# 🚀 Manual Deployment Guide (No Docker)

## Prerequisites

- ✅ Python 3.11+ installed
- ✅ Node.js 18+ installed
- ✅ PostgreSQL 14+ installed and running
- ✅ Git (optional)

---

## Quick Start

### Option 1: Automated Setup

```powershell
# Run the deployment script
.\deploy_manual.ps1

# Start all services
.\start_all.ps1
```

### Option 2: Manual Step-by-Step

#### 1. Setup Backend

```powershell
# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Initialize database
python initialize_db.py
```

#### 2. Setup Frontend

```powershell
# Navigate to frontend
cd frontend\frontend

# Install dependencies
npm install

# Build for production
npm run build

# Go back to root
cd ..\..
```

#### 3. Start Services

**Terminal 1 - Backend:**
```powershell
.\start_backend.ps1
```

**Terminal 2 - Frontend:**
```powershell
.\start_frontend.ps1
```

**Or use single command:**
```powershell
.\start_all.ps1
```

---

## Environment Configuration

### Database Setup

1. **Create PostgreSQL Database:**
```sql
CREATE DATABASE vok_leadgen;
CREATE USER postgres WITH PASSWORD 'Veer1201';
GRANT ALL PRIVILEGES ON DATABASE vok_leadgen TO postgres;
```

2. **Update .env file:**
```env
DATABASE_URL=postgresql://postgres:Veer1201@localhost:5432/vok_leadgen
```

### Environment Variables

Edit `.env` file with your settings:
- Database credentials
- Email SMTP settings
- API keys for enrichment services
- LinkedIn/Instagram credentials (optional)

---

## Production Deployment

### For Windows Server

1. **Install IIS with URL Rewrite and ARR**
2. **Setup as Windows Service using NSSM:**

```powershell
# Install NSSM
choco install nssm

# Create backend service
nssm install VOKLeadGen-Backend "C:\path\to\venv\Scripts\python.exe" "C:\path\to\venv\Scripts\uvicorn.exe app.main:app --host 0.0.0.0 --port 8000"

# Create frontend service
nssm install VOKLeadGen-Frontend "C:\Program Files\nodejs\node.exe" "C:\path\to\frontend\frontend\node_modules\.bin\next start"

# Start services
nssm start VOKLeadGen-Backend
nssm start VOKLeadGen-Frontend
```

### For Cloud Hosting (Vercel + Railway)

#### Deploy Frontend to Vercel

```bash
# Install Vercel CLI
npm i -g vercel

# Navigate to frontend
cd frontend\frontend

# Deploy
vercel --prod
```

#### Deploy Backend to Railway

1. Go to https://railway.app
2. Create new project
3. Connect GitHub repository
4. Add PostgreSQL addon
5. Set environment variables
6. Deploy

---

## Access URLs

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Documentation:** http://localhost:8000/docs
- **Database:** localhost:5432

---

## Login Credentials

### Admin
- Email: `veerajmatnale@gmail.com`
- Password: `vokadmin123`

### Employees
- Email: `shruti.jadhav@triversesolutions.com`
- Password: `Triverse@2025`

- Email: `pratiksha.kharat@triversesolutions.com`
- Password: `Triverse@2025`

---

## Troubleshooting

### Backend Won't Start

```powershell
# Check Python version
python --version

# Check if virtual environment is activated
# You should see (venv) in prompt

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check database connection
python -c "from app.database import engine; print(engine)"
```

### Frontend Won't Build

```powershell
# Clear cache
cd frontend\frontend
Remove-Item -Recurse -Force .next
Remove-Item -Recurse -Force node_modules

# Reinstall
npm install
npm run build
```

### Database Connection Issues

```powershell
# Test PostgreSQL connection
psql -U postgres -h localhost -d vok_leadgen

# Check if PostgreSQL is running
Get-Service postgresql*

# Start PostgreSQL if not running
Start-Service postgresql-x64-14
```

### Port Already in Use

```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process (replace PID with actual process ID)
taskkill /PID <PID> /F

# Same for port 3000
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

---

## Running in Production

### Using PM2 (Process Manager)

```powershell
# Install PM2
npm install -g pm2

# Start backend
pm2 start "uvicorn app.main:app --host 0.0.0.0 --port 8000" --name vok-backend

# Start frontend
cd frontend\frontend
pm2 start npm --name vok-frontend -- start

# Save configuration
pm2 save

# Setup auto-start on boot
pm2 startup
```

### Configure Firewall

```powershell
# Allow ports through Windows Firewall
New-NetFirewallRule -DisplayName "VOK Backend" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow
New-NetFirewallRule -DisplayName "VOK Frontend" -Direction Inbound -LocalPort 3000 -Protocol TCP -Action Allow
```

---

## Backup & Maintenance

### Database Backup

```powershell
# Backup database
$date = Get-Date -Format "yyyyMMdd"
pg_dump -U postgres -h localhost vok_leadgen > "backup_$date.sql"

# Restore database
psql -U postgres -h localhost vok_leadgen < backup_20251201.sql
```

### Application Updates

```bash
# Pull latest code
git pull origin main

# Update backend
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt --upgrade

# Update frontend
cd frontend\frontend
npm install
npm run build

# Restart services
# Ctrl+C in both terminals and run start_all.ps1 again
```

---

## Performance Optimization

### Backend

- Use Gunicorn with multiple workers
- Enable caching with Redis
- Optimize database queries
- Enable compression

### Frontend

- Build production version: `npm run build`
- Enable CDN for static assets
- Implement caching strategies
- Optimize images

---

## Monitoring

### View Logs

```powershell
# Backend logs are in terminal
# Or redirect to file:
uvicorn app.main:app --host 0.0.0.0 --port 8000 > backend.log 2>&1

# Frontend logs
npm start > frontend.log 2>&1
```

### Health Checks

```powershell
# Check backend health
Invoke-WebRequest http://localhost:8000/docs

# Check frontend health
Invoke-WebRequest http://localhost:3000
```

---

## Support

For issues:
1. Check logs in terminal windows
2. Verify environment variables in `.env`
3. Ensure database is running
4. Check firewall/antivirus settings

---

## Quick Commands Reference

```powershell
# Deploy everything
.\deploy_manual.ps1

# Start all services
.\start_all.ps1

# Start backend only
.\start_backend.ps1

# Start frontend only
.\start_frontend.ps1

# Initialize database
python initialize_db.py

# Create admin user
python app/scripts/create_admin.py

# Run tests
python test_icp_pipeline.py
```

---

## 🎉 You're All Set!

Your VOK LeadGen platform is now running locally without Docker!

Access your application at: **http://localhost:3000**
