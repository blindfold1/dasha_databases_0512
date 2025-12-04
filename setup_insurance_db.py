"""
Скрипт для настройки базы данных "Страховое Агентство"
Подключается к базе insurance и выполняет все SQL скрипты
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

def execute_sql_file(conn, filepath):
    """Выполнение SQL файла"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            sql = f.read()
        
        # Разделяем на отдельные команды (для psycopg2)
        if not USE_PSYCOPG3:
            # Удаляем комментарии и разделяем по ;
            commands = [cmd.strip() for cmd in sql.split(';') if cmd.strip() and not cmd.strip().startswith('--')]
            cur = conn.cursor()
            for cmd in commands:
                if cmd:
                    try:
                        cur.execute(cmd)
                    except Exception as e:
                        # Игнорируем ошибки типа "table does not exist" при DROP
                        if 'does not exist' not in str(e).lower():
                            print(f"    Предупреждение: {e}")
            conn.commit()
            cur.close()
        else:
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
    
    db_name = 'insurance'
    db_user = 'postgres'
    db_password = '3103'
    db_host = 'localhost'
    db_port = 5432
    
    # Подключаемся к базе данных
    print(f"Подключение к базе данных '{db_name}'...")
    try:
        if USE_PSYCOPG3:
            conn = psycopg.connect(
                dbname=db_name, user=db_user, password=db_password, host=db_host, port=db_port
            )
        else:
            dsn = f"dbname={db_name} user={db_user} password={db_password} host={db_host} port={db_port}"
            conn = psycopg2.connect(dsn)
            with conn.cursor() as cur:
                cur.execute("SET client_encoding TO 'UTF8'")
            conn.commit()
        
        print("✓ Подключение успешно!")
    except Exception as e:
        print(f"ОШИБКА: Не удалось подключиться к базе данных")
        print(f"Детали: {e}")
        print()
        print("Убедитесь, что:")
        print("1. PostgreSQL запущен")
        print("2. База данных 'insurance' создана")
        print("3. Пароль: 3103")
        sys.exit(1)
    
    # Выполняем SQL скрипты в правильном порядке
    print()
    print("Выполнение SQL скриптов...")
    scripts = [
        ("sql/create_tables_insurance.sql", "Создание таблиц"),
        ("sql/insert_data_insurance.sql", "Вставка данных"),
        ("lab7/lab7_indexes.sql", "Создание индексов"),
    ]
    
    success_count = 0
    for script_path, description in scripts:
        if os.path.exists(script_path):
            print(f"  {description} ({script_path})...")
            if execute_sql_file(conn, script_path):
                print(f"  ✓ {description} выполнено")
                success_count += 1
            else:
                print(f"  ✗ Ошибка при выполнении {description}")
        else:
            print(f"  ⚠ Файл {script_path} не найден")
    
    conn.close()
    
    print()
    print("=" * 60)
    if success_count == len(scripts):
        print("✓ Настройка завершена успешно!")
    else:
        print(f"⚠ Настроено {success_count} из {len(scripts)} скриптов")
    print("=" * 60)
    print()
    print("Теперь можно запустить сервер:")
    print("  venv\\Scripts\\python.exe src\\main.py")
    print()
    print("Приложение будет доступно по адресу: http://localhost:8000")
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

