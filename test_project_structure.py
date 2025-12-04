"""
Упрощенный тест для проверки структуры БД без подключения
"""
import os

def check_files():
    """Проверка наличия всех необходимых файлов"""
    print("=" * 60)
    print("ПРОВЕРКА СТРУКТУРЫ ПРОЕКТА")
    print("=" * 60)
    
    required_files = {
        'SQL схемы': [
            'sql/create_tables.sql',
            'lab3/lab3_schema.sql'
        ],
        'SQL данные': [
            'sql/insert_data.sql',
            'lab4/lab4_data.sql'
        ],
        'SQL запросы': [
            'lab5/lab5_queries.sql',
            'lab6/lab6_logging.sql',
            'lab7/lab7_indexes.sql'
        ],
        'Код приложения': [
            'src/main.py'
        ],
        'Шаблоны': [
            'templates/login.html',
            'templates/register.html',
            'templates/users.html',
            'templates/user_form.html',
            'templates/logs.html',
            'templates/admin_dashboard.html',
            'templates/client_dashboard.html',
            'templates/employee_dashboard.html'
        ]
    }
    
    all_ok = True
    for category, files in required_files.items():
        print(f"\n{category}:")
        for file in files:
            if os.path.exists(file):
                print(f"  [OK] {file}")
            else:
                print(f"  [FAIL] {file} - ОТСУТСТВУЕТ")
                all_ok = False
    
    return all_ok

def check_code_implementation():
    """Проверка реализации функций в коде"""
    print("\n" + "=" * 60)
    print("ПРОВЕРКА РЕАЛИЗАЦИИ ФУНКЦИЙ В КОДЕ")
    print("=" * 60)
    
    try:
        with open('src/main.py', 'r', encoding='utf-8') as f:
            code = f.read()
        
        functions_to_check = {
            'Авторизация': ['/login', 'email', 'password', 'bcrypt'],
            'Регистрация': ['/register', 'INSERT INTO person'],
            'Управление пользователями': [
                '/users', '/users/create', '/users/edit', 
                '/users/update', '/users/delete'
            ],
            'Журналирование': [
                'user_log', 'INSERT INTO user_log', 
                '/logs', 'action_type', 'severity'
            ],
            'Страховые продукты': ['/products', 'insurance_product'],
            'Полисы': ['/policies', 'policy', 'policy_number'],
            'Страховые случаи': ['/claims', 'claim', 'incident_date'],
            'Платежи': ['/payments', 'payment']
        }
        
        all_ok = True
        for func_name, keywords in functions_to_check.items():
            found = all(keyword.lower() in code.lower() for keyword in keywords)
            if found:
                print(f"[OK] {func_name}: реализовано")
            else:
                print(f"[FAIL] {func_name}: не все функции найдены")
                all_ok = False
        
        return all_ok
    except Exception as e:
        print(f"Ошибка проверки кода: {e}")
        return False

def check_sql_schema():
    """Проверка SQL схемы"""
    print("\n" + "=" * 60)
    print("ПРОВЕРКА SQL СХЕМЫ")
    print("=" * 60)
    
    try:
        with open('sql/create_tables.sql', 'r', encoding='utf-8') as f:
            schema = f.read()
        
        required_tables = [
            'role', 'person', 'client_details', 'agent_details', 
            'admin_details', 'insurance_product', 'policy', 
            'claim', 'payment', 'user_log'
        ]
        
        all_ok = True
        for table in required_tables:
            if f'CREATE TABLE {table}' in schema or f'CREATE TABLE {table}(' in schema:
                print(f"[OK] Таблица {table} найдена")
            else:
                print(f"[FAIL] Таблица {table} не найдена")
                all_ok = False
        
        # Проверка индексов
        required_indexes = [
            'idx_person_role', 'idx_policy_client', 
            'idx_policy_agent', 'idx_claim_policy', 'idx_payment_policy'
        ]
        
        print("\nИндексы:")
        for idx in required_indexes:
            if f'CREATE INDEX {idx}' in schema:
                print(f"[OK] Индекс {idx} найден")
            else:
                print(f"[FAIL] Индекс {idx} не найден")
                all_ok = False
        
        return all_ok
    except Exception as e:
        print(f"Ошибка проверки схемы: {e}")
        return False

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("ПОЛНАЯ ПРОВЕРКА ПРОЕКТА")
    print("=" * 60)
    
    results = []
    results.append(("Структура файлов", check_files()))
    results.append(("Реализация функций", check_code_implementation()))
    results.append(("SQL схема", check_sql_schema()))
    
    print("\n" + "=" * 60)
    print("ИТОГИ")
    print("=" * 60)
    
    for name, result in results:
        status = "[OK] ПРОЙДЕНО" if result else "[FAIL] ПРОВАЛЕНО"
        print(f"{name}: {status}")
    
    all_passed = all(r[1] for r in results)
    if all_passed:
        print("\n[SUCCESS] ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ УСПЕШНО!")
    else:
        print("\n[ERROR] Обнаружены проблемы. Проверьте вывод выше.")

