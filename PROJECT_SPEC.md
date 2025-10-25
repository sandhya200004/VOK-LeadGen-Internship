# VOK LeadGen – Complete Project Specification

## Project Overview

**Project Name:** VOK LeadGen

**Description:**
Build a full-stack lead generation platform for VOK Partners. The system should:

* Scrape leads from LinkedIn, Google Maps, and Instagram based on industry, location, and job titles.
* Enrich leads using Hunter.io or Snov.io to fetch verified emails with confidence scores.
* Store leads in PostgreSQL with fields: company name, website, contact name, title, email, location, source, scrape timestamp, outreach status, notes.
* Provide a FastAPI backend with CRUD APIs for leads and users.
* Include email/outreach module using SMTP or Mailshake with logs for opens, clicks, replies.
* Dashboard frontend in React/Next.js with tables, filters, lead detail view, CSV export, and analytics charts.
* Use Celery + Redis for scheduled scraping and email tasks.
* Modular structure: separate folders for scrapers, enrichment, email, utils, frontend, config.
* Include Docker setup for backend, frontend, database, and Redis.

**Tech Stack:** Python (FastAPI), PostgreSQL, React/Next.js, Playwright/Scrapy, Celery, Redis, Docker.

**Target Users:** VOK Partners marketing team / admin

---

## Tech Stack Details

### Backend
- **Framework:** FastAPI
- **Language:** Python 3.10+
- **Database:** PostgreSQL 14+
- **ORM:** SQLAlchemy 2.0+
- **Task Queue:** Celery
- **Message Broker:** Redis
- **Authentication:** JWT (python-jose)
- **Password Hashing:** bcrypt / passlib

### Frontend
- **Framework:** Next.js 14+ (App Router) or React 18+
- **UI Library:** Tailwind CSS + shadcn/ui or Material UI
- **State Management:** React Context / Zustand / Redux Toolkit
- **HTTP Client:** Axios
- **Charts:** Recharts / Chart.js
- **Tables:** TanStack Table (React Table)

### Scraping
- **Primary:** Playwright (for dynamic content)
- **Alternative:** Scrapy (for static content)
- **Selenium:** For fallback scenarios

### Email & Enrichment APIs
- **Hunter.io:** Email finding and verification
- **Snov.io:** Email enrichment
- **Apollo.io:** Alternative enrichment
- **SMTP:** For direct email sending
- **Mailshake/Lemlist:** For campaign automation

### DevOps
- **Containerization:** Docker + Docker Compose
- **Environment Management:** python-dotenv
- **Deployment:** AWS/GCP/DigitalOcean (optional)

---

## Project Structure

```
VOK-LeadGen/
├── app/
│   ├── __init__.py
│   ├── main.py                      # FastAPI entry point; mounts routers
│   ├── database.py                  # PostgreSQL connection, session maker
│   ├── models.py                    # SQLAlchemy models (Lead, User, EmailLog)
│   ├── schemas.py                   # Pydantic models for API validation
│   ├── crud.py                      # Database CRUD operations
│   ├── auth.py                      # Authentication & JWT utilities
│   ├── dependencies.py              # FastAPI dependencies (DB session, auth)
│   │
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── leads.py                 # Lead management endpoints
│   │   ├── users.py                 # User management endpoints
│   │   ├── scraper.py               # Scraper trigger endpoints
│   │   └── email.py                 # Email/outreach endpoints
│   │
│   ├── scraper/
│   │   ├── __init__.py
│   │   ├── base_scraper.py          # Base scraper class with common methods
│   │   ├── linkedin_scraper.py      # LinkedIn scraping logic
│   │   ├── google_maps_scraper.py   # Google Maps scraping logic
│   │   └── instagram_scraper.py     # Instagram scraping logic
│   │
│   ├── enrichment/
│   │   ├── __init__.py
│   │   ├── base_enrichment.py       # Base enrichment class
│   │   ├── hunter_integration.py    # Hunter.io API integration
│   │   ├── snov_integration.py      # Snov.io API integration
│   │   └── apollo_integration.py    # Apollo.io API integration
│   │
│   ├── email/
│   │   ├── __init__.py
│   │   ├── base_sender.py           # Base email sender class
│   │   ├── smtp_sender.py           # SMTP email sending
│   │   ├── mailshake_sender.py      # Mailshake API integration
│   │   └── templates.py             # Email template management
│   │
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── deduplicate.py           # Lead deduplication logic
│   │   ├── email_verify.py          # Email validation utilities
│   │   ├── csv_export.py            # CSV export functionality
│   │   └── helpers.py               # General utility functions
│   │
│   └── tasks/
│       ├── __init__.py
│       ├── celery_app.py            # Celery configuration
│       ├── scraping_tasks.py        # Async scraping tasks
│       └── email_tasks.py           # Async email tasks
│
├── frontend/
│   ├── package.json
│   ├── next.config.js / vite.config.js
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   │
│   ├── public/
│   │   └── assets/
│   │
│   └── src/
│       ├── app/                     # Next.js app router (or pages/)
│       │   ├── layout.tsx
│       │   ├── page.tsx             # Dashboard home
│       │   ├── login/
│       │   │   └── page.tsx
│       │   ├── leads/
│       │   │   ├── page.tsx         # Leads list
│       │   │   └── [id]/
│       │   │       └── page.tsx     # Lead detail
│       │   └── settings/
│       │       └── page.tsx
│       │
│       ├── components/
│       │   ├── ui/                  # Reusable UI components
│       │   │   ├── Button.tsx
│       │   │   ├── Input.tsx
│       │   │   ├── Table.tsx
│       │   │   ├── Modal.tsx
│       │   │   └── Card.tsx
│       │   ├── LeadTable.tsx
│       │   ├── LeadFilters.tsx
│       │   ├── LeadDetailModal.tsx
│       │   ├── Analytics.tsx
│       │   └── Navigation.tsx
│       │
│       ├── services/
│       │   ├── api.ts               # Axios instance config
│       │   ├── leadService.ts       # Lead API calls
│       │   ├── userService.ts       # User/auth API calls
│       │   └── scraperService.ts    # Scraper API calls
│       │
│       ├── types/
│       │   └── index.ts             # TypeScript types/interfaces
│       │
│       ├── context/
│       │   └── AuthContext.tsx      # Authentication context
│       │
│       └── utils/
│           ├── constants.ts
│           └── helpers.ts
│
├── config/
│   ├── __init__.py
│   └── config.py                    # Centralized configuration
│
├── tests/
│   ├── __init__.py
│   ├── test_api.py
│   ├── test_scraper.py
│   └── test_enrichment.py
│
├── docker/
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   └── nginx.conf                   # Optional nginx config
│
├── .env.example                     # Environment variable template
├── .gitignore
├── docker-compose.yml               # Multi-container orchestration
├── requirements.txt                 # Python dependencies
├── README.md                        # Setup & usage instructions
└── PROJECT_SPEC.md                  # This file
```

---

## Database Schema

### Table: `leads`

```sql
CREATE TABLE leads (
    id SERIAL PRIMARY KEY,
    company_name VARCHAR(255),
    website VARCHAR(500),
    linkedin_url VARCHAR(500),
    contact_name VARCHAR(255),
    contact_title VARCHAR(255),
    location_city VARCHAR(100),
    location_area VARCHAR(100),
    phone_public VARCHAR(50),
    email_found VARCHAR(255),
    email_confidence VARCHAR(20) CHECK (email_confidence IN ('High', 'Medium', 'Low')),
    source VARCHAR(50) CHECK (source IN ('LinkedIn', 'Google Maps', 'Instagram', 'Manual')),
    source_url VARCHAR(500),
    scrape_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    outreach_status VARCHAR(50) DEFAULT 'Not contacted' CHECK (
        outreach_status IN ('Not contacted', 'Contacted', 'Responded', 'Converted', 'Unqualified')
    ),
    tags TEXT[],
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_leads_company ON leads(company_name);
CREATE INDEX idx_leads_email ON leads(email_found);
CREATE INDEX idx_leads_status ON leads(outreach_status);
CREATE INDEX idx_leads_source ON leads(source);
```

### Table: `users`

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(50) DEFAULT 'Operator' CHECK (role IN ('Admin', 'Manager', 'Operator')),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
```

### Table: `email_logs`

```sql
CREATE TABLE email_logs (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER REFERENCES leads(id) ON DELETE CASCADE,
    campaign_name VARCHAR(255),
    email_subject VARCHAR(500),
    email_body TEXT,
    email_sent BOOLEAN DEFAULT FALSE,
    sent_timestamp TIMESTAMP,
    opened BOOLEAN DEFAULT FALSE,
    opened_timestamp TIMESTAMP,
    clicked BOOLEAN DEFAULT FALSE,
    clicked_timestamp TIMESTAMP,
    reply_received BOOLEAN DEFAULT FALSE,
    reply_timestamp TIMESTAMP,
    bounce BOOLEAN DEFAULT FALSE,
    unsubscribe BOOLEAN DEFAULT FALSE,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_email_logs_lead ON email_logs(lead_id);
CREATE INDEX idx_email_logs_campaign ON email_logs(campaign_name);
```

### Table: `scraping_jobs`

```sql
CREATE TABLE scraping_jobs (
    id SERIAL PRIMARY KEY,
    source VARCHAR(50),
    parameters JSONB,
    status VARCHAR(50) DEFAULT 'Pending' CHECK (
        status IN ('Pending', 'Running', 'Completed', 'Failed')
    ),
    leads_found INTEGER DEFAULT 0,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    error_message TEXT,
    created_by INTEGER REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## API Endpoints (FastAPI)

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/me` - Get current user info
- `POST /api/auth/refresh` - Refresh JWT token

### Lead Management
- `GET /api/leads/` - List leads with filtering, pagination, sorting
  - Query params: `skip`, `limit`, `city`, `status`, `source`, `search`
- `POST /api/leads/` - Create new lead (manual entry)
- `GET /api/leads/{id}` - Get lead details
- `PUT /api/leads/{id}` - Update lead information
- `DELETE /api/leads/{id}` - Delete lead
- `GET /api/leads/export` - Export leads to CSV
- `POST /api/leads/bulk-update` - Bulk update lead statuses
- `GET /api/leads/stats` - Get lead statistics

### User Management
- `GET /api/users/` - List all users (Admin only)
- `POST /api/users/` - Create new user (Admin only)
- `GET /api/users/{id}` - Get user details
- `PUT /api/users/{id}` - Update user
- `DELETE /api/users/{id}` - Delete user (Admin only)

### Scraping
- `POST /api/scraper/run` - Start scraping job
  - Body: `{ "source": "LinkedIn", "keywords": "...", "location": "...", "industry": "..." }`
- `GET /api/scraper/jobs` - List scraping jobs
- `GET /api/scraper/jobs/{id}` - Get job status
- `DELETE /api/scraper/jobs/{id}` - Cancel job

### Email/Outreach
- `POST /api/email/send` - Send email campaign
  - Body: `{ "lead_ids": [...], "template": "...", "subject": "...", "campaign_name": "..." }`
- `GET /api/email/campaigns` - List email campaigns
- `GET /api/email/logs` - Get email logs with filters
- `GET /api/email/stats` - Get email campaign statistics

### Enrichment
- `POST /api/enrichment/enrich` - Enrich leads with emails
  - Body: `{ "lead_ids": [...], "provider": "hunter" }`
- `GET /api/enrichment/status/{job_id}` - Get enrichment job status

### Analytics
- `GET /api/analytics/overview` - Dashboard overview stats
- `GET /api/analytics/sources` - Leads by source breakdown
- `GET /api/analytics/conversion` - Conversion funnel data

---

## Module Implementation Details

### 1. Scraper Modules

#### Base Scraper (`app/scraper/base_scraper.py`)
```python
"""
Base scraper class with common functionality.
- Anti-bot detection handling (delays, user agents, proxies)
- Retry logic with exponential backoff
- Data validation and cleaning
- Database saving utilities
"""
```

#### LinkedIn Scraper (`app/scraper/linkedin_scraper.py`)
```python
"""
Scrapes LinkedIn for leads.

Input:
- keywords: str (e.g., "CEO", "Founder")
- location: str (e.g., "San Francisco")
- industry: str (optional)

Output:
- List of leads with: company_name, contact_name, contact_title, linkedin_url

Features:
- Handles pagination (scroll/load more)
- Respects rate limits (random delays 2-5 seconds)
- Uses Playwright for dynamic content
- Extracts profile info from search results
- Saves raw data to database
"""
```

#### Google Maps Scraper (`app/scraper/google_maps_scraper.py`)
```python
"""
Scrapes Google Maps for business leads.

Input:
- search_query: str (e.g., "restaurants in NYC")
- location: str

Output:
- Leads with: company_name, website, phone_public, location_city, location_area

Features:
- Handles map scrolling and lazy loading
- Extracts business details from info cards
- Validates phone numbers and websites
- Geocoding for accurate location data
"""
```

#### Instagram Scraper (`app/scraper/instagram_scraper.py`)
```python
"""
Scrapes Instagram for business profiles.

Input:
- hashtags: List[str] or profile URLs
- business_category: str (optional)

Output:
- Leads with: company_name, website, contact_name (from bio), source_url

Features:
- Login handling (optional, for better access)
- Extracts email/website from bio
- Handles API rate limits
- Filters business accounts only
"""
```

---

### 2. Enrichment Modules

#### Hunter.io Integration (`app/enrichment/hunter_integration.py`)
```python
"""
Hunter.io API integration for email finding.

Methods:
- find_email(first_name, last_name, domain) -> dict
- verify_email(email) -> dict
- domain_search(domain) -> List[dict]

Returns:
- email: str
- confidence: str (High/Medium/Low)
- sources: List[dict]
"""
```

#### Snov.io Integration (`app/enrichment/snov_integration.py`)
```python
"""
Snov.io API integration.

Methods:
- find_emails_by_domain(domain) -> List[dict]
- verify_email(email) -> dict
- enrich_profile(linkedin_url) -> dict

Features:
- Bulk email finding
- LinkedIn profile enrichment
- Email verification with confidence scores
"""
```

---

### 3. Email/Outreach Modules

#### SMTP Sender (`app/email/smtp_sender.py`)
```python
"""
Direct SMTP email sending.

Features:
- HTML email templates
- Attachment support
- Tracking pixels for open tracking
- Link tracking for click tracking
- Batch sending with rate limiting
- Error handling and retry logic

Config needed:
- SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD
"""
```

#### Mailshake Integration (`app/email/mailshake_sender.py`)
```python
"""
Mailshake API integration for email campaigns.

Features:
- Create campaigns
- Add recipients
- Track opens, clicks, replies
- Automatic follow-ups
- A/B testing support

Methods:
- create_campaign(name, template) -> str
- add_recipients(campaign_id, leads) -> bool
- get_campaign_stats(campaign_id) -> dict
"""
```

---

### 4. Utility Modules

#### Deduplication (`app/utils/deduplicate.py`)
```python
"""
Lead deduplication logic.

Methods:
- find_duplicates(leads: List[Lead]) -> List[Tuple[Lead, Lead]]
- merge_leads(lead1: Lead, lead2: Lead) -> Lead
- deduplicate_by_email() -> int
- deduplicate_by_company() -> int

Logic:
- Email exact match
- Company name fuzzy match (Levenshtein distance)
- Website domain match
"""
```

#### Email Verification (`app/utils/email_verify.py`)
```python
"""
Email validation utilities.

Methods:
- validate_format(email: str) -> bool
- check_mx_records(email: str) -> bool
- is_disposable(email: str) -> bool
- validate_smtp(email: str) -> bool (optional, rate-limited)
"""
```

#### CSV Export (`app/utils/csv_export.py`)
```python
"""
CSV export functionality.

Methods:
- export_leads(leads: List[Lead], filename: str) -> str
- export_email_logs(logs: List[EmailLog]) -> str

Features:
- Custom column selection
- Filters applied before export
- Streaming for large datasets
"""
```

---

### 5. Task Scheduler (Celery)

#### Celery App (`app/tasks/celery_app.py`)
```python
"""
Celery configuration.

Config:
- Broker: Redis
- Backend: Redis (for result storage)
- Serializer: JSON
- Task time limits
- Retry policies
"""
```

#### Scraping Tasks (`app/tasks/scraping_tasks.py`)
```python
"""
Async scraping tasks.

Tasks:
- scrape_linkedin.delay(keywords, location)
- scrape_google_maps.delay(query, location)
- scrape_instagram.delay(hashtags)
- schedule_daily_scraping()

Features:
- Progress tracking
- Error handling and logging
- Result storage in database
"""
```

#### Email Tasks (`app/tasks/email_tasks.py`)
```python
"""
Async email tasks.

Tasks:
- send_campaign.delay(lead_ids, template, subject)
- schedule_followups.delay(campaign_id)
- process_email_events() (opens, clicks from webhooks)

Features:
- Retry failed sends
- Rate limiting (e.g., 50 emails/hour)
- Webhook processing for tracking
"""
```

---

## Frontend Implementation Details

### Components

#### LeadTable (`frontend/src/components/LeadTable.tsx`)
```typescript
/**
 * Main lead table component.
 * 
 * Features:
 * - Server-side pagination
 * - Sorting (multi-column)
 * - Row selection (bulk actions)
 * - Inline editing
 * - Export to CSV
 * - Column visibility toggle
 * 
 * Props:
 * - filters: FilterState
 * - onRowClick: (leadId) => void
 */
```

#### LeadFilters (`frontend/src/components/LeadFilters.tsx`)
```typescript
/**
 * Filter sidebar/panel.
 * 
 * Filters:
 * - Search (company, contact name)
 * - Location (city, area)
 * - Source (LinkedIn, Google Maps, Instagram)
 * - Outreach status
 * - Date range (scrape timestamp)
 * - Email confidence
 * 
 * Features:
 * - Real-time filtering
 * - Save filter presets
 * - Clear all filters
 */
```

#### Analytics (`frontend/src/components/Analytics.tsx`)
```typescript
/**
 * Analytics dashboard component.
 * 
 * Widgets:
 * - Total leads count
 * - Leads by source (pie chart)
 * - Leads by status (bar chart)
 * - Email campaign stats (open rate, click rate, reply rate)
 * - Conversion funnel
 * - Timeline (leads over time)
 * 
 * Uses: Recharts or Chart.js
 */
```

### Services

#### API Service (`frontend/src/services/api.ts`)
```typescript
/**
 * Axios instance with interceptors.
 * 
 * Features:
 * - JWT token auto-attach
 * - Token refresh on 401
 * - Error handling
 * - Request/response logging
 * - Base URL configuration
 */
```

#### Lead Service (`frontend/src/services/leadService.ts`)
```typescript
/**
 * Lead API calls.
 * 
 * Methods:
 * - getLeads(filters, pagination) -> Promise<PaginatedResponse<Lead>>
 * - getLeadById(id) -> Promise<Lead>
 * - createLead(data) -> Promise<Lead>
 * - updateLead(id, data) -> Promise<Lead>
 * - deleteLead(id) -> Promise<void>
 * - exportLeads(filters) -> Promise<Blob>
 * - bulkUpdate(ids, updates) -> Promise<void>
 */
```

---

## Configuration (`config/config.py`)

```python
"""
Centralized configuration using pydantic-settings.

Environment Variables Required:
- DATABASE_URL: PostgreSQL connection string
- REDIS_URL: Redis connection string
- SECRET_KEY: JWT secret key
- SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD
- HUNTER_API_KEY
- SNOV_API_KEY
- MAILSHAKE_API_KEY (optional)

Scraper Config:
- SCRAPER_DELAY_MIN: 2 (seconds)
- SCRAPER_DELAY_MAX: 5 (seconds)
- SCRAPER_MAX_RETRIES: 3
- SCRAPER_TIMEOUT: 30 (seconds)

Email Config:
- EMAIL_RATE_LIMIT: 50 (per hour)
- EMAIL_BATCH_SIZE: 10

Classes:
- Settings (BaseSettings)
  - database: DatabaseSettings
  - redis: RedisSettings
  - auth: AuthSettings
  - scraper: ScraperSettings
  - email: EmailSettings
  - enrichment: EnrichmentSettings
"""
```

---

## Docker Setup

### docker-compose.yml
```yaml
version: '3.8'

services:
  db:
    image: postgres:14-alpine
    environment:
      POSTGRES_USER: vok_user
      POSTGRES_PASSWORD: vok_password
      POSTGRES_DB: vok_leadgen
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  backend:
    build:
      context: .
      dockerfile: docker/Dockerfile.backend
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    volumes:
      - ./app:/app/app
      - ./config:/app/config
    ports:
      - "8000:8000"
    depends_on:
      - db
      - redis
    env_file:
      - .env

  celery_worker:
    build:
      context: .
      dockerfile: docker/Dockerfile.backend
    command: celery -A app.tasks.celery_app worker --loglevel=info
    volumes:
      - ./app:/app/app
      - ./config:/app/config
    depends_on:
      - db
      - redis
    env_file:
      - .env

  celery_beat:
    build:
      context: .
      dockerfile: docker/Dockerfile.backend
    command: celery -A app.tasks.celery_app beat --loglevel=info
    volumes:
      - ./app:/app/app
      - ./config:/app/config
    depends_on:
      - db
      - redis
    env_file:
      - .env

  frontend:
    build:
      context: ./frontend
      dockerfile: ../docker/Dockerfile.frontend
    command: npm run dev
    volumes:
      - ./frontend/src:/app/src
      - ./frontend/public:/app/public
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://localhost:8000
    depends_on:
      - backend

volumes:
  postgres_data:
```

---

## Development Guidelines

### Code Style
- **Python:** Follow PEP 8, use type hints, include docstrings
- **TypeScript:** Use strict mode, prefer functional components
- **Naming:** snake_case for Python, camelCase for TypeScript

### Error Handling
- All API endpoints return consistent error format:
  ```json
  {
    "detail": "Error message",
    "code": "ERROR_CODE",
    "field": "field_name" // optional
  }
  ```
- Use custom exception classes
- Log all errors with context

### Testing
- Unit tests for all utilities
- Integration tests for API endpoints
- E2E tests for critical user flows
- Minimum 70% code coverage

### Security
- Input validation on all endpoints
- SQL injection prevention (use SQLAlchemy properly)
- XSS prevention in frontend
- Rate limiting on scraping and email endpoints
- CORS configuration for frontend
- Secure password hashing (bcrypt)

### Performance
- Database indexes on frequently queried columns
- Query optimization (select only needed fields)
- Pagination on all list endpoints
- Caching for analytics (Redis)
- Background tasks for heavy operations

---

## Deployment Checklist

- [ ] Set all environment variables
- [ ] Run database migrations
- [ ] Set up SSL certificates
- [ ] Configure CORS for production domain
- [ ] Set up monitoring (Sentry, Datadog)
- [ ] Configure backups for PostgreSQL
- [ ] Set up logging (centralized)
- [ ] Test all API endpoints
- [ ] Performance testing
- [ ] Security audit

---

## Development Workflow

1. **Setup:**
   ```bash
   # Clone repository
   git clone <repo-url>
   cd VOK-LeadGen
   
   # Copy environment template
   cp .env.example .env
   
   # Edit .env with your credentials
   
   # Start services
   docker-compose up -d
   
   # Run migrations
   docker-compose exec backend alembic upgrade head
   
   # Create admin user
   docker-compose exec backend python -m app.scripts.create_admin
   ```

2. **Development:**
   - Backend: http://localhost:8000
   - Frontend: http://localhost:3000
   - API Docs: http://localhost:8000/docs

3. **Testing:**
   ```bash
   # Backend tests
   docker-compose exec backend pytest
   
   # Frontend tests
   docker-compose exec frontend npm test
   ```

---

## Key Features Implementation Priority

### Phase 1: MVP (Week 1-2)
1. Database setup and models
2. Basic FastAPI CRUD for leads and users
3. Authentication (JWT)
4. Simple frontend dashboard
5. Manual lead entry

### Phase 2: Scraping (Week 3-4)
1. Google Maps scraper
2. LinkedIn scraper
3. Scraping job management
4. Celery task queue setup

### Phase 3: Enrichment (Week 5)
1. Hunter.io integration
2. Email verification
3. Batch enrichment

### Phase 4: Outreach (Week 6)
1. SMTP email sending
2. Email templates
3. Tracking (opens, clicks)
4. Campaign management

### Phase 5: Analytics & Polish (Week 7-8)
1. Analytics dashboard
2. CSV export
3. Advanced filters
4. Performance optimization
5. Testing and bug fixes

---

## Support & Maintenance

- **API Documentation:** Auto-generated via FastAPI Swagger UI
- **Code Comments:** All functions have docstrings
- **Type Safety:** Python type hints, TypeScript strict mode
- **Logging:** Structured logging with context
- **Monitoring:** Health check endpoints for all services

---

## Notes for AI Coding Assistants

When generating code:
1. **Use type hints** in all Python functions
2. **Include comprehensive docstrings** (Google style)
3. **Validate all inputs** (Pydantic schemas)
4. **Handle errors gracefully** with try/except and proper logging
5. **Follow REST conventions** for API endpoints
6. **Use async/await** where applicable (FastAPI, Playwright)
7. **Implement pagination** for all list endpoints
8. **Add indexes** to database models for performance
9. **Use environment variables** for all secrets and config
10. **Write modular, reusable code** - avoid duplication

Example function template:
```python
async def function_name(
    param1: str,
    param2: int,
    db: Session = Depends(get_db)
) -> ReturnType:
    """
    Brief description of function.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        db: Database session
        
    Returns:
        Description of return value
        
    Raises:
        HTTPException: When validation fails
    """
    try:
        # Implementation
        pass
    except Exception as e:
        logger.error(f"Error in function_name: {e}")
        raise HTTPException(status_code=500, detail=str(e))
```

---

**End of Specification**

*This document is designed to be comprehensive enough for AI coding assistants to generate the complete VOK LeadGen platform with minimal additional guidance.*
