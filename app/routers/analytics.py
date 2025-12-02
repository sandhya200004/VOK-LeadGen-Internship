"""
Analytics router for querying user activity and usage statistics.

Provides endpoints for dashboards, reports, and real-time metrics.
"""

from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_user
from app.models import User, UserRole
from app.analytics import AnalyticsService
from pydantic import BaseModel


router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


class ActivityQueryParams(BaseModel):
    hours: int = 24
    activity_type: Optional[str] = None
    limit: int = 100


@router.get("/dashboard")
async def get_user_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get comprehensive dashboard statistics for the current user.
    
    Returns:
        - Usage statistics (leads, scraping, enrichment, API)
        - Quota information
        - Recent activity history
        - Top used features
    """
    try:
        dashboard_data = AnalyticsService.get_user_dashboard_stats(db, current_user.id)
        return {
            "success": True,
            "data": dashboard_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch dashboard: {str(e)}")


@router.get("/activity")
async def get_user_activity(
    hours: int = Query(24, ge=1, le=168, description="Hours of history to retrieve"),
    activity_type: Optional[str] = Query(None, description="Filter by activity type"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of activities"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user activity history.
    
    Query parameters:
        - hours: Number of hours to look back (1-168)
        - activity_type: Filter by specific activity type (optional)
        - limit: Maximum number of activities to return (1-1000)
    """
    try:
        activities = AnalyticsService.get_user_activity_history(
            db=db,
            user_id=current_user.id,
            hours=hours,
            activity_type=activity_type,
            limit=limit
        )
        
        return {
            "success": True,
            "count": len(activities),
            "activities": [
                {
                    "id": activity.id,
                    "type": activity.activity_type,
                    "endpoint": activity.endpoint,
                    "method": activity.method,
                    "resource_type": activity.resource_type,
                    "resource_id": activity.resource_id,
                    "status_code": activity.status_code,
                    "response_time_ms": activity.response_time_ms,
                    "timestamp": activity.timestamp.isoformat(),
                    "ip_address": activity.ip_address
                }
                for activity in activities
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch activity: {str(e)}")


@router.get("/quota")
async def get_user_quota(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current API quota usage and limits.
    
    Returns quota information for:
        - Leads management
        - Scraping operations
        - Email enrichment
        - Exports
        - API calls
    """
    try:
        quota = AnalyticsService.get_or_create_api_quota(db, current_user.id)
        
        return {
            "success": True,
            "quota": {
                "leads": {
                    "limit": quota.leads_quota,
                    "used": quota.leads_used,
                    "remaining": quota.leads_remaining,
                    "usage_percent": (quota.leads_used / quota.leads_quota * 100) if quota.leads_quota > 0 else 0
                },
                "scraping": {
                    "limit": quota.scraping_quota,
                    "used": quota.scraping_used,
                    "remaining": quota.scraping_remaining,
                    "usage_percent": (quota.scraping_used / quota.scraping_quota * 100) if quota.scraping_quota > 0 else 0
                },
                "enrichment": {
                    "limit": quota.enrichment_quota,
                    "used": quota.enrichment_used,
                    "remaining": quota.enrichment_remaining,
                    "usage_percent": (quota.enrichment_used / quota.enrichment_quota * 100) if quota.enrichment_quota > 0 else 0
                },
                "export": {
                    "limit": quota.export_quota,
                    "used": quota.export_used,
                    "remaining": max(0, quota.export_quota - quota.export_used),
                    "usage_percent": (quota.export_used / quota.export_quota * 100) if quota.export_quota > 0 else 0
                },
                "api_calls": {
                    "limit": quota.api_calls_quota,
                    "used": quota.api_calls_used,
                    "remaining": max(0, quota.api_calls_quota - quota.api_calls_used),
                    "usage_percent": (quota.api_calls_used / quota.api_calls_quota * 100) if quota.api_calls_quota > 0 else 0
                },
                "reset_date": quota.quota_reset_date.isoformat(),
                "days_until_reset": (quota.quota_reset_date - datetime.utcnow()).days,
                "is_exceeded": quota.is_quota_exceeded,
                "overall_usage_percent": quota.quota_usage_percent
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch quota: {str(e)}")


@router.get("/stats")
async def get_usage_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed usage statistics for the current user.
    
    Returns comprehensive statistics for all user activities.
    """
    try:
        stats = AnalyticsService.get_or_create_usage_stats(db, current_user.id)
        
        return {
            "success": True,
            "stats": {
                "leads": {
                    "total_created": stats.total_leads_created,
                    "total_updated": stats.total_leads_updated,
                    "total_deleted": stats.total_leads_deleted,
                    "total_exported": stats.total_leads_exported
                },
                "scraping": {
                    "total_jobs": stats.total_scraping_jobs,
                    "jobs_completed": stats.scraping_jobs_completed,
                    "jobs_failed": stats.scraping_jobs_failed,
                    "total_leads_scraped": stats.total_leads_scraped,
                    "success_rate": (stats.scraping_jobs_completed / stats.total_scraping_jobs * 100) if stats.total_scraping_jobs > 0 else 0
                },
                "enrichment": {
                    "total_jobs": stats.total_enrichment_jobs,
                    "jobs_completed": stats.enrichment_jobs_completed,
                    "jobs_failed": stats.enrichment_jobs_failed,
                    "total_emails_enriched": stats.total_emails_enriched,
                    "success_rate": (stats.enrichment_jobs_completed / stats.total_enrichment_jobs * 100) if stats.total_enrichment_jobs > 0 else 0
                },
                "api": {
                    "total_calls": stats.total_api_calls,
                    "failed_calls": stats.failed_api_calls,
                    "success_rate": ((stats.total_api_calls - stats.failed_api_calls) / stats.total_api_calls * 100) if stats.total_api_calls > 0 else 100,
                    "avg_response_time_ms": stats.avg_response_time_ms
                },
                "sessions": {
                    "total_logins": stats.total_logins,
                    "failed_login_attempts": stats.failed_login_attempts,
                    "last_login_at": stats.last_login_at.isoformat() if stats.last_login_at else None,
                    "last_activity_at": stats.last_activity_at.isoformat() if stats.last_activity_at else None
                },
                "features": {
                    "google_sheets_exports": stats.google_sheets_exports,
                    "pdf_reports_generated": stats.pdf_reports_generated,
                    "csv_exports": stats.csv_exports
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch stats: {str(e)}")


@router.get("/system/metrics")
async def get_system_metrics(
    hours: int = Query(1, ge=1, le=24, description="Hours of metrics to retrieve"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get system-wide metrics (Admin only).
    
    Returns aggregated metrics for all users in the specified time window.
    """
    # Only admins can view system metrics
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    try:
        metrics = AnalyticsService.get_system_metrics(db, hours=hours)
        
        return {
            "success": True,
            "metrics": metrics
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch system metrics: {str(e)}")


@router.post("/track/feature")
async def track_feature_manual(
    feature_name: str = Query(..., description="Name of the feature"),
    execution_time_ms: Optional[float] = Query(None, description="Execution time in milliseconds"),
    success: bool = Query(True, description="Whether the operation succeeded"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Manually track feature usage (for client-side features).
    
    Use this endpoint to track features that don't have server-side endpoints.
    """
    try:
        AnalyticsService.update_feature_usage(
            db=db,
            user_id=current_user.id,
            feature_name=feature_name,
            execution_time_ms=execution_time_ms,
            success=success
        )
        
        return {
            "success": True,
            "message": f"Feature usage tracked: {feature_name}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to track feature: {str(e)}")
