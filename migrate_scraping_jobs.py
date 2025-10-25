"""
Migrate scraping_jobs table to new schema.
"""

from sqlalchemy import text
from app.database import engine

def migrate():
    """Drop and recreate scraping_jobs table."""
    print("🔄 Migrating scraping_jobs table...")
    
    with engine.connect() as conn:
        # Drop existing table
        print("  Dropping old table...")
        conn.execute(text("DROP TABLE IF EXISTS scraping_jobs CASCADE"))
        conn.commit()
        
        # Create new table
        print("  Creating new table...")
        conn.execute(text("""
            CREATE TABLE scraping_jobs (
                id SERIAL PRIMARY KEY,
                source VARCHAR(50) NOT NULL,
                query VARCHAR(500) NOT NULL,
                max_results INTEGER DEFAULT 50,
                status VARCHAR(50) DEFAULT 'Pending' NOT NULL,
                results_count INTEGER DEFAULT 0,
                started_at TIMESTAMP,
                completed_at TIMESTAMP,
                error_message TEXT,
                user_id INTEGER NOT NULL REFERENCES users(id),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))
        conn.commit()
        
        # Create indexes
        print("  Creating indexes...")
        conn.execute(text("CREATE INDEX ix_scraping_jobs_source ON scraping_jobs(source)"))
        conn.execute(text("CREATE INDEX ix_scraping_jobs_status ON scraping_jobs(status)"))
        conn.execute(text("CREATE INDEX ix_scraping_jobs_user_id ON scraping_jobs(user_id)"))
        conn.commit()
    
    print("✅ Migration complete!")

if __name__ == "__main__":
    migrate()
