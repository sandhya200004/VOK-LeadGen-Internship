"""
Session management middleware for enhanced session stability.

Implements session timeout, activity tracking, and session recovery.
"""

import time
from typing import Optional
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from collections import defaultdict

class SessionManager:
    """
    Manages user sessions with timeout and activity tracking.
    """
    
    def __init__(self, session_timeout: int = 28800):  # 8 hours default
        """
        Initialize session manager.
        
        Args:
            session_timeout: Session timeout in seconds (default: 8 hours)
        """
        self.session_timeout = session_timeout
        self.sessions = defaultdict(lambda: {"last_activity": 0, "created_at": 0})
    
    def create_session(self, user_id: str) -> None:
        """Create a new session for user."""
        current_time = time.time()
        self.sessions[user_id] = {
            "last_activity": current_time,
            "created_at": current_time
        }
    
    def update_activity(self, user_id: str) -> None:
        """Update last activity time for user."""
        if user_id in self.sessions:
            self.sessions[user_id]["last_activity"] = time.time()
    
    def is_session_valid(self, user_id: str) -> bool:
        """Check if session is still valid."""
        if user_id not in self.sessions:
            return False
        
        last_activity = self.sessions[user_id]["last_activity"]
        current_time = time.time()
        
        return (current_time - last_activity) < self.session_timeout
    
    def cleanup_expired_sessions(self) -> None:
        """Remove expired sessions."""
        current_time = time.time()
        expired = [
            user_id for user_id, session in self.sessions.items()
            if (current_time - session["last_activity"]) >= self.session_timeout
        ]
        for user_id in expired:
            del self.sessions[user_id]


class SessionMiddleware(BaseHTTPMiddleware):
    """
    Middleware to track and manage user sessions.
    
    Updates session activity on each request and validates session timeout.
    """
    
    def __init__(self, app, session_timeout: int = 28800):
        """
        Initialize middleware.
        
        Args:
            app: FastAPI application
            session_timeout: Session timeout in seconds
        """
        super().__init__(app)
        self.session_manager = SessionManager(session_timeout)
        self.exempt_paths = ["/api/auth/login", "/api/auth/register", "/health", "/docs", "/redoc"]
    
    async def dispatch(self, request: Request, call_next):
        """Process request and update session activity."""
        # Skip session check for exempt paths
        if any(request.url.path.startswith(path) for path in self.exempt_paths):
            return await call_next(request)
        
        # Get user from request state (set by auth middleware)
        user_id = None
        if hasattr(request.state, "user") and request.state.user:
            user_id = str(request.state.user.id)
        
        # If user is authenticated, update session
        if user_id:
            if not self.session_manager.is_session_valid(user_id):
                # Session expired
                return HTTPException(
                    status_code=401,
                    detail="Session expired. Please log in again."
                )
            
            # Update session activity
            self.session_manager.update_activity(user_id)
        
        # Process request
        response = await call_next(request)
        
        # Add session info to response headers
        if user_id:
            session = self.session_manager.sessions.get(user_id)
            if session:
                remaining = self.session_manager.session_timeout - (
                    time.time() - session["last_activity"]
                )
                response.headers["X-Session-Timeout"] = str(int(remaining))
        
        return response


def create_session_for_user(session_manager: SessionManager, user_id: str):
    """
    Helper function to create session when user logs in.
    
    Args:
        session_manager: SessionManager instance
        user_id: User ID
    """
    session_manager.create_session(user_id)
