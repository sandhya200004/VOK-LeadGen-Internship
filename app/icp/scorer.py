"""
Step 4: ICP Scoring
Score leads against Ideal Customer Profile criteria
"""

from .models import EnrichedLead, QualifiedLead, ICP, LeadTier, EmployeeRange, DigitalMaturity


def score_lead(enriched: EnrichedLead, icp: ICP) -> QualifiedLead:
    """
    Score a lead against ICP criteria and assign tier.
    """
    score = 0
    
    # Positive scoring
    if enriched.city and _matches_cities(enriched.city, icp.cities):
        score += 20
    
    if enriched.category and _matches_industries(enriched.category, icp.industries):
        score += 15
    
    if enriched.employee_range in icp.employee_ranges:
        score += 15
    
    if enriched.has_website:
        score += 10
    
    if enriched.has_social:
        score += 10
    
    if enriched.digital_maturity == DigitalMaturity.HIGH:
        score += 10
    
    # Penalties
    if enriched.employee_range == EmployeeRange.RANGE_200_PLUS:
        score -= 20
    
    if enriched.category and any(keyword in enriched.category.lower() for keyword in ['enterprise', 'corporation']):
        score -= 20
    
    if enriched.digital_maturity == DigitalMaturity.LOW:
        score -= 15
    
    # Ensure score is within bounds
    score = max(0, min(100, score))
    
    # Assign tier
    tier = _calculate_tier(score)
    
    return QualifiedLead(
        **enriched.model_dump(),
        icp_fit_score=score,
        tier=tier
    )


def _matches_cities(city: str, target_cities: list[str]) -> bool:
    """Check if city matches any target city (case-insensitive)"""
    if not target_cities:
        return False
    
    city_lower = city.lower()
    return any(city_lower == target.lower() for target in target_cities)


def _matches_industries(category: str, target_industries: list[str]) -> bool:
    """Check if category matches any target industry (case-insensitive, partial match)"""
    if not target_industries:
        return False
    
    category_lower = category.lower()
    return any(target.lower() in category_lower for target in target_industries)


def _calculate_tier(score: int) -> LeadTier:
    """
    Calculate lead tier based on ICP fit score.
    
    Tiers:
    - A: score >= 70 (High fit)
    - B: 50 <= score < 70 (Medium fit)
    - C: score < 50 (Low fit)
    """
    if score >= 70:
        return LeadTier.A
    elif score >= 50:
        return LeadTier.B
    else:
        return LeadTier.C
