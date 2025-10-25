"""
Email Enrichment API Router

FastAPI endpoints for email enrichment operations.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth import get_current_user
from app import models
from app.enrichment import schemas, crud
from app.enrichment.hunter_io import enrich_lead_email, bulk_enrich_emails
from app.enrichment.snov_io import enrich_lead_email_snov


router = APIRouter(prefix="/api/enrichment", tags=["Email Enrichment"])


@router.post("/jobs", response_model=schemas.EnrichmentJobResponse, status_code=status.HTTP_201_CREATED)
async def create_enrichment_job(
    job_data: schemas.EnrichmentJobCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Create a new email enrichment job.
    
    - **lead_ids**: List of lead IDs to enrich
    - **provider**: Email provider (Hunter.io or Snov.io)
    - **force_refresh**: Force re-enrichment even if email exists
    """
    try:
        # Validate that all leads exist
        leads = db.query(models.Lead).filter(
            models.Lead.id.in_(job_data.lead_ids)
        ).all()
        
        if len(leads) != len(job_data.lead_ids):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Some leads not found"
            )
        
        # Create job
        job = crud.create_enrichment_job(db, job_data, current_user.id)
        
        return job
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/jobs/{job_id}/run", response_model=schemas.BulkEnrichmentResponse)
async def run_enrichment_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Execute an enrichment job and enrich leads with emails.
    
    - **job_id**: Enrichment job ID to run
    """
    # Get job
    job = crud.get_enrichment_job(db, job_id)
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Enrichment job {job_id} not found"
        )
    
    if job.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to run this job"
        )
    
    if job.status != models.JobStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Job is already {job.status.value}"
        )
    
    try:
        # Update job status to running
        crud.update_job_status(db, job_id, models.JobStatus.RUNNING)
        
        # Run enrichment based on provider
        if job.provider == models.EmailProvider.HUNTER_IO:
            results = await bulk_enrich_emails(job.lead_ids, db, job.force_refresh)
        else:  # Snov.io
            results = []
            for lead_id in job.lead_ids:
                result = await enrich_lead_email_snov(lead_id, db, job.force_refresh)
                results.append(result)
        
        # Count results
        enriched_count = sum(1 for r in results if r.get("enriched"))
        skipped_count = sum(1 for r in results if r.get("skipped"))
        failed_count = sum(1 for r in results if r.get("error"))
        
        # Update job status
        crud.update_job_status(
            db,
            job_id,
            models.JobStatus.COMPLETED,
            results_count=enriched_count
        )
        
        return schemas.BulkEnrichmentResponse(
            job_id=job_id,
            total_leads=len(job.lead_ids),
            enriched=enriched_count,
            skipped=skipped_count,
            failed=failed_count,
            results=[schemas.EnrichmentResult(**r) for r in results]
        )
        
    except Exception as e:
        # Update job as failed
        crud.update_job_status(
            db,
            job_id,
            models.JobStatus.FAILED,
            error_message=str(e)
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Enrichment failed: {str(e)}"
        )


@router.get("/jobs", response_model=schemas.EnrichmentJobListResponse)
def get_enrichment_jobs(
    skip: int = 0,
    limit: int = 100,
    status: Optional[models.JobStatus] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Get enrichment jobs for the current user.
    
    - **skip**: Number of records to skip
    - **limit**: Maximum number of records to return
    - **status**: Filter by job status
    """
    jobs = crud.get_user_enrichment_jobs(db, current_user.id, skip, limit, status)
    
    total = db.query(models.EnrichmentJob).filter(
        models.EnrichmentJob.user_id == current_user.id
    ).count()
    
    return schemas.EnrichmentJobListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=jobs
    )


@router.get("/jobs/{job_id}", response_model=schemas.EnrichmentJobResponse)
def get_enrichment_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Get details of a specific enrichment job."""
    job = crud.get_enrichment_job(db, job_id)
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Enrichment job {job_id} not found"
        )
    
    if job.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this job"
        )
    
    return job


@router.delete("/jobs/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def cancel_enrichment_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Cancel an enrichment job."""
    try:
        crud.cancel_enrichment_job(db, job_id, current_user.id)
        return None
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/verify", response_model=schemas.EmailVerifyResponse)
async def verify_email(
    email_data: schemas.EmailVerifyRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Verify an email address using Hunter.io.
    
    - **email**: Email address to verify
    """
    from app.enrichment.hunter_io import HunterIOClient
    
    try:
        async with HunterIOClient() as hunter:
            result = await hunter.verify_email(email_data.email)
            
            return schemas.EmailVerifyResponse(
                email=result.get("email"),
                valid=result.get("result") == "deliverable",
                status=result.get("status"),
                score=result.get("score"),
                disposable=result.get("disposable"),
                webmail=result.get("webmail"),
                mx_records=result.get("mx_records"),
                smtp_check=result.get("smtp_check")
            )
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Verification failed: {str(e)}"
        )


@router.post("/quick-enrich/{lead_id}", response_model=schemas.EnrichmentResult)
async def quick_enrich_lead(
    lead_id: int,
    provider: str = "hunter_io",
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Quick enrich a single lead with email.
    
    - **lead_id**: Lead ID to enrich
    - **provider**: Email provider ("hunter_io" or "snov_io")
    """
    # Get lead
    lead = crud.get_lead(db, lead_id)
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Lead {lead_id} not found"
        )
    
    try:
        if provider == "hunter_io":
            result = await enrich_lead_email(lead_id, db, force=False)
        else:
            result = await enrich_lead_email_snov(lead_id, db, force=False)
        
        return schemas.EnrichmentResult(**result)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Enrichment failed: {str(e)}"
        )


@router.post("/quick-enrich-bulk", response_model=schemas.BulkEnrichmentResponse)
async def quick_enrich_bulk(
    request: schemas.QuickEnrichBulkRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Quick enrich multiple leads with emails.
    
    - **lead_ids**: List of lead IDs to enrich
    - **provider**: Email provider ("hunter_io" or "snov_io")
    """
    try:
        print(f"\n🔍 Quick Bulk Enrich Request")
        print(f"   Lead IDs: {request.lead_ids}")
        print(f"   Provider: {request.provider}")
        print(f"   User: {current_user.email}")
        
        results = []
        lead_ids = request.lead_ids
        provider = request.provider or "hunter_io"

        if provider == "hunter_io":
            print(f"📧 Using Hunter.io for {len(lead_ids)} leads")
            results = await bulk_enrich_emails(lead_ids, db, force=False)
        else:
            print(f"📧 Using Snov.io for {len(lead_ids)} leads")
            for lead_id in lead_ids:
                result = await enrich_lead_email_snov(lead_id, db, force=False)
                results.append(result)
        
        enriched_count = sum(1 for r in results if r.get("enriched"))
        skipped_count = sum(1 for r in results if r.get("skipped"))
        failed_count = sum(1 for r in results if r.get("error"))
        
        print(f"✅ Enrichment complete: {enriched_count} enriched, {skipped_count} skipped, {failed_count} failed")
        
        # Convert results to EnrichmentResult objects safely
        enrichment_results = []
        for r in results:
            try:
                enrichment_results.append(schemas.EnrichmentResult(**r))
            except Exception as e:
                print(f"   ⚠️ Failed to convert result: {r} -> {str(e)}")
                # Create minimal valid result
                enrichment_results.append(schemas.EnrichmentResult(
                    lead_id=r.get("lead_id", 0),
                    error=r.get("error") or str(e),
                    enriched=False,
                    skipped=False
                ))
        
        return schemas.BulkEnrichmentResponse(
            job_id=None,
            total_leads=len(lead_ids),
            enriched=enriched_count,
            skipped=skipped_count,
            failed=failed_count,
            results=enrichment_results
        )
        
    except Exception as e:
        print(f"❌ Enrichment error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Bulk enrichment failed: {str(e)}"
        )


@router.get("/stats", response_model=schemas.EnrichmentStatsResponse)
def get_enrichment_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Get email enrichment statistics for the current user."""
    stats = crud.get_enrichment_stats(db, current_user.id)
    
    return schemas.EnrichmentStatsResponse(**stats)
