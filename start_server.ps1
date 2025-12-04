# Скрипт для быстрого запуска сервера с правильными настройками БД

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Запуск сервера 'Страховое Агентство'" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Устанавливаем переменные окружения
$env:DB_NAME = "insurance"
$env:DB_PASSWORD = "3103"
$env:DB_USER = "postgres"
$env:DB_HOST = "localhost"
$env:DB_PORT = "5432"

Write-Host "Настройки подключения:" -ForegroundColor Yellow
Write-Host "  База данных: $env:DB_NAME"
Write-Host "  Пользователь: $env:DB_USER"
Write-Host "  Хост: $env:DB_HOST"
Write-Host "  Порт: $env:DB_PORT"
Write-Host ""

Write-Host "Запуск сервера..." -ForegroundColor Green
Write-Host "Приложение будет доступно по адресу: http://localhost:8000" -ForegroundColor Cyan
Write-Host "Для остановки нажмите Ctrl+C" -ForegroundColor Yellow
Write-Host ""

# Запускаем сервер
venv\Scripts\python.exe src\main.py

