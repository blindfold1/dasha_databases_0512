"""
Скрипт для настройки базы данных "Страховое Агентство"
Создает БД и выполняет все SQL скрипты
"""
import sys
import os

# Устанавливаем кодировку
if sys.platform == 'win32':
    if hasattr(sys.stdout, 'reconfigure'):
        try:
            sys.stdout.reconfigure(encoding='utf-8', errors='replace')
            sys.stderr.reconfigure(encoding='utf-8', errors='replace')
        except:
            pass

try:
    import psycopg
    USE_PSYCOPG3 = True
except ImportError:
    try:
        import psycopg2
        USE_PSYCOPG3 = False
    except ImportError:
        print("ОШИБКА: Не установлен psycopg2 или psycopg3")
        print("Установите: pip install psycopg2-binary")
        sys.exit(1)

def connect_to_postgres(password=None):
    """Подключение к базе postgres для создания БД"""
    db_user = os.environ.get('DB_USER', 'postgres')
    db_host = os.environ.get('DB_HOST', 'localhost')
    db_port = int(os.environ.get('DB_PORT', '5432'))
    
    passwords = [password] if password else ['postgres', '123456', 'root', 'admin', '']
    
    for pwd in passwords:
        try:
            if USE_PSYCOPG3:
                conn = psycopg.connect(
                    dbname='postgres', user=db_user, password=pwd, host=db_host, port=db_port
                )
            else:
                dsn = f"dbname=postgres user={db_user} host={db_host} port={db_port}"
                if pwd: dsn += f" password={pwd}"
                conn = psycopg2.connect(dsn)
            return conn, pwd
        except Exception as e:
            continue
    return None, None

def execute_sql_file(conn, filepath):
    """Выполнение SQL файла"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            sql = f.read()
        
        cur = conn.cursor()
        cur.execute(sql)
        conn.commit()
        cur.close()
        return True
    except Exception as e:
        print(f"  Ошибка: {e}")
        conn.rollback()
        return False

def main():
    print("=" * 60)
    print("Настройка базы данных 'Страховое Агентство'")
    print("=" * 60)
    print()
    
    db_name = os.environ.get('DB_NAME', 'music_studio')
    
    # Пробуем подключиться
    print(f"Подключение к PostgreSQL...")
    conn, password = connect_to_postgres()
    
    if not conn:
        print("ОШИБКА: Не удалось подключиться к PostgreSQL")
        print()
        print("РЕШЕНИЕ:")
        print("1. Убедитесь, что PostgreSQL запущен")
        print("2. Установите пароль через переменную окружения:")
        print("   $env:DB_PASSWORD='ваш_пароль'")
        print("3. Или используйте Docker:")
        print("   docker run --name postgres-music-studio \\")
        print("     -e POSTGRES_PASSWORD=postgres \\")
        print("     -e POSTGRES_DB=music_studio \\")
        print("     -p 5432:5432 -d postgres:15")
        sys.exit(1)
    
    print("✓ Подключение успешно!")
    print()
    
    # Проверяем/создаем базу данных
    cur = conn.cursor()
    try:
        cur.execute(f"SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
        if not cur.fetchone():
            print(f"Создание базы данных '{db_name}'...")
            cur.execute(f'CREATE DATABASE "{db_name}"')
            conn.commit()
            print(f"✓ База данных создана")
        else:
            print(f"✓ База данных '{db_name}' уже существует")
    except Exception as e:
        print(f"Ошибка при работе с БД: {e}")
    finally:
        cur.close()
        conn.close()
    
    # Подключаемся к целевой БД
    print()
    print("Подключение к базе данных...")
    try:
        if USE_PSYCOPG3:
            target_conn = psycopg.connect(
                dbname=db_name, user='postgres', password=password, host='localhost', port=5432
            )
        else:
            dsn = f"dbname={db_name} user=postgres host=localhost port=5432"
            if password: dsn += f" password={password}"
            target_conn = psycopg2.connect(dsn)
        print("✓ Подключение успешно!")
    except Exception as e:
        print(f"ОШИБКА: {e}")
        sys.exit(1)
    
    # Выполняем SQL скрипты
    print()
    print("Выполнение SQL скриптов...")
    scripts = [
        "sql/create_tables.sql",
        "sql/insert_data.sql",
        "sql/procedures.sql",
        "sql/triggers.sql",
        "sql/views.sql"
    ]
    
    for script in scripts:
        if os.path.exists(script):
            print(f"  Выполнение: {script}...")
            if execute_sql_file(target_conn, script):
                print(f"  ✓ {script} выполнен")
            else:
                print(f"  ✗ Ошибка в {script}")
        else:
            print(f"  ⚠ {script} не найден")
    
    target_conn.close()
    
    print()
    print("=" * 60)
    print("Настройка завершена!")
    print("=" * 60)
    print()
    print("Теперь можно запустить сервер:")
    print("  venv\\Scripts\\python.exe src\\main.py")
    print()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nПрервано пользователем")
        sys.exit(1)
    except Exception as e:
        print(f"\nКРИТИЧЕСКАЯ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

