# Быстрое решение проблемы с PostgreSQL

## Проблема
Не удается подключиться к PostgreSQL на localhost:5432

## Быстрые решения

### 1. Проверьте, запущен ли PostgreSQL

**Windows:**
- Откройте "Службы" (services.msc)
- Найдите службу PostgreSQL
- Если она остановлена - запустите её
- Установите тип запуска "Автоматически"

**Или через PowerShell:**
```powershell
# Проверить службы
Get-Service | Where-Object { $_.Name -like "*postgres*" }

# Запустить службу (если найдена)
Start-Service postgresql-x64-15  # Замените на вашу версию
```

### 2. Используйте Docker (самый простой способ)

Если у вас установлен Docker:

```powershell
# Остановите существующий контейнер (если есть)
docker stop postgres-music-studio 2>$null
docker rm postgres-music-studio 2>$null

# Запустите новый контейнер PostgreSQL
docker run --name postgres-music-studio `
  -e POSTGRES_PASSWORD=postgres `
  -e POSTGRES_DB=music_studio `
  -p 5432:5432 `
  -d postgres:15

# Проверьте, что контейнер запущен
docker ps | Select-String postgres
```

После этого подключение должно работать с параметрами по умолчанию.

### 3. Проверьте пароль через pgAdmin

1. Откройте pgAdmin
2. Подключитесь к серверу PostgreSQL
3. Если запрашивает пароль - используйте тот, который вы установили
4. После подключения выполните:
   ```sql
   ALTER USER postgres WITH PASSWORD 'postgres';
   ```

### 4. Создайте базу данных вручную

Если PostgreSQL запущен, но базы данных нет:

```powershell
# Через psql (если установлен)
psql -U postgres
CREATE DATABASE music_studio;
\q
```

Или через pgAdmin:
- Правой кнопкой на "Databases" → Create → Database
- Имя: `music_studio`

### 5. Настройте параметры подключения

Если ваш пароль не "postgres", установите переменные окружения:

```powershell
$env:DB_PASSWORD="ваш_пароль"
```

Затем запустите сервер.

## После настройки PostgreSQL

Выполните SQL скрипты для создания структуры БД:

```powershell
cd C:\Users\Kirill\dasha\databases

# Если используете psql
psql -U postgres -d music_studio -f sql/create_tables.sql
psql -U postgres -d music_studio -f sql/insert_data.sql
psql -U postgres -d music_studio -f sql/procedures.sql
psql -U postgres -d music_studio -f sql/triggers.sql
psql -U postgres -d music_studio -f sql/views.sql
```

Или используйте pgAdmin для выполнения этих скриптов.

## Проверка

После настройки запустите:
```powershell
.\venv\Scripts\python.exe setup_postgres.py
```

Если все ОК - запустите сервер:
```powershell
.\venv\Scripts\python.exe -m uvicorn src.main:app --host 127.0.0.1 --port 8000
```

