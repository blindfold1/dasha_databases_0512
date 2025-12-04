# ИНСТРУКЦИЯ ПО НАСТРОЙКЕ БАЗЫ ДАННЫХ
## Система "Страховое Агентство"

## ПРОБЛЕМА: "Failed to connect"
Это означает, что приложение не может подключиться к PostgreSQL.

## РЕШЕНИЯ:

### ВАРИАНТ 1: Использовать Docker (РЕКОМЕНДУЕТСЯ)

1. **Запустите Docker Desktop** (если установлен)
   - Откройте Docker Desktop и дождитесь полного запуска

2. **Запустите PostgreSQL контейнер:**
   ```powershell
   docker run --name postgres-music-studio `
     -e POSTGRES_PASSWORD=postgres `
     -e POSTGRES_DB=music_studio `
     -p 5432:5432 -d postgres:15
   ```

3. **Настройте базу данных:**
   ```powershell
   venv\Scripts\python.exe setup_postgres.py
   ```

4. **Запустите сервер:**
   ```powershell
   venv\Scripts\python.exe src\main.py
   ```

---

### ВАРИАНТ 2: Использовать локальный PostgreSQL

1. **Убедитесь, что PostgreSQL установлен и запущен:**
   - Откройте "Службы" (services.msc)
   - Найдите службу PostgreSQL и запустите её

2. **Создайте базу данных:**
   ```sql
   CREATE DATABASE music_studio;
   ```

3. **Установите пароль через переменную окружения:**
   ```powershell
   $env:DB_PASSWORD='ваш_пароль'
   ```

4. **Настройте базу данных:**
   ```powershell
   venv\Scripts\python.exe setup_postgres.py
   ```

5. **Запустите сервер:**
   ```powershell
   venv\Scripts\python.exe src\main.py
   ```

---

### ВАРИАНТ 3: Использовать SQLite (для тестирования)

Если PostgreSQL недоступен, можно временно использовать SQLite для проверки функционала.

**Примечание**: Текущая версия приложения настроена на PostgreSQL. Для SQLite потребуется адаптация кода.

---

## ПРОВЕРКА ПОДКЛЮЧЕНИЯ

После настройки БД проверьте подключение:

```powershell
venv\Scripts\python.exe check_connection.ps1
```

Или запустите тестовый скрипт:

```powershell
venv\Scripts\python.exe test_project_structure.py
```

---

## БЫСТРЫЙ СТАРТ (если Docker установлен)

1. Запустите Docker Desktop
2. Выполните:
   ```powershell
   .\start_postgres.ps1
   venv\Scripts\python.exe setup_postgres.py
   venv\Scripts\python.exe src\main.py
   ```

Приложение будет доступно по адресу: http://localhost:8000

