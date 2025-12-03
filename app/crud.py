"""
CRUD (Create, Read, Update, Delete) operations for database models with CRM features.

Provides reusable database query functions for all models including date filtering.
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func
from datetime import datetime, date

from app import models, schemas
from app.auth import get_password_hash
from app.utils.helpers import generate_followup_sequence
from datetime import datetime


# ============================================================================
# Lead CRUD Operations
# ============================================================================

def get_lead(db: Session, lead_id: int) -> Optional[models.Lead]:
    """
    Get a single lead by ID.
    
    Args:
        db: Database session
        lead_id: Lead ID
        
    Returns:
        Lead object or None if not found
    """
    return db.query(models.Lead).filter(models.Lead.id == lead_id).first()


def get_leads(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    city: Optional[str] = None,
    source: Optional[models.LeadSource] = None,
    status: Optional[models.OutreachStatus] = None,
    has_email: Optional[bool] = None,
    confidence: Optional[models.EmailConfidence] = None,
    assigned_to: Optional[int] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    followup_pending: Optional[bool] = None,
    min_score: Optional[int] = None,
    current_user_id: Optional[int] = None  # NEW: Personalized dashboard filter
) -> List[models.Lead]:
    """
    Get leads with filtering and pagination including CRM filters.
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        search: Search term for company name or contact name
        city: Filter by city
        source: Filter by lead source
        status: Filter by outreach status
        has_email: Filter by email presence
        confidence: Filter by email confidence level
        assigned_to: Filter by assigned user ID
        date_from: Start date for created_at filter (ISO format string)
        date_to: End date for created_at filter (ISO format string)
        followup_pending: Filter leads with pending followups (next_followup_date is set and in the past)
        min_score: Minimum lead score
        current_user_id: Filter by user who created the lead (personalized dashboard)
        
    Returns:
        List of Lead objects
    """
    query = db.query(models.Lead)
    
    # PERSONALIZED DASHBOARD: Filter by current user
    if current_user_id is not None:
        query = query.filter(models.Lead.created_by == current_user_id)
    
    # Apply existing filters
    if search:
        search_filter = or_(
            models.Lead.company_name.ilike(f"%{search}%"),
            models.Lead.contact_name.ilike(f"%{search}%")
        )
        query = query.filter(search_filter)
    
    if city:
        query = query.filter(models.Lead.location_city.ilike(f"%{city}%"))
    
    if source:
        query = query.filter(models.Lead.source == source)
    
    if status:
        query = query.filter(models.Lead.outreach_status == status)
    
    if has_email is not None:
        if has_email:
            query = query.filter(models.Lead.email_found.isnot(None))
        else:
            query = query.filter(models.Lead.email_found.is_(None))
    
    if confidence:
        query = query.filter(models.Lead.email_confidence == confidence)
    
    # CRM Filters
    if assigned_to is not None:
        query = query.filter(models.Lead.assigned_to == assigned_to)
    
    if date_from:
        try:
            start_date = datetime.fromisoformat(date_from.replace('Z', '+00:00'))
            query = query.filter(models.Lead.created_at >= start_date)
        except (ValueError, AttributeError) as e:
            pass  # Invalid date format, skip filter
    
    if date_to:
        try:
            end_date = datetime.fromisoformat(date_to.replace('Z', '+00:00'))
            # Include the entire end date
            if end_date.hour == 0 and end_date.minute == 0:
                from datetime import timedelta
                end_date = end_date + timedelta(days=1)
            query = query.filter(models.Lead.created_at < end_date)
        except (ValueError, AttributeError) as e:
            pass  # Invalid date format, skip filter
    
    if followup_pending:
        now = datetime.utcnow()
        query = query.filter(
            and_(
                models.Lead.next_followup_date.isnot(None),
                models.Lead.next_followup_date <= now
            )
        )
    
    if min_score is not None:
        query = query.filter(models.Lead.lead_score >= min_score)
    
    # Order by most recent first
    query = query.order_by(models.Lead.created_at.desc())
    
    return query.offset(skip).limit(limit).all()


def get_leads_count(
    db: Session,
    search: Optional[str] = None,
    city: Optional[str] = None,
    source: Optional[models.LeadSource] = None,
    status: Optional[models.OutreachStatus] = None,
    has_email: Optional[bool] = None,
    confidence: Optional[models.EmailConfidence] = None,
    assigned_to: Optional[int] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    followup_pending: Optional[bool] = None,
    min_score: Optional[int] = None
) -> int:
    """
    Get total count of leads matching filters including CRM filters.
    
    Args:
        db: Database session
        search: Search term
        city: Filter by city
        source: Filter by source
        status: Filter by status
        has_email: Filter by email presence
        confidence: Filter by email confidence
        assigned_to: Filter by assigned user
        date_from: Start date filter
        date_to: End date filter
        followup_pending: Pending followups filter
        min_score: Minimum score filter
        
    Returns:
        Total count of matching leads
    """
    query = db.query(func.count(models.Lead.id))
    
    # Apply same filters as get_leads
    if search:
        search_filter = or_(
            models.Lead.company_name.ilike(f"%{search}%"),
            models.Lead.contact_name.ilike(f"%{search}%")
        )
        query = query.filter(search_filter)
    
    if city:
        query = query.filter(models.Lead.location_city.ilike(f"%{city}%"))
    
    if source:
        query = query.filter(models.Lead.source == source)
    
    if status:
        query = query.filter(models.Lead.outreach_status == status)
    
    if has_email is not None:
        if has_email:
            query = query.filter(models.Lead.email_found.isnot(None))
        else:
            query = query.filter(models.Lead.email_found.is_(None))
    
    if confidence:
        query = query.filter(models.Lead.email_confidence == confidence)
    
    # CRM Filters
    if assigned_to is not None:
        query = query.filter(models.Lead.assigned_to == assigned_to)
    
    if date_from:
        try:
            start_date = datetime.fromisoformat(date_from.replace('Z', '+00:00'))
            query = query.filter(models.Lead.created_at >= start_date)
        except (ValueError, AttributeError):
            pass
    
    if date_to:
        try:
            end_date = datetime.fromisoformat(date_to.replace('Z', '+00:00'))
            if end_date.hour == 0 and end_date.minute == 0:
                from datetime import timedelta
                end_date = end_date + timedelta(days=1)
            query = query.filter(models.Lead.created_at < end_date)
        except (ValueError, AttributeError):
            pass
    
    if followup_pending:
        now = datetime.utcnow()
        query = query.filter(
            and_(
                models.Lead.next_followup_date.isnot(None),
                models.Lead.next_followup_date <= now
            )
        )
    
    if min_score is not None:
        query = query.filter(models.Lead.lead_score >= min_score)
    
    return query.scalar() or 0


def create_lead(db: Session, lead: schemas.LeadCreate) -> models.Lead:
    """
    Create a new lead.
    
    Args:
        db: Database session
        lead: Lead creation schema
        
    Returns:
        Created Lead object
    """
    db_lead = models.Lead(**lead.model_dump())
    db.add(db_lead)
    db.commit()
    db.refresh(db_lead)
    return db_lead


def update_lead(
    db: Session,
    lead_id: int,
    lead_update: schemas.LeadUpdate
) -> Optional[models.Lead]:
    """
    Update a lead.
    
    Args:
        db: Database session
        lead_id: Lead ID to update
        lead_update: Lead update schema
        
    Returns:
        Updated Lead object or None if not found
    """
    db_lead = get_lead(db, lead_id)
    
    if not db_lead:
        return None
    
    update_data = lead_update.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(db_lead, field, value)
    
    db_lead.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_lead)
    return db_lead


def delete_lead(db: Session, lead_id: int) -> bool:
    """
    Delete a lead.
    
    Args:
        db: Database session
        lead_id: Lead ID to delete
        
    Returns:
        True if deleted, False if not found
    """
    db_lead = get_lead(db, lead_id)
    
    if not db_lead:
        return False
    
    db.delete(db_lead)
    db.commit()
    return True


def bulk_update_leads(
    db: Session,
    lead_ids: List[int],
    updates: schemas.LeadUpdate
) -> int:
    """
    Bulk update multiple leads.
    
    Args:
        db: Database session
        lead_ids: List of lead IDs to update
        updates: Update schema
        
    Returns:
        Number of leads updated
    """
    update_data = updates.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.utcnow()
    
    result = db.query(models.Lead).filter(
        models.Lead.id.in_(lead_ids)
    ).update(update_data, synchronize_session=False)
    
    db.commit()
    return result


# ============================================================================
# User CRUD Operations
# ============================================================================

def get_user(db: Session, user_id: int) -> Optional[models.User]:
    """
    Get a single user by ID.
    
    Args:
        db: Database session
        user_id: User ID
        
    Returns:
        User object or None
    """
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    """
    Get user by email address.
    
    Args:
        db: Database session
        email: User email
        
    Returns:
        User object or None
    """
    return db.query(models.User).filter(models.User.email == email).first()


def get_users(
    db: Session,
    skip: int = 0,
    limit: int = 100
) -> List[models.User]:
    """
    Get all users with pagination.
    
    Args:
        db: Database session
        skip: Number to skip
        limit: Maximum to return
        
    Returns:
        List of User objects
    """
    return db.query(models.User).offset(skip).limit(limit).all()


def get_users_count(db: Session) -> int:
    """
    Get total count of users.
    
    Args:
        db: Database session
        
    Returns:
        Total user count
    """
    return db.query(func.count(models.User.id)).scalar()


def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    """
    Create a new user with hashed password.
    
    Args:
        db: Database session
        user: User creation schema
        
    Returns:
        Created User object
    """
    hashed_password = get_password_hash(user.password)
    
    db_user = models.User(
        name=user.name,
        email=user.email,
        password=hashed_password,
        role=user.role
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user(
    db: Session,
    user_id: int,
    user_update: schemas.UserUpdate
) -> Optional[models.User]:
    """
    Update a user.
    
    Args:
        db: Database session
        user_id: User ID
        user_update: User update schema
        
    Returns:
        Updated User object or None
    """
    db_user = get_user(db, user_id)
    
    if not db_user:
        return None
    
    update_data = user_update.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(db_user, field, value)
    
    db_user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_user)
    return db_user


def delete_user(db: Session, user_id: int) -> bool:
    """
    Delete a user.
    
    Args:
        db: Database session
        user_id: User ID
        
    Returns:
        True if deleted, False if not found
    """
    db_user = get_user(db, user_id)
    
    if not db_user:
        return False
    
    db.delete(db_user)
    db.commit()
    return True


# ============================================================================
# Email Log CRUD Operations
# ============================================================================

def create_email_log(
    db: Session,
    email_log: schemas.EmailLogCreate
) -> models.EmailLog:
    """
    Create a new email log entry.
    
    Args:
        db: Database session
        email_log: Email log creation schema
        
    Returns:
        Created EmailLog object
    """
    db_log = models.EmailLog(**email_log.model_dump())
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log


def get_email_logs_by_lead(
    db: Session,
    lead_id: int
) -> List[models.EmailLog]:
    """
    Get all email logs for a specific lead.
    
    Args:
        db: Database session
        lead_id: Lead ID
        
    Returns:
        List of EmailLog objects
    """
    return db.query(models.EmailLog).filter(
        models.EmailLog.lead_id == lead_id
    ).order_by(models.EmailLog.created_at.desc()).all()


def get_email_logs_by_campaign(
    db: Session,
    campaign_name: str
) -> List[models.EmailLog]:
    """
    Get all email logs for a campaign.
    
    Args:
        db: Database session
        campaign_name: Campaign name
        
    Returns:
        List of EmailLog objects
    """
    return db.query(models.EmailLog).filter(
        models.EmailLog.campaign_name == campaign_name
    ).all()


# ============================================================================
# Scraping Job CRUD Operations
# ============================================================================

def create_scraping_job(
    db: Session,
    job: schemas.ScrapingJobCreate
) -> models.ScrapingJob:
    """
    Create a new scraping job.
    
    Args:
        db: Database session
        job: Scraping job creation schema
        
    Returns:
        Created ScrapingJob object
    """
    db_job = models.ScrapingJob(
        source=job.source,
        query=job.query,
        max_results=job.max_results,
        user_id=job.user_id,
        status=job.status
    )
    
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job


def get_scraping_job(db: Session, job_id: int) -> Optional[models.ScrapingJob]:
    """
    Get a scraping job by ID.
    
    Args:
        db: Database session
        job_id: Job ID
        
    Returns:
        ScrapingJob object or None
    """
    return db.query(models.ScrapingJob).filter(
        models.ScrapingJob.id == job_id
    ).first()


def get_scraping_jobs(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    source: Optional[models.LeadSource] = None,
    status: Optional[models.JobStatus] = None,
    user_id: Optional[int] = None
) -> List[models.ScrapingJob]:
    """
    Get all scraping jobs with pagination and filtering.
    
    Args:
        db: Database session
        skip: Number to skip
        limit: Maximum to return
        source: Filter by source
        status: Filter by status
        user_id: Filter by user ID
        
    Returns:
        List of ScrapingJob objects
    """
    query = db.query(models.ScrapingJob)
    
    if source:
        query = query.filter(models.ScrapingJob.source == source)
    
    if status:
        query = query.filter(models.ScrapingJob.status == status)
    
    if user_id:
        query = query.filter(models.ScrapingJob.user_id == user_id)
    
    return query.order_by(
        models.ScrapingJob.created_at.desc()
    ).offset(skip).limit(limit).all()


def get_scraping_jobs_count(
    db: Session,
    source: Optional[models.LeadSource] = None,
    status: Optional[models.JobStatus] = None,
    user_id: Optional[int] = None
) -> int:
    """
    Get total count of scraping jobs with filtering.
    
    Args:
        db: Database session
        source: Filter by source
        status: Filter by status
        user_id: Filter by user ID
        
    Returns:
        Total count
    """
    query = db.query(models.ScrapingJob)
    
    if source:
        query = query.filter(models.ScrapingJob.source == source)
    
    if status:
        query = query.filter(models.ScrapingJob.status == status)
    
    if user_id:
        query = query.filter(models.ScrapingJob.user_id == user_id)
    
    return query.count()


def update_scraping_job(
    db: Session,
    job_id: int,
    update_data: dict
) -> Optional[models.ScrapingJob]:
    """
    Update scraping job with arbitrary fields.
    
    Args:
        db: Database session
        job_id: Job ID
        update_data: Dictionary of fields to update
        
    Returns:
        Updated ScrapingJob object or None
    """
    db_job = get_scraping_job(db, job_id)
    
    if not db_job:
        return None
    
    for key, value in update_data.items():
        setattr(db_job, key, value)
    
    db.commit()
    db.refresh(db_job)
    return db_job


def get_scraping_stats(
    db: Session,
    user_id: Optional[int] = None
) -> dict:
    """
    Get scraping statistics.
    
    Args:
        db: Database session
        user_id: Optional user ID to filter stats
        
    Returns:
        Dictionary with statistics
    """
    query = db.query(models.ScrapingJob)
    
    if user_id:
        query = query.filter(models.ScrapingJob.user_id == user_id)
    
    # Total jobs
    total_jobs = query.count()
    
    # Jobs by status
    jobs_by_status = {}
    for status in models.JobStatus:
        count = query.filter(models.ScrapingJob.status == status).count()
        jobs_by_status[status.value] = count
    
    # Jobs by source
    jobs_by_source = {}
    for source in models.LeadSource:
        count = query.filter(models.ScrapingJob.source == source).count()
        if count > 0:
            jobs_by_source[source.value] = count
    
    # Total leads scraped
    total_leads = db.query(func.sum(models.ScrapingJob.results_count)).filter(
        models.ScrapingJob.user_id == user_id if user_id else True
    ).scalar() or 0
    
    # Success rate
    completed = query.filter(models.ScrapingJob.status == models.JobStatus.COMPLETED).count()
    failed = query.filter(models.ScrapingJob.status == models.JobStatus.FAILED).count()
    success_rate = (completed / (completed + failed) * 100) if (completed + failed) > 0 else 0
    
    return {
        "total_jobs": total_jobs,
        "jobs_by_status": jobs_by_status,
        "jobs_by_source": jobs_by_source,
        "total_leads_scraped": int(total_leads),
        "success_rate": round(success_rate, 2)
    }


# ============================================================================
# Follow-up Scheduling
# ============================================================================

def create_followups_for_lead(
    db: Session,
    lead_id: int,
    user_id: Optional[int],
    status: str,
    insight_summary: Optional[str],
    observations: Optional[list] = None,
    start_time: Optional[datetime] = None
) -> int:
    """Generate and store upcoming follow-ups for a lead.

    Args:
        db: DB session
        lead_id: Lead ID
        user_id: User scheduling the follow-ups
        status: "CALL" or "NURTURE"
        insight_summary: processed insight text (first insight used)
        observations: rotating list of observations
        start_time: base datetime for Day 1

    Returns:
        Number of follow-ups created
    """
    insights = []
    if insight_summary:
        insights = [insight_summary]
    obs = observations or [
        "Noticed site speed could impact conversions",
        "Social proof seems light vs competitors",
        "Ads messaging mismatches landing page headline",
        "Lead capture form has friction points"
    ]

    seq = generate_followup_sequence(status=status, start_time=start_time, insights=insights, observations=obs)

    created = 0
    for item in seq:
        fu = models.FollowUpSchedule(
            lead_id=lead_id,
            user_id=user_id,
            status=status.upper(),
            scheduled_at=item["scheduled_at"],
            channel=models.FollowUpChannel(item["channel"]),
            template=item["template"],
        )
        db.add(fu)
        created += 1

    # update next_followup_date on lead for convenience
    lead = get_lead(db, lead_id)
    if lead and seq:
        lead.next_followup_date = seq[0]["scheduled_at"]
        db.add(lead)

    db.commit()
    return created
