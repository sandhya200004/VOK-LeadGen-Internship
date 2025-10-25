"""
Test script for Google Maps scraper - Selenium version.
"""

import asyncio
import sys

# Add parent directory to path
sys.path.insert(0, '.')

from app.database import SessionLocal
from app.scraper.google_maps.scraper_simple import GoogleMapsScraperSimple


async def test_google_maps():
    """Test Google Maps scraper."""
    db = SessionLocal()
    
    try:
        print("=" * 60)
        print("🗺️  Google Maps Scraper Test (Selenium)")
        print("=" * 60)
        print()
        
        # Create scraper instance
        print("📝 Creating scraper instance...")
        scraper = GoogleMapsScraperSimple(db, job_id=None)
        
        print("✅ Scraper created")
        print()
        
        # Run the scraper
        print("🚀 Starting Google Maps scraper...")
        print("   Query: 'restaurants'")
        print("   Location: 'Pune'")
        print("   Max results: 3")
        print()
        
        results = await scraper.scrape(
            query="restaurants",
            max_results=3,
            location="Pune"
        )
        
        print()
        print("=" * 60)
        print(f"✅ Scraping complete! Got {len(results)} results")
        print("=" * 60)
        print()
        
        for i, business in enumerate(results, 1):
            print(f"{i}. {business.get('company_name', 'N/A')}")
            print(f"   Phone: {business.get('phone_public', 'N/A')}")
            print(f"   Website: {business.get('website', 'N/A')}")
            print(f"   Location: {business.get('location_area', 'N/A')}, {business.get('location_city', 'N/A')}")
            print()
        
    except Exception as e:
        print()
        print("=" * 60)
        print(f"❌ ERROR: {str(e)}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(test_google_maps())


if __name__ == "__main__":
    print()
    print("🧪 Running Google Maps Scraper Test")
    print()
    print("This will:")
    print("1. Create a test scraping job")
    print("2. Search for 5 coffee shops in New York")
    print("3. Extract business information")
    print("4. Save results to database")
    print()
    print("Press Ctrl+C to cancel...")
    print()
    
    try:
        asyncio.run(test_google_maps())
    except KeyboardInterrupt:
        print()
        print("❌ Test cancelled by user")
