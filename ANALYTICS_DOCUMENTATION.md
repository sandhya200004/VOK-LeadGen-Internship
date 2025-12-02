# Real-Time Analytics & Usage Tracking

## Overview

The VOK LeadGen platform now includes comprehensive real-time analytics and usage tracking for each user account. This feature provides detailed insights into user activity, API usage, quota management, and feature adoption.

## Features

### 1. User Activity Tracking
Every API call and user action is tracked in real-time with the following details:
- **Activity Type**: login, api_call, page_view, action
- **Endpoint**: API route accessed
- **HTTP Method**: GET, POST, PUT, DELETE
- **Resource**: Type and ID of resource accessed
- **Performance**: Response time in milliseconds
- **Context**: IP address, user agent, referer
- **Status**: HTTP status code

### 2. Usage Statistics
Comprehensive usage statistics tracked per user:

**Lead Management:**
- Total leads created
- Total leads updated
- Total leads deleted
- Total leads exported

**Scraping Operations:**
- Total scraping jobs
- Jobs completed/failed
- Total leads scraped
- Success rate

**Email Enrichment:**
- Total enrichment jobs
- Jobs completed/failed
- Total emails enriched
- Success rate

**API Usage:**
- Total API calls
- Failed API calls
- Average response time
- Success rate

**Session Information:**
- Total logins
- Failed login attempts
- Last login timestamp
- Last activity timestamp
- Total session time

### 3. API Quota Management
Each user has monthly quotas that reset automatically:

| Quota Type | Default Limit | Purpose |
|------------|---------------|---------|
| Leads | 10,000 | Lead management operations |
| Scraping | 5,000 | Scraping job executions |
| Enrichment | 1,000 | Email enrichment operations |
| Export | 500 | Data export operations |
| API Calls | 100,000 | Total API requests |

**Features:**
- Automatic quota reset every 30 days
- Real-time quota tracking
- Usage percentage calculation
- Quota exceeded alerts
- Remaining quota display

### 4. Feature Usage Analytics
Track which features users are using:
- Feature name and category
- Usage count
- First and last used timestamps
- Average execution time
- Success rate percentage
- Custom metadata storage

### 5. System Metrics (Admin Only)
System-wide analytics for administrators:
- Active users count
- Total requests
- Failed requests
- Success rate
- Average response time
- Error rates

## API Endpoints

### User Dashboard
```http
GET /api/analytics/dashboard
Authorization: Bearer <token>
```

Returns comprehensive dashboard with all user statistics, quota information, recent activity, and top features.

**Response:**
```json
{
  "success": true,
  "data": {
    "usage_stats": {
      "leads": { "created": 150, "updated": 45, "deleted": 5, "exported": 20 },
      "scraping": { "total_jobs": 30, "completed": 28, "failed": 2, "leads_scraped": 500 },
      "enrichment": { "total_jobs": 15, "completed": 14, "failed": 1, "emails_enriched": 120 },
      "api": { "total_calls": 1234, "failed_calls": 12, "avg_response_time_ms": 85.5 },
      "sessions": { "total_logins": 45, "failed_attempts": 2, "last_login": "2025-12-02T10:30:00Z" }
    },
    "quota": {
      "leads": { "limit": 10000, "used": 150, "remaining": 9850 },
      "scraping": { "limit": 5000, "used": 500, "remaining": 4500 },
      "enrichment": { "limit": 1000, "used": 120, "remaining": 880 },
      "reset_date": "2025-12-30T00:00:00Z",
      "usage_percent": 6.7,
      "is_exceeded": false
    },
    "recent_activity": [...],
    "top_features": [...]
  }
}
```

### Activity History
```http
GET /api/analytics/activity?hours=24&activity_type=api_call&limit=100
Authorization: Bearer <token>
```

Query recent user activity with filters.

**Parameters:**
- `hours` (1-168): Hours of history to retrieve
- `activity_type` (optional): Filter by activity type
- `limit` (1-1000): Maximum results to return

### Quota Information
```http
GET /api/analytics/quota
Authorization: Bearer <token>
```

Get detailed quota usage for all resource types.

**Response:**
```json
{
  "success": true,
  "quota": {
    "leads": { "limit": 10000, "used": 150, "remaining": 9850, "usage_percent": 1.5 },
    "scraping": { "limit": 5000, "used": 500, "remaining": 4500, "usage_percent": 10.0 },
    "enrichment": { "limit": 1000, "used": 120, "remaining": 880, "usage_percent": 12.0 },
    "export": { "limit": 500, "used": 20, "remaining": 480, "usage_percent": 4.0 },
    "api_calls": { "limit": 100000, "used": 1234, "remaining": 98766, "usage_percent": 1.23 },
    "reset_date": "2025-12-30T00:00:00Z",
    "days_until_reset": 28,
    "is_exceeded": false,
    "overall_usage_percent": 6.7
  }
}
```

### Usage Statistics
```http
GET /api/analytics/stats
Authorization: Bearer <token>
```

Get detailed usage statistics for all user activities.

### System Metrics (Admin Only)
```http
GET /api/analytics/system/metrics?hours=1
Authorization: Bearer <token>
```

Get system-wide metrics for the specified time window.

**Parameters:**
- `hours` (1-24): Hours of metrics to retrieve

**Response:**
```json
{
  "success": true,
  "metrics": {
    "time_window_hours": 1,
    "active_users": 15,
    "total_requests": 2345,
    "failed_requests": 23,
    "success_rate": 99.02,
    "avg_response_time_ms": 87.3
  }
}
```

### Manual Feature Tracking
```http
POST /api/analytics/track/feature?feature_name=lead_export&execution_time_ms=250&success=true
Authorization: Bearer <token>
```

Manually track feature usage (useful for client-side features).

## Database Schema

### user_activities
Stores individual user activity records:
- `id`: Primary key
- `user_id`: Foreign key to users
- `activity_type`: Type of activity
- `endpoint`: API endpoint
- `method`: HTTP method
- `resource_type`: Type of resource
- `resource_id`: ID of resource
- `ip_address`: User's IP
- `user_agent`: Browser/client info
- `referer`: Referring URL
- `response_time_ms`: Response time
- `status_code`: HTTP status
- `metadata`: JSON metadata
- `timestamp`: Activity timestamp

**Indexes:** `(user_id, timestamp)`, `activity_type`, `endpoint`

### user_usage_stats
Aggregated usage statistics per user:
- All lead management counters
- All scraping job counters
- All enrichment job counters
- API call statistics
- Session statistics
- Feature usage counters
- Timestamps

### api_quotas
Quota limits and usage per user:
- Quota limits for each resource type
- Current usage for each resource type
- Quota reset date
- Last reset date
- Quota exceeded flag

### feature_usage
Feature-specific usage tracking:
- `feature_name`: Name of feature
- `feature_category`: Category
- `usage_count`: Number of times used
- `last_used_at`: Last usage timestamp
- `first_used_at`: First usage timestamp
- `avg_execution_time_ms`: Average execution time
- `success_rate_percent`: Success rate
- `metadata`: Feature-specific data

### realtime_metrics
System-wide metrics (time-series data):
- Time window aggregations
- Active user counts
- Request statistics
- Performance metrics
- Error tracking

## Middleware Integration

### AnalyticsMiddleware
Automatically tracks all API requests:
- Records activity for authenticated users
- Measures response time
- Updates API usage statistics
- Checks and updates API quotas
- Adds `X-Response-Time` header to responses

**Exempt paths:**
- `/health`
- `/docs`
- `/redoc`
- `/openapi.json`
- `/favicon.ico`

### Usage in Code
Track specific features using the decorator:

```python
from app.middleware.analytics import track_feature_usage

@track_feature_usage("lead_export")
async def export_leads(db: Session, user_id: int):
    # Your code here
    pass
```

## Migration

Run the migration script to add analytics tables:

```bash
python migrate_analytics.py
```

This will:
1. Create all analytics tables
2. Initialize usage stats for existing users
3. Create API quotas for existing users
4. Verify table creation

## Usage Examples

### Check Quota Before Operation
```python
from app.analytics import AnalyticsService

# Check if user has quota for scraping
has_quota, remaining = AnalyticsService.check_and_update_quota(
    db=db,
    user_id=current_user.id,
    quota_type="scraping",
    count=1
)

if not has_quota:
    raise HTTPException(
        status_code=429,
        detail=f"Scraping quota exceeded. {remaining} remaining."
    )
```

### Update Usage Stats
```python
# After creating leads
AnalyticsService.update_lead_stats(
    db=db,
    user_id=current_user.id,
    action="created",
    count=10
)

# After scraping job completes
AnalyticsService.update_scraping_stats(
    db=db,
    user_id=current_user.id,
    status="completed",
    leads_scraped=50
)

# After enrichment job
AnalyticsService.update_enrichment_stats(
    db=db,
    user_id=current_user.id,
    status="completed",
    emails_enriched=25
)
```

### Record Custom Activity
```python
AnalyticsService.record_activity(
    db=db,
    user_id=current_user.id,
    activity_type="custom_action",
    endpoint="/api/custom/endpoint",
    method="POST",
    resource_type="custom_resource",
    resource_id="123",
    status_code=200,
    response_time_ms=150.5,
    metadata={"custom_field": "value"}
)
```

## Frontend Integration

### Display User Dashboard
The dashboard endpoint provides all necessary data for a user analytics page:

```typescript
// Fetch dashboard data
const response = await api.get('/api/analytics/dashboard');
const { usage_stats, quota, recent_activity, top_features } = response.data.data;

// Display quota usage with progress bars
const quotaPercent = quota.leads.usage_percent;
const remaining = quota.leads.remaining;

// Show recent activity timeline
recent_activity.forEach(activity => {
  console.log(`${activity.type} at ${activity.timestamp}`);
});
```

### Track Client-Side Features
```typescript
// Track feature usage from frontend
await api.post('/api/analytics/track/feature', null, {
  params: {
    feature_name: 'dashboard_view',
    success: true
  }
});
```

### Quota Warnings
```typescript
// Check quota and warn user
const { quota } = await api.get('/api/analytics/quota').then(r => r.data);

if (quota.leads.usage_percent > 80) {
  showWarning(`You've used ${quota.leads.usage_percent}% of your lead quota`);
}

if (quota.is_exceeded) {
  showError('Quota exceeded. Please upgrade or wait for reset.');
}
```

## Performance Considerations

- **Activity logging**: ~2ms overhead per request
- **Quota checks**: ~1ms per check (in-memory after first load)
- **Statistics updates**: Async, non-blocking
- **Database indexes**: Optimized for time-series queries
- **Cleanup**: Old activities can be archived/deleted periodically

## Best Practices

1. **Quota Management**: Check quotas before expensive operations
2. **Feature Tracking**: Track all major features for adoption insights
3. **Error Tracking**: Failed operations are tracked automatically
4. **Dashboard Updates**: Refresh dashboard every 30-60 seconds for real-time feel
5. **Cleanup**: Archive old activity records (>90 days) periodically
6. **Monitoring**: Set up alerts for quota exceeded events
7. **Reports**: Generate monthly usage reports for users

## Security

- Users can only view their own analytics data
- System metrics require Admin role
- Activity tracking includes IP addresses for security auditing
- Failed login attempts are tracked for security monitoring
- All timestamps are in UTC

## Future Enhancements

Potential additions to the analytics system:
- Real-time WebSocket updates for live dashboard
- Custom date range queries
- Export analytics data to CSV/PDF
- Comparative analytics (month-over-month)
- Team analytics (for organizations)
- Custom quota limits per user
- Usage-based billing integration
- Advanced visualizations (charts, graphs)
- Predictive quota warnings
- Activity heatmaps by time of day
