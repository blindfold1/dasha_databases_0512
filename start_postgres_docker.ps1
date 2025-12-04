# Быстрый запуск PostgreSQL через Docker для проекта "Страховое Агентство"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Запуск PostgreSQL через Docker" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Проверяем Docker
try {
    $null = docker --version 2>&1
    Write-Host "[OK] Docker установлен" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Docker не установлен или не запущен" -ForegroundColor Red
    Write-Host "Скачайте Docker Desktop: https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
    exit 1
}

$containerName = "postgres-music-studio"
$dbName = "music_studio"
$dbPassword = "postgres"
$dbPort = "5432"

# Проверяем, запущен ли контейнер
$running = docker ps --filter "name=$containerName" --format "{{.Names}}" 2>&1
if ($running -eq $containerName) {
    Write-Host "[INFO] Контейнер уже запущен" -ForegroundColor Yellow
} else {
    # Проверяем, существует ли контейнер
    $exists = docker ps -a --filter "name=$containerName" --format "{{.Names}}" 2>&1
    if ($exists -eq $containerName) {
        Write-Host "[INFO] Запуск существующего контейнера..." -ForegroundColor Yellow
        docker start $containerName 2>&1 | Out-Null
        Start-Sleep -Seconds 2
    } else {
        Write-Host "[INFO] Создание нового контейнера..." -ForegroundColor Yellow
        docker run --name $containerName `
            -e POSTGRES_PASSWORD=$dbPassword `
            -e POSTGRES_DB=$dbName `
            -p "${dbPort}:5432" `
            -d postgres:15 2>&1 | Out-Null
        
        Write-Host "[INFO] Ожидание запуска PostgreSQL..." -ForegroundColor Yellow
        Start-Sleep -Seconds 5
    }
}

# Проверяем, что контейнер запущен
$running = docker ps --filter "name=$containerName" --format "{{.Names}}" 2>&1
if ($running -eq $containerName) {
    Write-Host "[OK] Контейнер запущен!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Параметры подключения:" -ForegroundColor Cyan
    Write-Host "  Host: localhost" -ForegroundColor White
    Write-Host "  Port: $dbPort" -ForegroundColor White
    Write-Host "  Database: $dbName" -ForegroundColor White
    Write-Host "  User: postgres" -ForegroundColor White
    Write-Host "  Password: $dbPassword" -ForegroundColor White
    Write-Host ""
    Write-Host "Теперь выполните настройку БД:" -ForegroundColor Yellow
    Write-Host "  venv\Scripts\python.exe setup_postgres.py" -ForegroundColor Green
    Write-Host ""
} else {
    Write-Host "[ERROR] Не удалось запустить контейнер" -ForegroundColor Red
    Write-Host "Проверьте логи: docker logs $containerName" -ForegroundColor Yellow
}

