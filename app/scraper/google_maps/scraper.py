"""
Google Maps Business Scraper

Extracts business information from Google Maps including:
- Business name and category
- Address and location details
- Phone numbers and website
- Reviews and ratings
- Business hours
"""

from typing import Dict, List, Any, Optional
from playwright.async_api import Page, TimeoutError as PlaywrightTimeout
import asyncio
import re
from app.scraper.base.scraper import BaseScraper
from app import models


class GoogleMapsScraper(BaseScraper):
    """Scraper for extracting business data from Google Maps."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.base_url = "https://www.google.com/maps"
    
    async def login(self) -> bool:
        """
        Google Maps doesn't require login for basic searches.
        
        Returns:
            bool: Always returns True
        """
        return True
    
    async def scrape(
        self,
        query: str,
        max_results: int = 50,
        location: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Search Google Maps and extract business information.
        
        Args:
            query: Search query (e.g., "coffee shops", "restaurants")
            max_results: Maximum number of results to scrape
            location: Optional location to search in
            
        Returns:
            List of business data dictionaries
        """
        self.update_job_status(
            models.JobStatus.RUNNING,
            f"Searching Google Maps for: {query}"
        )
        
        try:
            # Navigate to Google Maps
            await self.page.goto(self.base_url, wait_until="domcontentloaded")
            await asyncio.sleep(2)
            
            # Perform search
            search_query = f"{query} {location}" if location else query
            await self._perform_search(search_query)
            
            # Wait for results to load
            await asyncio.sleep(3)
            
            # Extract business listings
            businesses = await self._extract_businesses(max_results)
            
            self.results = businesses
            
            # Save to database
            if self.results:
                self.save_results_to_db()
            
            self.update_job_status(
                models.JobStatus.COMPLETED,
                f"Successfully scraped {len(self.results)} businesses"
            )
            
            return self.results
            
        except Exception as e:
            error_msg = f"Error during Google Maps scraping: {str(e)}"
            self.update_job_status(models.JobStatus.FAILED, error_msg)
            raise
    
    async def _perform_search(self, query: str) -> None:
        """Execute search on Google Maps."""
        try:
            # Find and fill search box
            search_box = await self.page.wait_for_selector(
                'input[id="searchboxinput"]',
                timeout=10000
            )
            await search_box.fill(query)
            await asyncio.sleep(0.5)
            
            # Click search button
            search_button = await self.page.query_selector('button[id="searchbox-searchbutton"]')
            if search_button:
                await search_button.click()
            else:
                await search_box.press("Enter")
            
            await asyncio.sleep(2)
            
        except PlaywrightTimeout:
            raise Exception("Could not find Google Maps search box")
    
    async def _extract_businesses(self, max_results: int) -> List[Dict[str, Any]]:
        """
        Extract business information from search results.
        
        Args:
            max_results: Maximum number of businesses to extract
            
        Returns:
            List of business data dictionaries
        """
        businesses = []
        
        try:
            # Wait for results panel
            await self.page.wait_for_selector('div[role="feed"]', timeout=10000)
            
            # Scroll through results to load more
            await self._scroll_results(max_results)
            
            # Get all business cards
            business_cards = await self.page.query_selector_all(
                'div[role="feed"] > div > div > a'
            )
            
            for i, card in enumerate(business_cards[:max_results]):
                if i >= max_results:
                    break
                
                try:
                    # Click on business to open details
                    await card.click()
                    await asyncio.sleep(1.5)
                    
                    # Extract business details
                    business_data = await self._extract_business_details()
                    
                    if business_data:
                        businesses.append(business_data)
                        self.update_job_status(
                            models.JobStatus.RUNNING,
                            f"Extracted {len(businesses)}/{max_results} businesses"
                        )
                    
                    # Rate limiting
                    await asyncio.sleep(1)
                    
                except Exception as e:
                    print(f"Error extracting business {i+1}: {str(e)}")
                    continue
            
        except PlaywrightTimeout:
            print("Timeout waiting for results")
        
        return businesses
    
    async def _scroll_results(self, target_count: int) -> None:
        """Scroll the results panel to load more businesses."""
        try:
            results_panel = await self.page.query_selector('div[role="feed"]')
            
            if not results_panel:
                return
            
            # Scroll multiple times to load more results
            scrolls = min(target_count // 10, 5)  # Max 5 scrolls
            
            for _ in range(scrolls):
                await results_panel.evaluate(
                    '(element) => element.scrollTo(0, element.scrollHeight)'
                )
                await asyncio.sleep(1)
                
        except Exception as e:
            print(f"Error scrolling results: {str(e)}")
    
    async def _extract_business_details(self) -> Optional[Dict[str, Any]]:
        """
        Extract detailed information from a business page.
        
        Returns:
            Dictionary with business data or None if extraction fails
        """
        try:
            # Extract business name
            name_elem = await self.page.query_selector('h1')
            name = await name_elem.inner_text() if name_elem else None
            
            if not name:
                return None
            
            # Extract category
            category_elem = await self.page.query_selector('button[jsaction*="category"]')
            category = await category_elem.inner_text() if category_elem else None
            
            # Extract address
            address = await self._extract_text_by_aria_label("Address")
            
            # Parse address into city and area
            city, area = self._parse_location(address)
            
            # Extract phone
            phone = await self._extract_text_by_aria_label("Phone")
            
            # Extract website
            website = await self._extract_website()
            
            # Extract rating and reviews
            rating_elem = await self.page.query_selector('div[role="img"][aria-label*="stars"]')
            rating_text = await rating_elem.get_attribute('aria-label') if rating_elem else None
            rating = self._parse_rating(rating_text)
            
            # Create lead data matching schema
            business_data = {
                "company_name": name,
                "website": website,
                "location_city": city,
                "location_area": area,
                "phone_public": self._clean_phone(phone),
                "source": models.LeadSource.GOOGLE_MAPS,
                "source_url": self.page.url,
                "outreach_status": models.OutreachStatus.NOT_CONTACTED,
                "notes": f"Category: {category}\nAddress: {address}\nRating: {rating}" if category else None,
            }
            
            return business_data
            
        except Exception as e:
            print(f"Error extracting business details: {str(e)}")
            return None
    
    async def _extract_text_by_aria_label(self, label: str) -> Optional[str]:
        """Extract text from element with specific aria-label."""
        try:
            elem = await self.page.query_selector(f'button[aria-label*="{label}"]')
            if elem:
                text = await elem.inner_text()
                return text.strip() if text else None
        except Exception:
            pass
        return None
    
    async def _extract_website(self) -> Optional[str]:
        """Extract website URL from business page."""
        try:
            website_elem = await self.page.query_selector('a[data-item-id*="authority"]')
            if website_elem:
                url = await website_elem.get_attribute('href')
                return url
        except Exception:
            pass
        return None
    
    def _parse_location(self, address: Optional[str]) -> tuple[Optional[str], Optional[str]]:
        """
        Parse address into city and state/area.
        
        Args:
            address: Full address string
            
        Returns:
            Tuple of (city, state/area)
        """
        if not address:
            return None, None
        
        # Try to extract city and state from address
        # Format: "123 Main St, City, ST 12345"
        parts = [p.strip() for p in address.split(',')]
        
        if len(parts) >= 2:
            city = parts[-2] if len(parts) >= 2 else None
            
            # Extract state from last part (format: "ST 12345")
            state_part = parts[-1] if parts else None
            state = state_part.split()[0] if state_part else None
            
            return city, state
        
        return None, None
    
    def _clean_phone(self, phone: Optional[str]) -> Optional[str]:
        """Clean and format phone number."""
        if not phone:
            return None
        
        # Remove all non-digit characters except + and -
        cleaned = re.sub(r'[^\d+\-() ]', '', phone)
        return cleaned.strip() if cleaned else None
    
    def _parse_rating(self, rating_text: Optional[str]) -> Optional[str]:
        """Parse rating from aria-label text."""
        if not rating_text:
            return None
        
        # Extract number from text like "4.5 stars"
        match = re.search(r'([\d.]+)\s*star', rating_text.lower())
        if match:
            return match.group(1)
        
        return None
    
    async def scrape_by_url(self, url: str) -> Optional[Dict[str, Any]]:
        """
        Scrape a specific business by its Google Maps URL.
        
        Args:
            url: Direct Google Maps URL to a business
            
        Returns:
            Business data dictionary or None
        """
        self.update_job_status(
            models.JobStatus.RUNNING,
            f"Scraping business from URL: {url}"
        )
        
        try:
            await self.page.goto(url, wait_until="domcontentloaded")
            await asyncio.sleep(2)
            
            business_data = await self._extract_business_details()
            
            if business_data:
                self.results = [business_data]
                self.save_results_to_db()
                
                self.update_job_status(
                    models.JobStatus.COMPLETED,
                    "Successfully scraped business"
                )
            
            return business_data
            
        except Exception as e:
            error_msg = f"Error scraping URL: {str(e)}"
            self.update_job_status(models.JobStatus.FAILED, error_msg)
            raise
