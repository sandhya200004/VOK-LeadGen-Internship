"""
Leads router for CRUD operations on leads with CRM features.
"""

from typing import Optional, List
from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import io
import csv

from app import crud, schemas, models
from app.database import get_db
from app.auth import get_current_user
from app.utils.google_sheets import export_to_google_sheets
from app.schemas import ScheduleFollowUpsRequest, FollowUpScheduleResponse

router = APIRouter(prefix="/api/leads", tags=["Leads"])


@router.get("/", response_model=schemas.LeadListResponse)
def get_leads(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = None,
    city: Optional[str] = None,
    source: Optional[models.LeadSource] = None,
    status: Optional[models.OutreachStatus] = None,
    has_email: Optional[bool] = None,
    confidence: Optional[models.EmailConfidence] = None,
    assigned_to: Optional[int] = None,
    date_from: Optional[str] = None,  # ISO format: 2025-01-01
    date_to: Optional[str] = None,    # ISO format: 2025-12-31
    followup_pending: Optional[bool] = None,
    min_score: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Get paginated list of leads with optional filters including date ranges.
    
    Args:
        skip: Number of records to skip
        limit: Maximum records to return
        search: Search term for company/contact name
        city: Filter by city
        source: Filter by lead source
        status: Filter by outreach status
        has_email: Filter by email presence
        confidence: Filter by email confidence level
        assigned_to: Filter by assigned user ID
        date_from: Start date for created_at filter (ISO format)
        date_to: End date for created_at filter (ISO format)
        followup_pending: Filter leads with pending followups
        min_score: Minimum lead score
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Paginated lead list with CRM filters
    """
    leads = crud.get_leads(
        db=db,
        skip=skip,
        limit=limit,
        search=search,
        city=city,
        source=source,
        status=status,
        has_email=has_email,
        confidence=confidence,
        assigned_to=assigned_to,
        date_from=date_from,
        date_to=date_to,
        followup_pending=followup_pending,
        min_score=min_score
    )
    
    total = crud.get_leads_count(
        db=db,
        search=search,
        city=city,
        source=source,
        status=status,
        has_email=has_email,
        confidence=confidence,
        assigned_to=assigned_to,
        date_from=date_from,
        date_to=date_to,
        followup_pending=followup_pending,
        min_score=min_score
    )
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "items": leads
    }


@router.get("/{lead_id}", response_model=schemas.LeadResponse)
def get_lead(
    lead_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Get a single lead by ID.
    
    Args:
        lead_id: Lead ID
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Lead object
        
    Raises:
        HTTPException: If lead not found
    """
    lead = crud.get_lead(db, lead_id=lead_id)
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    return lead


@router.post("/", response_model=schemas.LeadResponse, status_code=status.HTTP_201_CREATED)
def create_lead(
    lead: schemas.LeadCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Create a new lead.
    
    Args:
        lead: Lead creation data
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Created lead object
    """
    return crud.create_lead(db=db, lead=lead)


@router.put("/{lead_id}", response_model=schemas.LeadResponse)
def update_lead(
    lead_id: int,
    lead_update: schemas.LeadUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Update a lead.
    
    Args:
        lead_id: Lead ID
        lead_update: Update data
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Updated lead object
        
    Raises:
        HTTPException: If lead not found
    """
    lead = crud.update_lead(db=db, lead_id=lead_id, lead_update=lead_update)
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    return lead


@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lead(
    lead_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Delete a lead.
    
    Args:
        lead_id: Lead ID
        db: Database session
        current_user: Authenticated user
        
    Raises:
        HTTPException: If lead not found
    """
    success = crud.delete_lead(db=db, lead_id=lead_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )


@router.post("/bulk-update", status_code=status.HTTP_200_OK)
def bulk_update_leads(
    request: schemas.BulkUpdateRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Bulk update multiple leads.
    
    Args:
        request: Bulk update request with lead IDs and updates
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Number of leads updated
    """
    count = crud.bulk_update_leads(
        db=db,
        lead_ids=request.lead_ids,
        updates=request.updates
    )
    
    return {"message": f"Updated {count} leads"}


@router.get("/export/csv")
def export_leads_csv(
    search: Optional[str] = None,
    city: Optional[str] = None,
    source: Optional[models.LeadSource] = None,
    status: Optional[models.OutreachStatus] = None,
    has_email: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Export leads to CSV file.
    
    Args:
        search: Search filter
        city: City filter
        source: Source filter
        status: Status filter
        has_email: Email presence filter
        db: Database session
        current_user: Authenticated user
        
    Returns:
        CSV file download
    """
    # Get all matching leads (no pagination for export)
    leads = crud.get_leads(
        db=db,
        skip=0,
        limit=10000,  # Max export limit
        search=search,
        city=city,
        source=source,
        status=status,
        has_email=has_email
    )
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow([
        "ID", "Company Name", "Website", "LinkedIn URL",
        "Contact Name", "Contact Title", "City", "Area",
        "Phone", "Email", "Email Confidence", "Source",
        "Source URL", "Outreach Status", "Tags", "Notes",
        "Scrape Date", "Created Date"
    ])
    
    # Write data
    for lead in leads:
        writer.writerow([
            lead.id,
            lead.company_name,
            lead.website,
            lead.linkedin_url,
            lead.contact_name,
            lead.contact_title,
            lead.location_city,
            lead.location_area,
            lead.phone_public,
            lead.email_found,
            lead.email_confidence.value if lead.email_confidence else "",
            lead.source.value if lead.source else "",
            lead.source_url,
            lead.outreach_status.value if lead.outreach_status else "",
            ",".join(lead.tags) if lead.tags else "",
            lead.notes,
            lead.scrape_timestamp,
            lead.created_at
        ])
    
    # Return as streaming response
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=leads_export.csv"}
    )


@router.post("/export/google-sheets")
def export_leads_google_sheets(
    search: Optional[str] = None,
    city: Optional[str] = None,
    source: Optional[models.LeadSource] = None,
    status: Optional[models.OutreachStatus] = None,
    has_email: Optional[bool] = None,
    confidence: Optional[models.EmailConfidence] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Export leads directly to Google Sheets.
    
    Args:
        search: Search filter
        city: City filter
        source: Source filter
        status: Status filter
        has_email: Email presence filter
        confidence: Email confidence filter
        date_from: Start date filter (YYYY-MM-DD)
        date_to: End date filter (YYYY-MM-DD)
        db: Database session
        current_user: Authenticated user
        
    Returns:
        JSON with Google Sheets URL and metadata
    """
    try:
        # Get all matching leads (no pagination for export)
        leads = crud.get_leads(
            db=db,
            skip=0,
            limit=10000,  # Max export limit
            search=search,
            city=city,
            source=source,
            status=status,
            has_email=has_email,
            confidence=confidence,
            date_from=date_from,
            date_to=date_to
        )
        
        if not leads:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No leads found matching the filters"
            )
        
        # Convert leads to dictionaries
        leads_data = []
        for lead in leads:
            lead_dict = {
                'id': lead.id,
                'company_name': lead.company_name,
                'contact_name': lead.contact_name,
                'contact_title': lead.contact_title,
                'phone_public': lead.phone_public,
                'email_found': lead.email_found,
                'email_confidence': lead.email_confidence.value if lead.email_confidence else '',
                'website': lead.website,
                'linkedin_url': lead.linkedin_url,
                'location_city': lead.location_city,
                'location_area': lead.location_area,
                'source': lead.source.value if lead.source else '',
                'outreach_status': lead.outreach_status.value if lead.outreach_status else '',
                'tags': lead.tags if lead.tags else [],
                'notes': lead.notes,
                'created_at': str(lead.created_at) if lead.created_at else '',
                'updated_at': str(lead.updated_at) if lead.updated_at else ''
            }
            leads_data.append(lead_dict)
        
        # Generate sheet title with filters
        sheet_title = f"Leads Export - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        if source:
            sheet_title += f" - {source.value}"
        if city:
            sheet_title += f" - {city}"
        if status:
            sheet_title += f" - {status.value}"
        
        # Export to Google Sheets
        result = export_to_google_sheets(
            leads_data=leads_data,
            sheet_title=sheet_title,
            folder_id=None  # Can be configured via env var
        )
        
        return {
            "success": True,
            "spreadsheet_url": result['spreadsheet_url'],
            "spreadsheet_id": result['spreadsheet_id'],
            "title": result['title'],
            "rows_exported": result.get('rows_exported', len(leads_data)),
            "message": f"Successfully exported {len(leads_data)} leads to Google Sheets"
        }
        
    except ValueError as e:
        # Credentials not configured
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Google Sheets export not configured: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to export to Google Sheets: {str(e)}"
        )


@router.get("/stats/overview", response_model=schemas.LeadStatsResponse)
def get_lead_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Get lead statistics for dashboard (filtered by current user's leads).
    
    Args:
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Lead statistics for the current user's leads only
    """
    from sqlalchemy import func
    
    # Base query filtered by current user's created leads
    base_query = db.query(models.Lead).filter(models.Lead.created_by == current_user.id)
    
    # Total leads for this user
    total_leads = base_query.count()
    
    # Leads by source
    by_source = {}
    source_stats = base_query.with_entities(
        models.Lead.source,
        func.count(models.Lead.id)
    ).group_by(models.Lead.source).all()
    
    for source, count in source_stats:
        by_source[source.value if source else "Unknown"] = count
    
    # Leads by status
    by_status = {}
    status_stats = base_query.with_entities(
        models.Lead.outreach_status,
        func.count(models.Lead.id)
    ).group_by(models.Lead.outreach_status).all()
    
    for stat, count in status_stats:
        by_status[stat.value if stat else "Unknown"] = count
    
    # Leads by city (top 10)
    by_city = {}
    city_stats = base_query.with_entities(
        models.Lead.location_city,
        func.count(models.Lead.id)
    ).group_by(models.Lead.location_city).order_by(
        func.count(models.Lead.id).desc()
    ).limit(10).all()
    
    for city, count in city_stats:
        by_city[city if city else "Unknown"] = count
    
    # Email counts for this user's leads
    with_email = base_query.filter(
        models.Lead.email_found.isnot(None)
    ).count()
    
    without_email = total_leads - with_email
    
    return {
        "total_leads": total_leads,
        "by_source": by_source,
        "by_status": by_status,
        "by_city": by_city,
        "with_email": with_email,
        "without_email": without_email
    }


@router.get("/stats/dashboard")
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Get comprehensive dashboard statistics for the current user.
    Includes leads, scraping jobs, and enrichment stats.
    
    Returns real-time metrics filtered by user's created data.
    """
    from sqlalchemy import func
    from datetime import datetime, timedelta
    
    # === LEADS STATS ===
    leads_query = db.query(models.Lead).filter(models.Lead.created_by == current_user.id)
    total_leads = leads_query.count()
    
    # Leads with email
    leads_with_email = leads_query.filter(models.Lead.email_found.isnot(None)).count()
    email_rate = round((leads_with_email / total_leads * 100) if total_leads > 0 else 0, 1)
    
    # Leads by source
    leads_by_source = {}
    source_stats = leads_query.with_entities(
        models.Lead.source,
        func.count(models.Lead.id)
    ).group_by(models.Lead.source).all()
    for source, count in source_stats:
        leads_by_source[source.value if source else "Unknown"] = count
    
    # Leads by status
    leads_by_status = {}
    status_stats = leads_query.with_entities(
        models.Lead.outreach_status,
        func.count(models.Lead.id)
    ).group_by(models.Lead.outreach_status).all()
    for status, count in status_stats:
        leads_by_status[status.value if status else "Unknown"] = count
    
    # Recent leads (last 7 days)
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    recent_leads = leads_query.filter(models.Lead.created_at >= seven_days_ago).count()
    
    # Today's leads
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_leads = leads_query.filter(models.Lead.created_at >= today_start).count()
    
    # === SCRAPING JOBS STATS ===
    jobs_query = db.query(models.ScrapingJob).filter(models.ScrapingJob.user_id == current_user.id)
    total_jobs = jobs_query.count()
    
    # Jobs by status
    jobs_by_status = {}
    job_status_stats = jobs_query.with_entities(
        models.ScrapingJob.status,
        func.count(models.ScrapingJob.id)
    ).group_by(models.ScrapingJob.status).all()
    for status, count in job_status_stats:
        jobs_by_status[status.value if status else "Unknown"] = count
    
    # Active/Running jobs
    active_jobs = jobs_query.filter(
        models.ScrapingJob.status.in_([models.JobStatus.PENDING, models.JobStatus.RUNNING])
    ).count()
    
    # Completed jobs
    completed_jobs = jobs_query.filter(models.ScrapingJob.status == models.JobStatus.COMPLETED).count()
    
    # Failed jobs
    failed_jobs = jobs_query.filter(models.ScrapingJob.status == models.JobStatus.FAILED).count()
    
    # Success rate
    success_rate = round((completed_jobs / total_jobs * 100) if total_jobs > 0 else 0, 1)
    
    # Total leads scraped from all jobs
    total_scraped = db.query(func.sum(models.ScrapingJob.results_count)).filter(
        models.ScrapingJob.user_id == current_user.id
    ).scalar() or 0
    
    # Recent jobs (last 7 days)
    recent_jobs = jobs_query.filter(models.ScrapingJob.created_at >= seven_days_ago).count()
    
    # === ENRICHMENT STATS ===
    enrichment_query = db.query(models.EnrichmentJob).filter(
        models.EnrichmentJob.user_id == current_user.id
    )
    total_enrichments = enrichment_query.count()
    
    # Completed enrichments
    completed_enrichments = enrichment_query.filter(
        models.EnrichmentJob.status == models.JobStatus.COMPLETED
    ).count()
    
    # Total emails enriched
    total_enriched = db.query(func.sum(models.EnrichmentJob.results_count)).filter(
        models.EnrichmentJob.user_id == current_user.id
    ).scalar() or 0
    
    # === PERFORMANCE METRICS ===
    # Average leads per job
    avg_leads_per_job = round(total_scraped / completed_jobs if completed_jobs > 0 else 0, 1)
    
    # Growth trend (compare this week vs last week)
    fourteen_days_ago = datetime.utcnow() - timedelta(days=14)
    last_week_leads = leads_query.filter(
        models.Lead.created_at >= fourteen_days_ago,
        models.Lead.created_at < seven_days_ago
    ).count()
    this_week_leads = recent_leads
    
    growth_rate = 0
    if last_week_leads > 0:
        growth_rate = round(((this_week_leads - last_week_leads) / last_week_leads * 100), 1)
    elif this_week_leads > 0:
        growth_rate = 100.0
    
    return {
        "user": {
            "id": current_user.id,
            "name": current_user.name,
            "email": current_user.email,
            "role": current_user.role.value
        },
        "leads": {
            "total": total_leads,
            "with_email": leads_with_email,
            "without_email": total_leads - leads_with_email,
            "email_rate": email_rate,
            "by_source": leads_by_source,
            "by_status": leads_by_status,
            "today": today_leads,
            "last_7_days": recent_leads,
            "growth_rate": growth_rate
        },
        "scraping": {
            "total_jobs": total_jobs,
            "active_jobs": active_jobs,
            "completed_jobs": completed_jobs,
            "failed_jobs": failed_jobs,
            "success_rate": success_rate,
            "total_scraped": total_scraped,
            "avg_per_job": avg_leads_per_job,
            "last_7_days": recent_jobs,
            "by_status": jobs_by_status
        },
        "enrichment": {
            "total_jobs": total_enrichments,
            "completed": completed_enrichments,
            "total_enriched": total_enriched
        },
        "timestamp": datetime.utcnow().isoformat()
    }


@router.post("/{lead_id}/schedule-followups", response_model=int)
def schedule_followups(
    lead_id: int,
    request: ScheduleFollowUpsRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Schedule upcoming follow-ups for a lead (CALL or NURTURE)."""
    lead = crud.get_lead(db, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    created = crud.create_followups_for_lead(
        db=db,
        lead_id=lead_id,
        user_id=current_user.id,
        status=request.status,
        insight_summary=request.insight_summary,
        observations=request.observations,
        start_time=request.start_time,
    )
    return created


@router.get("/{lead_id}/followups", response_model=List[FollowUpScheduleResponse])
def list_followups(
    lead_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """List upcoming follow-ups for a lead."""
    items = db.query(models.FollowUpSchedule).filter(
        models.FollowUpSchedule.lead_id == lead_id
    ).order_by(models.FollowUpSchedule.scheduled_at.asc()).all()
    return items
