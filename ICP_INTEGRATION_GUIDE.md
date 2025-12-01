# ICP Frontend-Backend Integration Guide

## ✅ What's Been Completed

### Backend (100% Complete)
- ✅ Complete ICP qualification pipeline (5 stages)
- ✅ REST API endpoints (`/api/icp/qualify`, `/api/icp/qualify/single`, `/api/icp/validate`)
- ✅ Pydantic models with validation
- ✅ Deterministic scoring system (0-100 scale)
- ✅ Tier classification (A/B/C)
- ✅ Tested with sample data

### Frontend (100% Complete)
- ✅ Beautiful ICP configuration page (`/icp`)
- ✅ Interactive UI for cities, industries, employee ranges
- ✅ Quick-select popular options
- ✅ Real-time validation
- ✅ Test functionality with sample data
- ✅ Results visualization with tier badges
- ✅ Navigation menu integration

---

## 🚀 How to Use

### 1. Access ICP Configuration
Navigate to: `http://localhost:3000/icp`

### 2. Configure Your ICP

#### **Target Cities**
- Click popular cities (Mumbai, Bangalore, Pune, etc.)
- Or add custom cities manually
- Remove by clicking the X on badges

#### **Target Industries**
- Select from popular industries (IT Services, Software, etc.)
- Or add custom industries
- Mix and match as needed

#### **Company Size**
- Click employee range buttons to toggle:
  - `1-5` - Micro businesses
  - `5-20` - Small businesses
  - `20-50` - Medium businesses
  - `50-200` - Large businesses
  - `200+` - Enterprise (penalty applied)

### 3. Test Your ICP
Click **"Test ICP"** button to:
- Run sample leads through the pipeline
- See qualification results
- View scores and tier distribution
- Understand how scoring works

### 4. View Results
Switch to **"Test Results"** tab to see:
- Summary cards (Total, Tier A/B/C counts)
- Individual lead cards with:
  - Company name and details
  - ICP fit score (0-100)
  - Tier badge (A/B/C)
  - Digital maturity
  - Company size
  - Feature badges (website, social, email)

---

## 🔌 Integration with Scrapers

### Option 1: Post-Scraping Qualification

Modify scraper routers to qualify leads after scraping:

```python
# In app/routers/scraper.py or app/routers/leads.py

from app.icp import qualify_leads, ICP
from app.icp.models import RawLead

@router.post("/scrape")
async def scrape_and_qualify(
    scrape_request: ScrapeRequest,
    icp_config: ICP | None = None,  # Optional ICP
    db: Session = Depends(get_db)
):
    # 1. Run scraper as usual
    scraped_data = await scraper.scrape(scrape_request)
    
    # 2. Convert to RawLead format
    raw_leads = [
        RawLead(
            company_name=item["name"],
            website=item.get("website"),
            email=item.get("email"),
            phone=item.get("phone"),
            location=item.get("address"),
            linkedin_url=item.get("linkedin"),
            instagram_url=item.get("instagram"),
            category=item.get("category")
        )
        for item in scraped_data
    ]
    
    # 3. Qualify if ICP provided
    if icp_config:
        qualified_leads = qualify_leads(raw_leads, icp_config, include_tier_c=False)
        return {"leads": qualified_leads, "qualified_count": len(qualified_leads)}
    
    # 4. Return raw if no ICP
    return {"leads": scraped_data}
```

### Option 2: Separate Qualification Endpoint

Keep scrapers unchanged, qualify separately:

```python
# Frontend flow:
# 1. User runs scraper → saves raw leads to DB
# 2. User configures ICP
# 3. User clicks "Qualify Leads" → POST /api/icp/qualify
# 4. Frontend displays qualified results
```

### Option 3: Real-Time Qualification

Qualify leads in real-time as they're scraped:

```python
async def scrape_with_live_qualification(target, icp):
    async for lead in scraper.scrape_stream(target):
        # Qualify each lead immediately
        qualified = qualify_single_lead(lead, icp)
        
        if qualified and qualified.tier in ["A", "B"]:
            # Save only high-quality leads
            db.add(qualified)
            yield qualified
```

---

## 📊 Database Integration

### Store ICP Configurations

Create a new model to save user ICP profiles:

```python
# app/models.py

class ICPProfile(Base):
    __tablename__ = "icp_profiles"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String, nullable=False)  # "Startup ICP", "Enterprise ICP"
    cities = Column(JSON)  # ["Mumbai", "Bangalore"]
    industries = Column(JSON)  # ["IT Services", "Software"]
    employee_ranges = Column(JSON)  # ["5-20", "20-50"]
    is_active = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="icp_profiles")
```

### Add to Lead Model

Store ICP score with each lead:

```python
# app/models.py

class Lead(Base):
    __tablename__ = "leads"
    
    # ... existing fields ...
    
    # Add ICP fields
    icp_fit_score = Column(Integer, nullable=True)  # 0-100
    icp_tier = Column(String, nullable=True)  # A, B, C
    digital_maturity = Column(String, nullable=True)  # high, medium, low
    employee_range = Column(String, nullable=True)  # 5-20, 20-50, etc.
    qualified_at = Column(DateTime, nullable=True)
    qualified_by_icp_id = Column(Integer, ForeignKey("icp_profiles.id"))
```

---

## 🎨 Frontend Enhancements

### 1. Save/Load ICP Profiles

Add to `/icp` page:

```typescript
// Save ICP
const saveICP = async (name: string) => {
  await api.post("/api/icp/profiles", {
    name,
    ...icp
  });
};

// Load saved ICPs
const loadICPs = async () => {
  const response = await api.get("/api/icp/profiles");
  return response.data;
};
```

### 2. Leads Page Integration

Show ICP scores on leads page:

```typescript
// In /leads page
<Badge className={getTierBadgeColor(lead.icp_tier)}>
  {lead.icp_tier ? `Tier ${lead.icp_tier}` : "Unqualified"}
</Badge>

<div className="text-sm text-muted-foreground">
  ICP Score: {lead.icp_fit_score || "N/A"}/100
</div>
```

### 3. Dashboard Widgets

Add ICP analytics:

```typescript
// Dashboard cards
<Card>
  <CardHeader>Tier A Leads</CardHeader>
  <CardContent>
    <div className="text-3xl font-bold text-green-600">
      {leads.filter(l => l.icp_tier === "A").length}
    </div>
  </CardContent>
</Card>
```

### 4. Scraping Page Integration

Add ICP toggle to scraping form:

```typescript
<Checkbox
  checked={useICP}
  onCheckedChange={setUseICP}
  label="Qualify with ICP"
/>

{useICP && (
  <Select>
    <SelectTrigger>Choose ICP Profile</SelectTrigger>
    <SelectContent>
      {savedICPs.map(icp => (
        <SelectItem value={icp.id}>{icp.name}</SelectItem>
      ))}
    </SelectContent>
  </Select>
)}
```

---

## 🧪 Testing Workflow

### 1. Backend Test (Already Working)
```bash
python test_icp_pipeline.py
```

### 2. API Test
```bash
curl -X POST http://localhost:8000/api/icp/qualify \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "raw_leads": [...],
    "icp": {
      "cities": ["Mumbai"],
      "industries": ["IT Services"],
      "employee_ranges": ["20-50"]
    }
  }'
```

### 3. Frontend Test
1. Navigate to `http://localhost:3000/icp`
2. Configure ICP (select cities, industries, sizes)
3. Click "Test ICP"
4. View results in "Test Results" tab

### 4. End-to-End Test
1. Run scraper from `/scraping` page
2. Go to `/icp` and configure profile
3. Qualify scraped leads
4. View qualified leads in `/leads` page
5. Verify scores and tiers are correct

---

## 📈 Scoring Breakdown

### Example: TechVision Pvt Ltd

**Input:**
- City: Mumbai ✓ (in ICP)
- Category: IT Services ✓ (in ICP)
- Company type: Pvt Ltd → 50-200 employees ✓ (in ICP)
- Website: techvision.com ✓
- LinkedIn: linkedin.com/company/techvision ✓

**Calculation:**
```
City match:           +20
Industry match:       +15
Employee range match: +15
Has website:          +10
Has social:           +10
High digital maturity:+10
Enterprise penalty:    0 (not 200+)
Low maturity penalty:  0 (has website + social)
------------------------
Total Score:          80/100 → Tier A
```

---

## 🔧 Configuration Options

### Backend Settings

```python
# In router or config
DEFAULT_ICP = ICP(
    cities=["Mumbai", "Bangalore"],
    industries=["IT Services"],
    employee_ranges=["20-50", "50-200"]
)

# Filter C-tier by default
INCLUDE_TIER_C = False  # Only return A & B

# Minimum score threshold
MIN_SCORE = 50  # Reject anything below
```

### Frontend Settings

```typescript
// config/icp.ts
export const ICP_CONFIG = {
  defaultCities: ["Mumbai", "Bangalore", "Pune"],
  defaultIndustries: ["IT Services", "Software"],
  defaultEmployeeRanges: ["20-50", "50-200"],
  showCTier: false,
  autoQualify: true  // Auto-qualify after scraping
};
```

---

## 🚨 Common Issues & Solutions

### Issue: "ICP validation failed"
**Solution:** Ensure at least 1 city, 1 industry, and 1 employee range selected

### Issue: "No qualified leads"
**Solution:** ICP criteria too strict. Broaden cities/industries or lower score threshold

### Issue: "All leads Tier C"
**Solution:** ICP mismatch. Review scoring rules and adjust criteria

### Issue: "Missing data rejection"
**Solution:** Scrapers must provide `company_name` AND `website` minimum

---

## 🎯 Next Steps

1. **Save ICP Profiles** - Create DB model and save/load functionality
2. **Dashboard Integration** - Add ICP analytics widgets
3. **Bulk Qualification** - Qualify all existing leads in database
4. **Email Templates** - Different emails for A/B/C tier leads
5. **Reporting** - Track ICP performance over time
6. **ML Scoring** - Train model on conversion data for smarter scoring

---

## 📞 Support

The ICP system is fully functional and ready for production use. For questions:
- Check `ICP_DOCUMENTATION.md` for detailed API docs
- Review `test_icp_pipeline.py` for usage examples
- Test in UI at `http://localhost:3000/icp`

**Status:** ✅ Production Ready
