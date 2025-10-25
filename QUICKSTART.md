# VOK LeadGen - Quick Start Guide

## 🚀 Getting Started (5 Minutes)

### Option 1: Docker (Recommended)

**Prerequisites:** Docker Desktop installed

1. **Copy environment file:**
```powershell
Copy-Item .env.example .env
```

2. **Edit .env file** (update at minimum):
```env
SECRET_KEY=your-super-secret-key-change-this-now-123456789
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

3. **Start all services:**
```powershell
docker-compose up -d
```

4. **Wait for services to be ready** (30-60 seconds)

5. **Create admin user:**
```powershell
docker-compose exec backend python -m app.scripts.create_admin
```

6. **Access the application:**
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Frontend: http://localhost:3000 (once Next.js setup is complete)

### Option 2: Local Development (Without Docker)

**Prerequisites:** Python 3.10+, PostgreSQL, Redis

1. **Setup environment:**
```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

2. **Setup PostgreSQL database:**
```sql
CREATE DATABASE vok_leadgen;
CREATE USER vok_user WITH PASSWORD 'vok_password';
GRANT ALL PRIVILEGES ON DATABASE vok_leadgen TO vok_user;
```

3. **Copy and edit .env:**
```powershell
Copy-Item .env.example .env
# Edit .env with your settings
```

4. **Start the backend:**
```powershell
uvicorn app.main:app --reload
```

5. **Create admin user** (in another terminal):
```powershell
.\venv\Scripts\activate
python -m app.scripts.create_admin
```

## 📝 First Steps After Setup

### 1. Login to API

Visit: http://localhost:8000/docs

1. Click "Authorize" button
2. Use OAuth2 Password Flow
3. Enter your admin credentials
4. Click "Authorize"

### 2. Create Your First Lead

**Using API Docs (http://localhost:8000/docs):**
1. Expand `POST /api/leads/`
2. Click "Try it out"
3. Enter lead data:
```json
{
  "company_name": "Tech Innovations Inc",
  "website": "https://techinnovations.com",
  "contact_name": "Jane Smith",
  "contact_title": "CEO",
  "location_city": "San Francisco",
  "email_found": "jane@techinnovations.com"
}
```
4. Click "Execute"

**Using cURL:**
```powershell
$token = "your-access-token"
$headers = @{ "Authorization" = "Bearer $token"; "Content-Type" = "application/json" }
$body = @{
    company_name = "Tech Innovations Inc"
    website = "https://techinnovations.com"
    contact_name = "Jane Smith"
    contact_title = "CEO"
    location_city = "San Francisco"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/api/leads/" -Method Post -Headers $headers -Body $body
```

### 3. Get All Leads

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/leads/" -Headers $headers
```

### 4. Export Leads to CSV

Visit: http://localhost:8000/api/leads/export/csv

(Must be logged in via API docs first)

## 🛠️ Common Tasks

### Check Service Status

```powershell
docker-compose ps
```

### View Logs

```powershell
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f db
```

### Stop Services

```powershell
docker-compose down
```

### Restart Services

```powershell
docker-compose restart
```

### Access Database

```powershell
docker-compose exec db psql -U vok_user -d vok_leadgen
```

Useful SQL commands:
```sql
-- List all leads
SELECT id, company_name, email_found, outreach_status FROM leads;

-- Count leads by source
SELECT source, COUNT(*) FROM leads GROUP BY source;

-- Find leads without email
SELECT company_name, website FROM leads WHERE email_found IS NULL;
```

### Reset Database

```powershell
docker-compose down -v  # Remove volumes
docker-compose up -d
docker-compose exec backend python -m app.scripts.create_admin
```

## 📊 Testing the API

### Health Check
```powershell
Invoke-RestMethod http://localhost:8000/health
```

### Register User
```powershell
$body = @{
    name = "John Doe"
    email = "john@example.com"
    password = "securepass123"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/api/auth/register" -Method Post -ContentType "application/json" -Body $body
```

### Login
```powershell
$body = @{
    username = "john@example.com"  # OAuth2 uses 'username' field
    password = "securepass123"
} | ConvertTo-Json

$response = Invoke-RestMethod -Uri "http://localhost:8000/api/auth/login" -Method Post -ContentType "application/x-www-form-urlencoded" -Body "username=john@example.com&password=securepass123"

$token = $response.access_token
```

### Get Lead Statistics
```powershell
$headers = @{ "Authorization" = "Bearer $token" }
Invoke-RestMethod -Uri "http://localhost:8000/api/leads/stats/overview" -Headers $headers
```

## 🐛 Troubleshooting

### Backend won't start
- Check if PostgreSQL is running: `docker-compose ps db`
- Check logs: `docker-compose logs backend`
- Verify .env file has correct DATABASE_URL

### Can't connect to database
- Ensure PostgreSQL is healthy: `docker-compose ps db`
- Check connection string in .env
- Try restarting: `docker-compose restart db backend`

### Permission denied errors
- On Windows, run PowerShell as Administrator
- Check Docker Desktop is running

### Port already in use
- Change ports in docker-compose.yml
- Or stop conflicting services:
  ```powershell
  # Check what's using port 8000
  netstat -ano | findstr :8000
  ```

## 📚 Next Steps

1. **Complete Frontend Setup** - Initialize Next.js dashboard
2. **Add Scraping Module** - Implement Google Maps/LinkedIn scrapers
3. **Email Enrichment** - Integrate Hunter.io/Snov.io
4. **Email Campaigns** - Setup SMTP sender
5. **Analytics** - Build dashboard charts

## 🔐 Security Reminders

- [ ] Change `SECRET_KEY` in .env to a strong random string
- [ ] Use strong passwords for admin accounts
- [ ] Keep API keys in .env (never commit to git)
- [ ] Enable SSL/TLS for production
- [ ] Set `DEBUG=False` in production

## 📞 Need Help?

- Check API docs: http://localhost:8000/docs
- Review PROJECT_SPEC.md for architecture details
- Check logs: `docker-compose logs -f`

---

**You're all set! Start building your lead database! 🎉**
