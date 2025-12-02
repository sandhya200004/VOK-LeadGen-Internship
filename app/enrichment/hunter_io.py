"""
Hunter.io Email Finder Integration

Provides email discovery services using Hunter.io API:
- Domain-based email search
- Email verification
- Confidence scoring
- Company email pattern detection
"""

import os
import aiohttp
from typing import Dict, List, Optional, Any
from datetime import datetime
from app import models
from app.database import SessionLocal
from sqlalchemy.orm import Session


class HunterIOClient:
    """Client for Hunter.io email finding API."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Hunter.io client.
        
        Args:
            api_key: Hunter.io API key (defaults to env variable)
        """
        self.api_key = api_key or os.getenv("HUNTER_API_KEY")
        self.base_url = "https://api.hunter.io/v2"
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        """Async context manager entry."""
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.close()
    
    async def find_email(
        self,
        domain: str,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        full_name: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Find email address for a person at a domain.
        
        Args:
            domain: Company domain (e.g., "stripe.com")
            first_name: Person's first name (optional)
            last_name: Person's last name (optional)
            full_name: Full name (alternative to first/last, optional)
            
        Returns:
            Dictionary with email, confidence score, and sources
        """
        if not self.api_key:
            raise ValueError("Hunter.io API key not configured")
        
        # Parse full name if provided
        if full_name and not (first_name and last_name):
            parts = full_name.strip().split()
            if len(parts) >= 2:
                first_name = parts[0]
                last_name = parts[-1]
        
        # Domain-based search (no name required)
        params = {
            "domain": domain,
            "api_key": self.api_key
        }
        
        # Add name parameters if available
        if first_name:
            params["first_name"] = first_name.strip()
        if last_name:
            params["last_name"] = last_name.strip()
        
        try:
            async with self.session.get(
                f"{self.base_url}/email-finder",
                params=params
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return self._parse_email_finder_response(data)
                elif response.status == 401:
                    raise ValueError("Invalid Hunter.io API key")
                elif response.status == 429:
                    raise ValueError("Hunter.io API rate limit exceeded")
                else:
                    error_data = await response.json()
                    raise ValueError(f"Hunter.io API error: {error_data}")
                    
        except aiohttp.ClientError as e:
            raise ValueError(f"Network error calling Hunter.io: {str(e)}")
    
    async def verify_email(self, email: str) -> Dict[str, Any]:
        """
        Verify an email address.
        
        Args:
            email: Email address to verify
            
        Returns:
            Dictionary with verification status and details
        """
        if not self.api_key:
            raise ValueError("Hunter.io API key not configured")
        
        params = {
            "email": email,
            "api_key": self.api_key
        }
        
        try:
            async with self.session.get(
                f"{self.base_url}/email-verifier",
                params=params
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return self._parse_verifier_response(data)
                else:
                    error_data = await response.json()
                    raise ValueError(f"Hunter.io verification error: {error_data}")
                    
        except aiohttp.ClientError as e:
            raise ValueError(f"Network error verifying email: {str(e)}")
    
    async def domain_search(
        self,
        domain: str,
        limit: int = 10,
        offset: int = 0,
        email_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Search all emails associated with a domain.
        
        Args:
            domain: Company domain
            limit: Maximum results to return
            offset: Pagination offset
            email_type: Filter by type ("personal" or "generic")
            
        Returns:
            Dictionary with emails and company information
        """
        if not self.api_key:
            raise ValueError("Hunter.io API key not configured")
        
        params = {
            "domain": domain,
            "limit": limit,
            "offset": offset,
            "api_key": self.api_key
        }
        
        if email_type:
            params["type"] = email_type
        
        try:
            async with self.session.get(
                f"{self.base_url}/domain-search",
                params=params
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return self._parse_domain_search_response(data)
                else:
                    error_data = await response.json()
                    raise ValueError(f"Hunter.io domain search error: {error_data}")
                    
        except aiohttp.ClientError as e:
            raise ValueError(f"Network error searching domain: {str(e)}")
    
    async def get_account_info(self) -> Dict[str, Any]:
        """
        Get API account information and usage.
        
        Returns:
            Dictionary with account details, requests used/available
        """
        if not self.api_key:
            raise ValueError("Hunter.io API key not configured")
        
        params = {"api_key": self.api_key}
        
        try:
            async with self.session.get(
                f"{self.base_url}/account",
                params=params
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("data", {})
                else:
                    raise ValueError("Failed to get account info")
                    
        except aiohttp.ClientError as e:
            raise ValueError(f"Network error getting account info: {str(e)}")
    
    def _parse_email_finder_response(self, data: Dict) -> Optional[Dict[str, Any]]:
        """Parse email finder API response."""
        email_data = data.get("data", {})
        
        if not email_data or not email_data.get("email"):
            return None
        
        return {
            "email": email_data.get("email"),
            "confidence": email_data.get("score", 0),
            "first_name": email_data.get("first_name"),
            "last_name": email_data.get("last_name"),
            "position": email_data.get("position"),
            "department": email_data.get("department"),
            "company": email_data.get("company"),
            "sources": email_data.get("sources", []),
            "verification_status": email_data.get("verification", {}).get("status"),
            "verification_date": email_data.get("verification", {}).get("date")
        }
    
    def _parse_verifier_response(self, data: Dict) -> Dict[str, Any]:
        """Parse email verifier API response."""
        verifier_data = data.get("data", {})
        
        return {
            "email": verifier_data.get("email"),
            "status": verifier_data.get("status"),
            "result": verifier_data.get("result"),
            "score": verifier_data.get("score", 0),
            "regexp": verifier_data.get("regexp"),
            "gibberish": verifier_data.get("gibberish"),
            "disposable": verifier_data.get("disposable"),
            "webmail": verifier_data.get("webmail"),
            "mx_records": verifier_data.get("mx_records"),
            "smtp_server": verifier_data.get("smtp_server"),
            "smtp_check": verifier_data.get("smtp_check"),
            "accept_all": verifier_data.get("accept_all"),
            "block": verifier_data.get("block")
        }
    
    def _parse_domain_search_response(self, data: Dict) -> Dict[str, Any]:
        """Parse domain search API response."""
        domain_data = data.get("data", {})
        
        emails = []
        for email_info in domain_data.get("emails", []):
            emails.append({
                "email": email_info.get("value"),
                "type": email_info.get("type"),
                "confidence": email_info.get("confidence"),
                "first_name": email_info.get("first_name"),
                "last_name": email_info.get("last_name"),
                "position": email_info.get("position"),
                "department": email_info.get("department"),
                "sources": email_info.get("sources", [])
            })
        
        return {
            "domain": domain_data.get("domain"),
            "disposable": domain_data.get("disposable"),
            "webmail": domain_data.get("webmail"),
            "accept_all": domain_data.get("accept_all"),
            "pattern": domain_data.get("pattern"),
            "organization": domain_data.get("organization"),
            "emails": emails,
            "total_emails": len(emails)
        }


async def enrich_lead_email(
    lead_id: int,
    db: Session,
    force: bool = False
) -> Optional[Dict[str, Any]]:
    """
    Enrich a lead with email information using Hunter.io.
    
    Args:
        lead_id: Lead database ID
        db: Database session
        force: Force re-enrichment even if email exists
        
    Returns:
        Dictionary with enrichment results or None
    """
    # Get lead from database
    lead = db.query(models.Lead).filter(models.Lead.id == lead_id).first()
    
    if not lead:
        raise ValueError(f"Lead {lead_id} not found")
    
    # Skip if already has email and not forcing
    if lead.email_found and not force:
        return {
            "lead_id": lead_id,
            "email": lead.email_found,
            "skipped": True,
            "reason": "Email already exists"
        }
    
    # Extract domain from website
    domain = None
    if lead.website:
        # Clean up the website URL - handle Google redirect URLs and newlines
        website = lead.website.strip()
        
        # Remove all whitespace including newlines
        website = ' '.join(website.split())
        
        # Handle Google redirect URLs
        if "google.com/url?" in website:
            # Extract the q= parameter
            import re
            match = re.search(r'q=([^&]+)', website)
            if match:
                website = match.group(1)
        
        # Remove protocol and path
        website = website.replace("http://", "").replace("https://", "").replace("www.", "")
        website = website.split("/")[0]
        website = website.strip()
        
        # Only use if it looks like a domain
        if website and "." in website:
            domain = website
    
    if not domain:
        return {
            "lead_id": lead_id,
            "error": "No valid domain available for email enrichment"
        }
    
    # Use Hunter.io domain search to find emails
    async with HunterIOClient() as hunter:
        try:
            print(f"      📧 Calling domain_search for domain: {domain}")
            # Use domain search which only needs domain (no name required)
            result = await hunter.domain_search(domain=domain, limit=1)
            
            print(f"      📦 Result: {result}")
            
            # Extract first email from results
            emails = result.get("emails", [])
            print(f"      📨 Found {len(emails)} emails")
            
            if emails:
                email_info = emails[0]
                email = email_info.get("email")
                
                if email:
                    # Update lead with found email
                    lead.email_found = email
                    
                    # Map Hunter.io confidence (0-100) to our enum
                    confidence_score = email_info.get("confidence", 0)
                    if confidence_score >= 90:
                        lead.email_confidence = models.EmailConfidence.HIGH
                    elif confidence_score >= 70:
                        lead.email_confidence = models.EmailConfidence.MEDIUM
                    else:
                        lead.email_confidence = models.EmailConfidence.LOW
                    
                    lead.updated_at = datetime.utcnow()
                    db.commit()
                    
                    return {
                        "lead_id": lead_id,
                        "email": email,
                        "confidence": confidence_score,
                        "confidence_level": lead.email_confidence.value,
                        "domain": result.get("domain"),
                        "source": "indexed",
                        "enriched": True
                    }
            else:
                # Fallback: Try to find a likely email pattern using company name if available
                print(f"      🔄 No indexed emails found, trying pattern generation")
                company_name = lead.company_name or "contact"
                
                # Try to find email with company name as reference
                try:
                    pattern_result = await hunter.find_email(
                        domain=domain,
                        full_name=company_name
                    )
                    
                    if pattern_result and pattern_result.get("email"):
                        email = pattern_result["email"]
                        confidence_score = pattern_result.get("confidence", 50)
                        
                        # Update lead with found email
                        lead.email_found = email
                        
                        # Map confidence
                        if confidence_score >= 90:
                            lead.email_confidence = models.EmailConfidence.HIGH
                        elif confidence_score >= 70:
                            lead.email_confidence = models.EmailConfidence.MEDIUM
                        else:
                            lead.email_confidence = models.EmailConfidence.LOW
                        
                        lead.updated_at = datetime.utcnow()
                        db.commit()
                        
                        print(f"      ✅ Generated email: {email} (confidence: {confidence_score})")
                        
                        return {
                            "lead_id": lead_id,
                            "email": email,
                            "confidence": confidence_score,
                            "confidence_level": lead.email_confidence.value,
                            "domain": domain,
                            "source": "pattern",
                            "enriched": True
                        }
                except Exception as pattern_err:
                    print(f"      ℹ️  Pattern generation also failed: {str(pattern_err)}")
            
            return {
                "lead_id": lead_id,
                "error": "No emails found for this domain"
            }
                
        except Exception as e:
            print(f"      ❌ Exception: {str(e)}")
            return {
                "lead_id": lead_id,
                "error": str(e)
            }


async def bulk_enrich_emails(
    lead_ids: List[int],
    db: Session,
    force: bool = False
) -> List[Dict[str, Any]]:
    """
    Enrich multiple leads with email information.
    
    Args:
        lead_ids: List of lead IDs to enrich
        db: Database session
        force: Force re-enrichment
        
    Returns:
        List of enrichment results
    """
    results = []
    print(f"   📝 Processing {len(lead_ids)} leads for bulk enrichment")
    
    for i, lead_id in enumerate(lead_ids, 1):
        print(f"   📧 Enriching lead {i}/{len(lead_ids)} (ID: {lead_id})")
        try:
            result = await enrich_lead_email(lead_id, db, force)
            results.append(result)
            print(f"      ✓ Result: {result.get('email') or result.get('error', 'Unknown')}")
        except Exception as e:
            print(f"      ✗ Exception: {str(e)}")
            results.append({
                "lead_id": lead_id,
                "error": str(e)
            })
    
    return results
