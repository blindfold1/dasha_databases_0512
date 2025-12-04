# Скрипт для проверки и настройки базы данных "Страховое Агентство"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Проверка подключения к PostgreSQL" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Проверяем Docker
$dockerAvailable = $false
try {
    $null = docker ps 2>&1
    if ($LASTEXITCODE -eq 0) {
        $containerRunning = docker ps --filter "name=postgres" --format "{{.Names}}" 2>&1
        if ($containerRunning -match "postgres") {
            $dockerAvailable = $true
            Write-Host "[INFO] Найден Docker контейнер PostgreSQL" -ForegroundColor Yellow
        }
    }
} catch {}

if (-not $dockerAvailable) {
    Write-Host "[INFO] Docker не используется, проверяем локальный PostgreSQL" -ForegroundColor Yellow
}

# Имя базы данных
$dbName = "music_studio"  # Используем существующее имя для совместимости

Write-Host ""
Write-Host "Попытка подключения к базе данных '$dbName'..." -ForegroundColor Cyan

# Пробуем подключиться через Python
$testScript = @"
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
except ImportError:
    try:
        import psycopg
        USE_PSYCOPG3 = True
    except ImportError:
        print('ERROR: psycopg2 or psycopg3 not installed')
        sys.exit(1)

db_name = '$dbName'
db_user = 'postgres'
passwords = ['postgres', '123456', 'root', 'admin', '']
db_host = 'localhost'
db_port = 5432

last_error = None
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
        
        cur = conn.cursor()
        cur.execute("SELECT version()")
        version = cur.fetchone()[0]
        print(f'SUCCESS: Connected to PostgreSQL')
        print(f'Version: {version.split(",")[0]}')
        
        # Проверяем таблицы
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_type = 'BASE TABLE'
            ORDER BY table_name
        """)
        tables = cur.fetchall()
        if tables:
            print(f'Tables found: {len(tables)}')
            for t in tables[:5]:
                print(f'  - {t[0]}')
        else:
            print('WARNING: No tables found. Run setup_database.ps1')
        
        cur.close()
        conn.close()
        sys.exit(0)
    except Exception as e:
        last_error = str(e)
        continue

print(f'ERROR: {last_error}')
sys.exit(1)
"@

$testScript | Out-File -FilePath "test_connection_temp.py" -Encoding UTF8

try {
    $result = & "venv/Scripts/python.exe" "test_connection_temp.py" 2>&1
    Write-Host $result
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "[OK] Подключение к базе данных успешно!" -ForegroundColor Green
    } else {
        Write-Host ""
        Write-Host "[ERROR] Не удалось подключиться к базе данных" -ForegroundColor Red
        Write-Host ""
        Write-Host "РЕШЕНИЕ:" -ForegroundColor Yellow
        Write-Host "1. Убедитесь, что PostgreSQL запущен" -ForegroundColor Yellow
        Write-Host "2. Создайте базу данных: CREATE DATABASE $dbName;" -ForegroundColor Yellow
        Write-Host "3. Выполните SQL скрипты: .\setup_database.ps1" -ForegroundColor Yellow
    }
} catch {
    Write-Host "[ERROR] Ошибка выполнения теста: $_" -ForegroundColor Red
} finally {
    if (Test-Path "test_connection_temp.py") {
        Remove-Item "test_connection_temp.py" -ErrorAction SilentlyContinue
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan

