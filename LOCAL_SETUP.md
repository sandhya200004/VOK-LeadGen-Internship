# 🚀 VOK LeadGen - Local Development Setup (Without Docker)

## Prerequisites

- ✅ Python 3.10+ installed
- ✅ PostgreSQL 14+ installed and running
- ✅ Git installed

## Step 1: Install PostgreSQL

### Windows:
1. Download PostgreSQL from: https://www.postgresql.org/download/windows/
2. Install PostgreSQL (remember the password you set!)
3. PostgreSQL will run as a Windows service automatically

### Verify PostgreSQL is running:
```powershell
# Check if PostgreSQL service is running
Get-Service -Name postgresql*

# Or connect using psql
psql -U postgres
```

## Step 2: Create Database

Open PostgreSQL command line (psql) or pgAdmin and run:

```sql
-- Create database
CREATE DATABASE vok_leadgen;

-- Create user (optional - you can use postgres user for development)
CREATE USER vok_user WITH PASSWORD 'vok_password';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE vok_leadgen TO vok_user;
```

## Step 3: Setup Python Environment

### 1. Create Virtual Environment
```powershell
# Already done!
python -m venv venv
```

### 2. Activate Virtual Environment
```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
```powershell
# Core dependencies (already installing)
pip install fastapi uvicorn[standard] sqlalchemy psycopg2-binary
pip install python-jose[cryptography] passlib[bcrypt]
pip install python-dotenv pydantic pydantic-settings
pip install email-validator dnspython phonenumbers

# Or install all from requirements.txt
pip install -r requirements.txt
```

## Step 4: Configure Environment

Update `.env` file with your PostgreSQL connection:

```env
# If using default postgres user
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/vok_leadgen

# If you created vok_user
DATABASE_URL=postgresql://vok_user:vok_password@localhost:5432/vok_leadgen

# JWT Secret (already set)
SECRET_KEY=vok-leadgen-super-secret-key-12345-change-in-production
```

## Step 5: Initialize Database

```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Start Python
python
```

Then in Python:
```python
from app.database import init_db
init_db()
exit()
```

Or run:
```powershell
python -c "from app.database import init_db; init_db(); print('✅ Database initialized!')"
```

## Step 6: Create Admin User

```powershell
# Make sure venv is activated
.\venv\Scripts\Activate.ps1

# Run admin creation script
python -m app.scripts.create_admin
```

Follow the prompts to create your admin account.

## Step 7: Run the Backend

```powershell
# Activate venv if not already active
.\venv\Scripts\Activate.ps1

# Start the backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## Step 8: Test the API

Open a new PowerShell window and test:

```powershell
# Health check
Invoke-RestMethod http://localhost:8000/health

# Should return:
# status      : healthy
# app         : VOK LeadGen
# version     : 1.0.0
# environment : development
```

## Frontend Setup (Later)

For now, you can use the API through:
1. **Swagger UI**: http://localhost:8000/docs
2. **PowerShell/curl commands**
3. **Postman** or similar API client

When ready to add frontend:
```powershell
cd frontend
npm install
npm run dev
```

---

## Quick Start Commands

### Every time you work on the project:

```powershell
# 1. Navigate to project
cd C:\Users\VEERAJ\Desktop\VOK-LeadGen

# 2. Activate virtual environment
.\venv\Scripts\Activate.ps1

# 3. Start the backend
uvicorn app.main:app --reload
```

### To stop the server:
Press `Ctrl+C` in the terminal

---

## Troubleshooting

### "Could not connect to database"
```powershell
# Check PostgreSQL is running
Get-Service -Name postgresql*

# Start if stopped
Start-Service -Name postgresql-x64-14  # or your version
```

### "Module not found" errors
```powershell
# Ensure venv is activated
.\venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

### Database connection refused
Check your `.env` file has correct credentials:
```env
DATABASE_URL=postgresql://postgres:YOUR_POSTGRES_PASSWORD@localhost:5432/vok_leadgen
```

### Port 8000 already in use
```powershell
# Find what's using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F

# Or use a different port
uvicorn app.main:app --reload --port 8001
```

---

## Development Workflow

1. **Make changes** to Python files
2. **Server auto-reloads** (thanks to `--reload` flag)
3. **Test in browser** at http://localhost:8000/docs
4. **Check logs** in the terminal running uvicorn

---

## Database Management

### View tables:
```powershell
# Connect to database
psql -U postgres -d vok_leadgen

# List tables
\dt

# View lead data
SELECT * FROM leads LIMIT 10;

# Exit
\q
```

### Reset database:
```sql
DROP DATABASE vok_leadgen;
CREATE DATABASE vok_leadgen;
```

Then re-run:
```powershell
python -c "from app.database import init_db; init_db()"
python -m app.scripts.create_admin
```

---

## Next Steps

1. ✅ Install PostgreSQL
2. ✅ Create database
3. ✅ Install Python dependencies
4. ✅ Configure .env
5. ✅ Initialize database
6. ✅ Create admin user
7. ✅ Start backend server
8. ✅ Test API endpoints
9. 🔄 Build scrapers (Phase 2)
10. 🔄 Add frontend (Phase 5)

---

## Status Check Script

Run this to verify everything is working:

```powershell
# Check if PostgreSQL is running
Get-Service postgresql*

# Check if venv is activated
python --version  # Should show Python from venv path

# Check if dependencies are installed
pip show fastapi uvicorn sqlalchemy

# Test database connection
python -c "from app.database import engine; print('✅ Database connected!' if engine else '❌ Connection failed')"

# Check API is running
Invoke-RestMethod http://localhost:8000/health
```

---

**You're now running VOK LeadGen locally without Docker!** 🎉

Use the API docs at http://localhost:8000/docs to test all endpoints.
