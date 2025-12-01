"""
Step 3: Lead Enrichment
Add derived attributes to normalized leads
"""

from .models import NormalizedLead, EnrichedLead, EmployeeRange, DigitalMaturity
from typing import Optional


def enrich_lead(normalized: NormalizedLead) -> EnrichedLead:
    """
    Enrich a normalized lead with additional attributes.
    """
    # Check digital presence
    has_website = bool(normalized.website)
    has_social = bool(normalized.linkedin_url or normalized.instagram_url)
    
    # Infer employee range from category
    employee_range = _infer_employee_range(normalized.category)
    
    # Calculate digital maturity
    digital_maturity = _calculate_digital_maturity(has_website, has_social)
    
    return EnrichedLead(
        **normalized.model_dump(),
        has_website=has_website,
        has_social=has_social,
        employee_range=employee_range,
        digital_maturity=digital_maturity
    )


def _infer_employee_range(category: Optional[str]) -> EmployeeRange:
    """
    Infer employee count range from category using simple heuristics.
    
    Rules:
    - "Pvt Ltd" or "Private Limited" → 20-200 employees
    - "LLP" → 5-50 employees
    - "Enterprise" or "Corporation" → 200+
    - Default → 1-20 employees
    """
    if not category:
        return EmployeeRange.RANGE_1_5
    
    category_lower = category.lower()
    
    # Large companies
    if any(keyword in category_lower for keyword in ['enterprise', 'corporation', 'multinational', 'group']):
        return EmployeeRange.RANGE_200_PLUS
    
    # Medium-large companies
    if any(keyword in category_lower for keyword in ['pvt ltd', 'private limited', 'pvt. ltd', 'ltd']):
        return EmployeeRange.RANGE_50_200
    
    # Small-medium companies
    if any(keyword in category_lower for keyword in ['llp', 'partnership', 'limited liability']):
        return EmployeeRange.RANGE_5_20
    
    # Micro companies (default)
    return EmployeeRange.RANGE_1_5


def _calculate_digital_maturity(has_website: bool, has_social: bool) -> DigitalMaturity:
    """
    Calculate digital maturity based on online presence.
    
    Rules:
    - HIGH: has website AND has social media
    - MEDIUM: has website but NO social media
    - LOW: no website AND no social media
    """
    if has_website and has_social:
        return DigitalMaturity.HIGH
    elif has_website and not has_social:
        return DigitalMaturity.MEDIUM
    else:
        return DigitalMaturity.LOW
