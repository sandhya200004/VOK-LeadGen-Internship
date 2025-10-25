"""
Quick test to see if Selenium + ChromeDriver works
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

print("Testing Selenium setup...")

try:
    # Setup Chrome options
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    
    print("Installing ChromeDriver...")
    service = Service(ChromeDriverManager().install())
    
    print("Starting Chrome browser...")
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    print("Navigating to Google Maps...")
    driver.get("https://www.google.com/maps")
    
    print("Page title:", driver.title)
    
    print("✅ SUCCESS! Selenium is working!")
    
    driver.quit()
    
except Exception as e:
    print(f"❌ ERROR: {str(e)}")
    import traceback
    traceback.print_exc()
