"""
SQLAlchemy database models for VOK LeadGen.

Defines all database tables: leads, users, email_logs, scraping_jobs.
"""

from datetime import datetime
from typing import List, Optional
from sqlalchemy import (
    Column, Integer, String, Text, Boolean, 
    DateTime, ForeignKey, Enum as SQLEnum, ARRAY
)
from sqlalchemy.orm import declarative_base, relationship
import enum

Base = declarative_base()


class OutreachStatus(str, enum.Enum):
    """Enum for lead outreach status."""
    NOT_CONTACTED = "Not contacted"
    CONTACTED = "Contacted"
    RESPONDED = "Responded"
    CONVERTED = "Converted"
    UNQUALIFIED = "Unqualified"


class EmailConfidence(str, enum.Enum):
    """Enum for email confidence level."""
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class LeadSource(str, enum.Enum):
    """Enum for lead source."""
    LINKEDIN = "LinkedIn"
    GOOGLE_MAPS = "Google Maps"
    INSTAGRAM = "Instagram"
    MANUAL = "Manual"


class UserRole(str, enum.Enum):
    """Enum for user roles."""
    ADMIN = "Admin"
    MANAGER = "Manager"
    OPERATOR = "Operator"


class JobStatus(str, enum.Enum):
    """Enum for scraping job status."""
    PENDING = "Pending"
    RUNNING = "Running"
    COMPLETED = "Completed"
    FAILED = "Failed"
    CANCELLED = "Cancelled"


class EmailProvider(str, enum.Enum):
    """Enum for email enrichment providers."""
    HUNTER_IO = "Hunter.io"
    SNOV_IO = "Snov.io"


class Lead(Base):
    """Lead model representing potential clients with CRM features."""
    
    __tablename__ = "leads"
    
    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(255), index=True)
    website = Column(String(500))
    linkedin_url = Column(String(500))
    contact_name = Column(String(255))
    contact_title = Column(String(255))
    location_city = Column(String(100))
    location_area = Column(String(100))
    phone_public = Column(String(50))
    email_found = Column(String(255), index=True)
    email_confidence = Column(SQLEnum(EmailConfidence), nullable=True)
    source = Column(SQLEnum(LeadSource), index=True, default=LeadSource.MANUAL)
    source_url = Column(String(500))
    scrape_timestamp = Column(DateTime, default=datetime.utcnow)
    outreach_status = Column(
        SQLEnum(OutreachStatus), 
        default=OutreachStatus.NOT_CONTACTED,
        index=True
    )
    tags = Column(ARRAY(String), default=[])
    notes = Column(Text)
    
    # CRM Enhancement Fields
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)  # Track who created the lead
    lead_score = Column(Integer, default=0)  # 0-100 score
    deal_value = Column(Integer, nullable=True)  # Potential deal value
    last_contact_date = Column(DateTime, nullable=True, index=True)
    next_followup_date = Column(DateTime, nullable=True, index=True)
    enrichment_attempts = Column(Integer, default=0)
    last_enriched_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    email_logs = relationship("EmailLog", back_populates="lead", cascade="all, delete-orphan")
    assigned_user = relationship("User", foreign_keys=[assigned_to])
    creator = relationship("User", foreign_keys=[created_by])
    
    def __repr__(self):
        return f"<Lead(id={self.id}, company={self.company_name}, status={self.outreach_status})>"


class User(Base):
    """User model for authentication and authorization."""
    
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)  # Hashed password
    role = Column(SQLEnum(UserRole), default=UserRole.OPERATOR)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    scraping_jobs = relationship("ScrapingJob", back_populates="user")
    enrichment_jobs = relationship("EnrichmentJob", back_populates="user")
    activities = relationship("UserActivity", back_populates="user", cascade="all, delete-orphan")
    usage_stats = relationship("UserUsageStats", back_populates="user", uselist=False, cascade="all, delete-orphan")
    feature_usage = relationship("FeatureUsage", back_populates="user", cascade="all, delete-orphan")
    api_quota = relationship("ApiQuota", back_populates="user", uselist=False, cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, role={self.role})>"


class EmailLog(Base):
    """Email log model for tracking outreach campaigns."""
    
    __tablename__ = "email_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"), index=True)
    campaign_name = Column(String(255), index=True)
    email_subject = Column(String(500))
    email_body = Column(Text)
    email_sent = Column(Boolean, default=False)
    sent_timestamp = Column(DateTime, nullable=True)
    opened = Column(Boolean, default=False)
    opened_timestamp = Column(DateTime, nullable=True)
    clicked = Column(Boolean, default=False)
    clicked_timestamp = Column(DateTime, nullable=True)
    reply_received = Column(Boolean, default=False)
    reply_timestamp = Column(DateTime, nullable=True)
    bounce = Column(Boolean, default=False)
    unsubscribe = Column(Boolean, default=False)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    lead = relationship("Lead", back_populates="email_logs")
    
    def __repr__(self):
        return f"<EmailLog(id={self.id}, lead_id={self.lead_id}, campaign={self.campaign_name})>"


class ScrapingJob(Base):
    """Scraping job model for tracking scraping tasks."""
    
    __tablename__ = "scraping_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    source = Column(SQLEnum(LeadSource), nullable=False, index=True)
    query = Column(String(500), nullable=False)
    max_results = Column(Integer, default=50)
    status = Column(SQLEnum(JobStatus), default=JobStatus.PENDING, index=True)
    results_count = Column(Integer, default=0)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="scraping_jobs")


class EnrichmentJob(Base):
    """Email enrichment job model."""
    
    __tablename__ = "enrichment_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    lead_ids = Column(ARRAY(Integer), nullable=False)
    provider = Column(SQLEnum(EmailProvider), nullable=False, default=EmailProvider.HUNTER_IO)
    force_refresh = Column(Boolean, default=False)
    status = Column(SQLEnum(JobStatus), nullable=False, default=JobStatus.PENDING)
    results_count = Column(Integer, default=0)
    error_message = Column(Text)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="enrichment_jobs")
    
    def __repr__(self):
        return f"<ScrapingJob(id={self.id}, source={self.source.value}, status={self.status.value})>"


class FollowUpChannel(str, enum.Enum):
    """Enum for follow-up channels."""
    EMAIL = "Email"
    CALL = "Call"
    WHATSAPP = "WhatsApp"
    LINKEDIN_DM = "LinkedIn DM"


class FollowUpSchedule(Base):
    """Stores upcoming follow-ups for a lead."""

    __tablename__ = "follow_up_schedules"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), index=True, nullable=True)
    status = Column(String(50), index=True)  # e.g., CALL or NURTURE
    scheduled_at = Column(DateTime, index=True, nullable=False)
    channel = Column(SQLEnum(FollowUpChannel), nullable=False, index=True)
    template = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    lead = relationship("Lead")
    user = relationship("User")

    def __repr__(self):
        return f"<FollowUpSchedule(id={self.id}, lead_id={self.lead_id}, at={self.scheduled_at}, channel={self.channel})>"

# Ensure analytics models are imported so SQLAlchemy can resolve relationships
# that reference classes defined in app.models_analytics
from app import models_analytics  # noqa: F401
