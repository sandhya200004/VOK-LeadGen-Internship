"""
Database migration script to add analytics tables.

Run this script to add real-time analytics tracking to your database.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import create_engine, text
from config.config import settings
from app.models import Base  # Import Base from models
from app.models_analytics import (
    UserActivity, UserUsageStats, RealtimeMetrics,
    FeatureUsage, ApiQuota
)


def migrate_database():
    """Create analytics tables in the database."""
    print("🔄 Starting analytics database migration...")
    
    # Create engine
    engine = create_engine(settings.database.url)
    
    try:
        # Create analytics tables
        print("📊 Creating analytics tables...")
        Base.metadata.create_all(bind=engine, tables=[
            UserActivity.__table__,
            UserUsageStats.__table__,
            RealtimeMetrics.__table__,
            FeatureUsage.__table__,
            ApiQuota.__table__
        ])
        
        # Verify tables were created
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name IN (
                    'user_activities', 
                    'user_usage_stats', 
                    'realtime_metrics',
                    'feature_usage',
                    'api_quotas'
                )
            """))
            
            tables = [row[0] for row in result]
            
            print(f"\n✅ Successfully created {len(tables)} analytics tables:")
            for table in tables:
                print(f"   - {table}")
            
            # Initialize usage stats and quotas for existing users
            print("\n🔄 Initializing analytics for existing users...")
            
            # Get all user IDs
            user_result = conn.execute(text("SELECT id FROM users"))
            user_ids = [row[0] for row in user_result]
            
            if user_ids:
                print(f"   Found {len(user_ids)} existing users")
                
                # Create usage stats for each user
                for user_id in user_ids:
                    # Check if stats already exist
                    existing_stats = conn.execute(
                        text("SELECT id FROM user_usage_stats WHERE user_id = :user_id"),
                        {"user_id": user_id}
                    ).fetchone()
                    
                    if not existing_stats:
                        conn.execute(
                            text("""
                                INSERT INTO user_usage_stats (user_id)
                                VALUES (:user_id)
                            """),
                            {"user_id": user_id}
                        )
                    
                    # Check if quota already exists
                    existing_quota = conn.execute(
                        text("SELECT id FROM api_quotas WHERE user_id = :user_id"),
                        {"user_id": user_id}
                    ).fetchone()
                    
                    if not existing_quota:
                        from datetime import datetime, timedelta
                        reset_date = datetime.utcnow() + timedelta(days=30)
                        
                        conn.execute(
                            text("""
                                INSERT INTO api_quotas (
                                    user_id, 
                                    quota_reset_date,
                                    leads_quota,
                                    scraping_quota,
                                    enrichment_quota,
                                    export_quota,
                                    api_calls_quota
                                )
                                VALUES (
                                    :user_id, 
                                    :reset_date,
                                    10000,
                                    5000,
                                    1000,
                                    500,
                                    100000
                                )
                            """),
                            {
                                "user_id": user_id,
                                "reset_date": reset_date
                            }
                        )
                
                conn.commit()
                print(f"   ✅ Initialized analytics for {len(user_ids)} users")
            else:
                print("   ℹ️  No existing users found")
        
        print("\n✅ Analytics migration completed successfully!")
        print("\n📊 New features available:")
        print("   - Real-time user activity tracking")
        print("   - Usage statistics per user")
        print("   - API quota management")
        print("   - Feature usage analytics")
        print("   - System-wide metrics")
        print("\n📍 API endpoints available at:")
        print("   - GET /api/analytics/dashboard")
        print("   - GET /api/analytics/activity")
        print("   - GET /api/analytics/quota")
        print("   - GET /api/analytics/stats")
        print("   - GET /api/analytics/system/metrics (Admin only)")
        
    except Exception as e:
        print(f"\n❌ Migration failed: {str(e)}")
        raise
    finally:
        engine.dispose()


if __name__ == "__main__":
    try:
        migrate_database()
    except KeyboardInterrupt:
        print("\n\n⚠️  Migration cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)
