"""
Fix website URLs in database to ensure they have proper http/https prefix.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Lead
from config.config import Settings

# Create settings instance and database connection
settings = Settings()
engine = create_engine(settings.database.url)
SessionLocal = sessionmaker(bind=engine)

def fix_website_urls():
    """Add http/https prefix to website URLs that don't have it."""
    db = SessionLocal()
    try:
        # Get all leads with websites
        leads = db.query(Lead).filter(Lead.website.isnot(None)).all()
        
        updated_count = 0
        for lead in leads:
            if lead.website and not lead.website.startswith('http'):
                # Add https prefix
                lead.website = 'https://' + lead.website
                updated_count += 1
                print(f"✅ Updated {lead.company_name}: {lead.website}")
        
        if updated_count > 0:
            db.commit()
            print(f"\n🎉 Updated {updated_count} website URLs")
        else:
            print("\n✓ All website URLs already have proper prefix")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("🔧 Fixing website URLs in database...\n")
    fix_website_urls()
