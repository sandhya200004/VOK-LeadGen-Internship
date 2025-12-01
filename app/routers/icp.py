"""
ICP Lead Qualification Router
API endpoints for lead qualification and ICP management
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth import get_current_user
from app.models import User
from app.icp.models import ICP, RawLead, QualifiedLead
from app.icp.pipeline import qualify_leads, qualify_single_lead

router = APIRouter(prefix="/api/icp", tags=["ICP Qualification"])


@router.post("/qualify", response_model=List[QualifiedLead])
def qualify_leads_endpoint(
    raw_leads: List[RawLead],
    icp: ICP,
    include_tier_c: bool = Query(False, description="Include C-tier leads in results"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Qualify a batch of raw leads against ICP criteria.
    
    Returns only A and B tier leads by default.
    Set include_tier_c=true to include all leads.
    """
    try:
        qualified = qualify_leads(raw_leads, icp, include_tier_c=include_tier_c)
        return qualified
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Qualification failed: {str(e)}")


@router.post("/qualify/single", response_model=QualifiedLead)
def qualify_single_lead_endpoint(
    raw_lead: RawLead,
    icp: ICP,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Qualify a single lead against ICP criteria.
    """
    try:
        qualified = qualify_single_lead(raw_lead, icp)
        if not qualified:
            raise HTTPException(
                status_code=400,
                detail="Lead cannot be qualified (missing company_name or website)"
            )
        return qualified
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Qualification failed: {str(e)}")


@router.post("/validate", response_model=dict)
def validate_icp(
    icp: ICP,
    current_user: User = Depends(get_current_user)
):
    """
    Validate ICP configuration.
    """
    return {
        "valid": True,
        "cities_count": len(icp.cities),
        "industries_count": len(icp.industries),
        "employee_ranges_count": len(icp.employee_ranges),
        "icp": icp
    }
