"""
Database migration script to add enrichment_jobs table.

Run this script to add email enrichment tracking to the database.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import create_engine, text
import os


def run_migration():
    """Create enrichment_jobs table."""
    
    # Get database URL from environment
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:Veer1201@localhost/vok_leadgen")
    
    print("🔄 Creating enrichment_jobs table...")
    
    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as conn:
        # Create enrichment_jobs table
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS enrichment_jobs (
                id SERIAL PRIMARY KEY,
                lead_ids INTEGER[] NOT NULL,
                provider VARCHAR(50) NOT NULL DEFAULT 'Hunter.io',
                force_refresh BOOLEAN DEFAULT FALSE,
                status VARCHAR(50) NOT NULL DEFAULT 'Pending',
                results_count INTEGER DEFAULT 0,
                error_message TEXT,
                started_at TIMESTAMP,
                completed_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE
            );
        """))
        
        # Create indexes
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_enrichment_jobs_user_id 
            ON enrichment_jobs(user_id);
        """))
        
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_enrichment_jobs_status 
            ON enrichment_jobs(status);
        """))
        
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_enrichment_jobs_created_at 
            ON enrichment_jobs(created_at);
        """))
        
        conn.commit()
        
        print("✅ enrichment_jobs table created successfully!")
        print("✅ Indexes created!")
        
        # Verify table
        result = conn.execute(text("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'enrichment_jobs'
            ORDER BY ordinal_position;
        """))
        
        print("\n📋 Table structure:")
        for row in result:
            print(f"  - {row[0]}: {row[1]}")
        
        print("\n✅ Migration completed successfully!")


if __name__ == "__main__":
    try:
        run_migration()
    except Exception as e:
        print(f"\n❌ Migration failed: {str(e)}")
        sys.exit(1)
