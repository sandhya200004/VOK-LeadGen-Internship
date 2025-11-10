# Lead Export Guide for Client Acquisition Team 📊

## Quick Start - Export Leads in 3 Steps

### Method 1: Export ALL Leads
1. Go to **http://localhost:3000/leads**
2. Click **"Export CSV"** button (top right)
3. Done! File downloads as `leads_export_2025-11-01.csv`

### Method 2: Export Filtered Leads (Recommended)
1. Click **"Filters"** button
2. Apply filters (date, source, status, etc.)
3. Click **"Export CSV"**
4. Done! File includes only filtered leads

---

## Export Scenarios

### Scenario 1: Export Today's Leads
```
1. Click "Filters"
2. Click "Today" button
3. Click "Export CSV"
→ Downloads: leads_export_2025-11-01.csv
```

### Scenario 2: Export This Week's Leads
```
1. Click "Filters"
2. Click "This Week" button
3. Click "Export CSV"
→ Downloads: leads_export_2025-10-27_to_2025-11-01.csv
```

### Scenario 3: Export Last Month's LinkedIn Leads
```
1. Click "Filters"
2. Click "This Month"
3. Select Source: "LinkedIn"
4. Click "Export CSV"
→ Downloads: leads_export_2025-11-01_to_2025-11-30_LinkedIn.csv
```

### Scenario 4: Export Uncontacted Leads with Email
```
1. Click "Filters"
2. Set Status: "Not contacted"
3. Set Email Status: "With Email"
4. Click "Export CSV"
→ Downloads: leads_export_2025-11-01_Not_contacted.csv
```

### Scenario 5: Custom Date Range
```
1. Click "Filters"
2. From Date: 2025-01-01
3. To Date: 2025-01-31
4. Click "Export CSV"
→ Downloads: leads_export_2025-01-01_to_2025-01-31.csv
```

---

## CSV File Contents

Every exported CSV includes these columns:

| Column | Description | Example |
|--------|-------------|---------|
| **Company Name** | Business name | "Tech Solutions Inc" |
| **Contact Name** | Person's name | "John Smith" |
| **Contact Title** | Job title | "CEO" |
| **Phone** | Phone number | "+1-555-0123" |
| **Email** | Email address | "john@techsolutions.com" |
| **Email Confidence** | Accuracy level | "High", "Medium", "Low" |
| **Website** | Company website | "https://techsolutions.com" |
| **LinkedIn** | LinkedIn profile | "https://linkedin.com/in/..." |
| **City** | Location city | "San Francisco" |
| **Area** | Location area | "California" |
| **Source** | Where found | "LinkedIn", "Google Maps" |
| **Status** | Outreach status | "Not contacted", "Contacted" |
| **Tags** | Custom tags | "Enterprise; Hot lead" |
| **Notes** | Additional info | "Follow up next week" |
| **Created At** | When added | "11/1/2025, 10:30:00 AM" |

---

## Filter Options

### Date Filters (NEW! ⭐)
- **Today** - Leads added today
- **Yesterday** - Leads from yesterday
- **This Week** - Sunday to today
- **This Month** - 1st of month to today
- **Last 30 Days** - Rolling 30-day window
- **Custom Range** - Pick any start/end date

### Source Filters
- **All Sources** - No filter
- **LinkedIn** - LinkedIn scraped leads
- **Google Maps** - Google Maps leads
- **Instagram** - Instagram leads
- **Manual** - Manually entered

### Status Filters
- **All Statuses** - No filter
- **Not contacted** - Fresh leads
- **Contacted** - Reached out
- **Responded** - They replied
- **Converted** - Became customers
- **Unqualified** - Not a fit

### Email Filters
- **All** - No filter
- **With Email** - Has email address
- **Without Email** - Needs enrichment

---

## Export Limits

- **Batch Size**: 1,000 leads per API request
- **Total Limit**: Up to 50,000 leads (automatic batching)
- **Typical Export**: 50-5,000 leads (filtered)
- **File Size**: ~50KB per 100 leads
- **Format**: UTF-8 CSV (Excel compatible)
- **Speed**: ~2-3 seconds per 1,000 leads

### How Batching Works
The system automatically fetches leads in batches of 1,000:
- **1-1,000 leads**: Single request (~1 second)
- **1,001-2,000 leads**: 2 requests (~2 seconds)
- **5,000 leads**: 5 requests (~5 seconds)
- **10,000 leads**: 10 requests (~10 seconds)

You'll see progress in browser console:
```
📦 Fetched batch: 1000 leads (total: 1000)
📦 Fetched batch: 1000 leads (total: 2000)
📦 Fetched batch: 847 leads (total: 2847)
✅ Total leads to export: 2847
```

---

## Best Practices for Client Acquisition Team

### Daily Workflow
```
Morning:
1. Export "Today" leads
2. Share with team via email/Slack
3. Team contacts fresh leads

End of Day:
1. Update status for contacted leads
2. Add notes about conversations
```

### Weekly Workflow
```
Monday:
1. Export "This Week" + "Not contacted"
2. Assign leads to team members
3. Track outreach progress

Friday:
1. Export "This Week" + "Responded"
2. Review conversion rates
3. Plan follow-ups for next week
```

### Monthly Reporting
```
1. Export "This Month" leads
2. Group by Source to see best channels
3. Group by Status to track funnel
4. Share metrics with management
```

---

## Tips & Tricks

### 💡 Combine Multiple Filters
- "Last 30 Days" + "LinkedIn" + "With Email" = Ready-to-contact leads
- "This Month" + "Not contacted" = Backlog to work through
- "This Week" + "Responded" = Hot leads to follow up

### 📊 Use Filenames for Organization
Exported files auto-include filters in name:
- `leads_export_2025-01-01_to_2025-01-31_LinkedIn.csv`
- `leads_export_2025-11-01_Not_contacted.csv`
- Easy to find specific exports later!

### 🔄 Re-export Anytime
- Filters don't modify the database
- Export same data multiple times
- Try different filter combinations

### 📧 Email Confidence Levels
- **High** - 95%+ accurate, safe to email
- **Medium** - 70-90% accurate, verify first
- **Low** - <70% accurate, needs validation

---

## Common Issues & Solutions

### Issue: "No leads to export"
**Solution**: 
- Check if filters are too restrictive
- Click "Clear" to remove all filters
- Verify leads exist in database

### Issue: Export button disabled
**Solution**:
- Wait for leads to load (loading spinner)
- Check internet connection
- Refresh page

### Issue: CSV opens weird in Excel
**Solution**:
- Excel → Data → From Text/CSV
- Select UTF-8 encoding
- Or use Google Sheets (auto-detects)

### Issue: Want more than 10,000 leads
**Solution**:
- Export in batches using date ranges
- Week 1: Jan 1-7
- Week 2: Jan 8-14
- Week 3: Jan 15-21
- Combine CSVs manually

---

## Quick Reference Card

```
┌─────────────────────────────────────────────┐
│          EXPORT CHEAT SHEET                 │
├─────────────────────────────────────────────┤
│ Today's Leads:                              │
│   Filters → Today → Export CSV              │
│                                             │
│ This Week:                                  │
│   Filters → This Week → Export CSV          │
│                                             │
│ Custom Range:                               │
│   Filters → Set Dates → Export CSV          │
│                                             │
│ LinkedIn Only:                              │
│   Filters → Source: LinkedIn → Export       │
│                                             │
│ Uncontacted + Email:                        │
│   Status: Not contacted                     │
│   Email: With Email → Export                │
│                                             │
│ Clear All Filters:                          │
│   Click "Clear" button                      │
└─────────────────────────────────────────────┘
```

---

## Support

### Still Having Issues?
1. Check browser console (F12) for errors
2. Verify backend is running (http://localhost:8000)
3. Check if date filters are set correctly
4. Contact tech support

### Want New Features?
- Bulk email sending?
- Automated follow-ups?
- Integration with CRM?
- Let us know!

---

**Last Updated**: November 1, 2025  
**Version**: 2.0 (with Date Filters)  
**Support**: Internal Dev Team
