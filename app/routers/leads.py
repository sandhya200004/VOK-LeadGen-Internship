"""
Leads router for CRUD operations on leads with CRM features.
"""

from typing import Optional
from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import io
import csv

from app import crud, schemas, models
from app.database import get_db
from app.auth import get_current_user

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


@router.get("/stats/overview", response_model=schemas.LeadStatsResponse)
def get_lead_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Get lead statistics for dashboard.
    
    Args:
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Lead statistics
    """
    from sqlalchemy import func
    
    # Total leads
    total_leads = db.query(func.count(models.Lead.id)).scalar()
    
    # Leads by source
    by_source = {}
    source_stats = db.query(
        models.Lead.source,
        func.count(models.Lead.id)
    ).group_by(models.Lead.source).all()
    
    for source, count in source_stats:
        by_source[source.value if source else "Unknown"] = count
    
    # Leads by status
    by_status = {}
    status_stats = db.query(
        models.Lead.outreach_status,
        func.count(models.Lead.id)
    ).group_by(models.Lead.outreach_status).all()
    
    for stat, count in status_stats:
        by_status[stat.value if stat else "Unknown"] = count
    
    # Leads by city (top 10)
    by_city = {}
    city_stats = db.query(
        models.Lead.location_city,
        func.count(models.Lead.id)
    ).group_by(models.Lead.location_city).order_by(
        func.count(models.Lead.id).desc()
    ).limit(10).all()
    
    for city, count in city_stats:
        by_city[city if city else "Unknown"] = count
    
    # Email counts
    with_email = db.query(func.count(models.Lead.id)).filter(
        models.Lead.email_found.isnot(None)
    ).scalar()
    
    without_email = total_leads - with_email
    
    return {
        "total_leads": total_leads,
        "by_source": by_source,
        "by_status": by_status,
        "by_city": by_city,
        "with_email": with_email,
        "without_email": without_email
    }
