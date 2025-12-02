# VOK LeadGen - Production Deployment Script
# This script prepares and deploys the application using Docker Compose

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "VOK LeadGen - Production Deployment" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is installed
Write-Host "Checking Docker installation..." -ForegroundColor Yellow
try {
    docker --version | Out-Null
    docker-compose --version | Out-Null
    Write-Host "✓ Docker and Docker Compose are installed" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker or Docker Compose not found!" -ForegroundColor Red
    Write-Host "Please install Docker Desktop from https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
    exit 1
}

Write-Host ""

# Check if .env file exists
if (-not (Test-Path ".env")) {
    Write-Host "✗ .env file not found!" -ForegroundColor Red
    Write-Host "Creating .env from .env.production..." -ForegroundColor Yellow
    Copy-Item ".env.production" ".env"
    Write-Host "⚠ IMPORTANT: Edit .env file and update all placeholder values!" -ForegroundColor Red
    Write-Host "Press any key to continue after editing .env..." -ForegroundColor Yellow
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
}

Write-Host ""

# Generate SECRET_KEY if not set
Write-Host "Checking SECRET_KEY..." -ForegroundColor Yellow
$envContent = Get-Content ".env" -Raw
if ($envContent -match "SECRET_KEY=GENERATE_SECURE_KEY_HERE" -or $envContent -match "SECRET_KEY=your-secret-key") {
    Write-Host "Generating secure SECRET_KEY..." -ForegroundColor Yellow
    $secretKey = -join ((65..90) + (97..122) + (48..57) | Get-Random -Count 32 | ForEach-Object {[char]$_})
    $envContent = $envContent -replace "SECRET_KEY=.*", "SECRET_KEY=$secretKey"
    Set-Content ".env" $envContent
    Write-Host "✓ SECRET_KEY generated" -ForegroundColor Green
}

Write-Host ""

# Ask deployment confirmation
Write-Host "Ready to deploy with the following services:" -ForegroundColor Cyan
Write-Host "  - PostgreSQL Database" -ForegroundColor White
Write-Host "  - Redis Cache" -ForegroundColor White
Write-Host "  - Backend API (FastAPI)" -ForegroundColor White
Write-Host "  - Frontend (Next.js)" -ForegroundColor White
Write-Host ""

$confirmation = Read-Host "Continue with deployment? (yes/no)"
if ($confirmation -ne "yes") {
    Write-Host "Deployment cancelled." -ForegroundColor Yellow
    exit 0
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Starting Deployment..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Stop any running containers
Write-Host "Stopping existing containers..." -ForegroundColor Yellow
docker-compose -f docker-compose.prod.yml down

Write-Host ""

# Build images
Write-Host "Building Docker images..." -ForegroundColor Yellow
docker-compose -f docker-compose.prod.yml build

if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Build failed!" -ForegroundColor Red
    exit 1
}

Write-Host "✓ Build completed successfully" -ForegroundColor Green
Write-Host ""

# Start services
Write-Host "Starting services..." -ForegroundColor Yellow
docker-compose -f docker-compose.prod.yml up -d

if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Failed to start services!" -ForegroundColor Red
    exit 1
}

Write-Host "✓ Services started successfully" -ForegroundColor Green
Write-Host ""

# Wait for services to be ready
Write-Host "Waiting for services to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Check service status
Write-Host ""
Write-Host "Service Status:" -ForegroundColor Cyan
docker-compose -f docker-compose.prod.yml ps

Write-Host ""

# Initialize database
Write-Host "Initializing database..." -ForegroundColor Yellow
docker-compose -f docker-compose.prod.yml exec -T backend python initialize_db.py

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Database initialized" -ForegroundColor Green
} else {
    Write-Host "⚠ Database initialization may have failed. Check logs." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Deployment Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Application URLs:" -ForegroundColor Cyan
Write-Host "  Frontend: http://localhost:3000" -ForegroundColor White
Write-Host "  Backend API: http://localhost:8000" -ForegroundColor White
Write-Host "  API Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "Login Credentials:" -ForegroundColor Cyan
Write-Host "  Email: veerajmatnale@gmail.com" -ForegroundColor White
Write-Host "  Password: vokadmin123" -ForegroundColor White
Write-Host ""
Write-Host "Useful Commands:" -ForegroundColor Cyan
Write-Host "  View logs: docker-compose -f docker-compose.prod.yml logs -f" -ForegroundColor White
Write-Host "  Stop services: docker-compose -f docker-compose.prod.yml down" -ForegroundColor White
Write-Host "  Restart services: docker-compose -f docker-compose.prod.yml restart" -ForegroundColor White
Write-Host ""
Write-Host "📖 For more details, see DEPLOYMENT_GUIDE.md" -ForegroundColor Yellow
Write-Host ""
