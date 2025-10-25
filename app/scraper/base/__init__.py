"""Base scraper components."""

from app.scraper.base.scraper import BaseScraper
from app.scraper.base.proxy_manager import ProxyManager
from app.scraper.base.rate_limiter import RateLimiter

__all__ = ["BaseScraper", "ProxyManager", "RateLimiter"]
