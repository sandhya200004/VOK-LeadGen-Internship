# 🚀 VOK LeadGen - Production Deployment Guide

## Prerequisites

Before deploying, ensure you have:
- [x] Docker & Docker Compose installed
- [x] PostgreSQL database credentials
- [x] Domain name (optional, for production)
- [x] SSL certificate (for HTTPS)
- [x] Email credentials configured
- [x] API keys for enrichment services

---

## Deployment Options

### Option 1: Docker Compose (Recommended for Production)
### Option 2: Manual Deployment
### Option 3: Cloud Platform (AWS/Azure/GCP)
### Option 4: Vercel (Frontend) + Railway/Render (Backend)

---

## 🐳 Option 1: Docker Compose Deployment (RECOMMENDED)

### Step 1: Prepare Environment

```bash
# Navigate to project directory
cd C:\Users\VEERAJ\Desktop\VOK-LeadGen

# Copy environment file (already exists)
# Review and update .env with production values
```

### Step 2: Update Environment Variables

Edit `.env` file with production settings:

```env
# IMPORTANT: Change these for production!
SECRET_KEY=generate-a-secure-random-key-here-use-openssl
DATABASE_URL=postgresql://vok_user:CHANGE_THIS_PASSWORD@db:5432/vok_leadgen
ENVIRONMENT=production
DEBUG=False
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
FRONTEND_URL=https://yourdomain.com
```

### Step 3: Generate Secure Secret Key

```powershell
# Generate a secure secret key
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Step 4: Build and Start Services

```bash
# Build all services
docker-compose build

# Start all services in detached mode
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### Step 5: Initialize Database

```bash
# Initialize database with tables
docker-compose exec backend python initialize_db.py

# Create admin user (if not exists)
docker-compose exec backend python app/scripts/create_admin.py
```

### Step 6: Verify Deployment

```bash
# Check backend health
curl http://localhost:8000/docs

# Check frontend
curl http://localhost:3000
```

---

## 📦 Production Docker Compose (Updated)

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  db:
    image: postgres:14-alpine
    container_name: vok_leadgen_db_prod
    environment:
      POSTGRES_USER: ${POSTGRES_USER:-vok_user}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-CHANGE_THIS}
      POSTGRES_DB: vok_leadgen
    volumes:
      - postgres_data_prod:/var/lib/postgresql/data
    restart: unless-stopped
    networks:
      - vok_network

  redis:
    image: redis:7-alpine
    container_name: vok_leadgen_redis_prod
    restart: unless-stopped
    networks:
      - vok_network

  backend:
    build:
      context: .
      dockerfile: docker/Dockerfile.backend
    container_name: vok_leadgen_backend_prod
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
    ports:
      - "8000:8000"
    depends_on:
      - db
      - redis
    networks:
      - vok_network
    env_file:
      - .env
    restart: unless-stopped

  frontend:
    build:
      context: ./frontend/frontend
      dockerfile: ../../docker/Dockerfile.frontend.prod
    container_name: vok_leadgen_frontend_prod
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://backend:8000
      - NODE_ENV=production
    depends_on:
      - backend
    networks:
      - vok_network
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    container_name: vok_leadgen_nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/ssl:/etc/nginx/ssl
    depends_on:
      - frontend
      - backend
    networks:
      - vok_network
    restart: unless-stopped

volumes:
  postgres_data_prod:

networks:
  vok_network:
    driver: bridge
```

---

## 🌐 Option 2: Cloud Deployment

### A. Deploy to AWS

#### Backend (EC2 + RDS)
```bash
# 1. Launch EC2 instance (Ubuntu 22.04)
# 2. Create RDS PostgreSQL instance
# 3. SSH into EC2

# Install Docker
sudo apt update
sudo apt install docker.io docker-compose -y

# Clone repository
git clone https://github.com/Vrajm12/VOK-LeadGen.git
cd VOK-LeadGen

# Update .env with RDS endpoint
nano .env

# Run with Docker Compose
docker-compose -f docker-compose.prod.yml up -d
```

#### Frontend (Vercel)
```bash
# Install Vercel CLI
npm i -g vercel

# Navigate to frontend
cd frontend/frontend

# Deploy
vercel --prod
```

### B. Deploy to Azure

```bash
# Install Azure CLI
az login

# Create resource group
az group create --name vok-leadgen-rg --location eastus

# Create App Service Plan
az appservice plan create --name vok-plan --resource-group vok-leadgen-rg --is-linux

# Deploy backend
az webapp create --resource-group vok-leadgen-rg --plan vok-plan --name vok-backend --runtime "PYTHON:3.11"

# Deploy frontend
az staticwebapp create --name vok-frontend --resource-group vok-leadgen-rg
```

---

## 🔒 Security Checklist

- [ ] Change default passwords in `.env`
- [ ] Generate secure `SECRET_KEY`
- [ ] Enable HTTPS/SSL
- [ ] Set up firewall rules
- [ ] Configure CORS properly
- [ ] Enable rate limiting
- [ ] Set up backup strategy
- [ ] Configure monitoring/logging
- [ ] Update database credentials
- [ ] Disable DEBUG mode
- [ ] Review API keys and secrets

---

## 🛡️ Nginx Configuration

Create `nginx/nginx.conf`:

```nginx
events {
    worker_connections 1024;
}

http {
    upstream backend {
        server backend:8000;
    }

    upstream frontend {
        server frontend:3000;
    }

    server {
        listen 80;
        server_name yourdomain.com www.yourdomain.com;
        
        # Redirect to HTTPS
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl http2;
        server_name yourdomain.com www.yourdomain.com;

        ssl_certificate /etc/nginx/ssl/certificate.crt;
        ssl_certificate_key /etc/nginx/ssl/private.key;

        # Frontend
        location / {
            proxy_pass http://frontend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Backend API
        location /api/ {
            proxy_pass http://backend/api/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # WebSocket support (if needed)
        location /ws/ {
            proxy_pass http://backend/ws/;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
        }
    }
}
```

---

## 📊 Monitoring & Maintenance

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f db
```

### Restart Services
```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart backend
```

### Update Application
```bash
# Pull latest changes
git pull origin main

# Rebuild and restart
docker-compose down
docker-compose build
docker-compose up -d
```

### Database Backup
```bash
# Backup database
docker-compose exec db pg_dump -U vok_user vok_leadgen > backup_$(date +%Y%m%d).sql

# Restore database
cat backup_20251201.sql | docker-compose exec -T db psql -U vok_user vok_leadgen
```

---

## 🚀 Quick Start Commands

```bash
# Start everything
docker-compose up -d

# Stop everything
docker-compose down

# View status
docker-compose ps

# View logs
docker-compose logs -f

# Rebuild after code changes
docker-compose up -d --build

# Clean up everything (WARNING: Deletes data)
docker-compose down -v
```

---

## 🔧 Troubleshooting

### Backend Not Starting
```bash
# Check logs
docker-compose logs backend

# Check database connection
docker-compose exec backend python -c "from app.database import engine; print(engine)"
```

### Frontend Not Accessible
```bash
# Check logs
docker-compose logs frontend

# Rebuild frontend
docker-compose up -d --build frontend
```

### Database Connection Issues
```bash
# Test database connection
docker-compose exec db psql -U vok_user -d vok_leadgen

# Check database status
docker-compose exec db pg_isready -U vok_user
```

---

## 📞 Support

For deployment issues:
1. Check logs: `docker-compose logs -f`
2. Verify .env configuration
3. Check network connectivity
4. Review Docker resource limits

---

## ✅ Post-Deployment Checklist

- [ ] Application accessible at domain/IP
- [ ] Database initialized with tables
- [ ] Admin user created and can login
- [ ] Email sending works
- [ ] Scraping functionality tested
- [ ] SSL certificate installed (production)
- [ ] Backups configured
- [ ] Monitoring set up
- [ ] Documentation updated
- [ ] Team members can access

---

## 🎉 Deployment Complete!

Your VOK LeadGen platform is now deployed and ready to use!

**Access Points:**
- Frontend: http://localhost:3000 (or your domain)
- Backend API: http://localhost:8000/docs
- Database: localhost:5432

**Default Credentials:**
- Admin: veerajmatnale@gmail.com / vokadmin123
