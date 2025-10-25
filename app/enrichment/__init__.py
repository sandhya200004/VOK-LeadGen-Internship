"""
Email Enrichment Package

Provides email discovery and verification services:
- Hunter.io integration
- Snov.io integration  
- Email validation
- Bulk enrichment
"""

from app.enrichment.hunter_io import HunterIOClient, enrich_lead_email, bulk_enrich_emails
from app.enrichment.snov_io import SnovIOClient, enrich_lead_email_snov

__all__ = [
    "HunterIOClient",
    "SnovIOClient",
    "enrich_lead_email",
    "enrich_lead_email_snov",
    "bulk_enrich_emails"
]
