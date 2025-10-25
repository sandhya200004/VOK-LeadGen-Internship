"""
Email Enrichment Pydantic Schemas

Request/response schemas for email enrichment operations.
"""

from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime
from app.models import JobStatus, EmailProvider


# ============================================================================
# Enrichment Job Schemas
# ============================================================================

class EnrichmentJobCreate(BaseModel):
    """Schema for creating email enrichment job."""
    lead_ids: List[int] = Field(..., min_length=1, description="List of lead IDs to enrich")
    provider: EmailProvider = Field(EmailProvider.HUNTER_IO, description="Email provider to use")
    force_refresh: bool = Field(False, description="Force re-enrichment even if email exists")


class EnrichmentJobResponse(BaseModel):
    """Schema for enrichment job response."""
    id: int
    lead_ids: List[int]
    provider: EmailProvider
    force_refresh: bool
    status: JobStatus
    results_count: Optional[int] = None
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    user_id: int
    
    class Config:
        from_attributes = True


class EnrichmentJobListResponse(BaseModel):
    """Schema for paginated enrichment job list."""
    total: int
    skip: int
    limit: int
    items: List[EnrichmentJobResponse]


# ============================================================================
# Email Enrichment Result Schemas
# ============================================================================

class EnrichmentResult(BaseModel):
    """Schema for individual enrichment result."""
    lead_id: int
    email: Optional[str] = None
    confidence: Optional[int] = None
    confidence_level: Optional[str] = None
    sources: Optional[int] = None
    enriched: bool = False
    skipped: bool = False
    reason: Optional[str] = None
    error: Optional[str] = None


class BulkEnrichmentResponse(BaseModel):
    """Schema for bulk enrichment response."""
    job_id: Optional[int] = None
    total_leads: int
    enriched: int
    skipped: int
    failed: int
    results: List[EnrichmentResult]


class QuickEnrichBulkRequest(BaseModel):
    """Request schema for quick bulk enrichment endpoint."""
    lead_ids: List[int] = Field(..., min_length=1, description="List of lead IDs to enrich")
    provider: Optional[str] = Field("hunter_io", description='Provider to use, e.g. "hunter_io" or "snov_io"')


# ============================================================================
# Email Verification Schemas
# ============================================================================

class EmailVerifyRequest(BaseModel):
    """Schema for email verification request."""
    email: str = Field(..., description="Email address to verify")


class EmailVerifyResponse(BaseModel):
    """Schema for email verification response."""
    email: str
    valid: bool
    status: str
    score: Optional[int] = None
    disposable: Optional[bool] = None
    webmail: Optional[bool] = None
    mx_records: Optional[bool] = None
    smtp_check: Optional[bool] = None


# ============================================================================
# Enrichment Stats Schemas
# ============================================================================

class EnrichmentStatsResponse(BaseModel):
    """Schema for enrichment statistics."""
    total_jobs: int
    completed_jobs: int
    total_leads: int
    total_enriched: int
    high_confidence: int
    medium_confidence: int
    low_confidence: int
    success_rate: float  # Percentage (0-100)
    emails_per_job: float  # Average
    last_job_date: Optional[str] = None
    last_enriched_count: int = 0  # From last job
