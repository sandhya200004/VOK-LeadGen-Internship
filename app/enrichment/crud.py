"""
Email Enrichment CRUD Operations

Database operations for email enrichment tracking and management.
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from app import models, schemas
from datetime import datetime


def create_enrichment_job(
    db: Session,
    job_data: schemas.EnrichmentJobCreate,
    user_id: int
) -> models.EnrichmentJob:
    """
    Create a new email enrichment job.
    
    Args:
        db: Database session
        job_data: Job creation data
        user_id: User ID creating the job
        
    Returns:
        Created EnrichmentJob instance
    """
    db_job = models.EnrichmentJob(
        lead_ids=job_data.lead_ids,
        provider=job_data.provider,
        force_refresh=job_data.force_refresh,
        status=models.JobStatus.PENDING,
        user_id=user_id
    )
    
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    
    return db_job


def get_enrichment_job(db: Session, job_id: int) -> Optional[models.EnrichmentJob]:
    """Get enrichment job by ID."""
    return db.query(models.EnrichmentJob).filter(
        models.EnrichmentJob.id == job_id
    ).first()


def get_user_enrichment_jobs(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    status: Optional[models.JobStatus] = None
) -> List[models.EnrichmentJob]:
    """Get enrichment jobs for a user."""
    query = db.query(models.EnrichmentJob).filter(
        models.EnrichmentJob.user_id == user_id
    )
    
    if status:
        query = query.filter(models.EnrichmentJob.status == status)
    
    return query.order_by(
        models.EnrichmentJob.created_at.desc()
    ).offset(skip).limit(limit).all()


def update_job_status(
    db: Session,
    job_id: int,
    status: models.JobStatus,
    results_count: Optional[int] = None,
    error_message: Optional[str] = None
) -> models.EnrichmentJob:
    """Update enrichment job status."""
    job = get_enrichment_job(db, job_id)
    
    if not job:
        raise ValueError(f"Enrichment job {job_id} not found")
    
    job.status = status
    
    if results_count is not None:
        job.results_count = results_count
    
    if error_message:
        job.error_message = error_message
    
    if status == models.JobStatus.RUNNING and not job.started_at:
        job.started_at = datetime.utcnow()
    
    if status in [models.JobStatus.COMPLETED, models.JobStatus.FAILED, models.JobStatus.CANCELLED]:
        job.completed_at = datetime.utcnow()
    
    job.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(job)
    
    return job


def cancel_enrichment_job(db: Session, job_id: int, user_id: int) -> models.EnrichmentJob:
    """Cancel an enrichment job."""
    job = get_enrichment_job(db, job_id)
    
    if not job:
        raise ValueError(f"Enrichment job {job_id} not found")
    
    if job.user_id != user_id:
        raise ValueError("Not authorized to cancel this job")
    
    if job.status in [models.JobStatus.COMPLETED, models.JobStatus.FAILED, models.JobStatus.CANCELLED]:
        raise ValueError(f"Cannot cancel job with status: {job.status.value}")
    
    return update_job_status(db, job_id, models.JobStatus.CANCELLED)


def get_enrichment_stats(db: Session, user_id: int) -> dict:
    """Get enrichment statistics for a user."""
    from datetime import datetime, timedelta
    
    # Total enrichment jobs
    total_jobs = db.query(models.EnrichmentJob).filter(
        models.EnrichmentJob.user_id == user_id
    ).count()
    
    # Completed jobs
    completed_jobs = db.query(models.EnrichmentJob).filter(
        models.EnrichmentJob.user_id == user_id,
        models.EnrichmentJob.status == models.JobStatus.COMPLETED
    ).count()
    
    # Total leads in system (not filtered by user since leads are global)
    total_leads = db.query(models.Lead).count()
    
    # Total emails enriched 
    total_enriched = db.query(models.Lead).filter(
        models.Lead.email_found.isnot(None),
        models.Lead.email_found != ''
    ).count()
    
    # Confidence levels
    high_confidence = db.query(models.Lead).filter(
        models.Lead.email_confidence == models.EmailConfidence.HIGH
    ).count()
    
    medium_confidence = db.query(models.Lead).filter(
        models.Lead.email_confidence == models.EmailConfidence.MEDIUM
    ).count()
    
    low_confidence = db.query(models.Lead).filter(
        models.Lead.email_confidence == models.EmailConfidence.LOW
    ).count()
    
    # Calculate success rate
    success_rate = 0.0
    if total_leads > 0:
        success_rate = (total_enriched / total_leads) * 100
    
    # Average emails per job
    emails_per_job = 0.0
    if completed_jobs > 0:
        emails_per_job = total_enriched / completed_jobs
    
    # Last job info
    last_job = db.query(models.EnrichmentJob).filter(
        models.EnrichmentJob.status == models.JobStatus.COMPLETED
    ).order_by(models.EnrichmentJob.created_at.desc()).first()
    
    last_job_date = None
    last_enriched_count = 0
    if last_job:
        last_job_date = last_job.created_at.isoformat() if last_job.created_at else None
        # Count emails enriched in last job (approximation - count emails modified recently)
        recent_leads = db.query(models.Lead).filter(
            models.Lead.email_found.isnot(None),
            models.Lead.updated_at >= last_job.created_at
        ).count()
        last_enriched_count = recent_leads
    
    return {
        "total_jobs": total_jobs,
        "completed_jobs": completed_jobs,
        "total_leads": total_leads,
        "total_enriched": total_enriched,
        "high_confidence": high_confidence,
        "medium_confidence": medium_confidence,
        "low_confidence": low_confidence,
        "success_rate": round(success_rate, 2),
        "emails_per_job": round(emails_per_job, 2),
        "last_job_date": last_job_date,
        "last_enriched_count": last_enriched_count
    }
