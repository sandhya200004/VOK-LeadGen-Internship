"""
Rate limiting middleware for FastAPI.

Implements per-IP and per-user rate limiting to prevent abuse.
"""

import time
from typing import Dict, Tuple
from collections import defaultdict
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

class RateLimiter:
    """
    Token bucket rate limiter.
    
    Tracks request counts per identifier (IP or user) and enforces limits.
    """
    
    def __init__(self, requests_per_minute: int = 100, requests_per_hour: int = 1000):
        """
        Initialize rate limiter.
        
        Args:
            requests_per_minute: Maximum requests per minute
            requests_per_hour: Maximum requests per hour
        """
        self.requests_per_minute = requests_per_minute
        self.requests_per_hour = requests_per_hour
        
        # Store: {identifier: [(timestamp, count), ...]}
        self.request_history: Dict[str, list] = defaultdict(list)
    
    def is_allowed(self, identifier: str) -> Tuple[bool, str]:
        """
        Check if request is allowed for identifier.
        
        Args:
            identifier: IP address or user ID
            
        Returns:
            Tuple of (is_allowed, error_message)
        """
        current_time = time.time()
        
        # Clean old entries
        self.request_history[identifier] = [
            (ts, count) for ts, count in self.request_history[identifier]
            if current_time - ts < 3600  # Keep last hour
        ]
        
        # Count requests in last minute
        minute_requests = sum(
            count for ts, count in self.request_history[identifier]
            if current_time - ts < 60
        )
        
        # Count requests in last hour
        hour_requests = sum(
            count for ts, count in self.request_history[identifier]
        )
        
        # Check limits
        if minute_requests >= self.requests_per_minute:
            return False, f"Rate limit exceeded: {self.requests_per_minute} requests per minute"
        
        if hour_requests >= self.requests_per_hour:
            return False, f"Rate limit exceeded: {self.requests_per_hour} requests per hour"
        
        # Record this request
        self.request_history[identifier].append((current_time, 1))
        
        return True, ""
    
    def get_usage(self, identifier: str) -> Dict[str, int]:
        """
        Get current usage for identifier.
        
        Args:
            identifier: IP address or user ID
            
        Returns:
            Dictionary with minute and hour counts
        """
        current_time = time.time()
        
        minute_requests = sum(
            count for ts, count in self.request_history[identifier]
            if current_time - ts < 60
        )
        
        hour_requests = sum(
            count for ts, count in self.request_history[identifier]
            if current_time - ts < 3600
        )
        
        return {
            "minute": minute_requests,
            "hour": hour_requests,
            "minute_limit": self.requests_per_minute,
            "hour_limit": self.requests_per_hour
        }


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    FastAPI middleware for rate limiting.
    
    Applies rate limits to all API requests.
    """
    
    def __init__(
        self,
        app,
        requests_per_minute: int = 100,
        requests_per_hour: int = 1000,
        exempt_paths: list = None
    ):
        """
        Initialize middleware.
        
        Args:
            app: FastAPI application
            requests_per_minute: Max requests per minute
            requests_per_hour: Max requests per hour
            exempt_paths: List of paths exempt from rate limiting
        """
        super().__init__(app)
        self.rate_limiter = RateLimiter(requests_per_minute, requests_per_hour)
        self.exempt_paths = exempt_paths or ["/health", "/docs", "/redoc", "/openapi.json"]
    
    async def dispatch(self, request: Request, call_next):
        """
        Process each request and apply rate limiting.
        
        Args:
            request: Incoming request
            call_next: Next middleware in chain
            
        Returns:
            Response
        """
        # Skip rate limiting for exempt paths
        if any(request.url.path.startswith(path) for path in self.exempt_paths):
            return await call_next(request)
        
        # Get identifier (user ID if authenticated, otherwise IP)
        identifier = self._get_identifier(request)
        
        # Check rate limit
        allowed, error_message = self.rate_limiter.is_allowed(identifier)
        
        if not allowed:
            # Get usage info for response headers
            usage = self.rate_limiter.get_usage(identifier)
            
            return Response(
                content=error_message,
                status_code=429,
                headers={
                    "X-RateLimit-Limit-Minute": str(usage["minute_limit"]),
                    "X-RateLimit-Limit-Hour": str(usage["hour_limit"]),
                    "X-RateLimit-Remaining-Minute": str(max(0, usage["minute_limit"] - usage["minute"])),
                    "X-RateLimit-Remaining-Hour": str(max(0, usage["hour_limit"] - usage["hour"])),
                    "Retry-After": "60"
                }
            )
        
        # Add rate limit headers to response
        response = await call_next(request)
        usage = self.rate_limiter.get_usage(identifier)
        
        response.headers["X-RateLimit-Limit-Minute"] = str(usage["minute_limit"])
        response.headers["X-RateLimit-Limit-Hour"] = str(usage["hour_limit"])
        response.headers["X-RateLimit-Remaining-Minute"] = str(max(0, usage["minute_limit"] - usage["minute"]))
        response.headers["X-RateLimit-Remaining-Hour"] = str(max(0, usage["hour_limit"] - usage["hour"]))
        
        return response
    
    def _get_identifier(self, request: Request) -> str:
        """
        Get identifier for rate limiting.
        
        Prefers user ID if authenticated, falls back to IP address.
        
        Args:
            request: Incoming request
            
        Returns:
            Identifier string
        """
        # Try to get user ID from request state (set by auth middleware)
        if hasattr(request.state, "user") and request.state.user:
            return f"user:{request.state.user.id}"
        
        # Fall back to IP address
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return f"ip:{forwarded.split(',')[0].strip()}"
        
        return f"ip:{request.client.host}"


# For use in dependencies
def check_rate_limit(identifier: str, rate_limiter: RateLimiter):
    """
    Dependency to check rate limit.
    
    Args:
        identifier: User ID or IP address
        rate_limiter: RateLimiter instance
        
    Raises:
        HTTPException: If rate limit exceeded
    """
    allowed, error_message = rate_limiter.is_allowed(identifier)
    
    if not allowed:
        raise HTTPException(status_code=429, detail=error_message)
