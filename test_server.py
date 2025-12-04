#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Тестовый скрипт для проверки запуска сервера"""

import sys
import os

# Добавляем путь к src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

print("=" * 50)
print("Проверка зависимостей...")
print("=" * 50)

try:
    import fastapi
    print("[OK] FastAPI установлен")
except ImportError as e:
    print(f"[ERROR] FastAPI не установлен: {e}")
    sys.exit(1)

try:
    import psycopg2
    print("[OK] psycopg2 установлен")
except ImportError as e:
    print(f"[ERROR] psycopg2 не установлен: {e}")
    sys.exit(1)

try:
    import bcrypt
    print("[OK] bcrypt установлен")
except ImportError as e:
    print(f"[ERROR] bcrypt не установлен: {e}")
    sys.exit(1)

print("\n" + "=" * 50)
print("Проверка подключения к БД...")
print("=" * 50)

try:
    conn = psycopg2.connect(
        dbname="music_studio",
        user="postgres",
        password="postgres",
        host="localhost"
    )
    print("[OK] Подключение к БД успешно")
    conn.close()
except psycopg2.OperationalError as e:
    print(f"[ERROR] Ошибка подключения к БД: {e}")
    print("\nУбедитесь, что:")
    print("  1. PostgreSQL запущен")
    print("  2. База данных 'music_studio' создана")
    print("  3. Параметры подключения правильные")
    sys.exit(1)

print("\n" + "=" * 50)
print("Проверка импорта приложения...")
print("=" * 50)

try:
    from main import app
    print("[OK] Приложение успешно импортировано")
except Exception as e:
    print(f"✗ Ошибка импорта приложения: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 50)
print("Все проверки пройдены!")
print("=" * 50)
print("\nДля запуска сервера выполните:")
print("  uvicorn src.main:app --host 127.0.0.1 --port 8000 --reload")
print("\nИли используйте файл start_server.bat")

