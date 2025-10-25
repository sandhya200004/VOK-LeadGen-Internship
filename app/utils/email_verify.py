"""
Email validation and verification utilities.
"""

import re
import dns.resolver
from typing import Optional
from email_validator import validate_email as validate_email_format, EmailNotValidError


# Disposable email domains (common ones)
DISPOSABLE_DOMAINS = {
    'tempmail.com', 'guerrillamail.com', '10minutemail.com',
    'throwaway.email', 'mailinator.com', 'maildrop.cc',
    'temp-mail.org', 'yopmail.com', 'fakeinbox.com'
}


def validate_format(email: str) -> bool:
    """
    Validate email format using email-validator library.
    
    Args:
        email: Email address to validate
        
    Returns:
        True if format is valid
    """
    try:
        validate_email_format(email)
        return True
    except EmailNotValidError:
        return False


def check_mx_records(email: str) -> bool:
    """
    Check if email domain has valid MX records.
    
    Args:
        email: Email address
        
    Returns:
        True if MX records exist
    """
    if not email or '@' not in email:
        return False
    
    domain = email.split('@')[1]
    
    try:
        dns.resolver.resolve(domain, 'MX')
        return True
    except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers):
        return False
    except Exception:
        # If DNS check fails for any reason, assume valid
        return True


def is_disposable(email: str) -> bool:
    """
    Check if email is from a disposable email service.
    
    Args:
        email: Email address
        
    Returns:
        True if disposable
    """
    if not email or '@' not in email:
        return False
    
    domain = email.split('@')[1].lower()
    return domain in DISPOSABLE_DOMAINS


def is_role_based(email: str) -> bool:
    """
    Check if email is a role-based address (not personal).
    
    Role-based emails: info@, admin@, support@, etc.
    
    Args:
        email: Email address
        
    Returns:
        True if role-based
    """
    if not email or '@' not in email:
        return False
    
    role_prefixes = {
        'admin', 'info', 'support', 'sales', 'contact',
        'help', 'service', 'office', 'team', 'hello',
        'noreply', 'no-reply', 'postmaster', 'webmaster'
    }
    
    local_part = email.split('@')[0].lower()
    return local_part in role_prefixes


def validate_email(email: str, check_mx: bool = True) -> dict:
    """
    Comprehensive email validation.
    
    Args:
        email: Email address to validate
        check_mx: Whether to check MX records (can be slow)
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'email': email,
        'valid': False,
        'format_valid': False,
        'mx_valid': False,
        'disposable': False,
        'role_based': False,
        'confidence': 'Low'
    }
    
    # Check format
    result['format_valid'] = validate_format(email)
    if not result['format_valid']:
        return result
    
    # Check if disposable
    result['disposable'] = is_disposable(email)
    
    # Check if role-based
    result['role_based'] = is_role_based(email)
    
    # Check MX records
    if check_mx:
        result['mx_valid'] = check_mx_records(email)
    else:
        result['mx_valid'] = True  # Assume valid if not checking
    
    # Determine overall validity
    result['valid'] = (
        result['format_valid'] and
        result['mx_valid'] and
        not result['disposable']
    )
    
    # Determine confidence
    if result['valid']:
        if result['role_based']:
            result['confidence'] = 'Medium'
        else:
            result['confidence'] = 'High'
    elif result['format_valid']:
        result['confidence'] = 'Low'
    else:
        result['confidence'] = 'Invalid'
    
    return result


def normalize_email(email: str) -> str:
    """
    Normalize email address to standard format.
    
    - Convert to lowercase
    - Remove leading/trailing whitespace
    - Remove plus addressing (gmail+tag@gmail.com -> gmail@gmail.com)
    
    Args:
        email: Email address
        
    Returns:
        Normalized email
    """
    if not email:
        return ""
    
    email = email.strip().lower()
    
    # Handle plus addressing
    if '+' in email:
        local, domain = email.split('@')
        if '+' in local:
            local = local.split('+')[0]
        email = f"{local}@{domain}"
    
    return email


def extract_email_from_text(text: str) -> Optional[str]:
    """
    Extract email address from text using regex.
    
    Args:
        text: Text that may contain email
        
    Returns:
        First email found or None
    """
    if not text:
        return None
    
    # Email regex pattern
    pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    
    match = re.search(pattern, text)
    if match:
        return match.group(0)
    
    return None


def extract_all_emails(text: str) -> list:
    """
    Extract all email addresses from text.
    
    Args:
        text: Text that may contain emails
        
    Returns:
        List of email addresses found
    """
    if not text:
        return []
    
    pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    return re.findall(pattern, text)
