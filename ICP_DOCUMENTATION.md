# ICP Lead Qualification Engine

## Overview

The **ICP (Ideal Customer Profile) Lead Qualification Engine** is a modular pipeline that transforms raw scraped leads into scored, tier-ranked prospects based on your business criteria.

## Architecture

```
RAW SCRAPE → NORMALIZE → ENRICH → SCORE → FILTER/OUTPUT
```

### Pipeline Stages

1. **RAW SCRAPE** - Existing scrapers (Google Maps, LinkedIn, Instagram)
2. **NORMALIZE** - Clean and standardize data
3. **ENRICH** - Add derived attributes (employee range, digital maturity)
4. **SCORE** - Calculate ICP fit score (0-100)
5. **FILTER** - Return A & B tier leads (C hidden by default)

---

## Data Models

### Input: Raw Lead
```python
{
  "company_name": "TechVision Pvt Ltd",
  "website": "www.techvision.com",
  "email": "contact@techvision.com",
  "phone": "+91-9876543210",
  "location": "Mumbai, Maharashtra, India",
  "linkedin_url": "linkedin.com/company/techvision",
  "instagram_url": "instagram.com/techvision",
  "category": "IT Services"
}
```

### ICP Configuration
```python
{
  "cities": ["Mumbai", "Bangalore", "Pune"],
  "industries": ["IT Services", "Software", "Consulting"],
  "employee_ranges": ["5-20", "20-50", "50-200"]
}
```

### Output: Qualified Lead
```python
{
  "company_name": "TechVision Pvt Ltd",
  "website": "http://www.techvision.com",
  "email": "contact@techvision.com",
  "city": "Mumbai",
  "category": "it services",
  "employee_range": "50-200",
  "digital_maturity": "high",
  "has_website": true,
  "has_social": true,
  "icp_fit_score": 80,
  "tier": "A"
}
```

---

## Scoring Logic

### Positive Points
- ✅ City matches ICP: **+20**
- ✅ Industry matches ICP: **+15**
- ✅ Employee range matches ICP: **+15**
- ✅ Has website: **+10**
- ✅ Has social media: **+10**
- ✅ High digital maturity: **+10**

### Penalties
- ❌ Enterprise/200+ employees: **-20**
- ❌ Low digital maturity: **-15**

### Tier Classification
- **A-Tier**: Score ≥ 70 (High fit)
- **B-Tier**: Score 50-69 (Medium fit)
- **C-Tier**: Score < 50 (Low fit)

---

## API Endpoints

### 1. Qualify Batch of Leads
```
POST /api/icp/qualify
```

**Request:**
```json
{
  "raw_leads": [
    {
      "company_name": "TechVision Pvt Ltd",
      "website": "techvision.com",
      "location": "Mumbai, India",
      "category": "IT Services"
    }
  ],
  "icp": {
    "cities": ["Mumbai", "Bangalore"],
    "industries": ["IT Services"],
    "employee_ranges": ["20-50", "50-200"]
  },
  "include_tier_c": false
}
```

**Response:**
```json
[
  {
    "company_name": "TechVision Pvt Ltd",
    "icp_fit_score": 80,
    "tier": "A",
    "digital_maturity": "high"
  }
]
```

### 2. Qualify Single Lead
```
POST /api/icp/qualify/single
```

### 3. Validate ICP Config
```
POST /api/icp/validate
```

---

## Usage Example

```python
from app.icp import qualify_leads, ICP, RawLead

# Define your ICP
icp = ICP(
    cities=["Mumbai", "Bangalore", "Pune"],
    industries=["IT Services", "Software"],
    employee_ranges=["5-20", "20-50", "50-200"]
)

# Raw leads from scrapers
raw_leads = [
    RawLead(
        company_name="TechVision Pvt Ltd",
        website="techvision.com",
        location="Mumbai, India",
        category="IT Services"
    )
]

# Qualify leads (returns only A & B tier)
qualified = qualify_leads(raw_leads, icp)

# Access results
for lead in qualified:
    print(f"{lead.company_name}: Tier {lead.tier} (Score: {lead.icp_fit_score})")
```

---

## Enrichment Rules

### Employee Range Inference
- **"Pvt Ltd"** → 50-200 employees
- **"LLP"** → 5-20 employees
- **"Enterprise"** → 200+ employees
- **Default** → 1-5 employees

### Digital Maturity
- **High**: Has website AND social media
- **Medium**: Has website, no social
- **Low**: No website AND no social

---

## Module Structure

```
app/icp/
├── __init__.py          # Package exports
├── models.py            # Pydantic models & enums
├── normalizer.py        # Step 2: Data cleaning
├── enricher.py          # Step 3: Attribute derivation
├── scorer.py            # Step 4: ICP scoring
└── pipeline.py          # Step 5: Orchestration

app/routers/
└── icp.py               # API endpoints
```

---

## Testing

Run the test suite:
```bash
python test_icp_pipeline.py
```

Expected output:
- Raw leads: 5
- Qualified (A & B): 3
- Rejected: 1 (missing data)
- Tier distribution shown

---

## Integration with Scrapers

The ICP engine integrates seamlessly with existing scrapers:

1. **Scrapers continue as-is** - No changes needed
2. **Post-scraping qualification** - Run `qualify_leads()` on results
3. **Store qualified leads** - Save with ICP scores to database
4. **Frontend filters** - Filter by tier (A/B/C)

---

## Key Features

✅ **Modular** - Each stage in separate function  
✅ **Deterministic** - Same input = same output  
✅ **Configurable** - Easy ICP customization  
✅ **Non-blocking** - Runs after scraping completes  
✅ **Clean code** - Well-documented, type-safe  
✅ **Zero dependencies** - Uses standard library + Pydantic  

---

## Future Enhancements

- Machine learning-based scoring
- Historical performance tracking
- Dynamic ICP optimization
- Enrichment via third-party APIs
- Industry-specific scoring templates

---

## Support

For issues or questions, contact the development team.
