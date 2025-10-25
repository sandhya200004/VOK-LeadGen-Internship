"""
Instagram Profile Scraper

Extracts business information from Instagram profiles including:
- Profile bio and description
- Contact information (email, phone)
- Follower/following counts
- Business category
- External links
"""

from typing import Dict, List, Any, Optional
from playwright.async_api import Page, TimeoutError as PlaywrightTimeout
import asyncio
import re
from app.scraper.base.scraper import BaseScraper
from app import models


class InstagramScraper(BaseScraper):
    """Scraper for extracting business data from Instagram profiles."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.base_url = "https://www.instagram.com"
        self.is_logged_in = False
    
    async def login(self, username: Optional[str] = None, password: Optional[str] = None) -> bool:
        """
        Log into Instagram.
        
        Args:
            username: Instagram username
            password: Instagram password
            
        Returns:
            bool: True if login successful
        """
        if not username or not password:
            print("Instagram credentials not provided - using logged-out scraping")
            return False
        
        try:
            self.update_job_status(
                models.JobStatus.RUNNING,
                "Logging into Instagram..."
            )
            
            # Navigate to login page
            await self.page.goto(f"{self.base_url}/accounts/login/", wait_until="domcontentloaded")
            await asyncio.sleep(3)
            
            # Fill in credentials
            await self.page.fill('input[name="username"]', username)
            await self.page.fill('input[name="password"]', password)
            
            # Click login button
            await self.page.click('button[type="submit"]')
            await asyncio.sleep(4)
            
            # Handle "Save Your Login Info" prompt
            try:
                not_now = await self.page.wait_for_selector(
                    'button:has-text("Not Now")',
                    timeout=5000
                )
                await not_now.click()
                await asyncio.sleep(1)
            except PlaywrightTimeout:
                pass
            
            # Check if login was successful
            current_url = self.page.url
            if "login" not in current_url:
                self.is_logged_in = True
                return True
            else:
                print("Login may have failed - check credentials")
                return False
                
        except Exception as e:
            print(f"Error during Instagram login: {str(e)}")
            return False
    
    async def scrape(
        self,
        query: str,
        max_results: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Search Instagram and extract profile information.
        
        Args:
            query: Search query or hashtag
            max_results: Maximum number of profiles to scrape
            
        Returns:
            List of lead data dictionaries
        """
        self.update_job_status(
            models.JobStatus.RUNNING,
            f"Searching Instagram for: {query}"
        )
        
        try:
            # For Instagram, we'll search for hashtags or direct profiles
            if query.startswith('#'):
                results = await self._scrape_hashtag(query, max_results)
            elif query.startswith('@'):
                # Direct profile
                username = query[1:]
                profile_data = await self.scrape_profile(username)
                results = [profile_data] if profile_data else []
            else:
                # Search for profiles
                results = await self._search_profiles(query, max_results)
            
            self.results = results
            
            # Save to database
            if self.results:
                self.save_results_to_db()
            
            self.update_job_status(
                models.JobStatus.COMPLETED,
                f"Successfully scraped {len(self.results)} profiles"
            )
            
            return self.results
            
        except Exception as e:
            error_msg = f"Error during Instagram scraping: {str(e)}"
            self.update_job_status(models.JobStatus.FAILED, error_msg)
            raise
    
    async def _search_profiles(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        """
        Search for profiles using Instagram search.
        
        Args:
            query: Search query
            max_results: Maximum profiles to extract
            
        Returns:
            List of lead data dictionaries
        """
        leads = []
        
        try:
            # Navigate to explore/tags page (Instagram doesn't have public search API)
            # We'll use hashtag search as a workaround
            search_tag = query.replace(' ', '').lower()
            await self.page.goto(
                f"{self.base_url}/explore/tags/{search_tag}/",
                wait_until="domcontentloaded"
            )
            await asyncio.sleep(3)
            
            # Get top posts and extract profile usernames
            usernames = await self._extract_usernames_from_posts(max_results)
            
            # Scrape each profile
            for i, username in enumerate(usernames[:max_results]):
                try:
                    profile_data = await self.scrape_profile(username)
                    if profile_data:
                        leads.append(profile_data)
                        self.update_job_status(
                            models.JobStatus.RUNNING,
                            f"Extracted {len(leads)}/{max_results} profiles"
                        )
                    
                    await asyncio.sleep(2)  # Rate limiting
                    
                except Exception as e:
                    print(f"Error scraping profile {username}: {str(e)}")
                    continue
            
        except Exception as e:
            print(f"Error searching profiles: {str(e)}")
        
        return leads
    
    async def _scrape_hashtag(self, hashtag: str, max_results: int) -> List[Dict[str, Any]]:
        """
        Scrape profiles from a hashtag page.
        
        Args:
            hashtag: Hashtag to search (with or without #)
            max_results: Maximum profiles to extract
            
        Returns:
            List of lead data dictionaries
        """
        tag = hashtag.replace('#', '')
        return await self._search_profiles(tag, max_results)
    
    async def _extract_usernames_from_posts(self, max_count: int) -> List[str]:
        """Extract unique usernames from posts on current page."""
        usernames = set()
        
        try:
            # Get all post links
            post_links = await self.page.query_selector_all('article a[href*="/p/"]')
            
            for link in post_links[:max_count * 2]:  # Get extra in case of duplicates
                try:
                    # Click to open post
                    await link.click()
                    await asyncio.sleep(1.5)
                    
                    # Extract username from post
                    username_elem = await self.page.query_selector('header a')
                    if username_elem:
                        username = await username_elem.inner_text()
                        if username:
                            usernames.add(username.strip())
                    
                    # Close post
                    close_btn = await self.page.query_selector('svg[aria-label="Close"]')
                    if close_btn:
                        await close_btn.click()
                    await asyncio.sleep(1)
                    
                    if len(usernames) >= max_count:
                        break
                        
                except Exception as e:
                    print(f"Error extracting username: {str(e)}")
                    continue
            
        except Exception as e:
            print(f"Error extracting usernames from posts: {str(e)}")
        
        return list(usernames)
    
    async def scrape_profile(self, username: str) -> Optional[Dict[str, Any]]:
        """
        Scrape a specific Instagram profile.
        
        Args:
            username: Instagram username (without @)
            
        Returns:
            Lead data dictionary or None
        """
        try:
            # Navigate to profile
            profile_url = f"{self.base_url}/{username}/"
            await self.page.goto(profile_url, wait_until="domcontentloaded")
            await asyncio.sleep(2)
            
            # Extract profile data
            profile_data = await self._extract_profile_data(username, profile_url)
            
            return profile_data
            
        except Exception as e:
            print(f"Error scraping Instagram profile {username}: {str(e)}")
            return None
    
    async def _extract_profile_data(
        self,
        username: str,
        profile_url: str
    ) -> Optional[Dict[str, Any]]:
        """
        Extract data from Instagram profile page.
        
        Args:
            username: Instagram username
            profile_url: Full profile URL
            
        Returns:
            Lead data dictionary or None
        """
        try:
            # Extract display name
            name_elem = await self.page.query_selector('section h2')
            name = await name_elem.inner_text() if name_elem else username
            
            # Extract bio
            bio_elem = await self.page.query_selector('section h1 + div')
            bio = await bio_elem.inner_text() if bio_elem else None
            
            # Extract category (business account)
            category_elem = await self.page.query_selector('div.x1lliihq.x1plvlek')
            category = await category_elem.inner_text() if category_elem else None
            
            # Extract email from bio or contact button
            email = self._extract_email_from_text(bio) if bio else None
            
            # Extract phone from bio
            phone = self._extract_phone_from_text(bio) if bio else None
            
            # Extract website/external link
            website = await self._extract_website()
            
            # Extract follower count
            followers = await self._extract_follower_count()
            
            # Try to extract location from bio
            city, area = self._extract_location_from_bio(bio)
            
            # Create lead data
            lead_data = {
                "company_name": name or username,
                "contact_name": name,
                "website": website,
                "location_city": city,
                "location_area": area,
                "phone_public": phone,
                "email_found": email,
                "source": models.LeadSource.INSTAGRAM,
                "source_url": profile_url,
                "outreach_status": models.OutreachStatus.NOT_CONTACTED,
                "notes": f"Instagram: @{username}\nCategory: {category}\nFollowers: {followers}\nBio: {bio}"
                if category else f"Instagram: @{username}\nBio: {bio}",
            }
            
            return lead_data
            
        except Exception as e:
            print(f"Error extracting profile data: {str(e)}")
            return None
    
    async def _extract_website(self) -> Optional[str]:
        """Extract website URL from profile."""
        try:
            # Look for external link
            link_elem = await self.page.query_selector('a[href*="l.instagram.com"]')
            if link_elem:
                url = await link_elem.get_attribute('href')
                return url
            
            # Alternative: direct link in bio
            link_elem = await self.page.query_selector('a[target="_blank"][rel*="nofollow"]')
            if link_elem:
                url = await link_elem.get_attribute('href')
                return url
                
        except Exception:
            pass
        return None
    
    async def _extract_follower_count(self) -> Optional[str]:
        """Extract follower count."""
        try:
            follower_elem = await self.page.query_selector('a[href*="/followers/"] span')
            if follower_elem:
                count = await follower_elem.get_attribute('title')
                if not count:
                    count = await follower_elem.inner_text()
                return count
        except Exception:
            pass
        return None
    
    def _extract_email_from_text(self, text: Optional[str]) -> Optional[str]:
        """Extract email address from text."""
        if not text:
            return None
        
        # Email pattern
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        match = re.search(email_pattern, text)
        
        if match:
            return match.group(0)
        
        return None
    
    def _extract_phone_from_text(self, text: Optional[str]) -> Optional[str]:
        """Extract phone number from text."""
        if not text:
            return None
        
        # Phone pattern (various formats)
        phone_pattern = r'[\+]?[(]?[0-9]{1,4}[)]?[-\s\.]?[(]?[0-9]{1,4}[)]?[-\s\.]?[0-9]{1,4}[-\s\.]?[0-9]{1,9}'
        match = re.search(phone_pattern, text)
        
        if match:
            phone = match.group(0)
            # Check if it looks valid (at least 7 digits)
            if len(re.sub(r'[^\d]', '', phone)) >= 7:
                return phone
        
        return None
    
    def _extract_location_from_bio(self, bio: Optional[str]) -> tuple[Optional[str], Optional[str]]:
        """
        Try to extract location from bio text.
        
        Args:
            bio: Profile bio text
            
        Returns:
            Tuple of (city, state/country)
        """
        if not bio:
            return None, None
        
        # Look for common location patterns
        # Format: "City, State" or "City, Country"
        location_pattern = r'📍\s*([A-Za-z\s]+),\s*([A-Za-z\s]+)'
        match = re.search(location_pattern, bio)
        
        if match:
            return match.group(1).strip(), match.group(2).strip()
        
        # Try without emoji
        location_pattern = r'\b([A-Za-z\s]+),\s*(CA|NY|TX|FL|UK|USA|United States)\b'
        match = re.search(location_pattern, bio)
        
        if match:
            return match.group(1).strip(), match.group(2).strip()
        
        return None, None
    
    async def scrape_business_profiles(
        self,
        category: str,
        max_results: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Scrape business profiles by category.
        
        Args:
            category: Business category (e.g., "restaurant", "fitness")
            max_results: Maximum profiles to scrape
            
        Returns:
            List of lead data dictionaries
        """
        self.update_job_status(
            models.JobStatus.RUNNING,
            f"Searching for {category} business profiles"
        )
        
        # Use hashtag search for category
        return await self._scrape_hashtag(f"#{category}business", max_results)
