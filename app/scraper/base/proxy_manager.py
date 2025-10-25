"""
Proxy manager for rotating proxies during scraping.

Manages a pool of proxies and rotates them to avoid IP bans.
"""

import random
from typing import List, Optional, Dict
from collections import deque


class ProxyManager:
    """
    Manages proxy rotation for web scraping.
    
    Note: This is a basic implementation. For production, integrate with
    proxy services like BrightData, Oxylabs, or Smartproxy.
    """
    
    def __init__(self, proxies: Optional[List[Dict[str, str]]] = None):
        """
        Initialize proxy manager.
        
        Args:
            proxies: List of proxy dictionaries with 'host', 'port', 'username', 'password'
        """
        self.proxies = deque(proxies or [])
        self.failed_proxies = set()
    
    def get_proxy(self) -> Optional[Dict[str, str]]:
        """
        Get next available proxy.
        
        Returns:
            Proxy dictionary or None if no proxies available
        """
        if not self.proxies:
            return None
        
        # Rotate to next proxy
        proxy = self.proxies[0]
        self.proxies.rotate(-1)
        
        # Skip failed proxies
        while proxy in self.failed_proxies and len(self.proxies) > 1:
            proxy = self.proxies[0]
            self.proxies.rotate(-1)
        
        return proxy
    
    def mark_proxy_failed(self, proxy: Dict[str, str]):
        """
        Mark a proxy as failed.
        
        Args:
            proxy: Proxy dictionary that failed
        """
        self.failed_proxies.add(tuple(proxy.items()))
    
    def reset_failed_proxies(self):
        """Reset failed proxies list (retry them)."""
        self.failed_proxies.clear()
    
    def add_proxy(self, host: str, port: int, username: str = None, password: str = None):
        """
        Add a new proxy to the pool.
        
        Args:
            host: Proxy host
            port: Proxy port
            username: Optional proxy username
            password: Optional proxy password
        """
        proxy = {
            "host": host,
            "port": port
        }
        
        if username and password:
            proxy.update({
                "username": username,
                "password": password
            })
        
        self.proxies.append(proxy)
    
    @property
    def proxy_count(self) -> int:
        """Get number of available proxies."""
        return len(self.proxies)
    
    @property
    def failed_count(self) -> int:
        """Get number of failed proxies."""
        return len(self.failed_proxies)
