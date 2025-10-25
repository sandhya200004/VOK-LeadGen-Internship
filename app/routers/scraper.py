"""
API router for scraping operations.

Provides endpoints to:
- Start scraping jobs
- Check job status
- Get job results
- Cancel running jobs
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app import crud, schemas, models
from app.auth import get_current_user
from app.scraper import LinkedInScraper, InstagramScraper
from app.scraper.google_maps.scraper_simple import GoogleMapsScraperSimple


router = APIRouter(prefix="/api/scraper", tags=["Scraper"])


async def run_scraper_job(
    job_id: int,
    source: models.LeadSource,
    query: str,
    max_results: int,
    db: Session
):
    """
    Background task to run scraper job.
    
    Args:
        job_id: Scraping job ID
        source: Lead source (LinkedIn, Google Maps, Instagram)
        query: Search query
        max_results: Maximum results to scrape
        db: Database session
    """
    try:
        print(f"\n{'='*80}")
        print(f"🚀 BACKGROUND TASK STARTED")
        print(f"Job ID: {job_id}")
        print(f"Source: {source}")
        print(f"Query: {query}")
        print(f"Max Results: {max_results}")
        print(f"{'='*80}\n")
        
        # Select appropriate scraper
        if source == models.LeadSource.LINKEDIN:
            scraper_class = LinkedInScraper
        elif source == models.LeadSource.GOOGLE_MAPS:
            scraper_class = GoogleMapsScraperSimple  # Use simple version without Playwright
        elif source == models.LeadSource.INSTAGRAM:
            scraper_class = InstagramScraper
        else:
            raise ValueError(f"Unsupported source: {source}")
        
        print(f"🔧 Using scraper: {scraper_class.__name__}")
        
        # Run scraper
        async with scraper_class(db, job_id) as scraper:
            # For Google Maps, parse the query to extract location if present
            if source == models.LeadSource.GOOGLE_MAPS:
                # Query might be like "restaurants Pune" or just "restaurants"
                results = await scraper.scrape(query, max_results, location=None)
            else:
                results = await scraper.scrape(query, max_results)
        
        print(f"\n✅ BACKGROUND TASK COMPLETED - {len(results)} results\n")
            
    except Exception as e:
        print(f"\n❌ BACKGROUND TASK FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        print()
        
        # Update job as failed
        try:
            crud.update_scraping_job(db, job_id, {
                "status": models.JobStatus.FAILED,
                "error_message": str(e)
            })
            db.commit()
        except Exception as db_error:
            print(f"❌ Failed to update job status: {str(db_error)}")


@router.post("/jobs/", response_model=schemas.ScrapingJob, status_code=201)
async def create_scraping_job(
    source: models.LeadSource,
    query: str,
    max_results: int = Query(50, ge=1, le=500),
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Create a new scraping job.
    
    - **source**: Lead source to scrape (linkedin, google_maps, instagram)
    - **query**: Search query or profile URL
    - **max_results**: Maximum number of results to scrape (1-500)
    
    Returns the created job with status tracking information.
    """
    print(f"\n📝 CREATE JOB REQUEST:")
    print(f"   Source: {source}")
    print(f"   Query: {query}")
    print(f"   Max Results: {max_results}")
    print(f"   User: {current_user.email}\n")
    
    # Create job
    job_data = schemas.ScrapingJobCreate(
        source=source,
        query=query,
        max_results=max_results,
        user_id=current_user.id,
        status=models.JobStatus.PENDING
    )
    
    job = crud.create_scraping_job(db, job_data)
    print(f"✅ Job created with ID: {job.id}\n")
    
    # Start scraper in background
    if background_tasks:
        print(f"🔄 Adding background task for job {job.id}\n")
        background_tasks.add_task(
            run_scraper_job,
            job.id,
            source,
            query,
            max_results,
            db
        )
    else:
        print(f"⚠️ WARNING: BackgroundTasks is None!\n")
    
    return job


@router.get("/jobs/")
def list_scraping_jobs(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    source: Optional[models.LeadSource] = None,
    status: Optional[models.JobStatus] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    List scraping jobs with optional filtering.
    
    - **skip**: Number of records to skip
    - **limit**: Maximum number of records to return
    - **source**: Filter by lead source
    - **status**: Filter by job status
    """
    # Regular users see only their jobs, admins see all
    user_id = None if current_user.role == models.UserRole.ADMIN else current_user.id
    
    jobs = crud.get_scraping_jobs(
        db,
        skip=skip,
        limit=limit,
        source=source,
        status=status,
        user_id=user_id
    )
    
    # Get total count
    total = crud.get_scraping_jobs_count(db, source=source, status=status, user_id=user_id)
    
    # Return paginated response
    return {
        "items": jobs,
        "total": total,
        "skip": skip,
        "limit": limit
    }


@router.get("/jobs/{job_id}", response_model=schemas.ScrapingJob)
def get_scraping_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Get details of a specific scraping job.
    
    Returns job status, progress, and results count.
    """
    job = crud.get_scraping_job(db, job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Scraping job not found")
    
    # Check permissions
    if current_user.role != models.UserRole.ADMIN and job.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this job")
    
    return job


@router.delete("/jobs/{job_id}", status_code=204)
def cancel_scraping_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Cancel a pending or running scraping job.
    
    Note: Jobs in PENDING or IN_PROGRESS status can be cancelled.
    """
    job = crud.get_scraping_job(db, job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Scraping job not found")
    
    # Check permissions
    if current_user.role != models.UserRole.ADMIN and job.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to cancel this job")
    
    # Only cancel if not already completed/failed
    if job.status in [models.JobStatus.COMPLETED, models.JobStatus.FAILED]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot cancel job in {job.status.value} status"
        )
    
    # Update status to cancelled
    crud.update_scraping_job(db, job_id, {"status": models.JobStatus.CANCELLED})
    
    return None


@router.post("/jobs/{job_id}/retry", response_model=schemas.ScrapingJob)
async def retry_scraping_job(
    job_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Retry a failed scraping job.
    
    Creates a new job with the same parameters as the failed one.
    """
    job = crud.get_scraping_job(db, job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Scraping job not found")
    
    # Check permissions
    if current_user.role != models.UserRole.ADMIN and job.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to retry this job")
    
    # Create new job with same parameters
    new_job_data = schemas.ScrapingJobCreate(
        source=job.source,
        query=job.query,
        max_results=job.max_results,
        user_id=current_user.id,
        status=models.JobStatus.PENDING
    )
    
    new_job = crud.create_scraping_job(db, new_job_data)
    
    # Start scraper in background
    background_tasks.add_task(
        run_scraper_job,
        new_job.id,
        job.source,
        job.query,
        job.max_results,
        db
    )
    
    return new_job


@router.get("/stats", response_model=schemas.ScraperStats)
def get_scraper_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Get scraping statistics.
    
    Returns:
    - Total jobs by status
    - Jobs by source
    - Total leads scraped
    - Success rate
    """
    # Regular users see only their stats, admins see all
    user_id = None if current_user.role == models.UserRole.ADMIN else current_user.id
    
    stats = crud.get_scraping_stats(db, user_id)
    
    return stats
