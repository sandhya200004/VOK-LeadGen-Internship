"""
Add created_by field to leads table for personalized dashboards
Each user will only see their own leads
"""

from sqlalchemy import create_engine, Column, Integer, text
from sqlalchemy.orm import Session
from config.config import settings
from app.database import SessionLocal
from app import models

def add_created_by_column():
    """Add created_by column to leads table"""
    
    db = SessionLocal()
    
    try:
        print("🔄 Adding created_by column to leads table...")
        
        # Check if column already exists
        result = db.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='leads' AND column_name='created_by'
        """))
        
        if result.fetchone():
            print("✓ Column 'created_by' already exists")
        else:
            # Add the column
            db.execute(text("""
                ALTER TABLE leads 
                ADD COLUMN created_by INTEGER REFERENCES users(id)
            """))
            
            # Add index for performance
            db.execute(text("""
                CREATE INDEX IF NOT EXISTS ix_leads_created_by ON leads(created_by)
            """))
            
            db.commit()
            print("✅ Successfully added created_by column with index")
        
        # Get the first user (admin) to assign existing leads
        first_user = db.query(models.User).first()
        
        if first_user:
            # Update existing leads without created_by to assign to first user
            result = db.execute(text(f"""
                UPDATE leads 
                SET created_by = {first_user.id}
                WHERE created_by IS NULL
            """))
            db.commit()
            
            updated_count = result.rowcount
            if updated_count > 0:
                print(f"✅ Assigned {updated_count} existing leads to user: {first_user.email}")
            else:
                print("✓ No existing leads to update")
        else:
            print("⚠️  No users found - existing leads will remain unassigned")
        
        print("\n" + "="*60)
        print("🎉 MIGRATION COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("\n✅ Personalized dashboards are now active!")
        print("   Each user will see only their own leads and stats")
        print("="*60)
        
    except Exception as e:
        print(f"❌ Error during migration: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    add_created_by_column()
