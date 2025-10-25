from app.database import SessionLocal
from app import models
import re
from urllib.parse import unquote

db = SessionLocal()
lead = db.query(models.Lead).filter(models.Lead.id == 38).first()

print(f"Original Website:\n{lead.website}\n")

# Simulate domain extraction logic
website = lead.website.strip()

# Handle Google redirect URLs
if "google.com/url?" in website:
    # Extract the q= parameter
    match = re.search(r'q=([^&]+)', website)
    if match:
        website = unquote(match.group(1))
        print(f"After Google extraction:\n{website}\n")

# Remove protocol and path
website = website.replace("http://", "").replace("https://", "").replace("www.", "")
website = website.split("/")[0]
website = website.strip()

print(f"Final domain: '{website}'")
print(f"Has dot: {'.' in website}")
