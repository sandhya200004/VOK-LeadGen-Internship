"""
Real-time analytics service for tracking user activity and usage.

Provides functions to record activities, update usage stats, and query analytics data.
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_
from app.models_analytics import (
    UserActivity, UserUsageStats, RealtimeMetrics, 
    FeatureUsage, ApiQuota
)


class AnalyticsService:
    """Service for managing real-time analytics and usage tracking."""
    
    @staticmethod
    def record_activity(
        db: Session,
        user_id: int,
        activity_type: str,
        endpoint: Optional[str] = None,
        method: Optional[str] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        referer: Optional[str] = None,
        response_time_ms: Optional[float] = None,
        status_code: Optional[int] = None,
        activity_metadata: Optional[Dict] = None
    ) -> UserActivity:
        """Record a user activity."""
        activity = UserActivity(
            user_id=user_id,
            activity_type=activity_type,
            endpoint=endpoint,
            method=method,
            resource_type=resource_type,
            resource_id=resource_id,
            ip_address=ip_address,
            user_agent=user_agent,
            referer=referer,
            response_time_ms=response_time_ms,
            status_code=status_code,
            activity_metadata=activity_metadata,
            timestamp=datetime.utcnow()
        )
        db.add(activity)
        db.commit()
        db.refresh(activity)
        return activity
    
    @staticmethod
    def get_or_create_usage_stats(db: Session, user_id: int) -> UserUsageStats:
        """Get or create usage stats for a user."""
        stats = db.query(UserUsageStats).filter(
            UserUsageStats.user_id == user_id
        ).first()
        
        if not stats:
            stats = UserUsageStats(
                user_id=user_id,
                total_leads_created=0,
                total_leads_updated=0,
                total_leads_deleted=0,
                total_leads_exported=0,
                total_scraping_jobs=0,
                scraping_jobs_completed=0,
                scraping_jobs_failed=0,
                total_leads_scraped=0,
                total_enrichment_jobs=0,
                enrichment_jobs_completed=0,
                enrichment_jobs_failed=0,
                total_emails_enriched=0,
                total_api_calls=0,
                failed_api_calls=0,
                avg_response_time_ms=0.0,
                total_logins=0,
                failed_login_attempts=0,
                total_session_time_minutes=0.0,
                google_sheets_exports=0,
                pdf_reports_generated=0,
                csv_exports=0
            )
            db.add(stats)
            db.commit()
            db.refresh(stats)
        else:
            # Ensure all values are not None (handle legacy data)
            if stats.total_logins is None:
                stats.total_logins = 0
            if stats.failed_login_attempts is None:
                stats.failed_login_attempts = 0
            if stats.total_api_calls is None:
                stats.total_api_calls = 0
            if stats.failed_api_calls is None:
                stats.failed_api_calls = 0
            if stats.avg_response_time_ms is None:
                stats.avg_response_time_ms = 0.0
            if stats.total_leads_created is None:
                stats.total_leads_created = 0
            if stats.total_leads_updated is None:
                stats.total_leads_updated = 0
            if stats.total_leads_deleted is None:
                stats.total_leads_deleted = 0
            if stats.total_leads_exported is None:
                stats.total_leads_exported = 0
            if stats.total_scraping_jobs is None:
                stats.total_scraping_jobs = 0
            if stats.scraping_jobs_completed is None:
                stats.scraping_jobs_completed = 0
            if stats.scraping_jobs_failed is None:
                stats.scraping_jobs_failed = 0
            if stats.total_leads_scraped is None:
                stats.total_leads_scraped = 0
            if stats.total_enrichment_jobs is None:
                stats.total_enrichment_jobs = 0
            if stats.enrichment_jobs_completed is None:
                stats.enrichment_jobs_completed = 0
            if stats.enrichment_jobs_failed is None:
                stats.enrichment_jobs_failed = 0
            if stats.total_emails_enriched is None:
                stats.total_emails_enriched = 0
            db.commit()
        
        return stats
    
    @staticmethod
    def update_login_stats(db: Session, user_id: int, success: bool = True):
        """Update login statistics."""
        stats = AnalyticsService.get_or_create_usage_stats(db, user_id)
        
        if success:
            stats.total_logins += 1
            stats.last_login_at = datetime.utcnow()
        else:
            stats.failed_login_attempts += 1
        
        stats.last_activity_at = datetime.utcnow()
        db.commit()
    
    @staticmethod
    def update_lead_stats(
        db: Session, 
        user_id: int, 
        action: str,  # created, updated, deleted, exported
        count: int = 1
    ):
        """Update lead-related statistics."""
        stats = AnalyticsService.get_or_create_usage_stats(db, user_id)
        
        if action == "created":
            stats.total_leads_created += count
        elif action == "updated":
            stats.total_leads_updated += count
        elif action == "deleted":
            stats.total_leads_deleted += count
        elif action == "exported":
            stats.total_leads_exported += count
        
        stats.last_activity_at = datetime.utcnow()
        db.commit()
    
    @staticmethod
    def update_scraping_stats(
        db: Session,
        user_id: int,
        status: str,  # started, completed, failed
        leads_scraped: int = 0
    ):
        """Update scraping statistics."""
        stats = AnalyticsService.get_or_create_usage_stats(db, user_id)
        
        if status == "started":
            stats.total_scraping_jobs += 1
        elif status == "completed":
            stats.scraping_jobs_completed += 1
            stats.total_leads_scraped += leads_scraped
        elif status == "failed":
            stats.scraping_jobs_failed += 1
        
        stats.last_activity_at = datetime.utcnow()
        db.commit()
    
    @staticmethod
    def update_enrichment_stats(
        db: Session,
        user_id: int,
        status: str,  # started, completed, failed
        emails_enriched: int = 0
    ):
        """Update enrichment statistics."""
        stats = AnalyticsService.get_or_create_usage_stats(db, user_id)
        
        if status == "started":
            stats.total_enrichment_jobs += 1
        elif status == "completed":
            stats.enrichment_jobs_completed += 1
            stats.total_emails_enriched += emails_enriched
        elif status == "failed":
            stats.enrichment_jobs_failed += 1
        
        stats.last_activity_at = datetime.utcnow()
        db.commit()
    
    @staticmethod
    def update_api_stats(
        db: Session,
        user_id: int,
        success: bool = True,
        response_time_ms: Optional[float] = None
    ):
        """Update API call statistics."""
        stats = AnalyticsService.get_or_create_usage_stats(db, user_id)
        
        stats.total_api_calls += 1
        if not success:
            stats.failed_api_calls += 1
        
        # Update average response time
        if response_time_ms is not None:
            if stats.avg_response_time_ms == 0:
                stats.avg_response_time_ms = response_time_ms
            else:
                # Running average calculation
                stats.avg_response_time_ms = (
                    stats.avg_response_time_ms * 0.9 + response_time_ms * 0.1
                )
        
        stats.last_activity_at = datetime.utcnow()
        db.commit()
    
    @staticmethod
    def update_feature_usage(
        db: Session,
        user_id: int,
        feature_name: str,
        execution_time_ms: Optional[float] = None,
        success: bool = True,
        feature_metadata: Optional[Dict] = None
    ):
        """Update feature usage statistics."""
        # Get or create feature usage record
        feature = db.query(FeatureUsage).filter(
            and_(
                FeatureUsage.user_id == user_id,
                FeatureUsage.feature_name == feature_name
            )
        ).first()
        
        if not feature:
            feature = FeatureUsage(
                user_id=user_id,
                feature_name=feature_name,
                usage_count=0,
                first_used_at=datetime.utcnow()
            )
            db.add(feature)
        
        feature.usage_count += 1
        feature.last_used_at = datetime.utcnow()
        
        if execution_time_ms is not None:
            if feature.avg_execution_time_ms is None:
                feature.avg_execution_time_ms = execution_time_ms
            else:
                # Running average
                feature.avg_execution_time_ms = (
                    feature.avg_execution_time_ms * 0.9 + execution_time_ms * 0.1
                )
        
        # Update success rate
        if feature.success_rate_percent is None:
            feature.success_rate_percent = 100.0 if success else 0.0
        else:
            # Running success rate calculation
            old_successes = (feature.usage_count - 1) * (feature.success_rate_percent / 100.0)
            new_successes = old_successes + (1 if success else 0)
            feature.success_rate_percent = (new_successes / feature.usage_count) * 100.0
        
        if feature_metadata:
            feature.feature_metadata = feature_metadata
        
        db.commit()
    
    @staticmethod
    def get_or_create_api_quota(db: Session, user_id: int) -> ApiQuota:
        """Get or create API quota for a user."""
        quota = db.query(ApiQuota).filter(ApiQuota.user_id == user_id).first()
        
        if not quota:
            # Create new quota with next month reset date
            next_reset = datetime.utcnow() + timedelta(days=30)
            quota = ApiQuota(
                user_id=user_id,
                leads_quota=10000,
                scraping_quota=5000,
                enrichment_quota=1000,
                export_quota=500,
                api_calls_quota=100000,
                leads_used=0,
                scraping_used=0,
                enrichment_used=0,
                export_used=0,
                api_calls_used=0,
                quota_reset_date=next_reset,
                is_quota_exceeded=False
            )
            db.add(quota)
            db.commit()
            db.refresh(quota)
        else:
            # Ensure all values are not None
            if quota.leads_used is None:
                quota.leads_used = 0
            if quota.scraping_used is None:
                quota.scraping_used = 0
            if quota.enrichment_used is None:
                quota.enrichment_used = 0
            if quota.export_used is None:
                quota.export_used = 0
            if quota.api_calls_used is None:
                quota.api_calls_used = 0
            db.commit()
        
        return quota
    
    @staticmethod
    def check_and_update_quota(
        db: Session,
        user_id: int,
        quota_type: str,  # leads, scraping, enrichment, export, api_calls
        count: int = 1
    ) -> tuple[bool, int]:
        """
        Check if user has quota available and update if so.
        
        Returns: (has_quota, remaining)
        """
        quota = AnalyticsService.get_or_create_api_quota(db, user_id)
        
        # Check if quota needs reset
        if datetime.utcnow() >= quota.quota_reset_date:
            quota.leads_used = 0
            quota.scraping_used = 0
            quota.enrichment_used = 0
            quota.export_used = 0
            quota.api_calls_used = 0
            quota.last_reset_date = datetime.utcnow()
            quota.quota_reset_date = datetime.utcnow() + timedelta(days=30)
            quota.is_quota_exceeded = False
            quota.quota_exceeded_at = None
        
        # Check and update specific quota
        quota_map = {
            "leads": (quota.leads_quota, quota.leads_used),
            "scraping": (quota.scraping_quota, quota.scraping_used),
            "enrichment": (quota.enrichment_quota, quota.enrichment_used),
            "export": (quota.export_quota, quota.export_used),
            "api_calls": (quota.api_calls_quota, quota.api_calls_used)
        }
        
        if quota_type not in quota_map:
            return False, 0
        
        limit, used = quota_map[quota_type]
        remaining = limit - used
        
        if remaining >= count:
            # Update quota usage
            if quota_type == "leads":
                quota.leads_used += count
            elif quota_type == "scraping":
                quota.scraping_used += count
            elif quota_type == "enrichment":
                quota.enrichment_used += count
            elif quota_type == "export":
                quota.export_used += count
            elif quota_type == "api_calls":
                quota.api_calls_used += count
            
            db.commit()
            return True, remaining - count
        else:
            # Quota exceeded
            if not quota.is_quota_exceeded:
                quota.is_quota_exceeded = True
                quota.quota_exceeded_at = datetime.utcnow()
                db.commit()
            
            return False, remaining
    
    @staticmethod
    def get_user_activity_history(
        db: Session,
        user_id: int,
        hours: int = 24,
        activity_type: Optional[str] = None,
        limit: int = 100
    ) -> List[UserActivity]:
        """Get recent user activity history."""
        since = datetime.utcnow() - timedelta(hours=hours)
        
        query = db.query(UserActivity).filter(
            and_(
                UserActivity.user_id == user_id,
                UserActivity.timestamp >= since
            )
        )
        
        if activity_type:
            query = query.filter(UserActivity.activity_type == activity_type)
        
        return query.order_by(desc(UserActivity.timestamp)).limit(limit).all()
    
    @staticmethod
    def get_user_dashboard_stats(db: Session, user_id: int) -> Dict:
        """Get comprehensive dashboard statistics for a user."""
        stats = AnalyticsService.get_or_create_usage_stats(db, user_id)
        quota = AnalyticsService.get_or_create_api_quota(db, user_id)
        
        # Get recent activity (last 24 hours)
        recent_activity = AnalyticsService.get_user_activity_history(
            db, user_id, hours=24, limit=10
        )
        
        # Get most used features
        top_features = db.query(FeatureUsage).filter(
            FeatureUsage.user_id == user_id
        ).order_by(desc(FeatureUsage.usage_count)).limit(5).all()
        
        return {
            "usage_stats": {
                "leads": {
                    "created": stats.total_leads_created,
                    "updated": stats.total_leads_updated,
                    "deleted": stats.total_leads_deleted,
                    "exported": stats.total_leads_exported
                },
                "scraping": {
                    "total_jobs": stats.total_scraping_jobs,
                    "completed": stats.scraping_jobs_completed,
                    "failed": stats.scraping_jobs_failed,
                    "leads_scraped": stats.total_leads_scraped
                },
                "enrichment": {
                    "total_jobs": stats.total_enrichment_jobs,
                    "completed": stats.enrichment_jobs_completed,
                    "failed": stats.enrichment_jobs_failed,
                    "emails_enriched": stats.total_emails_enriched
                },
                "api": {
                    "total_calls": stats.total_api_calls,
                    "failed_calls": stats.failed_api_calls,
                    "avg_response_time_ms": stats.avg_response_time_ms
                },
                "sessions": {
                    "total_logins": stats.total_logins,
                    "failed_attempts": stats.failed_login_attempts,
                    "last_login": stats.last_login_at.isoformat() if stats.last_login_at else None,
                    "last_activity": stats.last_activity_at.isoformat() if stats.last_activity_at else None
                }
            },
            "quota": {
                "leads": {
                    "limit": quota.leads_quota,
                    "used": quota.leads_used,
                    "remaining": quota.leads_remaining
                },
                "scraping": {
                    "limit": quota.scraping_quota,
                    "used": quota.scraping_used,
                    "remaining": quota.scraping_remaining
                },
                "enrichment": {
                    "limit": quota.enrichment_quota,
                    "used": quota.enrichment_used,
                    "remaining": quota.enrichment_remaining
                },
                "export": {
                    "limit": quota.export_quota,
                    "used": quota.export_used,
                    "remaining": max(0, quota.export_quota - quota.export_used)
                },
                "reset_date": quota.quota_reset_date.isoformat(),
                "usage_percent": quota.quota_usage_percent,
                "is_exceeded": quota.is_quota_exceeded
            },
            "recent_activity": [
                {
                    "type": activity.activity_type,
                    "endpoint": activity.endpoint,
                    "timestamp": activity.timestamp.isoformat(),
                    "status_code": activity.status_code
                }
                for activity in recent_activity
            ],
            "top_features": [
                {
                    "name": feature.feature_name,
                    "usage_count": feature.usage_count,
                    "last_used": feature.last_used_at.isoformat() if feature.last_used_at else None,
                    "avg_execution_time_ms": feature.avg_execution_time_ms,
                    "success_rate": feature.success_rate_percent
                }
                for feature in top_features
            ]
        }
    
    @staticmethod
    def get_system_metrics(db: Session, hours: int = 1) -> Dict:
        """Get system-wide metrics for the last N hours."""
        since = datetime.utcnow() - timedelta(hours=hours)
        
        # Aggregate activity metrics
        total_activities = db.query(func.count(UserActivity.id)).filter(
            UserActivity.timestamp >= since
        ).scalar() or 0
        
        unique_users = db.query(func.count(func.distinct(UserActivity.user_id))).filter(
            UserActivity.timestamp >= since
        ).scalar() or 0
        
        avg_response_time = db.query(func.avg(UserActivity.response_time_ms)).filter(
            and_(
                UserActivity.timestamp >= since,
                UserActivity.response_time_ms.isnot(None)
            )
        ).scalar() or 0
        
        failed_requests = db.query(func.count(UserActivity.id)).filter(
            and_(
                UserActivity.timestamp >= since,
                UserActivity.status_code >= 400
            )
        ).scalar() or 0
        
        return {
            "time_window_hours": hours,
            "active_users": unique_users,
            "total_requests": total_activities,
            "failed_requests": failed_requests,
            "success_rate": ((total_activities - failed_requests) / total_activities * 100) if total_activities > 0 else 100,
            "avg_response_time_ms": float(avg_response_time) if avg_response_time else 0
        }
