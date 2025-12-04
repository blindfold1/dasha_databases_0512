#!/usr/bin/env python3
"""
Скрипт для генерации хэшей паролей для вставки в базу данных.
Использование: python generate_password_hash.py <password>
"""

import sys
import bcrypt

if len(sys.argv) < 2:
    print("Использование: python generate_password_hash.py <password>")
    sys.exit(1)

password = sys.argv[1]
hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
print(f"Пароль: {password}")
print(f"Хэш: {hashed}")

