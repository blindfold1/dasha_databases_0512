#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Тест регистрации"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import psycopg2
from psycopg2.extras import RealDictCursor
import bcrypt

print("Тест регистрации пользователя...")
print("=" * 50)

try:
    conn = psycopg2.connect(
        dbname="music_studio",
        user="postgres",
        password="postgres",
        host="localhost"
    )
    print("[OK] Подключение к БД успешно")
    
    cur = conn.cursor()
    
    # Проверяем структуру таблицы Users
    cur.execute("""
        SELECT column_name, data_type, is_nullable 
        FROM information_schema.columns 
        WHERE table_name = 'users'
        ORDER BY ordinal_position
    """)
    columns = cur.fetchall()
    print("\nСтруктура таблицы Users:")
    for col in columns:
        print(f"  - {col[0]}: {col[1]} (nullable: {col[2]})")
    
    # Проверяем структуру таблицы Logs
    cur.execute("""
        SELECT column_name, data_type, is_nullable 
        FROM information_schema.columns 
        WHERE table_name = 'logs'
        ORDER BY ordinal_position
    """)
    columns = cur.fetchall()
    print("\nСтруктура таблицы Logs:")
    for col in columns:
        print(f"  - {col[0]}: {col[1]} (nullable: {col[2]})")
    
    # Тестируем вставку пользователя
    print("\n" + "=" * 50)
    print("Тест вставки пользователя...")
    
    test_email = "test_register@test.com"
    test_password = "test123"
    hashed = bcrypt.hashpw(test_password.encode(), bcrypt.gensalt()).decode('utf-8')
    
    # Удаляем тестового пользователя если существует
    cur.execute("DELETE FROM Users WHERE email = %s", (test_email,))
    conn.commit()
    
    cur.execute(
        "INSERT INTO Users (email, password_hash, first_name, last_name, role_id) VALUES (%s, %s, %s, %s, %s) RETURNING user_id",
        (test_email, hashed, "Test", "User", 3),
    )
    result = cur.fetchone()
    if result:
        user_id = result[0]
        print(f"[OK] Пользователь создан с ID: {user_id}")
        conn.commit()
        
        # Тестируем вставку в Logs
        print("\nТест вставки в Logs...")
        cur.execute("INSERT INTO Logs (user_id, action) VALUES (%s, %s)", (user_id, "Тест регистрации"))
        conn.commit()
        print("[OK] Запись в Logs успешна")
        
        # Удаляем тестового пользователя
        cur.execute("DELETE FROM Users WHERE email = %s", (test_email,))
        conn.commit()
        print("[OK] Тестовый пользователь удален")
    else:
        print("[ERROR] Не удалось получить user_id")
        conn.rollback()
    
    cur.close()
    conn.close()
    print("\n" + "=" * 50)
    print("Все тесты пройдены успешно!")
    
except psycopg2.OperationalError as e:
    print(f"[ERROR] Ошибка подключения к БД: {e}")
    sys.exit(1)
except psycopg2.IntegrityError as e:
    print(f"[ERROR] Ошибка целостности данных: {e}")
    sys.exit(1)
except Exception as e:
    print(f"[ERROR] Неожиданная ошибка: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

