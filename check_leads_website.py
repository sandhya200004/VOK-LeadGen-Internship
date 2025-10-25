from app.database import SessionLocal
from app import models

db = SessionLocal()
leads_with_site = db.query(models.Lead).filter(
    models.Lead.website != None, 
    models.Lead.website != ''
).all()

print(f"Total leads with website: {len(leads_with_site)}")
for lead in leads_with_site[:10]:
    print(f"  ID: {lead.id}, Company: {lead.company_name}, Website: {lead.website}")

print("\n\nLeads without website:")
leads_without_site = db.query(models.Lead).filter(
    (models.Lead.website == None) | (models.Lead.website == '')
).all()
print(f"Total leads without website: {len(leads_without_site)}")
for lead in leads_without_site[:5]:
    print(f"  ID: {lead.id}, Company: {lead.company_name}")
