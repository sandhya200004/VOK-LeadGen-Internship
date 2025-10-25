"""
Google Maps Scraper using Selenium
Real data extraction from Google Maps - works with Python 3.14
"""

from typing import Dict, List, Any, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
import time
import asyncio
import re
import requests
from concurrent.futures import ThreadPoolExecutor
from sqlalchemy.orm import Session
from app import models, crud, schemas


class GoogleMapsScraperSimple:
    """Real Google Maps scraper using Selenium - doesn't inherit from BaseScraper."""
    
    def __init__(self, db: Session, job_id: Optional[int] = None):
        self.db = db
        self.job_id = job_id
        self.driver = None
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.results = []
    
    async def __aenter__(self):
        """Async context manager entry."""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        self._cleanup_driver()
    
    def update_job_status(self, status: models.JobStatus, message: str = None):
        """Update the scraping job status in database."""
        if self.job_id:
            try:
                crud.update_scraping_job(self.db, self.job_id, {
                    "status": status,
                    "error_message": message if status == models.JobStatus.FAILED else None
                })
                self.db.commit()
                print(f"📝 Job {self.job_id} status: {status.value}")
            except Exception as e:
                print(f"⚠️ Failed to update job status: {str(e)}")
    
    def save_results_to_db(self):
        """Save scraped results to database as leads."""
        if not self.results:
            print("⚠️ No results to save")
            return
        
        try:
            print(f"💾 Saving {len(self.results)} results to database...")
            for lead_data in self.results:
                # Convert dict to Pydantic model
                lead_create = schemas.LeadCreate(**lead_data)
                
                # Create lead in database
                lead = crud.create_lead(self.db, lead_create)
                print(f"✅ Saved lead: {lead.company_name}")
            
            # Update job with results count
            if self.job_id:
                crud.update_scraping_job(self.db, self.job_id, {
                    "results_count": len(self.results)
                })
            
            self.db.commit()
            print(f"✅ All {len(self.results)} leads saved successfully!")
            
        except Exception as e:
            print(f"❌ Error saving results: {str(e)}")
            self.db.rollback()
            raise
    
    async def login(self) -> bool:
        """No login required for basic scraping."""
        return True
    
    def _init_driver(self):
        """Initialize Chrome WebDriver."""
        chrome_options = Options()
        chrome_options.add_argument('--headless')  # Run in background
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
    
    def extract_email_from_website(self, website: Optional[str]) -> Optional[str]:
        """
        Try to extract email address from website.
        
        Args:
            website: Website URL to search
            
        Returns:
            Email address if found, None otherwise
        """
        if not website:
            return None
        
        # Email regex pattern
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        
        try:
            # Add protocol if missing
            if not website.startswith('http'):
                url = f'https://{website}'
            else:
                url = website
            
            print(f"   🔍 Searching for email in website: {url}")
            
            # Fetch website content with timeout
            response = requests.get(
                url,
                timeout=5,
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                },
                allow_redirects=True
            )
            
            if response.status_code == 200:
                # Search for emails in HTML
                emails = re.findall(email_pattern, response.text)
                
                if emails:
                    # Filter out common non-contact emails
                    exclude_keywords = ['noreply', 'no-reply', 'donotreply', 'notification', 'alerts']
                    filtered_emails = [
                        e for e in emails 
                        if not any(keyword in e.lower() for keyword in exclude_keywords)
                    ]
                    
                    if filtered_emails:
                        # Prefer contact/info/hello emails, otherwise first found
                        priority_keywords = ['contact', 'info', 'hello', 'sales', 'support', 'business']
                        
                        for keyword in priority_keywords:
                            for email in filtered_emails:
                                if keyword in email.lower():
                                    print(f"   ✉️ Found email: {email}")
                                    return email
                        
                        # If no priority email, return first one
                        email = filtered_emails[0]
                        print(f"   ✉️ Found email: {email}")
                        return email
        
        except requests.Timeout:
            print(f"   ⏱️ Website timeout")
        except requests.RequestException as e:
            print(f"   ⚠️ Could not fetch website: {str(e)}")
        except Exception as e:
            print(f"   ❌ Error extracting email: {str(e)}")
        
        return None
    
    def _cleanup_driver(self):
        """Close the browser."""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    async def scrape(
        self,
        query: str,
        max_results: int = 50,
        location: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Search Google Maps and extract real business information.
        """
        self.update_job_status(
            models.JobStatus.RUNNING,
            f"Searching Google Maps for: {query}"
        )
        
        try:
            # Run Selenium scraping in thread pool (blocking operation)
            loop = asyncio.get_event_loop()
            businesses = await loop.run_in_executor(
                self.executor,
                self._scrape_sync,
                query,
                location,
                max_results
            )
            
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
            error_msg = f"Error during scraping: {str(e)}"
            self.update_job_status(models.JobStatus.FAILED, error_msg)
            raise
        finally:
            self._cleanup_driver()
    
    def _scrape_sync(self, query: str, location: Optional[str], max_results: int) -> List[Dict[str, Any]]:
        """Synchronous scraping method that runs in thread pool."""
        businesses = []
        
        try:
            print(f"🔍 Starting scrape: query={query}, location={location}, max={max_results}")
            
            # Initialize driver
            print("🌐 Initializing Chrome driver...")
            self._init_driver()
            
            # Build search query
            search_query = f"{query} {location}" if location else query
            print(f"📍 Search query: {search_query}")
            
            # Navigate to Google Maps
            print("🗺️ Navigating to Google Maps...")
            self.driver.get("https://www.google.com/maps")
            time.sleep(2)
            
            # Find search box and enter query
            print("⌨️ Finding search box...")
            search_box = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "searchboxinput"))
            )
            search_box.send_keys(search_query)
            search_box.send_keys(Keys.ENTER)
            print("✅ Search submitted!")
            time.sleep(3)
            
            # Wait for results to load
            print("⏳ Waiting for results...")
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'div[role="feed"]'))
            )
            print("✅ Results loaded!")
            
            # Scroll to load more results
            print("📜 Scrolling to load more results...")
            results_panel = self.driver.find_element(By.CSS_SELECTOR, 'div[role="feed"]')
            for i in range(3):  # Scroll 3 times
                self.driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", results_panel)
                time.sleep(1)
                print(f"  Scroll {i+1}/3 complete")
            
            # Get all business links
            business_elements = self.driver.find_elements(By.CSS_SELECTOR, 'div[role="feed"] a[href^="https://www.google.com/maps/place"]')
            
            print(f"🎯 Found {len(business_elements)} businesses on page")
            
            # Extract data from each business
            for idx, element in enumerate(business_elements[:max_results]):
                if idx >= max_results:
                    break
                
                try:
                    print(f"\n📊 Extracting business {idx+1}/{min(max_results, len(business_elements))}...")
                    
                    # Click on business
                    element.click()
                    time.sleep(2)
                    
                    # Extract business details
                    business_data = self._extract_business_details(query, location)
                    
                    if business_data:
                        businesses.append(business_data)
                        print(f"✅ Extracted: {business_data.get('company_name', 'Unknown')}")
                    else:
                        print(f"⚠️ Could not extract data for business {idx+1}")
                    
                except Exception as e:
                    print(f"❌ Error extracting business {idx}: {str(e)}")
                    continue
            
            print(f"\n🎉 Scraping complete! Total businesses extracted: {len(businesses)}")
            
        except Exception as e:
            print(f"❌ Scraping error: {str(e)}")
            import traceback
            traceback.print_exc()
            raise
        
        return businesses
    
    def _extract_business_details(self, query: str, location: Optional[str]) -> Optional[Dict[str, Any]]:
        """Extract details from the currently opened business panel."""
        try:
            time.sleep(1)  # Wait for panel to load
            
            # Business name - Try multiple selectors
            company_name = None
            for selector in ['h1.DUwDvf', 'h1', '[role="main"] h1', 'div.fontHeadlineLarge']:
                try:
                    name_elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                    company_name = name_elem.text.strip()
                    if company_name and company_name != "Results":
                        break
                except:
                    continue
            
            if not company_name or company_name == "Results":
                print("⚠️ Could not find valid business name")
                return None
            
            # Address
            location_city = location if location else "Pune"
            location_area = None
            try:
                # Try multiple address selectors
                for selector in ['button[data-item-id="address"]', '[data-item-id="address"]', 'button[data-tooltip="Copy address"]']:
                    try:
                        address_elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                        full_address = address_elem.get_attribute('aria-label') or address_elem.text
                        if full_address:
                            full_address = full_address.replace('Address: ', '').strip()
                            # Extract area from address
                            if ',' in full_address:
                                parts = full_address.split(',')
                                if len(parts) > 1:
                                    location_area = parts[0].strip()
                            break
                    except:
                        continue
            except Exception as e:
                print(f"Could not find address: {str(e)}")
            
            # Phone number
            phone_public = None
            try:
                for selector in ['button[data-item-id^="phone"]', '[data-item-id^="phone"]', 'button[data-tooltip="Copy phone number"]']:
                    try:
                        phone_elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                        phone_text = phone_elem.get_attribute('aria-label') or phone_elem.text
                        if phone_text:
                            phone_public = phone_text.replace('Phone: ', '').strip()
                            break
                    except:
                        continue
            except Exception as e:
                print(f"Could not find phone: {str(e)}")
            
            # Website
            website = None
            try:
                for selector in ['a[data-item-id="authority"]', '[data-item-id="authority"]', 'a[aria-label^="Website"]']:
                    try:
                        website_elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                        website = website_elem.get_attribute('href') or website_elem.text
                        if website:
                            # Ensure website has http/https prefix
                            if not website.startswith('http'):
                                website = 'https://' + website
                            break
                    except:
                        continue
            except Exception as e:
                print(f"Could not find website: {str(e)}")
            
            print(f"   📍 Name: {company_name}")
            print(f"   📞 Phone: {phone_public or 'N/A'}")
            print(f"   🌐 Website: {website or 'N/A'}")
            
            # Try to extract email from website
            email_found = None
            if website:
                email_found = self.extract_email_from_website(website)
            
            print(f"   ✉️ Email: {email_found or 'N/A'}")
            
            return {
                'company_name': company_name,
                'website': website,
                'linkedin_url': None,
                'contact_name': None,
                'contact_title': None,
                'location_city': location_city,
                'location_area': location_area,
                'phone_public': phone_public,
                'email_found': email_found,
                'source': models.LeadSource.GOOGLE_MAPS,
                'outreach_status': models.OutreachStatus.NOT_CONTACTED,
                'notes': f"Scraped from Google Maps: {query}"
            }
            
        except Exception as e:
            print(f"❌ Error extracting details: {str(e)}")
            import traceback
            traceback.print_exc()
            return None
