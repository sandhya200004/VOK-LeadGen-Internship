"""
Test ICP Lead Qualification Pipeline
Demonstrates the complete qualification flow
"""

from app.icp.models import RawLead, ICP, EmployeeRange
from app.icp.pipeline import qualify_leads

# Sample raw leads from scrapers
raw_leads = [
    RawLead(
        company_name="TechVision Pvt Ltd ✨",
        website="www.techvision.com",
        email="contact@techvision.com",
        phone="+91-9876543210",
        location="Mumbai, Maharashtra, India",
        linkedin_url="linkedin.com/company/techvision",
        instagram_url="instagram.com/techvision",
        category="IT Services - Pvt Ltd"
    ),
    RawLead(
        company_name="Global Enterprise Corp",
        website="https://globalenterprise.com",
        location="Bangalore, Karnataka, India",
        category="Enterprise Software"
    ),
    RawLead(
        company_name="StartupHub LLP",
        website="startuphub.io",
        location="Pune, Maharashtra, India",
        linkedin_url="linkedin.com/company/startuphub",
        category="Consulting - LLP"
    ),
    RawLead(
        company_name="Local Cafe",
        location="Delhi, India",
        category="Food & Beverage"
    ),
    RawLead(
        company_name="DigitalFirst Solutions",
        website="digitalfirst.in",
        email="hello@digitalfirst.in",
        location="Hyderabad, Telangana, India",
        linkedin_url="linkedin.com/company/digitalfirst",
        instagram_url="instagram.com/digitalfirst",
        category="Digital Marketing Agency"
    ),
]

# Define Ideal Customer Profile
icp = ICP(
    cities=["Mumbai", "Bangalore", "Pune", "Hyderabad"],
    industries=["IT Services", "Digital Marketing", "Consulting", "Software"],
    employee_ranges=[
        EmployeeRange.RANGE_5_20,
        EmployeeRange.RANGE_20_50,
        EmployeeRange.RANGE_50_200
    ]
)

print("="*80)
print("ICP LEAD QUALIFICATION TEST")
print("="*80)

print("\nIDEAL CUSTOMER PROFILE:")
print(f"  Target Cities: {', '.join(icp.cities)}")
print(f"  Target Industries: {', '.join(icp.industries)}")
print(f"  Target Employee Ranges: {', '.join([r.value for r in icp.employee_ranges])}")

print(f"\nRAW LEADS: {len(raw_leads)}")

# Qualify leads (A and B tier only)
qualified = qualify_leads(raw_leads, icp, include_tier_c=False)

print(f"\nQUALIFIED LEADS (A & B Tier): {len(qualified)}")
print("="*80)

for i, lead in enumerate(qualified, 1):
    print(f"\n{i}. {lead.company_name}")
    print(f"   Tier: {lead.tier.value} | ICP Score: {lead.icp_fit_score}/100")
    print(f"   City: {lead.city or 'N/A'}")
    print(f"   Category: {lead.category or 'N/A'}")
    print(f"   Website: {lead.website}")
    print(f"   Employee Range: {lead.employee_range.value}")
    print(f"   Digital Maturity: {lead.digital_maturity.value}")
    print(f"   Has Website: {lead.has_website} | Has Social: {lead.has_social}")

# Now include C tier to see what was filtered out
print("\n" + "="*80)
print("ALL LEADS (Including C Tier):")
print("="*80)

all_qualified = qualify_leads(raw_leads, icp, include_tier_c=True)

print(f"\nTotal Qualified: {len(all_qualified)}")
print(f"Rejected (missing data): {len(raw_leads) - len(all_qualified)}")

tier_counts = {"A": 0, "B": 0, "C": 0}
for lead in all_qualified:
    tier_counts[lead.tier.value] += 1

print(f"\nTier Distribution:")
print(f"  A-Tier (High Fit): {tier_counts['A']}")
print(f"  B-Tier (Medium Fit): {tier_counts['B']}")
print(f"  C-Tier (Low Fit): {tier_counts['C']}")

print("\nC-Tier Leads (Filtered Out by Default):")
for lead in all_qualified:
    if lead.tier.value == "C":
        print(f"  - {lead.company_name} (Score: {lead.icp_fit_score}) - Reason: Low ICP fit")

print("\n" + "="*80)
print("TEST COMPLETE")
print("="*80)
