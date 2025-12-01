"""
Step 5: ICP Lead Qualification Pipeline
Main orchestration logic
"""

from typing import List
from .models import RawLead, QualifiedLead, ICP, LeadTier
from .normalizer import normalize_lead
from .enricher import enrich_lead
from .scorer import score_lead


def qualify_leads(
    raw_leads: List[RawLead],
    icp: ICP,
    include_tier_c: bool = False
) -> List[QualifiedLead]:
    """
    Run complete ICP qualification pipeline on raw leads.
    
    Pipeline stages:
    1. Normalize → clean and standardize
    2. Enrich → add derived attributes
    3. Score → calculate ICP fit score
    4. Filter → return only A and B tier leads (unless include_tier_c=True)
    
    Args:
        raw_leads: List of raw lead data from scrapers
        icp: Ideal Customer Profile configuration
        include_tier_c: Whether to include C-tier leads in output (default: False)
    
    Returns:
        List of qualified leads with ICP scores and tiers
    """
    qualified_leads: List[QualifiedLead] = []
    
    for raw_lead in raw_leads:
        # Step 2: Normalize
        normalized = normalize_lead(raw_lead)
        if not normalized:
            # Skip if company_name or website is missing
            continue
        
        # Step 3: Enrich
        enriched = enrich_lead(normalized)
        
        # Step 4: Score
        qualified = score_lead(enriched, icp)
        
        qualified_leads.append(qualified)
    
    # Step 5: Filter by tier
    if not include_tier_c:
        qualified_leads = [
            lead for lead in qualified_leads
            if lead.tier in [LeadTier.A, LeadTier.B]
        ]
    
    # Sort by score (highest first)
    qualified_leads.sort(key=lambda x: x.icp_fit_score, reverse=True)
    
    return qualified_leads


def qualify_single_lead(raw_lead: RawLead, icp: ICP) -> QualifiedLead | None:
    """
    Qualify a single lead through the pipeline.
    
    Returns None if lead cannot be normalized.
    """
    # Step 2: Normalize
    normalized = normalize_lead(raw_lead)
    if not normalized:
        return None
    
    # Step 3: Enrich
    enriched = enrich_lead(normalized)
    
    # Step 4: Score
    qualified = score_lead(enriched, icp)
    
    return qualified
