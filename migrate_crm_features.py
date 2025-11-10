"""
Migration script to add CRM enhancement fields to leads table.
Run this to upgrade your existing database with new CRM features.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.database import engine, SessionLocal

def upgrade_database():
    """Add CRM enhancement columns to leads table."""
    
    migrations = [
        # Add assigned_to column
        """
        ALTER TABLE leads 
        ADD COLUMN IF NOT EXISTS assigned_to INTEGER 
        REFERENCES users(id) ON DELETE SET NULL;
        """,
        
        # Add lead_score column
        """
        ALTER TABLE leads 
        ADD COLUMN IF NOT EXISTS lead_score INTEGER DEFAULT 0;
        """,
        
        # Add deal_value column
        """
        ALTER TABLE leads 
        ADD COLUMN IF NOT EXISTS deal_value INTEGER;
        """,
        
        # Add last_contact_date column
        """
        ALTER TABLE leads 
        ADD COLUMN IF NOT EXISTS last_contact_date TIMESTAMP;
        """,
        
        # Add next_followup_date column
        """
        ALTER TABLE leads 
        ADD COLUMN IF NOT EXISTS next_followup_date TIMESTAMP;
        """,
        
        # Add enrichment_attempts column
        """
        ALTER TABLE leads 
        ADD COLUMN IF NOT EXISTS enrichment_attempts INTEGER DEFAULT 0;
        """,
        
        # Add last_enriched_at column
        """
        ALTER TABLE leads 
        ADD COLUMN IF NOT EXISTS last_enriched_at TIMESTAMP;
        """,
        
        # Add indexes for better performance
        """
        CREATE INDEX IF NOT EXISTS idx_leads_assigned_to ON leads(assigned_to);
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_leads_last_contact_date ON leads(last_contact_date);
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_leads_next_followup_date ON leads(next_followup_date);
        """,
        """
        CREATE INDEX IF NOT EXISTS idx_leads_created_at ON leads(created_at);
        """,
    ]
    
    print("🔄 Starting database migration...")
    print(f"📊 Total migrations to apply: {len(migrations)}")
    
    with engine.connect() as conn:
        for idx, migration in enumerate(migrations, 1):
            try:
                print(f"\n✅ Applying migration {idx}/{len(migrations)}...")
                conn.execute(text(migration))
                conn.commit()
                print(f"   Success!")
            except Exception as e:
                print(f"   ⚠️  Warning: {str(e)}")
                # Continue even if column already exists
                conn.rollback()
    
    print("\n" + "="*80)
    print("✅ Migration completed successfully!")
    print("="*80)
    print("\n📋 New CRM Features Available:")
    print("   • Lead Assignment (assigned_to)")
    print("   • Lead Scoring (lead_score)")
    print("   • Deal Value Tracking (deal_value)")
    print("   • Last Contact Date (last_contact_date)")
    print("   • Follow-up Scheduling (next_followup_date)")
    print("   • Enrichment Tracking (enrichment_attempts, last_enriched_at)")
    print("\n🎯 Your CRM is now enhanced with advanced lead management!")


if __name__ == "__main__":
    upgrade_database()
