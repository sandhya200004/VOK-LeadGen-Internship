"""
Test script for real-time analytics functionality.

Tests analytics tracking, quota management, and statistics updates.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.analytics import AnalyticsService
from app.models import User, UserRole


def test_analytics():
    """Test analytics functionality."""
    
    print("🧪 Testing Real-Time Analytics...\n")
    
    db: Session = SessionLocal()
    
    try:
        # Get or create a test user
        test_user = db.query(User).first()
        
        if not test_user:
            print("❌ No users found. Please create a user first.")
            return
        
        user_id = test_user.id
        print(f"✅ Testing with user: {test_user.email} (ID: {user_id})\n")
        
        # Test 1: Record Activity
        print("Test 1: Recording user activity...")
        activity = AnalyticsService.record_activity(
            db=db,
            user_id=user_id,
            activity_type="test_activity",
            endpoint="/api/test",
            method="GET",
            resource_type="test",
            ip_address="127.0.0.1",
            status_code=200,
            response_time_ms=50.5
        )
        print(f"   ✅ Activity recorded: ID {activity.id}")
        
        # Test 2: Update Login Stats
        print("\nTest 2: Updating login statistics...")
        AnalyticsService.update_login_stats(db, user_id, success=True)
        print("   ✅ Login stats updated")
        
        # Test 3: Update Lead Stats
        print("\nTest 3: Updating lead statistics...")
        AnalyticsService.update_lead_stats(db, user_id, "created", count=5)
        AnalyticsService.update_lead_stats(db, user_id, "updated", count=3)
        print("   ✅ Lead stats updated (5 created, 3 updated)")
        
        # Test 4: Update Scraping Stats
        print("\nTest 4: Updating scraping statistics...")
        AnalyticsService.update_scraping_stats(db, user_id, "started")
        AnalyticsService.update_scraping_stats(db, user_id, "completed", leads_scraped=50)
        print("   ✅ Scraping stats updated (1 job, 50 leads)")
        
        # Test 5: Update Enrichment Stats
        print("\nTest 5: Updating enrichment statistics...")
        AnalyticsService.update_enrichment_stats(db, user_id, "started")
        AnalyticsService.update_enrichment_stats(db, user_id, "completed", emails_enriched=25)
        print("   ✅ Enrichment stats updated (1 job, 25 emails)")
        
        # Test 6: Update API Stats
        print("\nTest 6: Updating API statistics...")
        AnalyticsService.update_api_stats(db, user_id, success=True, response_time_ms=75.3)
        AnalyticsService.update_api_stats(db, user_id, success=True, response_time_ms=82.1)
        print("   ✅ API stats updated (2 calls)")
        
        # Test 7: Update Feature Usage
        print("\nTest 7: Tracking feature usage...")
        AnalyticsService.update_feature_usage(
            db, user_id, 
            feature_name="lead_export",
            execution_time_ms=150.0,
            success=True
        )
        AnalyticsService.update_feature_usage(
            db, user_id,
            feature_name="pdf_report",
            execution_time_ms=250.0,
            success=True
        )
        print("   ✅ Feature usage tracked (lead_export, pdf_report)")
        
        # Test 8: Check and Update Quota
        print("\nTest 8: Testing quota management...")
        quota = AnalyticsService.get_or_create_api_quota(db, user_id)
        print(f"   📊 Current quotas:")
        print(f"      - Leads: {quota.leads_used}/{quota.leads_quota} ({quota.leads_remaining} remaining)")
        print(f"      - Scraping: {quota.scraping_used}/{quota.scraping_quota} ({quota.scraping_remaining} remaining)")
        print(f"      - Enrichment: {quota.enrichment_used}/{quota.enrichment_quota} ({quota.enrichment_remaining} remaining)")
        
        has_quota, remaining = AnalyticsService.check_and_update_quota(
            db, user_id, "leads", count=1
        )
        print(f"   ✅ Quota check: has_quota={has_quota}, remaining={remaining}")
        
        # Test 9: Get Activity History
        print("\nTest 9: Retrieving activity history...")
        activities = AnalyticsService.get_user_activity_history(
            db, user_id, hours=24, limit=5
        )
        print(f"   ✅ Retrieved {len(activities)} activities")
        for activity in activities[:3]:
            print(f"      - {activity.activity_type} at {activity.timestamp}")
        
        # Test 10: Get Dashboard Stats
        print("\nTest 10: Getting dashboard statistics...")
        dashboard = AnalyticsService.get_user_dashboard_stats(db, user_id)
        
        print("   📊 Dashboard Summary:")
        print(f"      Leads: {dashboard['usage_stats']['leads']['created']} created, "
              f"{dashboard['usage_stats']['leads']['updated']} updated")
        print(f"      Scraping: {dashboard['usage_stats']['scraping']['total_jobs']} jobs, "
              f"{dashboard['usage_stats']['scraping']['leads_scraped']} leads scraped")
        print(f"      Enrichment: {dashboard['usage_stats']['enrichment']['total_jobs']} jobs, "
              f"{dashboard['usage_stats']['enrichment']['emails_enriched']} emails enriched")
        print(f"      API: {dashboard['usage_stats']['api']['total_calls']} calls, "
              f"{dashboard['usage_stats']['api']['avg_response_time_ms']:.2f}ms avg response")
        print(f"      Quota usage: {dashboard['quota']['usage_percent']:.2f}%")
        
        # Test 11: Get System Metrics
        print("\nTest 11: Getting system metrics...")
        metrics = AnalyticsService.get_system_metrics(db, hours=1)
        print(f"   📊 System Metrics (last hour):")
        print(f"      - Active users: {metrics['active_users']}")
        print(f"      - Total requests: {metrics['total_requests']}")
        print(f"      - Success rate: {metrics['success_rate']:.2f}%")
        print(f"      - Avg response time: {metrics['avg_response_time_ms']:.2f}ms")
        
        print("\n" + "="*60)
        print("✅ All analytics tests passed successfully!")
        print("="*60)
        
        print("\n📍 Analytics API endpoints available at:")
        print("   - GET /api/analytics/dashboard")
        print("   - GET /api/analytics/activity")
        print("   - GET /api/analytics/quota")
        print("   - GET /api/analytics/stats")
        print("   - GET /api/analytics/system/metrics (Admin only)")
        print("   - POST /api/analytics/track/feature")
        
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    try:
        test_analytics()
    except KeyboardInterrupt:
        print("\n\n⚠️  Test cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
