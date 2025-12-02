"""
Real-time analytics and usage tracking models.

Tracks user activity, API usage, feature usage, and performance metrics.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, ForeignKey, JSON, Index
from sqlalchemy.orm import relationship
from app.models import Base


class UserActivity(Base):
    """Track user activity in real-time."""
    
    __tablename__ = "user_activities"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Activity details
    activity_type = Column(String(50), nullable=False)  # login, logout, page_view, action, etc.
    endpoint = Column(String(255))  # API endpoint accessed
    method = Column(String(10))  # HTTP method (GET, POST, etc.)
    resource_type = Column(String(50))  # lead, job, enrichment, user, etc.
    resource_id = Column(String(100))  # ID of resource accessed
    
    # Request details
    ip_address = Column(String(45))  # IPv4 or IPv6
    user_agent = Column(String(500))
    referer = Column(String(500))
    
    # Performance metrics
    response_time_ms = Column(Float)  # Response time in milliseconds
    status_code = Column(Integer)
    
    # Additional context
    activity_metadata = Column(JSON)  # Additional context (renamed from 'metadata')
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = relationship("User", back_populates="activities")
    
    # Indexes for fast queries
    __table_args__ = (
        Index('idx_user_timestamp', 'user_id', 'timestamp'),
        Index('idx_activity_type', 'activity_type'),
        Index('idx_endpoint', 'endpoint'),
    )


class UserUsageStats(Base):
    """Aggregate usage statistics per user (updated in real-time)."""
    
    __tablename__ = "user_usage_stats"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    # Lead management stats
    total_leads_created = Column(Integer, default=0)
    total_leads_updated = Column(Integer, default=0)
    total_leads_deleted = Column(Integer, default=0)
    total_leads_exported = Column(Integer, default=0)
    
    # Scraping stats
    total_scraping_jobs = Column(Integer, default=0)
    scraping_jobs_completed = Column(Integer, default=0)
    scraping_jobs_failed = Column(Integer, default=0)
    total_leads_scraped = Column(Integer, default=0)
    
    # Enrichment stats
    total_enrichment_jobs = Column(Integer, default=0)
    enrichment_jobs_completed = Column(Integer, default=0)
    enrichment_jobs_failed = Column(Integer, default=0)
    total_emails_enriched = Column(Integer, default=0)
    
    # API usage stats
    total_api_calls = Column(Integer, default=0)
    failed_api_calls = Column(Integer, default=0)
    avg_response_time_ms = Column(Float, default=0.0)
    
    # Session stats
    total_logins = Column(Integer, default=0)
    failed_login_attempts = Column(Integer, default=0)
    last_login_at = Column(DateTime)
    last_activity_at = Column(DateTime)
    total_session_time_minutes = Column(Float, default=0.0)
    
    # Feature usage
    google_sheets_exports = Column(Integer, default=0)
    pdf_reports_generated = Column(Integer, default=0)
    csv_exports = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="usage_stats")


class RealtimeMetrics(Base):
    """Real-time system metrics (aggregated by time window)."""
    
    __tablename__ = "realtime_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Time window
    timestamp = Column(DateTime, nullable=False, index=True)
    window_minutes = Column(Integer, default=5)  # 5-minute windows
    
    # User metrics
    active_users = Column(Integer, default=0)
    total_logins = Column(Integer, default=0)
    total_logouts = Column(Integer, default=0)
    
    # API metrics
    total_requests = Column(Integer, default=0)
    successful_requests = Column(Integer, default=0)
    failed_requests = Column(Integer, default=0)
    avg_response_time_ms = Column(Float, default=0.0)
    
    # Lead metrics
    leads_created = Column(Integer, default=0)
    leads_updated = Column(Integer, default=0)
    leads_deleted = Column(Integer, default=0)
    
    # Job metrics
    scraping_jobs_started = Column(Integer, default=0)
    scraping_jobs_completed = Column(Integer, default=0)
    enrichment_jobs_started = Column(Integer, default=0)
    enrichment_jobs_completed = Column(Integer, default=0)
    
    # Performance metrics
    peak_concurrent_users = Column(Integer, default=0)
    peak_requests_per_minute = Column(Integer, default=0)
    
    # Error tracking
    total_errors = Column(Integer, default=0)
    error_rate_percent = Column(Float, default=0.0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_metrics_timestamp', 'timestamp'),
    )


class FeatureUsage(Base):
    """Track feature usage per user."""
    
    __tablename__ = "feature_usage"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Feature identifier
    feature_name = Column(String(100), nullable=False)  # e.g., "lead_export", "scraping", "enrichment"
    feature_category = Column(String(50))  # e.g., "export", "scraping", "enrichment"
    
    # Usage tracking
    usage_count = Column(Integer, default=0)
    last_used_at = Column(DateTime)
    first_used_at = Column(DateTime, default=datetime.utcnow)
    
    # Performance
    avg_execution_time_ms = Column(Float)
    success_rate_percent = Column(Float)
    
    # Feature-specific data
    feature_metadata = Column(JSON)  # Additional feature-specific data (renamed from 'metadata')
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="feature_usage")
    
    __table_args__ = (
        Index('idx_user_feature', 'user_id', 'feature_name'),
    )


class ApiQuota(Base):
    """Track API quota usage per user."""
    
    __tablename__ = "api_quotas"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    # Quota limits (monthly)
    leads_quota = Column(Integer, default=10000)
    scraping_quota = Column(Integer, default=5000)
    enrichment_quota = Column(Integer, default=1000)
    export_quota = Column(Integer, default=500)
    api_calls_quota = Column(Integer, default=100000)
    
    # Current usage (resets monthly)
    leads_used = Column(Integer, default=0)
    scraping_used = Column(Integer, default=0)
    enrichment_used = Column(Integer, default=0)
    export_used = Column(Integer, default=0)
    api_calls_used = Column(Integer, default=0)
    
    # Quota period
    quota_reset_date = Column(DateTime, nullable=False)
    last_reset_date = Column(DateTime, default=datetime.utcnow)
    
    # Status
    is_quota_exceeded = Column(Boolean, default=False)
    quota_exceeded_at = Column(DateTime)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="api_quota")
    
    @property
    def leads_remaining(self) -> int:
        return max(0, self.leads_quota - self.leads_used)
    
    @property
    def scraping_remaining(self) -> int:
        return max(0, self.scraping_quota - self.scraping_used)
    
    @property
    def enrichment_remaining(self) -> int:
        return max(0, self.enrichment_quota - self.enrichment_used)
    
    @property
    def quota_usage_percent(self) -> float:
        total_quota = (
            self.leads_quota + self.scraping_quota + 
            self.enrichment_quota + self.export_quota
        )
        total_used = (
            self.leads_used + self.scraping_used + 
            self.enrichment_used + self.export_used
        )
        return (total_used / total_quota * 100) if total_quota > 0 else 0.0
