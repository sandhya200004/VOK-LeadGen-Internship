# 🔵 LinkedIn Scraping Setup Guide

## Overview
This guide will help you set up LinkedIn scraping for the VOK-LeadGen platform. LinkedIn scraping allows you to extract professional contact information from profiles and company pages.

---

## ⚠️ Important Disclaimers

### Legal Considerations
- **LinkedIn Terms of Service**: Scraping LinkedIn may violate their Terms of Service
- **Rate Limiting**: LinkedIn actively blocks automated scraping
- **Account Risk**: Your LinkedIn account may be suspended or banned
- **Data Privacy**: Respect GDPR and data privacy regulations
- **Recommended**: Use LinkedIn's official Sales Navigator API for commercial purposes

### Best Practices
1. Use a dedicated LinkedIn account (not your main account)
2. Add delays between requests (2-5 seconds minimum)
3. Limit daily scraping volume (max 100-200 profiles/day)
4. Use residential proxies to avoid IP bans
5. Rotate user agents and browser fingerprints
6. Consider using LinkedIn's official API instead

---

## 🚀 Quick Setup (Development)

### Option 1: Without Login (Limited Access)
```bash
# No additional setup needed
# Can access public profiles only
# Limited to ~5-10 results before being blocked
```

### Option 2: With Login (Recommended for Testing)
```bash
# Create a LinkedIn account specifically for scraping
# Add credentials to .env file:
LINKEDIN_EMAIL=your_scraping_account@example.com
LINKEDIN_PASSWORD=your_strong_password
```

---

## 📋 Prerequisites

### 1. Install Playwright Browsers
```powershell
# In your virtual environment
pip install playwright
playwright install chromium

# Or install all browsers
playwright install
```

### 2. Environment Variables
Add to your `.env` file:
```env
# LinkedIn Credentials (Optional - for logged-in scraping)
LINKEDIN_EMAIL=scraper@example.com
LINKEDIN_PASSWORD=YourPassword123

# Scraping Configuration
LINKEDIN_MAX_RESULTS=50
LINKEDIN_DELAY_MIN=2
LINKEDIN_DELAY_MAX=5
LINKEDIN_TIMEOUT=30000

# Proxy Settings (Highly Recommended)
USE_PROXY=false
PROXY_SERVER=http://your-proxy-server:port
PROXY_USERNAME=proxy_user
PROXY_PASSWORD=proxy_pass
```

---

## 🔧 Backend Configuration

### 1. Update Config File
Edit `config/config.py`:

```python
class Settings(BaseSettings):
    # Existing settings...
    
    # LinkedIn Scraping
    LINKEDIN_EMAIL: Optional[str] = None
    LINKEDIN_PASSWORD: Optional[str] = None
    LINKEDIN_MAX_RESULTS: int = 50
    LINKEDIN_DELAY_MIN: int = 2
    LINKEDIN_DELAY_MAX: int = 5
    LINKEDIN_TIMEOUT: int = 30000
    
    # Proxy Configuration
    USE_PROXY: bool = False
    PROXY_SERVER: Optional[str] = None
    PROXY_USERNAME: Optional[str] = None
    PROXY_PASSWORD: Optional[str] = None
```

### 2. Proxy Setup (Recommended)

#### Why Use Proxies?
- Avoid IP bans from LinkedIn
- Distribute requests across multiple IPs
- Appear as organic traffic from different locations

#### Recommended Proxy Providers:
- **Bright Data** (formerly Luminati) - https://brightdata.com
- **Oxylabs** - https://oxylabs.io
- **SmartProxy** - https://smartproxy.com
- **ProxyMesh** - https://proxymesh.com

#### Setup with Bright Data Example:
```env
USE_PROXY=true
PROXY_SERVER=brd.superproxy.io:22225
PROXY_USERNAME=brd-customer-YOUR_ID-zone-residential
PROXY_PASSWORD=your_password
```

---

## 💻 Usage Examples

### 1. Search for People

#### From Frontend (Scraping Page):
```typescript
// Search Query Examples:
"Software Engineer in San Francisco"
"CEO at tech companies"
"Product Manager with 5+ years experience"
"Data Scientist at FAANG"
```

#### From API Directly:
```bash
curl -X POST "http://localhost:8000/api/scraper/jobs/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "source": "LinkedIn",
    "query": "Software Engineer in San Francisco",
    "max_results": 50
  }'
```

### 2. Search for Companies

```python
# In your scraping job
{
    "source": "LinkedIn",
    "query": "AI startups in Silicon Valley",
    "search_type": "companies",
    "max_results": 30
}
```

### 3. Scrape Specific Profile

```python
# Direct profile URL scraping
profile_url = "https://www.linkedin.com/in/username/"
# Add this URL to scraping job
```

---

## 🎯 Frontend Integration

### Update Scraping Page
The LinkedIn scraper is already integrated in `/scraping` page.

#### Available Options:
1. **Search Query**: Free-text search (e.g., "CTO in Boston")
2. **Search Type**: People or Companies
3. **Max Results**: 10-100 (recommended: 50)
4. **Login Required**: Toggle for logged-in scraping

---

## 🔒 Security Best Practices

### 1. Credential Management
```powershell
# Never commit .env file
# Add to .gitignore
echo ".env" >> .gitignore

# Use environment variables in production
# Set in hosting platform (Railway, Heroku, etc.)
```

### 2. Rate Limiting
```python
# Already implemented in base scraper
# Delays between requests: 2-5 seconds
# Exponential backoff on errors
# Maximum retry attempts: 3
```

### 3. Error Handling
```python
# Graceful failure handling
# Automatic job status updates
# Error logging to database
# User notifications via toast
```

---

## 🚨 Troubleshooting

### Issue 1: "Login Failed"
**Solutions:**
- Verify credentials in .env
- Check if account needs 2FA (disable for scraper account)
- LinkedIn may require CAPTCHA (use session cookies)
- Wait 24 hours if account is temporarily blocked

### Issue 2: "No Results Found"
**Solutions:**
- LinkedIn is blocking your IP
- Enable proxy configuration
- Reduce max_results to 10-20
- Add longer delays (5-10 seconds)
- Try different search queries

### Issue 3: "Browser Launch Failed"
**Solutions:**
```powershell
# Reinstall Playwright browsers
playwright install chromium --force

# Check system requirements
python -m playwright install-deps
```

### Issue 4: "Profile Data Extraction Failed"
**Solutions:**
- LinkedIn changed their HTML structure (common)
- Check console logs for selector errors
- Update selectors in `scraper.py`
- Use browser dev tools to find new selectors

### Issue 5: "IP Banned"
**Solutions:**
- Wait 24-48 hours
- Use residential proxy (rotate IP)
- Reduce scraping frequency
- Scrape only public profiles
- Consider LinkedIn's official API

---

## 🎓 Advanced Configuration

### 1. Custom Selectors
If LinkedIn changes their layout, update selectors in `app/scraper/linkedin/scraper.py`:

```python
# Current selectors (as of Dec 2025)
PROFILE_NAME = 'h1.text-heading-xlarge'
PROFILE_TITLE = 'div.text-body-medium'
RESULT_CARD = 'li.reusable-search__result-container'
```

### 2. Session Persistence
Save login session to avoid repeated logins:

```python
# In scraper.py
async def save_session(self):
    """Save browser session cookies"""
    cookies = await self.context.cookies()
    with open('linkedin_session.json', 'w') as f:
        json.dump(cookies, f)

async def load_session(self):
    """Load saved session"""
    with open('linkedin_session.json', 'r') as f:
        cookies = json.load(f)
    await self.context.add_cookies(cookies)
```

### 3. Headless vs Headed Mode
```python
# config.py
HEADLESS_BROWSER = True  # Set to False for debugging

# In scraper initialization
browser = await playwright.chromium.launch(
    headless=settings.HEADLESS_BROWSER
)
```

---

## 📊 Data Extracted

### From People Profiles:
- ✅ Full Name
- ✅ Job Title
- ✅ Company Name
- ✅ Location (City, State/Country)
- ✅ LinkedIn Profile URL
- ⚠️ Email (rarely available)
- ⚠️ Phone (rarely available)

### From Company Pages:
- ✅ Company Name
- ✅ Industry
- ✅ Location
- ✅ LinkedIn Company URL
- ⚠️ Employee Count (if visible)
- ⚠️ Website (if listed)

---

## 🔄 Automated Workflows

### 1. Scheduled Scraping
```python
# Use APScheduler or Celery
from apscheduler.schedulers.asyncio import AsyncIOScheduler

scheduler = AsyncIOScheduler()

@scheduler.scheduled_job('cron', hour=2)  # Run at 2 AM daily
async def daily_linkedin_scrape():
    # Your scraping logic
    pass
```

### 2. Webhook Integration
```python
# Trigger scraping via webhook
@router.post("/scraper/linkedin/webhook")
async def linkedin_webhook(data: dict):
    # Start scraping job
    pass
```

---

## 🌐 Alternative Solutions

### Official LinkedIn APIs (Recommended)
1. **LinkedIn Sales Navigator API**
   - Legal and ToS-compliant
   - Reliable data access
   - No risk of account bans
   - Paid subscription required

2. **LinkedIn Marketing Developer Platform**
   - For ad targeting data
   - Company insights
   - Demographic data

3. **Third-Party Data Providers**
   - **ZoomInfo**: B2B contact database
   - **Apollo.io**: Sales intelligence
   - **Clearbit**: Company enrichment
   - **Hunter.io**: Email finding (already integrated)

---

## 📈 Monitoring & Analytics

### Track Scraping Performance
```sql
-- View scraping statistics
SELECT 
    source,
    COUNT(*) as total_jobs,
    SUM(result_count) as total_leads,
    AVG(result_count) as avg_per_job,
    COUNT(CASE WHEN status = 'COMPLETED' THEN 1 END) as successful
FROM scraping_jobs
WHERE source = 'LinkedIn'
GROUP BY source;
```

### Monitor in Frontend
- Check `/scraping` page for job status
- View real-time progress updates
- Download results as CSV
- Export to Google Sheets

---

## ⚖️ Legal Compliance

### GDPR Compliance
- Obtain consent before storing personal data
- Provide data export functionality
- Implement data deletion requests
- Maintain audit logs

### Terms of Service
- Review LinkedIn's Terms of Service: https://www.linkedin.com/legal/user-agreement
- Consider robots.txt: https://www.linkedin.com/robots.txt
- Respect rate limits and blocks

### Recommended Approach
**For commercial use, strongly consider:**
1. LinkedIn Sales Navigator API (official)
2. Third-party data providers (legal)
3. Manual prospecting (time-intensive but safe)
4. Inbound marketing (generate leads organically)

---

## 🎬 Getting Started Checklist

- [ ] Install Playwright browsers: `playwright install chromium`
- [ ] Create dedicated LinkedIn account for scraping
- [ ] Add credentials to `.env` file
- [ ] (Optional) Set up proxy service
- [ ] Test with small scraping job (10 results)
- [ ] Monitor for blocks or errors
- [ ] Scale up gradually if successful
- [ ] Set up error monitoring
- [ ] Document any custom selectors
- [ ] Review legal implications for your use case

---

## 🆘 Support & Resources

### Documentation
- Playwright: https://playwright.dev/python/
- LinkedIn API: https://learn.microsoft.com/en-us/linkedin/
- Web Scraping Guide: https://scrapinghub.com/guides/web-scraping-legal

### Community
- GitHub Issues: Report bugs or request features
- Stack Overflow: Search for common issues
- Reddit r/webscraping: Community discussions

### Professional Help
Consider hiring:
- Data extraction specialists on Upwork/Fiverr
- LinkedIn API integration developers
- Legal counsel for compliance review

---

## ✅ Summary

**LinkedIn scraping is:**
- ✅ Technically possible
- ⚠️ Against LinkedIn's ToS
- 🚨 Risk of account suspension
- 💰 Consider official APIs for production

**Best for:**
- Personal research
- Small-scale testing
- Proof of concept
- Development/learning

**Not recommended for:**
- Large-scale commercial use
- Long-term production systems
- Regulated industries
- Mission-critical applications

**Recommended alternatives:**
- LinkedIn Sales Navigator API
- Apollo.io
- ZoomInfo
- Hunter.io (already integrated)
- Manual prospecting

---

**Last Updated**: December 2, 2025  
**Version**: 1.0  
**Platform**: VOK-LeadGen by Triverse Solutions
