"""
Snov.io Email Finder Integration

Provides email discovery and verification using Snov.io API:
- Email finder by name and domain
- Email verification
- Bulk email search
- Drip campaign integration (future)
"""

import os
import aiohttp
from typing import Dict, List, Optional, Any
from datetime import datetime
from app import models
from app.database import SessionLocal


class SnovIOClient:
    """Client for Snov.io email finding API."""
    
    def __init__(
        self,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None
    ):
        """
        Initialize Snov.io client.
        
        Args:
            client_id: Snov.io Client ID (defaults to env variable)
            client_secret: Snov.io Client Secret (defaults to env variable)
        """
        self.client_id = client_id or os.getenv("SNOV_IO_CLIENT_ID")
        self.client_secret = client_secret or os.getenv("SNOV_IO_CLIENT_SECRET")
        self.base_url = "https://api.snov.io/v1"
        self.access_token: Optional[str] = None
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        """Async context manager entry."""
        self.session = aiohttp.ClientSession()
        await self._get_access_token()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.close()
    
    async def _get_access_token(self) -> str:
        """Get OAuth access token from Snov.io."""
        if not self.client_id or not self.client_secret:
            raise ValueError("Snov.io credentials not configured")
        
        data = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret
        }
        
        try:
            async with self.session.post(
                f"{self.base_url}/oauth/access_token",
                json=data
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    self.access_token = result.get("access_token")
                    return self.access_token
                else:
                    raise ValueError("Failed to get Snov.io access token")
                    
        except aiohttp.ClientError as e:
            raise ValueError(f"Network error getting Snov.io token: {str(e)}")
    
    async def find_email(
        self,
        first_name: str,
        last_name: str,
        domain: str
    ) -> Optional[Dict[str, Any]]:
        """
        Find email address for a person.
        
        Args:
            first_name: Person's first name
            last_name: Person's last name
            domain: Company domain
            
        Returns:
            Dictionary with email and confidence
        """
        if not self.access_token:
            await self._get_access_token()
        
        data = {
            "firstName": first_name,
            "lastName": last_name,
            "domain": domain
        }
        
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
        
        try:
            async with self.session.post(
                f"{self.base_url}/get-emails-from-names",
                json=data,
                headers=headers
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    return self._parse_find_email_response(result)
                elif response.status == 401:
                    # Token expired, refresh and retry
                    await self._get_access_token()
                    return await self.find_email(first_name, last_name, domain)
                else:
                    error_data = await response.json()
                    raise ValueError(f"Snov.io API error: {error_data}")
                    
        except aiohttp.ClientError as e:
            raise ValueError(f"Network error calling Snov.io: {str(e)}")
    
    async def verify_email(self, email: str) -> Dict[str, Any]:
        """
        Verify an email address.
        
        Args:
            email: Email address to verify
            
        Returns:
            Dictionary with verification results
        """
        if not self.access_token:
            await self._get_access_token()
        
        data = {"emails": [email]}
        
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
        
        try:
            async with self.session.post(
                f"{self.base_url}/add-emails-to-verification",
                json=data,
                headers=headers
            ) as response:
                if response.status == 200:
                    # Get verification ID
                    result = await response.json()
                    verification_id = result.get("identifier")
                    
                    # Fetch verification results
                    return await self._get_verification_results(verification_id)
                else:
                    error_data = await response.json()
                    raise ValueError(f"Snov.io verification error: {error_data}")
                    
        except aiohttp.ClientError as e:
            raise ValueError(f"Network error verifying email: {str(e)}")
    
    async def _get_verification_results(self, verification_id: str) -> Dict[str, Any]:
        """Get verification results by ID."""
        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }
        
        params = {"id": verification_id}
        
        try:
            async with self.session.get(
                f"{self.base_url}/get-emails-verification-status",
                params=params,
                headers=headers
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    return self._parse_verification_response(result)
                else:
                    raise ValueError("Failed to get verification results")
                    
        except aiohttp.ClientError as e:
            raise ValueError(f"Network error getting verification: {str(e)}")
    
    async def domain_search(
        self,
        domain: str,
        email_type: str = "all",
        limit: int = 100
    ) -> Dict[str, Any]:
        """
        Search emails by domain.
        
        Args:
            domain: Company domain
            email_type: Type filter ("all", "personal", "generic")
            limit: Maximum results
            
        Returns:
            Dictionary with found emails
        """
        if not self.access_token:
            await self._get_access_token()
        
        data = {
            "domain": domain,
            "type": email_type,
            "limit": limit
        }
        
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
        
        try:
            async with self.session.post(
                f"{self.base_url}/domain-emails-with-info",
                json=data,
                headers=headers
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    return self._parse_domain_search_response(result)
                else:
                    error_data = await response.json()
                    raise ValueError(f"Snov.io domain search error: {error_data}")
                    
        except aiohttp.ClientError as e:
            raise ValueError(f"Network error searching domain: {str(e)}")
    
    async def get_profile_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """
        Get social profile information by email.
        
        Args:
            email: Email address
            
        Returns:
            Dictionary with profile information
        """
        if not self.access_token:
            await self._get_access_token()
        
        data = {"email": email}
        
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
        
        try:
            async with self.session.post(
                f"{self.base_url}/get-profile-by-email",
                json=data,
                headers=headers
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    return result.get("data")
                else:
                    return None
                    
        except aiohttp.ClientError:
            return None
    
    def _parse_find_email_response(self, data: Dict) -> Optional[Dict[str, Any]]:
        """Parse find email API response."""
        if not data or "data" not in data:
            return None
        
        email_data = data["data"]
        
        if not email_data or not email_data.get("emails"):
            return None
        
        # Get first email result
        first_email = email_data["emails"][0] if email_data["emails"] else None
        
        if not first_email:
            return None
        
        return {
            "email": first_email.get("email"),
            "confidence": first_email.get("confidence", 0),
            "first_name": email_data.get("firstName"),
            "last_name": email_data.get("lastName"),
            "company": email_data.get("companyName"),
            "position": first_email.get("position"),
            "sources": first_email.get("sources", [])
        }
    
    def _parse_verification_response(self, data: Dict) -> Dict[str, Any]:
        """Parse verification API response."""
        if not data or "data" not in data:
            return {"status": "unknown"}
        
        verification_data = data["data"]
        
        if isinstance(verification_data, list) and len(verification_data) > 0:
            result = verification_data[0]
            
            return {
                "email": result.get("email"),
                "status": result.get("status"),
                "result": result.get("result"),
                "valid": result.get("result") == "valid",
                "smtp_check": result.get("smtp_check"),
                "catch_all": result.get("catch_all"),
                "disposable": result.get("disposable")
            }
        
        return {"status": "unknown"}
    
    def _parse_domain_search_response(self, data: Dict) -> Dict[str, Any]:
        """Parse domain search API response."""
        emails = data.get("emails", [])
        
        parsed_emails = []
        for email_info in emails:
            parsed_emails.append({
                "email": email_info.get("email"),
                "first_name": email_info.get("firstName"),
                "last_name": email_info.get("lastName"),
                "position": email_info.get("position"),
                "status": email_info.get("status"),
                "social_url": email_info.get("socialUrl")
            })
        
        return {
            "domain": data.get("domain"),
            "company_name": data.get("companyName"),
            "emails": parsed_emails,
            "total_emails": len(parsed_emails)
        }


async def enrich_lead_email_snov(
    lead_id: int,
    db: SessionLocal,
    force: bool = False
) -> Optional[Dict[str, Any]]:
    """
    Enrich a lead with email using Snov.io.
    
    Args:
        lead_id: Lead database ID
        db: Database session
        force: Force re-enrichment
        
    Returns:
        Dictionary with enrichment results
    """
    # Get lead from database
    lead = db.query(models.Lead).filter(models.Lead.id == lead_id).first()
    
    if not lead:
        raise ValueError(f"Lead {lead_id} not found")
    
    # Skip if already has email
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
        domain = lead.website.replace("http://", "").replace("https://", "")
        domain = domain.split("/")[0].replace("www.", "")
    
    if not domain:
        return {
            "lead_id": lead_id,
            "error": "No domain available"
        }
    
    # Parse contact name
    if not lead.contact_name:
        return {
            "lead_id": lead_id,
            "error": "No contact name available"
        }
    
    name_parts = lead.contact_name.strip().split()
    if len(name_parts) < 2:
        return {
            "lead_id": lead_id,
            "error": "Invalid contact name format"
        }
    
    first_name = name_parts[0]
    last_name = name_parts[-1]
    
    # Use Snov.io to find email
    async with SnovIOClient() as snov:
        try:
            result = await snov.find_email(first_name, last_name, domain)
            
            if result and result.get("email"):
                # Update lead
                lead.email_found = result["email"]
                
                # Map confidence
                confidence_score = result.get("confidence", 0)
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
                    "email": result["email"],
                    "confidence": confidence_score,
                    "enriched": True
                }
            else:
                return {
                    "lead_id": lead_id,
                    "error": "No email found"
                }
                
        except Exception as e:
            return {
                "lead_id": lead_id,
                "error": str(e)
            }
