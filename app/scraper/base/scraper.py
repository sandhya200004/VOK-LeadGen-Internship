"""
Abstract base scraper class.

All scrapers inherit from this class for consistent interface and common functionality.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
import asyncio
import random
from datetime import datetime
from playwright.async_api import async_playwright, Browser, Page
from sqlalchemy.orm import Session

from config.config import settings
from app.scraper.base.rate_limiter import RateLimiter
from app.scraper.base.proxy_manager import ProxyManager
from app import models, crud, schemas


class BaseScraper(ABC):
    """
    Abstract base class for all scrapers.
    
    Provides common functionality:
    - Browser management with Playwright
    - Rate limiting
    - Proxy rotation
    - Error handling and retries
    - Data validation and storage
    """
    
    def __init__(self, db: Session, job_id: Optional[int] = None):
        """
        Initialize scraper.
        
        Args:
            db: Database session
            job_id: Optional scraping job ID for tracking
        """
        self.db = db
        self.job_id = job_id
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.rate_limiter = RateLimiter(
            min_delay=settings.scraper.delay_min,
            max_delay=settings.scraper.delay_max
        )
        self.proxy_manager = ProxyManager()
        self.results: List[Dict[str, Any]] = []
        
    async def __aenter__(self):
        """Async context manager entry."""
        await self.initialize()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.cleanup()
    
    async def initialize(self):
        """Initialize browser and page."""
        playwright = await async_playwright().start()
        
        # Browser launch options
        launch_options = {
            "headless": True,
            "args": [
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
                "--no-sandbox",
            ]
        }
        
        # Add proxy if available
        proxy = self.proxy_manager.get_proxy()
        if proxy:
            launch_options["proxy"] = {
                "server": f"http://{proxy['host']}:{proxy['port']}"
            }
        
        self.browser = await playwright.chromium.launch(**launch_options)
        
        # Create context with realistic settings
        context = await self.browser.new_context(
            user_agent=settings.scraper.user_agent,
            viewport={"width": 1920, "height": 1080},
            locale="en-US",
        )
        
        # Create page
        self.page = await context.new_page()
        
        # Remove webdriver flag
        await self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            })
        """)
    
    async def cleanup(self):
        """Close browser and clean up resources."""
        if self.page:
            await self.page.close()
        if self.browser:
            await self.browser.close()
    
    async def random_delay(self):
        """Add random delay between requests."""
        await self.rate_limiter.wait()
    
    async def retry_on_failure(self, func, max_retries: int = None, *args, **kwargs):
        """
        Retry a function on failure.
        
        Args:
            func: Async function to retry
            max_retries: Maximum number of retries
            *args, **kwargs: Arguments to pass to function
            
        Returns:
            Function result
            
        Raises:
            Last exception if all retries fail
        """
        if max_retries is None:
            max_retries = settings.scraper.max_retries
        
        last_exception = None
        
        for attempt in range(max_retries):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                last_exception = e
                if attempt < max_retries - 1:
                    # Wait before retry with exponential backoff
                    wait_time = (2 ** attempt) + random.uniform(0, 1)
                    await asyncio.sleep(wait_time)
                    continue
                break
        
        raise last_exception
    
    def update_job_status(self, status: models.JobStatus, message: str = None):
        """
        Update scraping job status in database.
        
        Args:
            status: New job status
            message: Optional status message
        """
        if not self.job_id:
            return
        
        job = crud.get_scraping_job(self.db, self.job_id)
        if not job:
            return
        
        update_data = {
            "status": status,
            "updated_at": datetime.utcnow()
        }
        
        if message:
            update_data["error_message"] = message
        
        if status == models.JobStatus.COMPLETED:
            update_data["completed_at"] = datetime.utcnow()
            update_data["results_count"] = len(self.results)
        
        crud.update_scraping_job(self.db, self.job_id, update_data)
    
    def save_results_to_db(self) -> List[models.Lead]:
        """
        Save scraping results as leads in database.
        
        Returns:
            List of created Lead objects
        """
        created_leads = []
        
        for result in self.results:
            try:
                # Create lead from scraped data
                lead_data = schemas.LeadCreate(**result)
                lead = crud.create_lead(self.db, lead_data)
                created_leads.append(lead)
            except Exception as e:
                print(f"Error saving lead: {e}")
                continue
        
        return created_leads
    
    @abstractmethod
    async def scrape(self, query: str, max_results: int = 50) -> List[Dict[str, Any]]:
        """
        Main scraping method to be implemented by subclasses.
        
        Args:
            query: Search query or URL
            max_results: Maximum number of results to scrape
            
        Returns:
            List of scraped data dictionaries
        """
        pass
    
    @abstractmethod
    async def login(self) -> bool:
        """
        Login to platform if required.
        
        Returns:
            bool: True if login successful
        """
        pass
