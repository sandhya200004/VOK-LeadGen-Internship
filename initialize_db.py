"""
Database initialization script for VOK LeadGen.
Creates all database tables.
"""

from app.database import init_db

if __name__ == "__main__":
    print("Creating database tables...")
    try:
        init_db()
        print("✓ Database tables created successfully!")
        print("\nTables created:")
        print("  - users")
        print("  - leads")
        print("  - email_logs")
        print("  - scraping_jobs")
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        exit(1)
