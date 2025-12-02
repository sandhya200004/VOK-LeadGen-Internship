# Analytics Setup Guide

## Quick Start

### 1. Run Database Migration

First, migrate the database to add analytics tables:

```powershell
python migrate_analytics.py
```

This will:
- Create analytics tables (user_activities, user_usage_stats, api_quotas, feature_usage, realtime_metrics)
- Initialize analytics for existing users
- Set up default quota limits

### 2. Restart Backend Server

The analytics middleware is already integrated. Just restart the backend:

```powershell
.\start_backend.ps1
```

Or manually:

```powershell
uvicorn app.main:app --reload
```

### 3. Test Analytics

Run the test script to verify everything works:

```powershell
python test_analytics.py
```

## Features Overview

### Automatic Tracking
Once deployed, the system automatically tracks:
- ✅ Every API call (endpoint, method, response time, status)
- ✅ User activity (login, logout, page views)
- ✅ Lead operations (create, update, delete, export)
- ✅ Scraping jobs (started, completed, failed)
- ✅ Enrichment jobs (started, completed, failed)
- ✅ API quota usage
- ✅ Feature usage patterns

### API Endpoints Available

**User Dashboard** (all stats in one call):
```http
GET /api/analytics/dashboard
```

**Activity History**:
```http
GET /api/analytics/activity?hours=24&limit=100
```

**Quota Information**:
```http
GET /api/analytics/quota
```

**Detailed Statistics**:
```http
GET /api/analytics/stats
```

**System Metrics** (Admin only):
```http
GET /api/analytics/system/metrics?hours=1
```

**Track Feature** (manual tracking):
```http
POST /api/analytics/track/feature?feature_name=custom_feature&success=true
```

## Default Quota Limits

Each user gets monthly quotas that reset automatically:

| Resource | Limit | Description |
|----------|-------|-------------|
| Leads | 10,000 | Lead management operations |
| Scraping | 5,000 | Scraping job executions |
| Enrichment | 1,000 | Email enrichment operations |
| Export | 500 | Data export operations |
| API Calls | 100,000 | Total API requests per month |

## Frontend Integration Example

### Display User Dashboard

```typescript
import { useEffect, useState } from 'react';
import api from '@/lib/api';

function AnalyticsDashboard() {
  const [analytics, setAnalytics] = useState(null);
  
  useEffect(() => {
    // Fetch dashboard data
    api.get('/api/analytics/dashboard').then(response => {
      setAnalytics(response.data.data);
    });
  }, []);
  
  if (!analytics) return <div>Loading...</div>;
  
  const { usage_stats, quota } = analytics;
  
  return (
    <div>
      <h2>Your Usage Statistics</h2>
      
      {/* Leads */}
      <div>
        <h3>Leads</h3>
        <p>Created: {usage_stats.leads.created}</p>
        <p>Updated: {usage_stats.leads.updated}</p>
        <p>Quota: {quota.leads.used}/{quota.leads.limit} ({quota.leads.remaining} remaining)</p>
      </div>
      
      {/* Scraping */}
      <div>
        <h3>Scraping</h3>
        <p>Jobs: {usage_stats.scraping.total_jobs}</p>
        <p>Leads Scraped: {usage_stats.scraping.leads_scraped}</p>
        <p>Quota: {quota.scraping.used}/{quota.scraping.limit}</p>
      </div>
      
      {/* API Usage */}
      <div>
        <h3>API Performance</h3>
        <p>Total Calls: {usage_stats.api.total_calls}</p>
        <p>Avg Response Time: {usage_stats.api.avg_response_time_ms.toFixed(2)}ms</p>
      </div>
      
      {/* Quota Warning */}
      {quota.usage_percent > 80 && (
        <div className="alert alert-warning">
          Warning: You've used {quota.usage_percent.toFixed(1)}% of your quota
        </div>
      )}
    </div>
  );
}
```

### Check Quota Before Operation

```typescript
async function createLeads(leads: Lead[]) {
  // Check quota first
  const quotaResponse = await api.get('/api/analytics/quota');
  const { quota } = quotaResponse.data;
  
  if (quota.leads.remaining < leads.length) {
    alert(`Insufficient quota. You have ${quota.leads.remaining} leads remaining.`);
    return;
  }
  
  // Proceed with creation
  await api.post('/api/leads/bulk', leads);
}
```

### Track Custom Features

```typescript
async function exportToPDF() {
  const startTime = Date.now();
  
  try {
    // Perform export
    await generatePDF();
    
    // Track success
    const executionTime = Date.now() - startTime;
    await api.post('/api/analytics/track/feature', null, {
      params: {
        feature_name: 'pdf_export',
        execution_time_ms: executionTime,
        success: true
      }
    });
  } catch (error) {
    // Track failure
    const executionTime = Date.now() - startTime;
    await api.post('/api/analytics/track/feature', null, {
      params: {
        feature_name: 'pdf_export',
        execution_time_ms: executionTime,
        success: false
      }
    });
  }
}
```

## Backend Usage Examples

### Track Lead Operations

```python
from app.analytics import AnalyticsService

@router.post("/api/leads")
async def create_lead(
    lead: LeadCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check quota
    has_quota, remaining = AnalyticsService.check_and_update_quota(
        db, current_user.id, "leads", count=1
    )
    
    if not has_quota:
        raise HTTPException(
            status_code=429,
            detail=f"Lead quota exceeded. {remaining} remaining until reset."
        )
    
    # Create lead
    new_lead = crud.create_lead(db, lead)
    
    # Update statistics
    AnalyticsService.update_lead_stats(
        db, current_user.id, action="created", count=1
    )
    
    return new_lead
```

### Track Scraping Jobs

```python
@router.post("/api/scraper/start")
async def start_scraping(
    job: ScrapingJobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check quota
    has_quota, remaining = AnalyticsService.check_and_update_quota(
        db, current_user.id, "scraping", count=1
    )
    
    if not has_quota:
        raise HTTPException(status_code=429, detail="Scraping quota exceeded")
    
    # Start job
    AnalyticsService.update_scraping_stats(db, current_user.id, "started")
    
    # ... scraping logic ...
    
    # On completion
    AnalyticsService.update_scraping_stats(
        db, current_user.id, 
        status="completed",
        leads_scraped=result_count
    )
```

### Use Feature Tracking Decorator

```python
from app.middleware.analytics import track_feature_usage

@router.get("/api/reports/generate")
@track_feature_usage("pdf_report_generation")
async def generate_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Feature usage is automatically tracked
    # Including execution time and success/failure
    report = generate_pdf_report(db, current_user.id)
    return report
```

## Customizing Quotas

### Update Quotas for Specific User

```python
from app.models_analytics import ApiQuota

def update_user_quota(db: Session, user_id: int):
    quota = db.query(ApiQuota).filter(ApiQuota.user_id == user_id).first()
    
    # Update limits (e.g., for premium users)
    quota.leads_quota = 50000  # Increase from 10,000 to 50,000
    quota.scraping_quota = 20000  # Increase from 5,000 to 20,000
    quota.enrichment_quota = 5000  # Increase from 1,000 to 5,000
    
    db.commit()
```

### Reset Quota Manually

```python
from datetime import datetime, timedelta

def reset_user_quota(db: Session, user_id: int):
    quota = db.query(ApiQuota).filter(ApiQuota.user_id == user_id).first()
    
    quota.leads_used = 0
    quota.scraping_used = 0
    quota.enrichment_used = 0
    quota.export_used = 0
    quota.api_calls_used = 0
    quota.is_quota_exceeded = False
    quota.quota_exceeded_at = None
    quota.last_reset_date = datetime.utcnow()
    quota.quota_reset_date = datetime.utcnow() + timedelta(days=30)
    
    db.commit()
```

## Monitoring & Maintenance

### Cleanup Old Activities

```python
from datetime import datetime, timedelta
from app.models_analytics import UserActivity

def cleanup_old_activities(db: Session, days_to_keep: int = 90):
    """Remove activity records older than specified days."""
    cutoff_date = datetime.utcnow() - timedelta(days=days_to_keep)
    
    deleted = db.query(UserActivity).filter(
        UserActivity.timestamp < cutoff_date
    ).delete()
    
    db.commit()
    print(f"Deleted {deleted} old activity records")
```

### Generate Usage Report

```python
def generate_monthly_report(db: Session, user_id: int):
    """Generate a monthly usage report for a user."""
    stats = AnalyticsService.get_or_create_usage_stats(db, user_id)
    quota = AnalyticsService.get_or_create_api_quota(db, user_id)
    
    report = {
        "period": "Monthly",
        "leads_created": stats.total_leads_created,
        "scraping_jobs": stats.total_scraping_jobs,
        "enrichment_jobs": stats.total_enrichment_jobs,
        "api_calls": stats.total_api_calls,
        "avg_response_time": stats.avg_response_time_ms,
        "quota_usage_percent": quota.quota_usage_percent,
        "last_activity": stats.last_activity_at
    }
    
    return report
```

## Troubleshooting

### Analytics Not Tracking

1. **Check middleware is loaded**:
   - Verify `AnalyticsMiddleware` is in `app/main.py`
   - Check middleware order (should be after GZip, before error handlers)

2. **Check database connection**:
   - Ensure `app.state.db` is set in `main.py`
   - Verify database tables exist: `python migrate_analytics.py`

3. **Check user authentication**:
   - Analytics only tracks authenticated users
   - Verify JWT token is valid

### Quota Not Updating

1. **Check quota exists**:
   ```python
   quota = db.query(ApiQuota).filter(ApiQuota.user_id == user_id).first()
   print(f"Quota exists: {quota is not None}")
   ```

2. **Manually create quota**:
   ```python
   AnalyticsService.get_or_create_api_quota(db, user_id)
   ```

### Performance Issues

1. **Add database indexes** (already included):
   - `(user_id, timestamp)` on user_activities
   - `activity_type` on user_activities
   - `endpoint` on user_activities

2. **Archive old data**:
   - Move activities older than 90 days to archive table
   - Keep only recent data in main tables

3. **Optimize queries**:
   - Use pagination for activity history
   - Limit query results with `limit` parameter
   - Use specific time windows instead of "all time"

## Support

For questions or issues:
- 📖 Read full documentation: `ANALYTICS_DOCUMENTATION.md`
- 🧪 Run test suite: `python test_analytics.py`
- 🔍 Check logs for errors
- 📧 Contact support team

## Next Steps

1. ✅ Run migration: `python migrate_analytics.py`
2. ✅ Restart backend: `.\start_backend.ps1`
3. ✅ Test analytics: `python test_analytics.py`
4. 🎨 Build frontend dashboard using `/api/analytics/dashboard` endpoint
5. 📊 Monitor quota usage and adjust limits as needed
6. 🔔 Set up alerts for quota exceeded events
7. 📈 Generate monthly usage reports for users
