"""Альтернативный модуль подключения к БД с использованием psycopg (версия 3)"""

try:
    # Пробуем использовать psycopg (версия 3) - более новая версия без проблем с кодировкой
    import psycopg
    PSYCOPG3_AVAILABLE = True
    print("[db_connection] Используется psycopg (версия 3)")
except ImportError:
    PSYCOPG3_AVAILABLE = False
    print("[db_connection] psycopg3 не установлен, используем psycopg2")

def get_db_connection():
    """Создает подключение к базе данных"""
    if PSYCOPG3_AVAILABLE:
        # Используем psycopg (версия 3)
        try:
            conn = psycopg.connect(
                dbname='music_studio',
                user='postgres',
                password='postgres',
                host='localhost',
                port=5432
            )
            return conn
        except Exception as e:
            print(f"[db_connection] Ошибка подключения через psycopg3: {e}")
            raise
    else:
        # Используем psycopg2 с обработкой ошибок
        import psycopg2
        try:
            dsn = "dbname=music_studio user=postgres password=postgres host=localhost port=5432"
            conn = psycopg2.connect(dsn)
            return conn
        except Exception as e:
            print(f"[db_connection] Ошибка подключения через psycopg2: {e}")
            raise

