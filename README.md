# VOK LeadGen Platform

A comprehensive lead generation and management platform built for VOK Partners. This system scrapes leads from multiple sources, enriches contact data, manages outreach campaigns, and provides analytics.

## Features

- 🔍 **Multi-Source Scraping**: LinkedIn, Google Maps, Instagram
- 📧 **Email Enrichment**: Hunter.io, Snov.io, Apollo integration
- 📊 **Lead Management**: Full CRUD with filtering, tagging, and search
- 🚀 **Outreach Automation**: SMTP and campaign management
- 📈 **Analytics Dashboard**: Real-time stats and reporting
- 🔐 **Secure Authentication**: JWT-based with role-based access
- 🐳 **Docker Ready**: Full containerization for easy deployment

## Tech Stack

**Backend:**
- FastAPI (Python)
- PostgreSQL
- SQLAlchemy ORM
- Celery + Redis (Task Queue)
- JWT Authentication

**Frontend:**
- Next.js / React
- TypeScript
- Tailwind CSS
- Axios

**Scraping:**
- Playwright (dynamic content)
- Scrapy (static content)
- Selenium (fallback)

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Git

### Installation

1. **Clone the repository:**
```bash
git clone <repository-url>
cd VOK-LeadGen
```

2. **Setup environment variables:**
```bash
cp .env.example .env
# Edit .env with your API keys and credentials
```

3. **Start services with Docker:**
```bash
docker-compose up -d
```

4. **Access the application:**
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Frontend Dashboard: http://localhost:3000

### Manual Setup (Without Docker)

**Backend:**
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Setup environment variables
cp .env.example .env
# Edit .env file

# Run database migrations
# (Add Alembic commands when ready)

# Start the backend
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## Environment Variables

### Required Variables

```env
# Database
DATABASE_URL=postgresql://vok_user:vok_password@localhost:5432/vok_leadgen

# Redis
REDIS_URL=redis://localhost:6379/0

# JWT
SECRET_KEY=your-secret-key-here

# SMTP
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### Optional API Keys

```env
# Email Enrichment
HUNTER_API_KEY=your-hunter-api-key
SNOV_API_KEY=your-snov-api-key
APOLLO_API_KEY=your-apollo-api-key

# Campaign Services
MAILSHAKE_API_KEY=your-mailshake-api-key
LEMLIST_API_KEY=your-lemlist-api-key
```

See `.env.example` for all available configuration options.

## API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Main Endpoints

**Authentication:**
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get token
- `GET /api/auth/me` - Get current user

**Leads:**
- `GET /api/leads/` - List leads (with filters)
- `POST /api/leads/` - Create lead
- `GET /api/leads/{id}` - Get lead details
- `PUT /api/leads/{id}` - Update lead
- `DELETE /api/leads/{id}` - Delete lead
- `GET /api/leads/export/csv` - Export to CSV
- `GET /api/leads/stats/overview` - Get statistics

**Users:**
- `GET /api/users/` - List users (Admin)
- `POST /api/users/` - Create user (Admin)
- `PUT /api/users/{id}` - Update user
- `DELETE /api/users/{id}` - Delete user (Admin)

## Project Structure

```
VOK-LeadGen/
├── app/                      # Backend application
│   ├── main.py              # FastAPI entry point
│   ├── models.py            # Database models
│   ├── schemas.py           # Pydantic schemas
│   ├── crud.py              # Database operations
│   ├── auth.py              # Authentication
│   ├── database.py          # Database connection
│   ├── routers/             # API routes
│   │   ├── auth.py
│   │   ├── leads.py
│   │   └── users.py
│   ├── scraper/             # Scraping modules
│   ├── enrichment/          # Email enrichment
│   ├── email/               # Email sending
│   ├── utils/               # Utilities
│   └── tasks/               # Celery tasks
├── frontend/                # Next.js frontend
├── config/                  # Configuration
├── docker/                  # Dockerfiles
├── requirements.txt         # Python dependencies
├── docker-compose.yml       # Docker orchestration
└── .env.example            # Environment template
```

## Development

### Running Tests

```bash
# Backend tests
pytest

# Frontend tests
cd frontend
npm test
```

### Database Migrations

```bash
# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Code Quality

```bash
# Format code
black app/

# Lint
flake8 app/

# Type checking
mypy app/
```

## Deployment

### Production Checklist

- [ ] Set strong `SECRET_KEY`
- [ ] Update `DATABASE_URL` to production database
- [ ] Set `ENVIRONMENT=production`
- [ ] Configure `CORS_ORIGINS` for your domain
- [ ] Set up SSL/TLS certificates
- [ ] Configure backup strategy for PostgreSQL
- [ ] Set up monitoring and logging
- [ ] Review and limit API rate limits
- [ ] Set up email service (SMTP/SendGrid)

### Docker Production Build

```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Start in production mode
docker-compose -f docker-compose.prod.yml up -d
```

## Usage Examples

### Creating Your First Admin User

After starting the services, create an admin user via API:

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Admin User",
    "email": "admin@vokpartners.com",
    "password": "securepassword123",
    "role": "Admin"
  }'
```

### Adding Leads Manually

```bash
curl -X POST "http://localhost:8000/api/leads/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "company_name": "Tech Corp",
    "website": "https://techcorp.com",
    "contact_name": "John Doe",
    "contact_title": "CEO",
    "location_city": "San Francisco"
  }'
```

## Roadmap

### Phase 1: MVP ✅ (Completed)
- [x] Database setup
- [x] Authentication system
- [x] Lead CRUD operations
- [x] User management
- [x] Docker configuration

### Phase 2: Scraping (In Progress)
- [ ] Google Maps scraper
- [ ] LinkedIn scraper
- [ ] Instagram scraper
- [ ] Celery task queue
- [ ] Job management

### Phase 3: Enrichment
- [ ] Hunter.io integration
- [ ] Snov.io integration
- [ ] Email verification
- [ ] Batch enrichment

### Phase 4: Outreach
- [ ] SMTP email sending
- [ ] Email templates
- [ ] Campaign management
- [ ] Tracking (opens, clicks)

### Phase 5: Frontend & Analytics
- [ ] Next.js dashboard
- [ ] Lead table with filters
- [ ] Analytics charts
- [ ] CSV export
- [ ] User settings

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔒 Security

Please review our [Security Policy](SECURITY.md) for:
- Reporting vulnerabilities
- Security best practices
- Production deployment checklist
- GDPR/compliance guidelines

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for:
- Code of conduct
- Development setup
- Coding standards
- Pull request process
- Testing guidelines

## 📊 Project Status

- ✅ **MVP Complete**: Authentication, lead management, basic features
- ✅ **Scraping**: LinkedIn, Google Maps, Instagram integrations
- ✅ **Enrichment**: Hunter.io email finding and verification
- ✅ **ICP Scoring**: Intelligent lead qualification system
- ✅ **Reports**: Analytics dashboard with PDF export
- ✅ **Production Ready**: Docker, CI/CD, security, tests

## 🌟 Features

### Core Features
- ✅ Multi-source web scraping (LinkedIn, Google Maps, Instagram)
- ✅ Email enrichment and verification (Hunter.io, Snov.io, Apollo)
- ✅ ICP (Ideal Customer Profile) scoring and qualification
- ✅ Lead management with CRUD operations
- ✅ Google Sheets integration for data export
- ✅ Analytics and reporting with PDF export
- ✅ JWT authentication with role-based access control
- ✅ Rate limiting and security middleware

### Technical Highlights
- 🐳 Docker containerization for easy deployment
- 🔄 CI/CD pipeline with GitHub Actions
- 🧪 Comprehensive test coverage (pytest)
- 🔐 Production-grade security (rate limiting, CORS, JWT)
- 📊 Real-time analytics and statistics
- 🎨 Modern UI with Next.js 16 and React 19
- ⚡ Fast API with async support
- 🔍 Advanced filtering and search

## 📞 Contact & Support

- **Email**: support@triversesolutions.com
- **Website**: https://triversesolutions.com
- **GitHub Issues**: [Report bugs or request features](https://github.com/Vrajm12/VOK-LeadGen/issues)
- **Documentation**: See `/docs` folder for detailed guides

## 🙏 Acknowledgments

Built with modern technologies:
- FastAPI, PostgreSQL, SQLAlchemy
- Next.js, React, TypeScript, Tailwind CSS
- Playwright, Celery, Redis
- Docker, GitHub Actions

Special thanks to all contributors and the open-source community.

## License

MIT License - Copyright (c) 2025 Triverse Solutions

## Support

For issues and questions, please contact:
- Email: support@vokpartners.com
- Documentation: [Link to docs]

---

**Built with ❤️ for VOK Partners**
