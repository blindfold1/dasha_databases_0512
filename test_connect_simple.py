#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Простой тест подключения с минимальными настройками"""

import os
import sys

# Очищаем ВСЕ переменные окружения, связанные с PostgreSQL
for key in list(os.environ.keys()):
    if any(x in key.upper() for x in ['PG', 'POSTGRES']):
        try:
            del os.environ[key]
        except:
            pass

# Устанавливаем только необходимые
os.environ['PGCLIENTENCODING'] = 'SQL_ASCII'  # Используем SQL_ASCII вместо UTF8
os.environ['LANG'] = 'C'
os.environ['LC_ALL'] = 'C'

print("Попытка подключения с SQL_ASCII кодировкой...")

try:
    import psycopg2
    
    # Пробуем подключиться
    conn = psycopg2.connect(
        dbname='music_studio',
        user='postgres',
        password='postgres',
        host='localhost',
        port=5432,
        connect_timeout=5
    )
    
    print("УСПЕХ! Подключение установлено")
    
    # Проверяем кодировку
    cur = conn.cursor()
    cur.execute("SHOW client_encoding")
    encoding = cur.fetchone()[0]
    print(f"Кодировка клиента: {encoding}")
    
    cur.execute("SELECT version()")
    version = cur.fetchone()[0]
    print(f"Версия PostgreSQL: {version[:50]}...")
    
    conn.close()
    print("Соединение закрыто")
    
except UnicodeDecodeError as e:
    print(f"ОШИБКА КОДИРОВКИ: {e}")
    print(f"Позиция ошибки: {e.start if hasattr(e, 'start') else 'unknown'}")
    import traceback
    traceback.print_exc()
except Exception as e:
    print(f"ДРУГАЯ ОШИБКА: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

