"""
Pydantic schemas for request/response validation.

Defines data models for API endpoints with validation rules.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, validator
from app.models import OutreachStatus, EmailConfidence, LeadSource, UserRole, JobStatus, EmailProvider
from app.models import FollowUpChannel


# ============================================================================
# Lead Schemas
# ============================================================================

class LeadBase(BaseModel):
    """Base lead schema with common fields."""
    company_name: Optional[str] = Field(None, max_length=255)
    website: Optional[str] = Field(None, max_length=500)
    linkedin_url: Optional[str] = Field(None, max_length=500)
    contact_name: Optional[str] = Field(None, max_length=255)
    contact_title: Optional[str] = Field(None, max_length=255)
    location_city: Optional[str] = Field(None, max_length=100)
    location_area: Optional[str] = Field(None, max_length=100)
    phone_public: Optional[str] = Field(None, max_length=50)
    email_found: Optional[EmailStr] = None
    email_confidence: Optional[EmailConfidence] = None
    source: Optional[LeadSource] = LeadSource.MANUAL
    source_url: Optional[str] = Field(None, max_length=500)
    outreach_status: Optional[OutreachStatus] = OutreachStatus.NOT_CONTACTED
    tags: Optional[List[str]] = []
    notes: Optional[str] = None


class LeadCreate(LeadBase):
    """Schema for creating a new lead."""
    company_name: str = Field(..., min_length=1, max_length=255)


class LeadUpdate(LeadBase):
    """Schema for updating a lead (all fields optional)."""
    pass


class LeadResponse(LeadBase):
    """Schema for lead response."""
    id: int
    scrape_timestamp: datetime
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class LeadListResponse(BaseModel):
    """Schema for paginated lead list response."""
    total: int
    skip: int
    limit: int
    items: List[LeadResponse]


# ============================================================================
# User Schemas
# ============================================================================

class UserBase(BaseModel):
    """Base user schema."""
    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    role: Optional[UserRole] = UserRole.OPERATOR


class UserCreate(UserBase):
    """Schema for user registration."""
    password: str = Field(..., min_length=8, max_length=100)


class UserUpdate(BaseModel):
    """Schema for updating user (all fields optional)."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """Schema for user response (without password)."""
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    """Schema for paginated user list response."""
    total: int
    skip: int
    limit: int
    items: List[UserResponse]


# ============================================================================
# Authentication Schemas
# ============================================================================

class LoginRequest(BaseModel):
    """Schema for login request."""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Schema for token response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Schema for token payload data."""
    user_id: Optional[int] = None
    email: Optional[str] = None


class PasswordChange(BaseModel):
    """Schema for password change request."""
    old_password: str
    new_password: str = Field(..., min_length=8, max_length=100)


# ============================================================================
# Email Log Schemas
# ============================================================================

class EmailLogBase(BaseModel):
    """Base email log schema."""
    campaign_name: Optional[str] = Field(None, max_length=255)
    email_subject: Optional[str] = Field(None, max_length=500)
    email_body: Optional[str] = None
    notes: Optional[str] = None


class EmailLogCreate(EmailLogBase):
    """Schema for creating email log."""
    lead_id: int
    campaign_name: str = Field(..., min_length=1)
    email_subject: str = Field(..., min_length=1)
    email_body: str = Field(..., min_length=1)


class EmailLogUpdate(BaseModel):
    """Schema for updating email log."""
    opened: Optional[bool] = None
    clicked: Optional[bool] = None
    reply_received: Optional[bool] = None
    bounce: Optional[bool] = None
    unsubscribe: Optional[bool] = None
    notes: Optional[str] = None


class EmailLogResponse(EmailLogBase):
    """Schema for email log response."""
    id: int
    lead_id: int
    email_sent: bool
    sent_timestamp: Optional[datetime]
    opened: bool
    opened_timestamp: Optional[datetime]
    clicked: bool
    clicked_timestamp: Optional[datetime]
    reply_received: bool
    reply_timestamp: Optional[datetime]
    bounce: bool
    unsubscribe: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# Scraping Job Schemas
# ============================================================================

class ScrapingJobBase(BaseModel):
    """Base scraping job schema."""
    source: LeadSource
    query: str = Field(..., min_length=1, max_length=500)
    max_results: int = Field(50, ge=1, le=500)


class ScrapingJobCreate(ScrapingJobBase):
    """Schema for creating scraping job."""
    user_id: int
    status: JobStatus = JobStatus.PENDING


class ScrapingJob(ScrapingJobBase):
    """Schema for scraping job response."""
    id: int
    user_id: int
    status: JobStatus
    results_count: int = 0
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ScraperStats(BaseModel):
    """Schema for scraper statistics."""
    total_jobs: int
    jobs_by_status: dict
    jobs_by_source: dict
    total_leads_scraped: int
    success_rate: float


# ============================================================================
# Campaign Schemas
# ============================================================================

class EmailCampaignCreate(BaseModel):
    """Schema for creating email campaign."""
    campaign_name: str = Field(..., min_length=1, max_length=255)
    subject: str = Field(..., min_length=1, max_length=500)
    body: str = Field(..., min_length=1)
    lead_ids: List[int] = Field(..., min_items=1)


class EmailCampaignResponse(BaseModel):
    """Schema for email campaign response."""
    campaign_name: str
    total_sent: int
    total_opened: int
    total_clicked: int
    total_replied: int
    open_rate: float
    click_rate: float
    reply_rate: float


# ============================================================================
# Analytics Schemas
# ============================================================================

class LeadStatsResponse(BaseModel):
    """Schema for lead statistics."""
    total_leads: int
    by_source: dict
    by_status: dict
    by_city: dict
    with_email: int
    without_email: int


class OverviewStatsResponse(BaseModel):
    """Schema for dashboard overview statistics."""
    total_leads: int
    total_emails_sent: int
    total_campaigns: int
    avg_open_rate: float
    avg_click_rate: float
    avg_reply_rate: float
    recent_leads: List[LeadResponse]


# ============================================================================
# Bulk Operations Schemas
# ============================================================================

class BulkUpdateRequest(BaseModel):
    """Schema for bulk update request."""
    lead_ids: List[int] = Field(..., min_items=1)
    updates: LeadUpdate


class BulkDeleteRequest(BaseModel):
    """Schema for bulk delete request."""
    lead_ids: List[int] = Field(..., min_items=1)


# ============================================================================
# Filter Schemas
# ============================================================================

class LeadFilter(BaseModel):
    """Schema for lead filtering."""
    search: Optional[str] = None
    city: Optional[str] = None
    source: Optional[LeadSource] = None
    status: Optional[OutreachStatus] = None
    email_confidence: Optional[EmailConfidence] = None
    has_email: Optional[bool] = None
    tags: Optional[List[str]] = None


# ============================================================================
# Follow-up Schemas
# ============================================================================

class ScheduleFollowUpsRequest(BaseModel):
    """Schema to schedule follow-ups for a lead."""
    status: str  # "CALL" or "NURTURE"
    insight_summary: Optional[str] = None
    observations: Optional[List[str]] = None
    start_time: Optional[datetime] = None


class FollowUpScheduleResponse(BaseModel):
    """Schema for follow-up schedule response."""
    id: int
    lead_id: int
    user_id: Optional[int]
    status: str
    scheduled_at: datetime
    channel: FollowUpChannel
    template: str
    created_at: datetime

    class Config:
        from_attributes = True
