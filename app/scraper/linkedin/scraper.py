"""
LinkedIn Profile and Company Scraper

Extracts professional information from LinkedIn including:
- Personal profiles (name, title, location, experience)
- Company pages (name, industry, size, description)
- Contact information when available
- Employee lists and job postings
"""

from typing import Dict, List, Any, Optional
from playwright.async_api import Page, TimeoutError as PlaywrightTimeout
import asyncio
import re
from app.scraper.base.scraper import BaseScraper
from app import models


class LinkedInScraper(BaseScraper):
    """Scraper for extracting data from LinkedIn profiles and companies."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.base_url = "https://www.linkedin.com"
        self.is_logged_in = False
    
    async def login(self, email: Optional[str] = None, password: Optional[str] = None) -> bool:
        """
        Log into LinkedIn.
        
        Args:
            email: LinkedIn email/username
            password: LinkedIn password
            
        Returns:
            bool: True if login successful
        """
        if not email or not password:
            print("LinkedIn credentials not provided - using logged-out scraping")
            return False
        
        try:
            self.update_job_status(
                models.JobStatus.RUNNING,
                "Logging into LinkedIn..."
            )
            
            # Navigate to login page
            await self.page.goto(f"{self.base_url}/login", wait_until="domcontentloaded")
            await asyncio.sleep(2)
            
            # Fill in credentials
            await self.page.fill('input[id="username"]', email)
            await self.page.fill('input[id="password"]', password)
            
            # Click login button
            await self.page.click('button[type="submit"]')
            await asyncio.sleep(3)
            
            # Check if login was successful
            current_url = self.page.url
            if "feed" in current_url or "mynetwork" in current_url:
                self.is_logged_in = True
                return True
            else:
                print("Login may have failed - check credentials")
                return False
                
        except Exception as e:
            print(f"Error during LinkedIn login: {str(e)}")
            return False
    
    async def scrape(
        self,
        query: str,
        max_results: int = 50,
        search_type: str = "people"
    ) -> List[Dict[str, Any]]:
        """
        Search LinkedIn and extract profile/company information.
        
        Args:
            query: Search query (e.g., "CEO at tech companies")
            max_results: Maximum number of results to scrape
            search_type: Type of search - "people" or "companies"
            
        Returns:
            List of lead data dictionaries
        """
        self.update_job_status(
            models.JobStatus.RUNNING,
            f"Searching LinkedIn for: {query}"
        )
        
        try:
            # Perform search
            search_url = self._build_search_url(query, search_type)
            await self.page.goto(search_url, wait_until="domcontentloaded")
            await asyncio.sleep(3)
            
            # Extract results based on type
            if search_type == "people":
                results = await self._extract_people_results(max_results)
            else:
                results = await self._extract_company_results(max_results)
            
            self.results = results
            
            # Save to database
            if self.results:
                self.save_results_to_db()
            
            self.update_job_status(
                models.JobStatus.COMPLETED,
                f"Successfully scraped {len(self.results)} results"
            )
            
            return self.results
            
        except Exception as e:
            error_msg = f"Error during LinkedIn scraping: {str(e)}"
            self.update_job_status(models.JobStatus.FAILED, error_msg)
            raise
    
    def _build_search_url(self, query: str, search_type: str) -> str:
        """Build LinkedIn search URL."""
        encoded_query = query.replace(" ", "%20")
        
        if search_type == "companies":
            return f"{self.base_url}/search/results/companies/?keywords={encoded_query}"
        else:
            return f"{self.base_url}/search/results/people/?keywords={encoded_query}"
    
    async def _extract_people_results(self, max_results: int) -> List[Dict[str, Any]]:
        """
        Extract people profile data from search results.
        
        Args:
            max_results: Maximum number of profiles to extract
            
        Returns:
            List of lead data dictionaries
        """
        leads = []
        
        try:
            # Scroll to load results
            await self._scroll_search_results(max_results)
            
            # Get all result cards
            result_cards = await self.page.query_selector_all(
                'li.reusable-search__result-container'
            )
            
            for i, card in enumerate(result_cards[:max_results]):
                if i >= max_results:
                    break
                
                try:
                    lead_data = await self._extract_person_card(card)
                    
                    if lead_data:
                        leads.append(lead_data)
                        self.update_job_status(
                            models.JobStatus.RUNNING,
                            f"Extracted {len(leads)}/{max_results} profiles"
                        )
                    
                    await asyncio.sleep(0.5)
                    
                except Exception as e:
                    print(f"Error extracting profile {i+1}: {str(e)}")
                    continue
            
        except Exception as e:
            print(f"Error extracting people results: {str(e)}")
        
        return leads
    
    async def _extract_person_card(self, card) -> Optional[Dict[str, Any]]:
        """Extract data from a person result card."""
        try:
            # Extract name
            name_elem = await card.query_selector('span[aria-hidden="true"]')
            name = await name_elem.inner_text() if name_elem else None
            
            # Extract title/headline
            title_elem = await card.query_selector('.entity-result__primary-subtitle')
            title = await title_elem.inner_text() if title_elem else None
            
            # Extract location
            location_elem = await card.query_selector('.entity-result__secondary-subtitle')
            location = await location_elem.inner_text() if location_elem else None
            
            # Parse location into city and area
            city, area = self._parse_location(location)
            
            # Extract profile URL
            link_elem = await card.query_selector('a.app-aware-link')
            profile_url = await link_elem.get_attribute('href') if link_elem else None
            
            # Clean LinkedIn URL
            if profile_url:
                profile_url = profile_url.split('?')[0]  # Remove query params
            
            # Extract company from title if possible
            company = self._extract_company_from_title(title)
            
            # Create lead data
            lead_data = {
                "contact_name": name,
                "contact_title": title,
                "company_name": company if company else name,  # Use name as fallback
                "location_city": city,
                "location_area": area,
                "linkedin_url": profile_url,
                "source": models.LeadSource.LINKEDIN,
                "source_url": profile_url,
                "outreach_status": models.OutreachStatus.NOT_CONTACTED,
                "notes": f"Found via LinkedIn search\nLocation: {location}" if location else None,
            }
            
            return lead_data
            
        except Exception as e:
            print(f"Error extracting person card: {str(e)}")
            return None
    
    async def _extract_company_results(self, max_results: int) -> List[Dict[str, Any]]:
        """
        Extract company data from search results.
        
        Args:
            max_results: Maximum number of companies to extract
            
        Returns:
            List of lead data dictionaries
        """
        leads = []
        
        try:
            # Scroll to load results
            await self._scroll_search_results(max_results)
            
            # Get all result cards
            result_cards = await self.page.query_selector_all(
                'li.reusable-search__result-container'
            )
            
            for i, card in enumerate(result_cards[:max_results]):
                if i >= max_results:
                    break
                
                try:
                    lead_data = await self._extract_company_card(card)
                    
                    if lead_data:
                        leads.append(lead_data)
                        self.update_job_status(
                            models.JobStatus.RUNNING,
                            f"Extracted {len(leads)}/{max_results} companies"
                        )
                    
                    await asyncio.sleep(0.5)
                    
                except Exception as e:
                    print(f"Error extracting company {i+1}: {str(e)}")
                    continue
            
        except Exception as e:
            print(f"Error extracting company results: {str(e)}")
        
        return leads
    
    async def _extract_company_card(self, card) -> Optional[Dict[str, Any]]:
        """Extract data from a company result card."""
        try:
            # Extract company name
            name_elem = await card.query_selector('span[aria-hidden="true"]')
            name = await name_elem.inner_text() if name_elem else None
            
            # Extract industry/tagline
            tagline_elem = await card.query_selector('.entity-result__primary-subtitle')
            industry = await tagline_elem.inner_text() if tagline_elem else None
            
            # Extract location
            location_elem = await card.query_selector('.entity-result__secondary-subtitle')
            location = await location_elem.inner_text() if location_elem else None
            
            # Parse location
            city, area = self._parse_location(location)
            
            # Extract LinkedIn URL
            link_elem = await card.query_selector('a.app-aware-link')
            linkedin_url = await link_elem.get_attribute('href') if link_elem else None
            
            # Clean URL
            if linkedin_url:
                linkedin_url = linkedin_url.split('?')[0]
            
            # Create lead data
            lead_data = {
                "company_name": name,
                "location_city": city,
                "location_area": area,
                "linkedin_url": linkedin_url,
                "source": models.LeadSource.LINKEDIN,
                "source_url": linkedin_url,
                "outreach_status": models.OutreachStatus.NOT_CONTACTED,
                "notes": f"Industry: {industry}\nLocation: {location}" if industry else None,
            }
            
            return lead_data
            
        except Exception as e:
            print(f"Error extracting company card: {str(e)}")
            return None
    
    async def _scroll_search_results(self, target_count: int) -> None:
        """Scroll search results to load more items."""
        try:
            scrolls = min(target_count // 10, 5)  # Max 5 scrolls
            
            for _ in range(scrolls):
                await self.page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
                await asyncio.sleep(2)
                
        except Exception as e:
            print(f"Error scrolling results: {str(e)}")
    
    def _parse_location(self, location: Optional[str]) -> tuple[Optional[str], Optional[str]]:
        """
        Parse location string into city and state/country.
        
        Args:
            location: Location string (e.g., "San Francisco, CA" or "London, UK")
            
        Returns:
            Tuple of (city, state/country)
        """
        if not location:
            return None, None
        
        parts = [p.strip() for p in location.split(',')]
        
        if len(parts) >= 2:
            city = parts[0]
            area = parts[1]
            return city, area
        elif len(parts) == 1:
            return parts[0], None
        
        return None, None
    
    def _extract_company_from_title(self, title: Optional[str]) -> Optional[str]:
        """
        Extract company name from job title.
        
        Args:
            title: Job title (e.g., "CEO at Acme Corp")
            
        Returns:
            Company name or None
        """
        if not title:
            return None
        
        # Look for "at Company" pattern
        match = re.search(r'\s+at\s+(.+?)(?:\s*\||$)', title, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        
        return None
    
    async def scrape_profile(self, profile_url: str) -> Optional[Dict[str, Any]]:
        """
        Scrape a specific LinkedIn profile by URL.
        
        Args:
            profile_url: Direct LinkedIn profile URL
            
        Returns:
            Lead data dictionary or None
        """
        self.update_job_status(
            models.JobStatus.RUNNING,
            f"Scraping profile: {profile_url}"
        )
        
        try:
            await self.page.goto(profile_url, wait_until="domcontentloaded")
            await asyncio.sleep(3)
            
            # Extract profile data
            lead_data = await self._extract_full_profile()
            
            if lead_data:
                self.results = [lead_data]
                self.save_results_to_db()
                
                self.update_job_status(
                    models.JobStatus.COMPLETED,
                    "Successfully scraped profile"
                )
            
            return lead_data
            
        except Exception as e:
            error_msg = f"Error scraping profile: {str(e)}"
            self.update_job_status(models.JobStatus.FAILED, error_msg)
            raise
    
    async def _extract_full_profile(self) -> Optional[Dict[str, Any]]:
        """Extract detailed data from a full profile page."""
        try:
            # Extract name
            name_elem = await self.page.query_selector('h1.text-heading-xlarge')
            name = await name_elem.inner_text() if name_elem else None
            
            # Extract title
            title_elem = await self.page.query_selector('div.text-body-medium')
            title = await title_elem.inner_text() if title_elem else None
            
            # Extract location
            location_elem = await self.page.query_selector('span.text-body-small.inline')
            location = await location_elem.inner_text() if location_elem else None
            
            city, area = self._parse_location(location)
            
            # Try to extract contact info (if available)
            email = await self._try_extract_email()
            phone = await self._try_extract_phone()
            
            # Create lead data
            lead_data = {
                "contact_name": name,
                "contact_title": title,
                "company_name": name,  # Will be updated if company found
                "location_city": city,
                "location_area": area,
                "linkedin_url": self.page.url,
                "email_found": email,
                "phone_public": phone,
                "source": models.LeadSource.LINKEDIN,
                "source_url": self.page.url,
                "outreach_status": models.OutreachStatus.NOT_CONTACTED,
            }
            
            return lead_data
            
        except Exception as e:
            print(f"Error extracting full profile: {str(e)}")
            return None
    
    async def _try_extract_email(self) -> Optional[str]:
        """Try to extract email from contact info section."""
        try:
            # Click contact info if available
            contact_button = await self.page.query_selector('a[href*="overlay/contact-info"]')
            if contact_button:
                await contact_button.click()
                await asyncio.sleep(1)
                
                # Look for email
                email_elem = await self.page.query_selector('a[href^="mailto:"]')
                if email_elem:
                    email = await email_elem.inner_text()
                    # Close modal
                    close_btn = await self.page.query_selector('button[data-test-modal-close-btn]')
                    if close_btn:
                        await close_btn.click()
                    return email.strip()
        except Exception:
            pass
        return None
    
    async def _try_extract_phone(self) -> Optional[str]:
        """Try to extract phone from contact info section."""
        try:
            phone_elem = await self.page.query_selector('span.t-14.t-black.t-normal')
            if phone_elem:
                text = await phone_elem.inner_text()
                # Check if it looks like a phone number
                if re.search(r'[\d\+\-\(\) ]{7,}', text):
                    return text.strip()
        except Exception:
            pass
        return None
