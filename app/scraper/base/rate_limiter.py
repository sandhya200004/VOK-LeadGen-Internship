"""
Rate limiter for scraping requests.

Implements delays between requests to avoid detection and rate limiting.
"""

import asyncio
import random
from datetime import datetime, timedelta
from typing import Optional


class RateLimiter:
    """
    Rate limiter with random delays and request tracking.
    """
    
    def __init__(self, min_delay: float = 2.0, max_delay: float = 5.0, 
                 max_requests_per_minute: int = 20):
        """
        Initialize rate limiter.
        
        Args:
            min_delay: Minimum delay between requests in seconds
            max_delay: Maximum delay between requests in seconds
            max_requests_per_minute: Maximum requests allowed per minute
        """
        self.min_delay = min_delay
        self.max_delay = max_delay
        self.max_requests_per_minute = max_requests_per_minute
        self.request_times = []
        self.last_request_time: Optional[datetime] = None
    
    async def wait(self):
        """
        Wait before next request based on rate limiting rules.
        """
        # Clean old request times (older than 1 minute)
        cutoff_time = datetime.now() - timedelta(minutes=1)
        self.request_times = [t for t in self.request_times if t > cutoff_time]
        
        # Check if we've exceeded requests per minute
        if len(self.request_times) >= self.max_requests_per_minute:
            # Wait until oldest request is more than 1 minute old
            oldest_request = min(self.request_times)
            wait_until = oldest_request + timedelta(minutes=1)
            wait_seconds = (wait_until - datetime.now()).total_seconds()
            
            if wait_seconds > 0:
                await asyncio.sleep(wait_seconds)
        
        # Add random delay between min and max
        delay = random.uniform(self.min_delay, self.max_delay)
        
        # If last request was recent, ensure minimum delay
        if self.last_request_time:
            time_since_last = (datetime.now() - self.last_request_time).total_seconds()
            if time_since_last < self.min_delay:
                additional_wait = self.min_delay - time_since_last
                delay += additional_wait
        
        await asyncio.sleep(delay)
        
        # Record this request
        now = datetime.now()
        self.request_times.append(now)
        self.last_request_time = now
    
    def reset(self):
        """Reset rate limiter state."""
        self.request_times = []
        self.last_request_time = None
