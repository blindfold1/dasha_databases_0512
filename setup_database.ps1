# Скрипт для выполнения всех SQL скриптов в базе данных
# Для системы "Страховое Агентство"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Настройка структуры базы данных" -ForegroundColor Cyan
Write-Host "Страховое Агентство" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$dbName = "music_studio"  # Используем существующее имя для совместимости
$dbUser = "postgres"

# Запрашиваем пароль
$dbPassword = Read-Host "Введите пароль PostgreSQL (или нажмите Enter для попытки стандартных)" -AsSecureString
$plainPassword = [Runtime.InteropServices.Marshal]::PtrToStringAuto(
    [Runtime.InteropServices.Marshal]::SecureStringToBSTR($dbPassword)
)

if ([string]::IsNullOrEmpty($plainPassword)) {
    $passwords = @('postgres', '123456', 'root', 'admin', '')
} else {
    $passwords = @($plainPassword)
}

$scripts = @(
    "sql/create_tables.sql",
    "sql/insert_data.sql",
    "sql/procedures.sql",
    "sql/triggers.sql",
    "sql/views.sql"
)

# Проверяем Docker
$dockerAvailable = $false
try {
    $null = docker ps 2>&1
    if ($LASTEXITCODE -eq 0) {
        $containerRunning = docker ps --filter "name=postgres" --format "{{.Names}}" 2>&1
        if ($containerRunning -match "postgres") {
            $dockerAvailable = $true
            Write-Host "[INFO] Используется Docker контейнер" -ForegroundColor Yellow
        }
    }
} catch {}

if ($dockerAvailable) {
    Write-Host "[INFO] Используется Docker контейнер" -ForegroundColor Yellow
    Write-Host ""
    
    foreach ($script in $scripts) {
        if (Test-Path $script) {
            Write-Host "Выполнение: $script..." -ForegroundColor Cyan
            Get-Content $script | docker exec -i $containerRunning psql -U postgres -d $dbName 2>&1 | Out-Null
            if ($LASTEXITCODE -eq 0) {
                Write-Host "[OK] $script выполнен успешно" -ForegroundColor Green
            } else {
                Write-Host "[ERROR] Ошибка при выполнении $script" -ForegroundColor Red
            }
        } else {
            Write-Host "[WARNING] Файл $script не найден" -ForegroundColor Yellow
        }
    }
} else {
    Write-Host "[INFO] Используется локальный PostgreSQL" -ForegroundColor Yellow
    Write-Host ""
    
    # Проверяем наличие psql
    $psqlPath = Get-Command psql -ErrorAction SilentlyContinue
    if (-not $psqlPath) {
        Write-Host "[ERROR] psql не найден в PATH" -ForegroundColor Red
        Write-Host "[INFO] Установите PostgreSQL или используйте Docker" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "Альтернатива: используйте Python скрипт setup_postgres.py" -ForegroundColor Yellow
        exit 1
    }
    
    $connected = $false
    foreach ($pwd in $passwords) {
        try {
            $env:PGPASSWORD = $pwd
            Write-Host "Попытка подключения с паролем..." -ForegroundColor Cyan
            
            # Проверяем существование базы
            $checkDb = "SELECT 1 FROM pg_database WHERE datname = '$dbName'"
            $result = & psql -U $dbUser -d postgres -t -c $checkDb 2>&1
            if ($result -match "1") {
                Write-Host "[OK] База данных '$dbName' существует" -ForegroundColor Green
            } else {
                Write-Host "[INFO] Создание базы данных '$dbName'..." -ForegroundColor Yellow
                & psql -U $dbUser -d postgres -c "CREATE DATABASE $dbName" 2>&1 | Out-Null
                if ($LASTEXITCODE -eq 0) {
                    Write-Host "[OK] База данных создана" -ForegroundColor Green
                }
            }
            
            foreach ($script in $scripts) {
                if (Test-Path $script) {
                    Write-Host "Выполнение: $script..." -ForegroundColor Cyan
                    & psql -U $dbUser -d $dbName -f $script 2>&1 | Out-Null
                    if ($LASTEXITCODE -eq 0) {
                        Write-Host "[OK] $script выполнен успешно" -ForegroundColor Green
                    } else {
                        Write-Host "[WARNING] Возможны ошибки в $script (проверьте вручную)" -ForegroundColor Yellow
                    }
                } else {
                    Write-Host "[WARNING] Файл $script не найден" -ForegroundColor Yellow
                }
            }
            
            $connected = $true
            break
        } catch {
            Write-Host "[INFO] Попытка с другим паролем..." -ForegroundColor Yellow
            continue
        }
    }
    
    if (-not $connected) {
        Write-Host "[ERROR] Не удалось подключиться к PostgreSQL" -ForegroundColor Red
        Write-Host ""
        Write-Host "РЕШЕНИЕ:" -ForegroundColor Yellow
        Write-Host "1. Установите пароль через переменную окружения:" -ForegroundColor Yellow
        Write-Host "   `$env:DB_PASSWORD='ваш_пароль'" -ForegroundColor Yellow
        Write-Host "2. Или используйте Python скрипт:" -ForegroundColor Yellow
        Write-Host "   venv\Scripts\python.exe setup_postgres.py" -ForegroundColor Yellow
    }
    
    $env:PGPASSWORD = $null
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Настройка завершена!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Теперь можно запустить сервер:" -ForegroundColor Green
Write-Host "  venv\Scripts\python.exe src\main.py" -ForegroundColor Green
Write-Host ""

