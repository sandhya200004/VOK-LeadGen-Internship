# Security Policy

## Supported Versions

Currently supported versions with security updates:

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

We take the security of Triverse Solutions LeadGen seriously. If you discover a security vulnerability, please follow these steps:

### 1. **DO NOT** disclose the vulnerability publicly
- Do not create a public GitHub issue
- Do not post about it on social media or forums

### 2. Report the vulnerability privately
- Email: security@triversesolutions.com
- Subject: [SECURITY] Brief description of the issue
- Include:
  - Detailed description of the vulnerability
  - Steps to reproduce
  - Potential impact
  - Any suggested fixes (optional)

### 3. Response Timeline
- **Initial Response**: Within 48 hours
- **Status Update**: Within 7 days
- **Fix Timeline**: Varies by severity (Critical: 7 days, High: 14 days, Medium: 30 days, Low: 90 days)

### 4. Disclosure Policy
- We will work with you to understand and validate the issue
- Once fixed, we will publicly acknowledge your contribution (with your permission)
- We follow coordinated disclosure practices

## Security Best Practices

### For Developers

#### 1. Environment Variables
```bash
# NEVER commit .env files
# Always use strong, unique secrets in production
SECRET_KEY=$(openssl rand -hex 32)
```

#### 2. Database Security
- Use parameterized queries (SQLAlchemy handles this)
- Regularly update dependencies: `pip install --upgrade -r requirements.txt`
- Enable SSL for database connections in production

#### 3. Authentication
- JWT tokens expire after 30 minutes (configurable)
- Refresh tokens expire after 7 days
- Passwords are hashed with bcrypt (cost factor: 12)
- Implement account lockout after failed login attempts

#### 4. API Security
- Rate limiting: 100 requests per minute per IP (configure in middleware)
- CORS restricted to allowed origins only
- Input validation with Pydantic schemas
- SQL injection prevention via ORM

#### 5. Scraping Security
- Respect robots.txt
- Use rate limiting to avoid bans
- Rotate proxies when scraping at scale
- Store credentials securely (never in code)

### For Production Deployments

#### 1. Environment Configuration
```env
# Set in production
ENVIRONMENT=production
DEBUG=False
SECRET_KEY=<strong-random-key-here>

# Use strong database passwords
DATABASE_URL=postgresql://user:STRONG_PASSWORD@host:5432/db

# Restrict CORS
CORS_ORIGINS=https://yourdomain.com
```

#### 2. HTTPS/SSL
- Always use HTTPS in production
- Configure SSL certificates (Let's Encrypt recommended)
- Enable HSTS headers
- Redirect HTTP to HTTPS

#### 3. Database Security
- Regular backups (automated daily)
- Encryption at rest
- SSL connections only
- Restricted database user permissions

#### 4. Secrets Management
- Use environment variables or secret management service
- AWS Secrets Manager / Azure Key Vault / HashiCorp Vault
- Rotate secrets regularly (every 90 days)

#### 5. Monitoring & Logging
- Enable audit logs for sensitive operations
- Monitor for suspicious activity
- Set up alerts for:
  - Multiple failed login attempts
  - Unusual API usage patterns
  - Database errors
  - High server load

#### 6. Updates & Patches
```bash
# Check for vulnerabilities
pip install safety
safety check

# Update dependencies regularly
pip-review --local --interactive
```

#### 7. Network Security
- Use firewalls (allow only necessary ports)
- Enable DDoS protection
- Use VPC/private networks
- Implement IP whitelisting for admin endpoints

## Known Security Considerations

### 1. Scraping Risks
- **LinkedIn/Instagram scraping may violate Terms of Service**
- Account bans/suspensions possible
- Legal implications in some jurisdictions
- **Recommendation**: Use official APIs for commercial use

### 2. Email Enrichment
- API keys for Hunter.io, Snov.io stored in environment variables
- Keys should be rotated regularly
- Monitor API usage to detect unauthorized access

### 3. SMTP Credentials
- Use app-specific passwords (not main account password)
- Enable 2FA on email accounts
- Monitor for unauthorized email sending

### 4. Rate Limiting
- Default: 100 req/min per IP (configure as needed)
- Email sending: 50 per hour (to avoid spam flags)
- Scraping: 2-5 second delays between requests

## Compliance

### GDPR (General Data Protection Regulation)
- **Data Collection**: Only collect necessary data
- **Consent**: Obtain explicit consent before storing personal data
- **Right to Access**: Provide data export functionality
- **Right to Erasure**: Implement data deletion endpoints
- **Data Portability**: Export data in standard formats (CSV, JSON)
- **Breach Notification**: Report breaches within 72 hours

### CAN-SPAM Act (Email Marketing)
- Include unsubscribe links in all emails
- Honor opt-out requests within 10 business days
- Use accurate "From" and "Subject" lines
- Include physical business address

### CCPA (California Consumer Privacy Act)
- Disclose data collection practices
- Allow users to opt-out of data sale
- Provide data deletion functionality

## Vulnerability Disclosure Log

### 2025-12-02: Initial Release (v1.0.0)
- No known vulnerabilities at release
- All dependencies up-to-date
- Security audit completed

## Security Checklist for Deployment

- [ ] Strong `SECRET_KEY` generated (32+ characters)
- [ ] `DEBUG=False` in production
- [ ] HTTPS/SSL enabled
- [ ] Database connections use SSL
- [ ] CORS restricted to specific domains
- [ ] Rate limiting configured
- [ ] Environment variables properly set
- [ ] `.env` files not committed to git
- [ ] API keys rotated and secured
- [ ] Monitoring and alerting configured
- [ ] Regular backup strategy implemented
- [ ] Security headers configured (HSTS, CSP, etc.)
- [ ] Input validation on all endpoints
- [ ] Authentication middleware on protected routes
- [ ] Audit logging enabled
- [ ] Dependency vulnerability scanning automated

## Security Headers

Configure these headers in production (via nginx/caddy/middleware):

```nginx
# nginx configuration
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Referrer-Policy "no-referrer-when-downgrade" always;
add_header Content-Security-Policy "default-src 'self' http: https: data: blob: 'unsafe-inline'" always;
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
```

## Contact

For security concerns or questions:
- **Security Email**: security@triversesolutions.com
- **General Support**: support@triversesolutions.com
- **Website**: https://triversesolutions.com

## Acknowledgments

We appreciate the security research community and will acknowledge contributors who responsibly disclose vulnerabilities.

---

**Last Updated**: December 2, 2025  
**Version**: 1.0  
**Maintainer**: Triverse Solutions Security Team
