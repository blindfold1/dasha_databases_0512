# Quick start PostgreSQL via Docker
$containerName = "postgres-music-studio"
$dbName = "music_studio"
$dbPassword = "postgres"

Write-Host "Checking Docker..." -ForegroundColor Cyan

try {
    docker --version | Out-Null
    Write-Host "[OK] Docker is available" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Docker not found" -ForegroundColor Red
    exit 1
}

$running = docker ps --filter "name=$containerName" --format "{{.Names}}" 2>&1
if ($running -eq $containerName) {
    Write-Host "[INFO] Container already running" -ForegroundColor Yellow
} else {
    $exists = docker ps -a --filter "name=$containerName" --format "{{.Names}}" 2>&1
    if ($exists -eq $containerName) {
        Write-Host "[INFO] Starting existing container..." -ForegroundColor Yellow
        docker start $containerName | Out-Null
        Start-Sleep -Seconds 3
    } else {
        Write-Host "[INFO] Creating new container..." -ForegroundColor Yellow
        docker run --name $containerName -e POSTGRES_PASSWORD=$dbPassword -e POSTGRES_DB=$dbName -p 5432:5432 -d postgres:15 | Out-Null
        Write-Host "[INFO] Waiting for PostgreSQL to start..." -ForegroundColor Yellow
        Start-Sleep -Seconds 5
    }
}

$running = docker ps --filter "name=$containerName" --format "{{.Names}}" 2>&1
if ($running -eq $containerName) {
    Write-Host "[SUCCESS] PostgreSQL is running!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Connection info:" -ForegroundColor Cyan
    Write-Host "  Host: localhost"
    Write-Host "  Port: 5432"
    Write-Host "  Database: $dbName"
    Write-Host "  User: postgres"
    Write-Host "  Password: $dbPassword"
    Write-Host ""
    Write-Host "Next step: Run setup script" -ForegroundColor Yellow
    Write-Host "  venv\Scripts\python.exe setup_postgres.py" -ForegroundColor Green
} else {
    Write-Host "[ERROR] Failed to start container" -ForegroundColor Red
}
