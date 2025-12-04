"""
Тестовый скрипт для проверки всех требований и функционала системы "Страховое Агентство"
"""
import sys
import os

# Добавляем путь к проекту
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
except ImportError:
    try:
        import psycopg
        from psycopg.rows import dict_row
        USE_PSYCOPG3 = True
    except ImportError:
        print("ОШИБКА: Не установлен psycopg2 или psycopg3")
        sys.exit(1)

def get_db():
    db_name = os.environ.get('DB_NAME', 'music_studio')
    db_user = os.environ.get('DB_USER', 'postgres')
    db_password = os.environ.get('DB_PASSWORD')
    db_host = os.environ.get('DB_HOST', 'localhost')
    db_port = int(os.environ.get('DB_PORT', '5432'))
    
    passwords = [db_password] if db_password else ['postgres', '123456', 'root', 'admin', '']
    
    for pwd in passwords:
        try:
            if 'USE_PSYCOPG3' in globals() and USE_PSYCOPG3:
                conn = psycopg.connect(
                    dbname=db_name, user=db_user, password=pwd, host=db_host, port=db_port
                )
            else:
                dsn = f"dbname={db_name} user={db_user} host={db_host} port={db_port}"
                if pwd: dsn += f" password={pwd}"
                conn = psycopg2.connect(dsn)
            return conn
        except:
            continue
    raise Exception("Не удалось подключиться к БД")

def test_requirements():
    """Проверка всех требований"""
    print("=" * 60)
    print("ПРОВЕРКА ТРЕБОВАНИЙ И ФУНКЦИОНАЛА")
    print("=" * 60)
    
    conn = get_db()
    cur = conn.cursor(cursor_factory=RealDictCursor if not 'USE_PSYCOPG3' in globals() else None)
    
    if 'USE_PSYCOPG3' in globals() and USE_PSYCOPG3:
        from psycopg.rows import dict_row
        cur = conn.cursor(row_factory=dict_row)
    
    results = {
        'passed': 0,
        'failed': 0,
        'warnings': 0
    }
    
    # ========== ТРЕБОВАНИЕ 1: Авторизация пользователя ==========
    print("\n1. ПРОВЕРКА АВТОРИЗАЦИИ ПОЛЬЗОВАТЕЛЯ")
    print("-" * 60)
    
    try:
        # Проверка таблицы person
        cur.execute("SELECT COUNT(*) as c FROM person")
        person_count = cur.fetchone()['c']
        print(f"✓ Таблица person существует, записей: {person_count}")
        
        # Проверка наличия поля password
        cur.execute("""
            SELECT column_name FROM information_schema.columns 
            WHERE table_name = 'person' AND column_name = 'password'
        """)
        if cur.fetchone():
            print("✓ Поле password существует в таблице person")
            results['passed'] += 1
        else:
            print("✗ Поле password отсутствует")
            results['failed'] += 1
        
        # Проверка наличия поля email
        cur.execute("""
            SELECT column_name FROM information_schema.columns 
            WHERE table_name = 'person' AND column_name = 'email'
        """)
        if cur.fetchone():
            print("✓ Поле email существует (для авторизации)")
            results['passed'] += 1
        else:
            print("✗ Поле email отсутствует")
            results['failed'] += 1
            
    except Exception as e:
        print(f"✗ Ошибка проверки авторизации: {e}")
        results['failed'] += 1
    
    # ========== ТРЕБОВАНИЕ 2: Управление пользователями ==========
    print("\n2. ПРОВЕРКА УПРАВЛЕНИЯ ПОЛЬЗОВАТЕЛЯМИ")
    print("-" * 60)
    
    try:
        # Проверка наличия минимум двух ролей
        cur.execute("SELECT COUNT(*) as c FROM role")
        role_count = cur.fetchone()['c']
        if role_count >= 2:
            print(f"✓ Ролей в системе: {role_count} (требуется минимум 2)")
            results['passed'] += 1
        else:
            print(f"✗ Ролей недостаточно: {role_count} (требуется минимум 2)")
            results['failed'] += 1
        
        # Проверка наличия роли администратора
        cur.execute("SELECT * FROM role WHERE name IN ('admin', 'Администратор')")
        admin_role = cur.fetchone()
        if admin_role:
            print(f"✓ Роль администратора существует (ID: {admin_role['id']})")
            results['passed'] += 1
        else:
            print("✗ Роль администратора не найдена")
            results['failed'] += 1
        
        # Проверка наличия других ролей
        cur.execute("SELECT * FROM role")
        all_roles = cur.fetchall()
        print(f"✓ Все роли в системе: {[r['name'] for r in all_roles]}")
        
        # Проверка структуры таблиц для детализации ролей
        for table in ['client_details', 'agent_details', 'admin_details']:
            cur.execute(f"""
                SELECT table_name FROM information_schema.tables 
                WHERE table_name = '{table}'
            """)
            if cur.fetchone():
                print(f"✓ Таблица {table} существует")
                results['passed'] += 1
            else:
                print(f"✗ Таблица {table} отсутствует")
                results['failed'] += 1
                
    except Exception as e:
        print(f"✗ Ошибка проверки управления пользователями: {e}")
        results['failed'] += 1
    
    # ========== ТРЕБОВАНИЕ 3: Журналирование действий ==========
    print("\n3. ПРОВЕРКА ЖУРНАЛИРОВАНИЯ ДЕЙСТВИЙ")
    print("-" * 60)
    
    try:
        # Проверка таблицы user_log
        cur.execute("SELECT table_name FROM information_schema.tables WHERE table_name = 'user_log'")
        if cur.fetchone():
            print("✓ Таблица user_log существует")
            results['passed'] += 1
        else:
            print("✗ Таблица user_log отсутствует")
            results['failed'] += 1
        
        # Проверка обязательных полей в user_log
        required_fields = ['person_id', 'action_type', 'action_description', 'action_time', 'ip_address', 'severity']
        for field in required_fields:
            cur.execute(f"""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name = 'user_log' AND column_name = '{field}'
            """)
            if cur.fetchone():
                print(f"✓ Поле {field} существует в user_log")
                results['passed'] += 1
            else:
                print(f"✗ Поле {field} отсутствует в user_log")
                results['failed'] += 1
        
        # Проверка наличия записей в логе
        cur.execute("SELECT COUNT(*) as c FROM user_log")
        log_count = cur.fetchone()['c']
        print(f"✓ Записей в журнале: {log_count}")
        
    except Exception as e:
        print(f"✗ Ошибка проверки журналирования: {e}")
        results['failed'] += 1
    
    # ========== ПРОВЕРКА БИЗНЕС-ФУНКЦИОНАЛА ==========
    print("\n4. ПРОВЕРКА БИЗНЕС-ФУНКЦИОНАЛА")
    print("-" * 60)
    
    # Проверка страховых продуктов
    try:
        cur.execute("SELECT table_name FROM information_schema.tables WHERE table_name = 'insurance_product'")
        if cur.fetchone():
            print("✓ Таблица insurance_product существует")
            results['passed'] += 1
        else:
            print("✗ Таблица insurance_product отсутствует")
            results['failed'] += 1
    except Exception as e:
        print(f"✗ Ошибка: {e}")
        results['failed'] += 1
    
    # Проверка полисов
    try:
        cur.execute("SELECT table_name FROM information_schema.tables WHERE table_name = 'policy'")
        if cur.fetchone():
            print("✓ Таблица policy существует")
            results['passed'] += 1
        else:
            print("✗ Таблица policy отсутствует")
            results['failed'] += 1
    except Exception as e:
        print(f"✗ Ошибка: {e}")
        results['failed'] += 1
    
    # Проверка страховых случаев
    try:
        cur.execute("SELECT table_name FROM information_schema.tables WHERE table_name = 'claim'")
        if cur.fetchone():
            print("✓ Таблица claim существует")
            results['passed'] += 1
        else:
            print("✗ Таблица claim отсутствует")
            results['failed'] += 1
    except Exception as e:
        print(f"✗ Ошибка: {e}")
        results['failed'] += 1
    
    # Проверка платежей
    try:
        cur.execute("SELECT table_name FROM information_schema.tables WHERE table_name = 'payment'")
        if cur.fetchone():
            print("✓ Таблица payment существует")
            results['passed'] += 1
        else:
            print("✗ Таблица payment отсутствует")
            results['failed'] += 1
    except Exception as e:
        print(f"✗ Ошибка: {e}")
        results['failed'] += 1
    
    # ========== ПРОВЕРКА ИНДЕКСОВ ==========
    print("\n5. ПРОВЕРКА ИНДЕКСОВ")
    print("-" * 60)
    
    try:
        required_indexes = [
            'idx_person_role',
            'idx_policy_client',
            'idx_policy_agent',
            'idx_claim_policy',
            'idx_payment_policy'
        ]
        
        for idx_name in required_indexes:
            cur.execute(f"""
                SELECT indexname FROM pg_indexes 
                WHERE indexname = '{idx_name}'
            """)
            if cur.fetchone():
                print(f"✓ Индекс {idx_name} существует")
                results['passed'] += 1
            else:
                print(f"✗ Индекс {idx_name} отсутствует")
                results['failed'] += 1
                
    except Exception as e:
        print(f"✗ Ошибка проверки индексов: {e}")
        results['failed'] += 1
    
    # ========== ПРОВЕРКА ВНЕШНИХ КЛЮЧЕЙ ==========
    print("\n6. ПРОВЕРКА ЦЕЛОСТНОСТИ ДАННЫХ (FOREIGN KEYS)")
    print("-" * 60)
    
    try:
        cur.execute("""
            SELECT 
                tc.table_name, 
                kcu.column_name, 
                ccu.table_name AS foreign_table_name,
                ccu.column_name AS foreign_column_name 
            FROM information_schema.table_constraints AS tc 
            JOIN information_schema.key_column_usage AS kcu
              ON tc.constraint_name = kcu.constraint_name
            JOIN information_schema.constraint_column_usage AS ccu
              ON ccu.constraint_name = tc.constraint_name
            WHERE tc.constraint_type = 'FOREIGN KEY'
            ORDER BY tc.table_name
        """)
        fks = cur.fetchall()
        print(f"✓ Найдено внешних ключей: {len(fks)}")
        for fk in fks[:5]:  # Показываем первые 5
            print(f"  - {fk['table_name']}.{fk['column_name']} -> {fk['foreign_table_name']}.{fk['foreign_column_name']}")
        if len(fks) > 5:
            print(f"  ... и еще {len(fks) - 5}")
        results['passed'] += 1
    except Exception as e:
        print(f"✗ Ошибка проверки внешних ключей: {e}")
        results['failed'] += 1
    
    # ========== ИТОГИ ==========
    print("\n" + "=" * 60)
    print("ИТОГИ ПРОВЕРКИ")
    print("=" * 60)
    print(f"✓ Пройдено проверок: {results['passed']}")
    print(f"✗ Провалено проверок: {results['failed']}")
    print(f"⚠ Предупреждений: {results['warnings']}")
    
    if results['failed'] == 0:
        print("\n✅ ВСЕ ТРЕБОВАНИЯ ВЫПОЛНЕНЫ!")
    else:
        print(f"\n❌ Обнаружено проблем: {results['failed']}")
    
    cur.close()
    conn.close()
    
    return results

if __name__ == "__main__":
    try:
        test_requirements()
    except Exception as e:
        print(f"\n❌ КРИТИЧЕСКАЯ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

