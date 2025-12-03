# VOK LeadGen Backend Startup Script
# This script activates the virtual environment and starts the FastAPI backend server

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   VOK LeadGen Backend Startup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (-Not (Test-Path ".\venv\Scripts\Activate.ps1")) {
    Write-Host "ERROR: Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run: python -m venv venv" -ForegroundColor Yellow
    exit 1
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Green
& .\venv\Scripts\Activate.ps1

# Check if .env file exists
if (-Not (Test-Path ".\.env")) {
    Write-Host "Warning: .env file not found!" -ForegroundColor Yellow
    Write-Host "Creating .env from template..." -ForegroundColor Yellow
    Copy-Item .env.example .env -ErrorAction SilentlyContinue
    Write-Host "Please update .env with your database credentials!" -ForegroundColor Yellow
    Write-Host ""
}

# Display environment info
Write-Host "Python version: $((python --version))" -ForegroundColor Green
Write-Host "Working directory: $(Get-Location)" -ForegroundColor Green
Write-Host ""

# Check if database is configured
try {
    $envContent = Get-Content .env -ErrorAction Stop
    if ($envContent -match "DATABASE_URL=postgresql://") {
        Write-Host "PostgreSQL database configured" -ForegroundColor Green
    } else {
        Write-Host "Warning: DATABASE_URL not configured for PostgreSQL" -ForegroundColor Yellow
    }
} catch {
    Write-Host "Warning: Could not read .env file" -ForegroundColor Yellow
}
Write-Host ""

# Start the backend server
Write-Host "Starting FastAPI backend server..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "API Documentation: http://localhost:8000/docs" -ForegroundColor Magenta
Write-Host "Health Check: http://localhost:8000/health" -ForegroundColor Magenta
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Gray
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Run uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
