# 🚀 Triverse Solutions LeadGen - Deployment & User Guide

## 📋 Employee Login Credentials

### 👤 **Shruti Jadhav**
- **Email:** shruti.jadhav@triversesolutions.com
- **Password:** Triverse@2025
- **Role:** Operator
- **Status:** Active ✅

### 👤 **Pratiksha Kharat**
- **Email:** pratiksha.kharat@triversesolutions.com  
- **Password:** Triverse@2025
- **Role:** Operator
- **Status:** Active ✅

---

## 🌐 Access Information

### Local Development
- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Documentation:** http://localhost:8000/docs

### Production (After Deployment)
- Replace `localhost` with your deployed domain
- Example: `https://your-domain.com`

---

## 🔐 Security & First Login

### ⚠️ IMPORTANT: First-Time Password Change
1. Employees should change their password immediately after first login
2. Go to Profile → Settings → Change Password
3. Use a strong, unique password (minimum 8 characters)

### Password Requirements
- Minimum 8 characters
- Mix of letters, numbers, and symbols recommended
- Keep passwords confidential

---

## 🛠️ Features Available to Employees

### ✅ Full Access (No API Key Required)
Both employees have complete access to all platform features:

#### 1. **Lead Management**
- View all scraped leads
- Filter leads by source, status, date, city
- Export leads to CSV (up to 50,000 leads)
- Edit lead information
- Add manual leads
- Delete leads

#### 2. **Email Enrichment**
- Enrich leads with verified email addresses
- View email confidence scores
- Bulk enrichment operations
- No API key configuration needed (pre-configured)

#### 3. **Web Scraping**
- **LinkedIn Scraping:** Search for companies and contacts
- **Google Maps Scraping:** Find local businesses
- **Instagram Scraping:** Scrape business profiles
- All scrapers pre-configured (no setup required)

#### 4. **CRM Features**
- Track outreach status (Not Contacted, Contacted, Responded, Converted)
- Assign leads to team members
- Set lead scores and deal values
- Schedule follow-ups
- Add notes and tags

#### 5. **Dashboard & Analytics**
- View lead statistics
- Performance trends
- Source distribution
- Status breakdowns
- Export reports

---

## 🔧 Pre-Configured Services (No User Action Required)

### Email Enrichment APIs
✅ **Hunter.io** - Pre-configured with API key  
✅ **Snov.io** - Ready to use  
✅ **Apollo** - Configured

### Social Media Scrapers
✅ **LinkedIn** - Credentials configured  
✅ **Instagram** - Credentials configured  
✅ **Google Maps** - Ready to use

### Email Sending
✅ **SMTP** - Configured for notifications  
✅ **Rate limiting** - Set to 50 emails/hour

**Employees DO NOT need to:**
- Enter any API keys
- Configure scraper credentials
- Set up email services
- Manage rate limits

Everything is pre-configured in the server environment variables!

---

## 📱 How to Use the Platform

### Step 1: Login
1. Go to http://localhost:3000/login (or your deployed URL)
2. Enter your email and password
3. Click "Sign in to Dashboard"

### Step 2: Navigate
- Use the left sidebar to access different sections:
  - **Dashboard:** Overview and statistics
  - **Leads:** View and manage leads
  - **Enrichment:** Find email addresses
  - **Scraping:** Start new scraping jobs
  - **Settings:** Update your profile

### Step 3: Common Tasks

#### 📊 View Leads
1. Click "Leads" in sidebar
2. Use filters to find specific leads:
   - Source (LinkedIn, Google Maps, etc.)
   - Status (Not Contacted, Contacted, etc.)
   - Date range
   - City/Location
   - Has Email checkbox
3. View in Card or Table mode
4. Click edit icon to update lead info

#### 📥 Export Leads
1. Go to Leads page
2. Apply desired filters
3. Click "Export to CSV" button
4. File downloads automatically with all filtered leads
5. Open in Excel or Google Sheets

#### 🔍 Enrich Emails
1. Click "Enrichment" in sidebar
2. Enter company name and website
3. Click "Find Email"
4. View confidence score
5. Email automatically saved to lead

#### 🕷️ Start Scraping
1. Click "Scraping" in sidebar
2. Choose source:
   - LinkedIn: Enter search query (e.g., "CEO of tech companies")
   - Google Maps: Enter business type and location
   - Instagram: Enter profile username
3. Set number of results
4. Click "Start Scraping"
5. Monitor progress in Jobs list
6. Leads automatically added to database

---

## 🚫 Common Errors & Solutions

### ❌ "Login Failed"
- **Solution:** Check email and password spelling
- Ensure caps lock is off
- Try password reset if needed

### ❌ "API Key Error"
- **Solution:** This should NOT happen - all keys are pre-configured
- If you see this, contact the administrator immediately

### ❌ "Export Failed"
- **Solution:** Try reducing the number of leads
- Check your internet connection
- Clear browser cache and try again

### ❌ "Scraping Failed"
- **Solution:** Check your internet connection
- Verify the search query is valid
- Try reducing the number of results

---

## 🚀 Deployment Checklist (For Administrator)

### Pre-Deployment
- [x] Update all API keys in `.env` file
- [x] Set `ENVIRONMENT=production`
- [x] Set `DEBUG=False`
- [x] Update `CORS_ORIGINS` with production domain
- [x] Create employee user accounts
- [x] Test all features locally

### Deployment Steps
1. **Choose Hosting Platform:**
   - Recommended: Railway, Render, DigitalOcean, AWS, Heroku
   - Ensure PostgreSQL database support

2. **Environment Variables:**
   Copy all variables from `.env` to hosting platform:
   ```
   DATABASE_URL=postgresql://...
   SECRET_KEY=your-secret-key
   HUNTER_API_KEY=...
   LINKEDIN_EMAIL=...
   LINKEDIN_PASSWORD=...
   INSTAGRAM_USERNAME=...
   INSTAGRAM_PASSWORD=...
   CORS_ORIGINS=https://your-frontend-domain.com
   ```

3. **Deploy Backend:**
   ```bash
   # Install dependencies
   pip install -r requirements.txt
   
   # Run database migrations
   python initialize_db.py
   
   # Start server
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

4. **Deploy Frontend:**
   ```bash
   cd frontend/frontend
   
   # Update .env.local with backend URL
   echo "NEXT_PUBLIC_API_URL=https://your-backend-domain.com" > .env.local
   
   # Install and build
   npm install
   npm run build
   
   # Start production server
   npm start
   ```

5. **Verify Deployment:**
   - Test login with employee credentials
   - Run a small scraping job
   - Enrich a few emails
   - Export leads to CSV
   - Check dashboard loads correctly

6. **Post-Deployment:**
   - Share production URL with employees
   - Monitor error logs for first few days
   - Set up backup strategy for database
   - Enable SSL/HTTPS for security

---

## 📞 Support & Questions

### For Employees
If you encounter any issues:
1. Check this guide first
2. Clear browser cache and reload
3. Try logging out and back in
4. Contact your administrator

### For Administrator
- Check application logs for errors
- Verify all environment variables are set
- Test API endpoints using `/docs`
- Monitor database connection

---

## 🔄 Regular Maintenance

### Weekly Tasks
- [ ] Check scraping job success rates
- [ ] Monitor email enrichment quota
- [ ] Review exported lead counts

### Monthly Tasks
- [ ] Backup database
- [ ] Update API keys if expired
- [ ] Review user activity logs
- [ ] Clean up old/duplicate leads

---

## 📚 Additional Resources

### Documentation
- **API Docs:** http://your-domain.com/docs
- **Backend Code:** `/app` directory
- **Frontend Code:** `/frontend/frontend/src` directory

### API Keys & Services
- **Hunter.io:** https://hunter.io/api-keys
- **Snov.io:** https://snov.io/api
- **LinkedIn:** https://linkedin.com (use personal accounts)
- **Instagram:** https://instagram.com (use business accounts)

---

## ✅ Success Checklist

Use this checklist to ensure everything is working:

- [ ] Both employees can login successfully
- [ ] Dashboard loads and shows statistics
- [ ] Can view leads in both card and table view
- [ ] Filters work correctly (source, status, date, city)
- [ ] Export to CSV downloads leads successfully
- [ ] Email enrichment finds emails with confidence scores
- [ ] LinkedIn scraper finds company leads
- [ ] Google Maps scraper finds local businesses
- [ ] Instagram scraper retrieves profile data
- [ ] Can edit lead information
- [ ] Can add manual leads
- [ ] No API key errors appear
- [ ] No authentication errors
- [ ] All features work without user configuration

---

**Last Updated:** November 10, 2025  
**Platform:** Triverse Solutions LeadGen v1.0.0  
**Status:** Production Ready ✅
