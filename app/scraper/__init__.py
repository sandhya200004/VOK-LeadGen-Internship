"""
Web scraping module for VOK LeadGen.

Provides scrapers for LinkedIn, Google Maps, and Instagram.
"""

from app.scraper.base.scraper import BaseScraper
from app.scraper.linkedin.scraper import LinkedInScraper
from app.scraper.google_maps.scraper import GoogleMapsScraper
from app.scraper.instagram.scraper import InstagramScraper

__all__ = [
    "BaseScraper",
    "LinkedInScraper",
    "GoogleMapsScraper",
    "InstagramScraper",
]
