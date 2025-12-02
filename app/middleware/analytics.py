"""
Analytics middleware for tracking user activity in real-time.

Automatically records API calls, response times, and updates usage statistics.
"""

import time
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
from app.analytics import AnalyticsService


class AnalyticsMiddleware(BaseHTTPMiddleware):
    """Middleware to track user activity and API usage in real-time."""
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
        self.exempt_paths = {
            "/health",
            "/docs",
            "/redoc",
            "/openapi.json",
            "/favicon.ico"
        }
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Skip tracking for exempt paths
        if request.url.path in self.exempt_paths:
            return await call_next(request)
        
        # Record start time
        start_time = time.time()
        
        # Get user info from request state (set by auth middleware)
        user_id = getattr(request.state, "user_id", None)
        
        # Process request
        response = await call_next(request)
        
        # Calculate response time
        response_time_ms = (time.time() - start_time) * 1000
        
        # Track activity if user is authenticated
        if user_id and hasattr(request.app.state, "db"):
            try:
                db = next(request.app.state.db())
                
                # Determine resource type from path
                resource_type = None
                resource_id = None
                path_parts = request.url.path.strip("/").split("/")
                
                if len(path_parts) >= 2:
                    if path_parts[0] == "api":
                        resource_type = path_parts[1]
                        if len(path_parts) >= 3 and path_parts[2].isdigit():
                            resource_id = path_parts[2]
                
                # Record activity
                AnalyticsService.record_activity(
                    db=db,
                    user_id=user_id,
                    activity_type="api_call",
                    endpoint=request.url.path,
                    method=request.method,
                    resource_type=resource_type,
                    resource_id=resource_id,
                    ip_address=request.client.host if request.client else None,
                    user_agent=request.headers.get("user-agent"),
                    referer=request.headers.get("referer"),
                    response_time_ms=response_time_ms,
                    status_code=response.status_code
                )
                
                # Update API stats
                AnalyticsService.update_api_stats(
                    db=db,
                    user_id=user_id,
                    success=response.status_code < 400,
                    response_time_ms=response_time_ms
                )
                
                # Check API quota
                AnalyticsService.check_and_update_quota(
                    db=db,
                    user_id=user_id,
                    quota_type="api_calls",
                    count=1
                )
                
            except Exception as e:
                # Don't fail the request if analytics fails
                print(f"Analytics tracking error: {str(e)}")
        
        # Add response time header
        response.headers["X-Response-Time"] = f"{response_time_ms:.2f}ms"
        
        return response


def track_feature_usage(feature_name: str):
    """
    Decorator to track feature usage.
    
    Usage:
        @track_feature_usage("lead_export")
        async def export_leads(...):
            ...
    """
    def decorator(func):
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            success = True
            
            try:
                result = await func(*args, **kwargs)
                return result
            except Exception as e:
                success = False
                raise e
            finally:
                execution_time_ms = (time.time() - start_time) * 1000
                
                # Try to get user_id from kwargs or args
                user_id = kwargs.get("user_id") or kwargs.get("current_user")
                if user_id and hasattr(user_id, "id"):
                    user_id = user_id.id
                
                # Try to get db from kwargs
                db = kwargs.get("db")
                
                if user_id and db:
                    try:
                        AnalyticsService.update_feature_usage(
                            db=db,
                            user_id=user_id,
                            feature_name=feature_name,
                            execution_time_ms=execution_time_ms,
                            success=success
                        )
                    except Exception as e:
                        print(f"Feature usage tracking error: {str(e)}")
        
        return wrapper
    return decorator
