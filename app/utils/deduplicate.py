"""
Lead deduplication utilities.

Identifies and removes duplicate leads based on various criteria.
"""

from typing import List, Tuple, Optional
from sqlalchemy.orm import Session
from difflib import SequenceMatcher

from app import models


def calculate_similarity(str1: str, str2: str) -> float:
    """
    Calculate similarity ratio between two strings.
    
    Args:
        str1: First string
        str2: Second string
        
    Returns:
        Similarity ratio (0.0 to 1.0)
    """
    if not str1 or not str2:
        return 0.0
    
    return SequenceMatcher(None, str1.lower(), str2.lower()).ratio()


def are_duplicates(
    lead1: models.Lead,
    lead2: models.Lead,
    email_threshold: float = 1.0,
    company_threshold: float = 0.85,
    website_threshold: float = 0.9
) -> bool:
    """
    Check if two leads are duplicates.
    
    Criteria:
    - Exact email match
    - Company name similarity > threshold
    - Website domain match
    
    Args:
        lead1: First lead
        lead2: Second lead
        email_threshold: Similarity threshold for emails (usually 1.0 for exact match)
        company_threshold: Similarity threshold for company names
        website_threshold: Similarity threshold for websites
        
    Returns:
        True if leads are considered duplicates
    """
    # Exact email match
    if lead1.email_found and lead2.email_found:
        if lead1.email_found.lower() == lead2.email_found.lower():
            return True
    
    # Company name similarity
    if lead1.company_name and lead2.company_name:
        similarity = calculate_similarity(lead1.company_name, lead2.company_name)
        if similarity >= company_threshold:
            return True
    
    # Website domain match
    if lead1.website and lead2.website:
        # Extract domain from URL
        domain1 = lead1.website.replace('http://', '').replace('https://', '').replace('www.', '').split('/')[0]
        domain2 = lead2.website.replace('http://', '').replace('https://', '').replace('www.', '').split('/')[0]
        
        if domain1 == domain2:
            return True
    
    return False


def find_duplicates(
    db: Session,
    limit: int = 1000
) -> List[Tuple[models.Lead, models.Lead]]:
    """
    Find duplicate leads in database.
    
    Args:
        db: Database session
        limit: Maximum leads to check (for performance)
        
    Returns:
        List of tuples containing duplicate lead pairs
    """
    duplicates = []
    
    # Get recent leads
    leads = db.query(models.Lead).order_by(
        models.Lead.created_at.desc()
    ).limit(limit).all()
    
    # Compare each lead with others
    for i in range(len(leads)):
        for j in range(i + 1, len(leads)):
            if are_duplicates(leads[i], leads[j]):
                duplicates.append((leads[i], leads[j]))
    
    return duplicates


def deduplicate_by_email(db: Session) -> int:
    """
    Remove leads with duplicate emails, keeping the most recent.
    
    Args:
        db: Database session
        
    Returns:
        Number of duplicates removed
    """
    from sqlalchemy import func
    
    # Find emails with multiple leads
    duplicate_emails = db.query(
        models.Lead.email_found,
        func.count(models.Lead.id).label('count')
    ).filter(
        models.Lead.email_found.isnot(None)
    ).group_by(
        models.Lead.email_found
    ).having(
        func.count(models.Lead.id) > 1
    ).all()
    
    removed_count = 0
    
    for email, count in duplicate_emails:
        # Get all leads with this email
        leads = db.query(models.Lead).filter(
            models.Lead.email_found == email
        ).order_by(
            models.Lead.created_at.desc()
        ).all()
        
        # Keep the first (most recent), delete the rest
        for lead in leads[1:]:
            db.delete(lead)
            removed_count += 1
    
    db.commit()
    return removed_count


def deduplicate_by_company(
    db: Session,
    similarity_threshold: float = 0.9
) -> int:
    """
    Remove leads with very similar company names.
    
    Args:
        db: Database session
        similarity_threshold: Minimum similarity to consider duplicates
        
    Returns:
        Number of duplicates removed
    """
    from sqlalchemy import func
    
    # Get all leads with company names
    leads = db.query(models.Lead).filter(
        models.Lead.company_name.isnot(None)
    ).all()
    
    removed_count = 0
    processed_ids = set()
    
    for i in range(len(leads)):
        if leads[i].id in processed_ids:
            continue
        
        for j in range(i + 1, len(leads)):
            if leads[j].id in processed_ids:
                continue
            
            similarity = calculate_similarity(
                leads[i].company_name,
                leads[j].company_name
            )
            
            if similarity >= similarity_threshold:
                # Keep the lead with more information
                keep_lead = leads[i]
                remove_lead = leads[j]
                
                # Determine which has more data
                i_data_count = sum([
                    bool(leads[i].email_found),
                    bool(leads[i].phone_public),
                    bool(leads[i].website),
                    bool(leads[i].contact_name)
                ])
                
                j_data_count = sum([
                    bool(leads[j].email_found),
                    bool(leads[j].phone_public),
                    bool(leads[j].website),
                    bool(leads[j].contact_name)
                ])
                
                if j_data_count > i_data_count:
                    keep_lead = leads[j]
                    remove_lead = leads[i]
                
                db.delete(remove_lead)
                processed_ids.add(remove_lead.id)
                removed_count += 1
    
    db.commit()
    return removed_count


def merge_leads(
    db: Session,
    lead_id_keep: int,
    lead_id_merge: int
) -> Optional[models.Lead]:
    """
    Merge two leads, combining their data.
    
    Keeps lead_id_keep and merges data from lead_id_merge.
    
    Args:
        db: Database session
        lead_id_keep: ID of lead to keep
        lead_id_merge: ID of lead to merge and delete
        
    Returns:
        Merged lead object or None if not found
    """
    lead_keep = db.query(models.Lead).filter(models.Lead.id == lead_id_keep).first()
    lead_merge = db.query(models.Lead).filter(models.Lead.id == lead_id_merge).first()
    
    if not lead_keep or not lead_merge:
        return None
    
    # Merge data - fill in missing fields from merge lead
    if not lead_keep.email_found and lead_merge.email_found:
        lead_keep.email_found = lead_merge.email_found
        lead_keep.email_confidence = lead_merge.email_confidence
    
    if not lead_keep.phone_public and lead_merge.phone_public:
        lead_keep.phone_public = lead_merge.phone_public
    
    if not lead_keep.website and lead_merge.website:
        lead_keep.website = lead_merge.website
    
    if not lead_keep.contact_name and lead_merge.contact_name:
        lead_keep.contact_name = lead_merge.contact_name
        lead_keep.contact_title = lead_merge.contact_title
    
    if not lead_keep.linkedin_url and lead_merge.linkedin_url:
        lead_keep.linkedin_url = lead_merge.linkedin_url
    
    # Merge tags
    if lead_merge.tags:
        existing_tags = set(lead_keep.tags or [])
        new_tags = set(lead_merge.tags)
        lead_keep.tags = list(existing_tags.union(new_tags))
    
    # Append notes
    if lead_merge.notes:
        if lead_keep.notes:
            lead_keep.notes += f"\n\n[Merged from lead #{lead_id_merge}]\n{lead_merge.notes}"
        else:
            lead_keep.notes = f"[Merged from lead #{lead_id_merge}]\n{lead_merge.notes}"
    
    # Delete merged lead
    db.delete(lead_merge)
    db.commit()
    db.refresh(lead_keep)
    
    return lead_keep
