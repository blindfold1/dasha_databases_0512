#!/usr/bin/env python3
"""
Тестовый скрипт для проверки функционала приложения Страховое Агентство
Проверяет все обязательные требования из технического задания
"""

import requests
import sys
from typing import Dict, List

BASE_URL = "http://localhost:8000"

def test_endpoint(method: str, url: str, data: Dict = None, cookies: Dict = None, expected_status: int = 200) -> bool:
    """Тестирует HTTP эндпоинт"""
    try:
        if method == "GET":
            response = requests.get(url, cookies=cookies)
        elif method == "POST":
            response = requests.post(url, data=data, cookies=cookies, allow_redirects=False)
        else:
            return False
        
        if response.status_code == expected_status:
            print(f"✓ {method} {url} - OK (статус {response.status_code})")
            return True
        else:
            print(f"✗ {method} {url} - FAILED (ожидался {expected_status}, получен {response.status_code})")
            return False
    except Exception as e:
        print(f"✗ {method} {url} - ERROR: {e}")
        return False

def main():
    print("=" * 60)
    print("ТЕСТИРОВАНИЕ ФУНКЦИОНАЛА СТРАХОВОГО АГЕНТСТВА")
    print("=" * 60)
    print()
    
    results = []
    
    # 1. Тест авторизации
    print("1. ТЕСТ АВТОРИЗАЦИИ")
    print("-" * 60)
    results.append(("Авторизация - страница входа", test_endpoint("GET", f"{BASE_URL}/")))
    results.append(("Авторизация - страница регистрации", test_endpoint("GET", f"{BASE_URL}/register")))
    print()
    
    # 2. Тест управления пользователями (требуется авторизация админа)
    print("2. ТЕСТ УПРАВЛЕНИЯ ПОЛЬЗОВАТЕЛЯМИ")
    print("-" * 60)
    print("⚠ Требуется авторизация администратора")
    results.append(("Управление пользователями - список", test_endpoint("GET", f"{BASE_URL}/users", expected_status=401)))
    results.append(("Управление пользователями - форма создания", test_endpoint("GET", f"{BASE_URL}/users/create", expected_status=401)))
    print()
    
    # 3. Тест журналирования
    print("3. ТЕСТ ЖУРНАЛИРОВАНИЯ")
    print("-" * 60)
    print("⚠ Требуется авторизация администратора")
    results.append(("Журнал действий", test_endpoint("GET", f"{BASE_URL}/logs", expected_status=401)))
    print()
    
    # 4. Тест основных страниц (требуется авторизация)
    print("4. ТЕСТ ОСНОВНЫХ СТРАНИЦ")
    print("-" * 60)
    print("⚠ Требуется авторизация")
    results.append(("Дашборд", test_endpoint("GET", f"{BASE_URL}/dashboard", expected_status=401)))
    results.append(("Страховые продукты", test_endpoint("GET", f"{BASE_URL}/products", expected_status=401)))
    results.append(("Полисы", test_endpoint("GET", f"{BASE_URL}/policies", expected_status=401)))
    results.append(("Страховые случаи", test_endpoint("GET", f"{BASE_URL}/claims", expected_status=401)))
    results.append(("Платежи", test_endpoint("GET", f"{BASE_URL}/payments", expected_status=401)))
    print()
    
    # 5. Проверка структуры БД через SQL
    print("5. ПРОВЕРКА СТРУКТУРЫ БД")
    print("-" * 60)
    try:
        import psycopg2
        from psycopg2.extras import RealDictCursor
        
        conn = psycopg2.connect(
            dbname=os.environ.get('DB_NAME', 'music_studio'),
            user=os.environ.get('DB_USER', 'postgres'),
            host=os.environ.get('DB_HOST', 'localhost'),
            port=int(os.environ.get('DB_PORT', '5432'))
        )
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        # Проверка обязательных таблиц
        required_tables = ['person', 'role', 'client_details', 'agent_details', 'admin_details', 
                          'insurance_product', 'policy', 'claim', 'payment', 'user_log']
        
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_type = 'BASE TABLE'
        """)
        existing_tables = [row['table_name'] for row in cur.fetchall()]
        
        for table in required_tables:
            if table in existing_tables:
                print(f"✓ Таблица {table} существует")
                results.append((f"Таблица {table}", True))
            else:
                print(f"✗ Таблица {table} НЕ найдена")
                results.append((f"Таблица {table}", False))
        
        # Проверка ролей
        cur.execute("SELECT name FROM role")
        roles = [row['name'] for row in cur.fetchall()]
        required_roles = ['admin', 'agent', 'client']
        
        for role in required_roles:
            if role in roles:
                print(f"✓ Роль {role} существует")
                results.append((f"Роль {role}", True))
            else:
                print(f"✗ Роль {role} НЕ найдена")
                results.append((f"Роль {role}", False))
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"✗ Ошибка проверки БД: {e}")
        results.append(("Проверка БД", False))
    
    print()
    
    # Итоги
    print("=" * 60)
    print("ИТОГИ ТЕСТИРОВАНИЯ")
    print("=" * 60)
    passed = sum(1 for _, result in results if result)
    total = len(results)
    print(f"Пройдено: {passed}/{total}")
    print()
    
    if passed == total:
        print("✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ!")
        return 0
    else:
        print("⚠ НЕКОТОРЫЕ ТЕСТЫ НЕ ПРОЙДЕНЫ")
        print("\nНе пройденные тесты:")
        for name, result in results:
            if not result:
                print(f"  - {name}")
        return 1

if __name__ == "__main__":
    import os
    sys.exit(main())

