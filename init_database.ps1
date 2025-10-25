# VOK LeadGen Database Initialization Script
# This script initializes the database tables and creates an admin user

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   VOK LeadGen Database Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (-Not (Test-Path ".\venv\Scripts\Activate.ps1")) {
    Write-Host "❌ Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run: python -m venv venv" -ForegroundColor Yellow
    exit 1
}

# Activate virtual environment
Write-Host "✓ Activating virtual environment..." -ForegroundColor Green
& .\venv\Scripts\Activate.ps1
Write-Host ""

# Check if .env file exists
if (-Not (Test-Path ".\.env")) {
    Write-Host "❌ .env file not found!" -ForegroundColor Red
    Write-Host "Please create .env file with DATABASE_URL" -ForegroundColor Yellow
    exit 1
}

Write-Host "Step 1: Creating database tables..." -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray

# Initialize database tables
$pythonCode = "from app.database import init_db; init_db(); print('Database tables created successfully')"
$initResult = python -c $pythonCode 2>&1

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ $initResult" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to create database tables!" -ForegroundColor Red
    Write-Host $initResult -ForegroundColor Red
    Write-Host ""
    Write-Host "Common issues:" -ForegroundColor Yellow
    Write-Host "1. PostgreSQL is not running" -ForegroundColor Yellow
    Write-Host "2. Database 'vok_leadgen' does not exist" -ForegroundColor Yellow
    Write-Host "3. Wrong credentials in .env DATABASE_URL" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "Step 2: Creating admin user..." -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""

# Create admin user interactively
python -m app.scripts.create_admin

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "   Database Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Start the backend: .\start_backend.ps1" -ForegroundColor White
Write-Host "2. Open API docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host "3. Login with your admin credentials" -ForegroundColor White
Write-Host ""
