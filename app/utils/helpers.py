"""
General helper utilities and functions.
"""

import re
import json
from typing import Optional, Any
from datetime import datetime
import phonenumbers
from urllib.parse import urlparse


def clean_url(url: str) -> str:
    """
    Clean and normalize URL.
    
    Args:
        url: URL to clean
        
    Returns:
        Cleaned URL
    """
    if not url:
        return ""
    
    url = url.strip()
    
    # Add https:// if no protocol
    if not url.startswith(('http://', 'https://')):
        url = f"https://{url}"
    
    # Remove trailing slash
    url = url.rstrip('/')
    
    return url


def extract_domain(url: str) -> Optional[str]:
    """
    Extract domain from URL.
    
    Args:
        url: URL string
        
    Returns:
        Domain name or None
    """
    if not url:
        return None
    
    try:
        parsed = urlparse(clean_url(url))
        domain = parsed.netloc
        
        # Remove www.
        if domain.startswith('www.'):
            domain = domain[4:]
        
        return domain
    except Exception:
        return None


def format_phone_number(phone: str, country_code: str = 'US') -> Optional[str]:
    """
    Format phone number to international format.
    
    Args:
        phone: Phone number string
        country_code: Country code (ISO 3166-1 alpha-2)
        
    Returns:
        Formatted phone number or None if invalid
    """
    if not phone:
        return None
    
    try:
        parsed = phonenumbers.parse(phone, country_code)
        if phonenumbers.is_valid_number(parsed):
            return phonenumbers.format_number(
                parsed,
                phonenumbers.PhoneNumberFormat.INTERNATIONAL
            )
    except phonenumbers.phonenumberutil.NumberParseException:
        pass
    
    return None


def clean_company_name(name: str) -> str:
    """
    Clean company name by removing common suffixes.
    
    Args:
        name: Company name
        
    Returns:
        Cleaned company name
    """
    if not name:
        return ""
    
    # Remove common company suffixes
    suffixes = [
        ' Inc.', ' Inc', ' LLC', ' Ltd.', ' Ltd',
        ' Corp.', ' Corp', ' Corporation', ' Company',
        ' Co.', ' Co', ' L.L.C.', ' L.P.', ' LLP'
    ]
    
    cleaned = name.strip()
    
    for suffix in suffixes:
        if cleaned.endswith(suffix):
            cleaned = cleaned[:-len(suffix)]
    
    return cleaned.strip()


def truncate_text(text: str, max_length: int = 100, suffix: str = '...') -> str:
    """
    Truncate text to maximum length.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated
        
    Returns:
        Truncated text
    """
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename by removing invalid characters.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    if not filename:
        return "file"
    
    # Remove invalid characters
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Remove leading/trailing dots and spaces
    sanitized = sanitized.strip('. ')
    
    # Limit length
    if len(sanitized) > 200:
        name, ext = os.path.splitext(sanitized)
        sanitized = name[:200 - len(ext)] + ext
    
    return sanitized or "file"


def parse_json_safe(data: str, default: Any = None) -> Any:
    """
    Safely parse JSON string.
    
    Args:
        data: JSON string
        default: Default value if parsing fails
        
    Returns:
        Parsed object or default
    """
    try:
        return json.loads(data)
    except (json.JSONDecodeError, TypeError):
        return default


def format_datetime(dt: datetime, format_str: str = '%Y-%m-%d %H:%M:%S') -> str:
    """
    Format datetime to string.
    
    Args:
        dt: Datetime object
        format_str: Format string
        
    Returns:
        Formatted datetime string
    """
    if not dt:
        return ""
    
    return dt.strftime(format_str)


def calculate_percentage(part: float, total: float) -> float:
    """
    Calculate percentage safely.
    
    Args:
        part: Part value
        total: Total value
        
    Returns:
        Percentage (0-100)
    """
    if not total or total == 0:
        return 0.0
    
    return round((part / total) * 100, 2)


def chunk_list(lst: list, chunk_size: int):
    """
    Split list into chunks.
    
    Args:
        lst: List to chunk
        chunk_size: Size of each chunk
        
    Yields:
        Chunks of the list
    """
    for i in range(0, len(lst), chunk_size):
        yield lst[i:i + chunk_size]


def remove_duplicates_preserve_order(lst: list) -> list:
    """
    Remove duplicates from list while preserving order.
    
    Args:
        lst: List with potential duplicates
        
    Returns:
        List without duplicates
    """
    seen = set()
    result = []
    
    for item in lst:
        if item not in seen:
            seen.add(item)
            result.append(item)
    
    return result


def extract_numbers(text: str) -> list:
    """
    Extract all numbers from text.
    
    Args:
        text: Text to search
        
    Returns:
        List of numbers as strings
    """
    if not text:
        return []
    
    return re.findall(r'\d+', text)


def is_valid_linkedin_url(url: str) -> bool:
    """
    Check if URL is a valid LinkedIn profile/company URL.
    
    Args:
        url: URL to validate
        
    Returns:
        True if valid LinkedIn URL
    """
    if not url:
        return False
    
    linkedin_patterns = [
        r'linkedin\.com/in/',
        r'linkedin\.com/company/',
        r'linkedin\.com/pub/'
    ]
    
    return any(re.search(pattern, url.lower()) for pattern in linkedin_patterns)
