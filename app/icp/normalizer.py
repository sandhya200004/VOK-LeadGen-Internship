"""
Step 2: Lead Normalization
Clean and standardize raw lead data
"""

import re
from typing import Optional
from urllib.parse import urlparse
from .models import RawLead, NormalizedLead


def normalize_lead(raw: RawLead) -> Optional[NormalizedLead]:
    """
    Normalize and clean a raw lead.
    
    Returns None if company_name OR website is missing.
    """
    # Extract and clean company name
    company_name = _clean_company_name(raw.company_name)
    if not company_name:
        return None
    
    # Extract and clean website
    website = _clean_website(raw.website)
    if not website:
        return None
    
    # Extract location components
    city, state, country = _extract_location(raw.location)
    
    # Extract domain from website
    domain = _extract_domain(website)
    
    # Clean category
    category = _clean_category(raw.category)
    
    # Clean URLs
    linkedin_url = _clean_url(raw.linkedin_url)
    instagram_url = _clean_url(raw.instagram_url)
    
    return NormalizedLead(
        company_name=company_name,
        website=website,
        email=raw.email,
        phone=raw.phone,
        city=city,
        state=state,
        country=country,
        domain=domain,
        linkedin_url=linkedin_url,
        instagram_url=instagram_url,
        category=category
    )


def _clean_company_name(name: Optional[str]) -> Optional[str]:
    """Remove emojis, special chars, and trim"""
    if not name:
        return None
    
    # Remove emojis and special characters, keep alphanumeric and basic punctuation
    cleaned = re.sub(r'[^\w\s\-\.\,\&\(\)]', '', name, flags=re.UNICODE)
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    
    return cleaned if cleaned else None


def _clean_website(url: Optional[str]) -> Optional[str]:
    """Clean and validate website URL"""
    if not url:
        return None
    
    url = url.strip().lower()
    
    # Add http:// if no protocol
    if not url.startswith(('http://', 'https://')):
        url = 'http://' + url
    
    # Basic validation
    try:
        parsed = urlparse(url)
        if parsed.netloc:
            return url
    except:
        pass
    
    return None


def _extract_domain(url: Optional[str]) -> Optional[str]:
    """Extract domain from URL"""
    if not url:
        return None
    
    try:
        parsed = urlparse(url)
        domain = parsed.netloc or parsed.path
        # Remove www.
        domain = re.sub(r'^www\.', '', domain)
        return domain if domain else None
    except:
        return None


def _extract_location(location: Optional[str]) -> tuple[Optional[str], Optional[str], Optional[str]]:
    """
    Extract city, state, country from location string.
    
    Common formats:
    - "Mumbai, Maharashtra, India"
    - "Delhi, India"
    - "Bangalore"
    """
    if not location:
        return None, None, None
    
    parts = [p.strip() for p in location.split(',')]
    
    city = parts[0] if len(parts) >= 1 else None
    state = parts[1] if len(parts) >= 2 else None
    country = parts[2] if len(parts) >= 3 else parts[1] if len(parts) == 2 else None
    
    return city, state, country


def _clean_category(category: Optional[str]) -> Optional[str]:
    """Clean and lowercase category"""
    if not category:
        return None
    
    return category.strip().lower()


def _clean_url(url: Optional[str]) -> Optional[str]:
    """Clean and validate social media URL"""
    if not url:
        return None
    
    url = url.strip()
    
    # Add https:// if no protocol
    if url and not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    return url if url else None
