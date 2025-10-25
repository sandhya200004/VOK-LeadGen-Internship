from app.database import SessionLocal
from app import models

db = SessionLocal()

for lead_id in [61, 21, 37]:
    lead = db.query(models.Lead).filter(models.Lead.id == lead_id).first()
    if lead:
        print(f"\nID: {lead.id}")
        print(f"  Contact: {lead.contact_name}")
        print(f"  Website: {lead.website}")
        print(f"  Company: {lead.company_name}")
