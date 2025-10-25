# VOK LeadGen - Installation Verification Script
# Run this after setup to verify everything is working

Write-Host "================================" -ForegroundColor Cyan
Write-Host "VOK LeadGen - Installation Check" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

$errors = 0
$warnings = 0

# Check 1: Docker is running
Write-Host "✓ Checking Docker..." -NoNewline
try {
    docker --version | Out-Null
    Write-Host " OK" -ForegroundColor Green
} catch {
    Write-Host " FAILED" -ForegroundColor Red
    Write-Host "  → Docker is not installed or not running" -ForegroundColor Yellow
    $errors++
}

# Check 2: Docker Compose is available
Write-Host "✓ Checking Docker Compose..." -NoNewline
try {
    docker-compose --version | Out-Null
    Write-Host " OK" -ForegroundColor Green
} catch {
    Write-Host " FAILED" -ForegroundColor Red
    Write-Host "  → Docker Compose is not available" -ForegroundColor Yellow
    $errors++
}

# Check 3: .env file exists
Write-Host "✓ Checking .env file..." -NoNewline
if (Test-Path ".env") {
    Write-Host " OK" -ForegroundColor Green
} else {
    Write-Host " WARNING" -ForegroundColor Yellow
    Write-Host "  → .env file not found. Run: Copy-Item .env.example .env" -ForegroundColor Yellow
    $warnings++
}

# Check 4: Check if services are running
Write-Host "✓ Checking Docker services..." -NoNewline
try {
    $services = docker-compose ps --services 2>$null
    if ($services) {
        $runningServices = docker-compose ps --services --filter "status=running" 2>$null
        $expectedServices = @("db", "redis", "backend", "celery_worker", "celery_beat")
        $runningCount = ($runningServices | Measure-Object).Count
        
        if ($runningCount -ge 3) {
            Write-Host " OK ($runningCount services running)" -ForegroundColor Green
        } else {
            Write-Host " WARNING" -ForegroundColor Yellow
            Write-Host "  → Only $runningCount services running. Run: docker-compose up -d" -ForegroundColor Yellow
            $warnings++
        }
    } else {
        Write-Host " NOT STARTED" -ForegroundColor Yellow
        Write-Host "  → Services not running. Run: docker-compose up -d" -ForegroundColor Yellow
        $warnings++
    }
} catch {
    Write-Host " NOT STARTED" -ForegroundColor Yellow
    Write-Host "  → Services not running. Run: docker-compose up -d" -ForegroundColor Yellow
    $warnings++
}

# Check 5: Backend API is responding
Write-Host "✓ Checking Backend API..." -NoNewline
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/health" -TimeoutSec 5 -ErrorAction Stop
    if ($response.status -eq "healthy") {
        Write-Host " OK" -ForegroundColor Green
    } else {
        Write-Host " UNHEALTHY" -ForegroundColor Yellow
        $warnings++
    }
} catch {
    Write-Host " NOT RESPONDING" -ForegroundColor Yellow
    Write-Host "  → Backend not accessible. Check: docker-compose logs backend" -ForegroundColor Yellow
    $warnings++
}

# Check 6: Database is accessible
Write-Host "✓ Checking PostgreSQL..." -NoNewline
try {
    $dbCheck = docker-compose exec -T db pg_isready -U vok_user 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host " OK" -ForegroundColor Green
    } else {
        Write-Host " NOT READY" -ForegroundColor Yellow
        $warnings++
    }
} catch {
    Write-Host " NOT ACCESSIBLE" -ForegroundColor Yellow
    Write-Host "  → Database not accessible" -ForegroundColor Yellow
    $warnings++
}

# Check 7: Redis is accessible
Write-Host "✓ Checking Redis..." -NoNewline
try {
    $redisCheck = docker-compose exec -T redis redis-cli ping 2>$null
    if ($redisCheck -match "PONG") {
        Write-Host " OK" -ForegroundColor Green
    } else {
        Write-Host " NOT RESPONDING" -ForegroundColor Yellow
        $warnings++
    }
} catch {
    Write-Host " NOT ACCESSIBLE" -ForegroundColor Yellow
    $warnings++
}

# Check 8: API Documentation is accessible
Write-Host "✓ Checking API Docs..." -NoNewline
try {
    $docs = Invoke-WebRequest -Uri "http://localhost:8000/docs" -TimeoutSec 5 -UseBasicParsing -ErrorAction Stop
    if ($docs.StatusCode -eq 200) {
        Write-Host " OK" -ForegroundColor Green
    } else {
        Write-Host " FAILED" -ForegroundColor Yellow
        $warnings++
    }
} catch {
    Write-Host " NOT ACCESSIBLE" -ForegroundColor Yellow
    $warnings++
}

Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "Summary" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan

if ($errors -eq 0 -and $warnings -eq 0) {
    Write-Host "✅ All checks passed! Your installation is ready." -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Cyan
    Write-Host "  1. Create admin user: docker-compose exec backend python -m app.scripts.create_admin"
    Write-Host "  2. Access API docs: http://localhost:8000/docs"
    Write-Host "  3. See QUICKSTART.md for usage examples"
} elseif ($errors -eq 0) {
    Write-Host "⚠️  Installation complete with $warnings warning(s)." -ForegroundColor Yellow
    Write-Host "   Review warnings above and fix if needed."
} else {
    Write-Host "❌ Installation has $errors error(s) and $warnings warning(s)." -ForegroundColor Red
    Write-Host "   Please fix errors above before proceeding."
}

Write-Host ""
Write-Host "Useful commands:" -ForegroundColor Cyan
Write-Host "  Start services:    docker-compose up -d"
Write-Host "  Stop services:     docker-compose down"
Write-Host "  View logs:         docker-compose logs -f"
Write-Host "  Check services:    docker-compose ps"
Write-Host "  Create admin:      docker-compose exec backend python -m app.scripts.create_admin"
Write-Host ""
