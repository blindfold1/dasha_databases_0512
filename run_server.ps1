# Script to run server with visible output
$env:DB_NAME='insurance'
$env:DB_PASSWORD='3103'

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Starting server 'Insurance Agency'" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Database: $env:DB_NAME" -ForegroundColor Yellow
Write-Host "User: postgres" -ForegroundColor Yellow
Write-Host ""
Write-Host "Application will be available at:" -ForegroundColor Green
Write-Host "  http://localhost:8000" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
Write-Host ""
Write-Host "Starting server..." -ForegroundColor White
Write-Host ""

# Run server (output will be visible in terminal)
venv\Scripts\python.exe src\main.py
