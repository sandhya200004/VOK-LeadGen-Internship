"""
Security firewall middleware for FastAPI.

Implements IP filtering, request validation, security headers, and threat detection.
"""

import re
import time
from typing import Dict, Set, List, Optional
from collections import defaultdict
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
import ipaddress


class SecurityFirewall:
    """
    Advanced security firewall with threat detection.
    
    Features:
    - IP blacklisting/whitelisting
    - SQL injection detection
    - XSS attack detection
    - Path traversal detection
    - Rate limiting per endpoint
    - Suspicious pattern detection
    - Bot detection
    """
    
    def __init__(self):
        """Initialize firewall with security rules."""
        self.blacklisted_ips: Set[str] = set()
        self.whitelisted_ips: Set[str] = set()
        self.suspicious_patterns = self._load_suspicious_patterns()
        self.blocked_user_agents = self._load_blocked_user_agents()
        self.failed_attempts: Dict[str, List[float]] = defaultdict(list)
        self.max_failed_attempts = 10
        self.lockout_duration = 900  # 15 minutes
        
    def _load_suspicious_patterns(self) -> List[re.Pattern]:
        """Load patterns for detecting malicious requests."""
        patterns = [
            # SQL Injection
            r"(\bunion\b.*\bselect\b|\bselect\b.*\bfrom\b|\binsert\b.*\binto\b)",
            r"(\bdrop\b.*\btable\b|\bdelete\b.*\bfrom\b|\bupdate\b.*\bset\b)",
            r"(;|\-\-|\/\*|\*\/|xp_|sp_|exec\(|execute\()",
            r"(\bor\b\s+\d+\s*=\s*\d+|\band\b\s+\d+\s*=\s*\d+)",
            
            # XSS
            r"(<script|<iframe|<object|<embed|<img.*onerror|javascript:)",
            r"(alert\(|prompt\(|confirm\(|eval\(|expression\()",
            
            # Path Traversal
            r"(\.\.\/|\.\.\\|%2e%2e%2f|%2e%2e\/|\.\.%2f)",
            
            # Command Injection
            r"(;|\||&|\$\(|\`|<\(|>\()",
            r"(\bwget\b|\bcurl\b|\bchmod\b|\bchown\b|\bnc\b|\bnetcat\b)",
            
            # LDAP Injection
            r"(\*\)|\(\||&\(|!\(|=\*\))",
            
            # XML Injection
            r"(<!ENTITY|<!DOCTYPE|SYSTEM|PUBLIC)",
        ]
        return [re.compile(p, re.IGNORECASE) for p in patterns]
    
    def _load_blocked_user_agents(self) -> List[str]:
        """Load list of blocked user agents."""
        return [
            "sqlmap",
            "nikto",
            "nmap",
            "masscan",
            "metasploit",
            "havij",
            "acunetix",
            "netsparker",
            "burp",
            "zap",
            "w3af",
            "scrapy",  # Block scrapers (allow only authenticated)
        ]
    
    def is_ip_blacklisted(self, ip: str) -> bool:
        """Check if IP is blacklisted."""
        return ip in self.blacklisted_ips
    
    def is_ip_whitelisted(self, ip: str) -> bool:
        """Check if IP is whitelisted."""
        if not self.whitelisted_ips:
            return False  # If no whitelist, all IPs allowed
        return ip in self.whitelisted_ips
    
    def blacklist_ip(self, ip: str, duration: Optional[int] = None):
        """Add IP to blacklist."""
        self.blacklisted_ips.add(ip)
        # TODO: Implement temporary blacklist with duration
    
    def check_suspicious_patterns(self, text: str) -> bool:
        """Check if text contains suspicious patterns."""
        for pattern in self.suspicious_patterns:
            if pattern.search(text):
                return True
        return False
    
    def check_user_agent(self, user_agent: str) -> bool:
        """Check if user agent is suspicious."""
        user_agent_lower = user_agent.lower()
        for blocked in self.blocked_user_agents:
            if blocked in user_agent_lower:
                return True
        return False
    
    def record_failed_attempt(self, identifier: str):
        """Record failed authentication/access attempt."""
        current_time = time.time()
        
        # Clean old attempts
        self.failed_attempts[identifier] = [
            ts for ts in self.failed_attempts[identifier]
            if current_time - ts < self.lockout_duration
        ]
        
        # Record new attempt
        self.failed_attempts[identifier].append(current_time)
    
    def is_locked_out(self, identifier: str) -> bool:
        """Check if identifier is locked out due to failed attempts."""
        current_time = time.time()
        
        # Clean old attempts
        self.failed_attempts[identifier] = [
            ts for ts in self.failed_attempts[identifier]
            if current_time - ts < self.lockout_duration
        ]
        
        return len(self.failed_attempts[identifier]) >= self.max_failed_attempts
    
    def validate_request(self, request: Request) -> tuple[bool, str]:
        """
        Validate request for security threats.
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Get IP address
        ip = self._get_client_ip(request)
        
        # Check if IP is blacklisted
        if self.is_ip_blacklisted(ip):
            return False, "Access denied: IP blacklisted"
        
        # Check if locked out
        if self.is_locked_out(ip):
            return False, "Access denied: Too many failed attempts. Try again in 15 minutes."
        
        # Check user agent
        user_agent = request.headers.get("user-agent", "")
        if self.check_user_agent(user_agent):
            self.blacklist_ip(ip)
            return False, "Access denied: Suspicious user agent"
        
        # Check query parameters
        for key, value in request.query_params.items():
            if self.check_suspicious_patterns(f"{key}={value}"):
                self.record_failed_attempt(ip)
                return False, "Access denied: Suspicious query parameters"
        
        # Check path for traversal
        if self.check_suspicious_patterns(request.url.path):
            self.record_failed_attempt(ip)
            return False, "Access denied: Suspicious path"
        
        return True, ""
    
    def _get_client_ip(self, request: Request) -> str:
        """Get client IP address from request."""
        # Check X-Forwarded-For header (for proxies/load balancers)
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            return forwarded.split(",")[0].strip()
        
        # Check X-Real-IP header
        real_ip = request.headers.get("x-real-ip")
        if real_ip:
            return real_ip
        
        # Fall back to direct connection
        return request.client.host if request.client else "unknown"


class SecurityFirewallMiddleware(BaseHTTPMiddleware):
    """
    FastAPI middleware implementing security firewall.
    
    Blocks malicious requests and adds security headers.
    """
    
    def __init__(self, app, exempt_paths: List[str] = None):
        """
        Initialize middleware.
        
        Args:
            app: FastAPI application
            exempt_paths: Paths exempt from firewall checks
        """
        super().__init__(app)
        self.firewall = SecurityFirewall()
        self.exempt_paths = exempt_paths or ["/health", "/docs", "/redoc", "/openapi.json"]
    
    async def dispatch(self, request: Request, call_next):
        """
        Process request through firewall.
        
        Args:
            request: Incoming request
            call_next: Next middleware
            
        Returns:
            Response with security headers
        """
        # Skip firewall for exempt paths
        if any(request.url.path.startswith(path) for path in self.exempt_paths):
            response = await call_next(request)
            return self._add_security_headers(response)
        
        # Validate request
        is_valid, error_message = self.firewall.validate_request(request)
        
        if not is_valid:
            return JSONResponse(
                status_code=403,
                content={"detail": error_message},
                headers=self._get_security_headers()
            )
        
        # Process request
        try:
            response = await call_next(request)
        except Exception as e:
            # Log error (implement proper logging)
            return JSONResponse(
                status_code=500,
                content={"detail": "Internal server error"},
                headers=self._get_security_headers()
            )
        
        # Add security headers
        return self._add_security_headers(response)
    
    def _get_security_headers(self) -> Dict[str, str]:
        """Get security headers to add to response."""
        return {
            # Prevent clickjacking
            "X-Frame-Options": "DENY",
            
            # Prevent MIME type sniffing
            "X-Content-Type-Options": "nosniff",
            
            # Enable XSS protection
            "X-XSS-Protection": "1; mode=block",
            
            # Referrer policy
            "Referrer-Policy": "strict-origin-when-cross-origin",
            
            # Content Security Policy
            "Content-Security-Policy": (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
                "style-src 'self' 'unsafe-inline'; "
                "img-src 'self' data: https:; "
                "font-src 'self' data:; "
                "connect-src 'self'; "
                "frame-ancestors 'none';"
            ),
            
            # HSTS (HTTP Strict Transport Security)
            "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
            
            # Permissions Policy
            "Permissions-Policy": (
                "accelerometer=(), camera=(), geolocation=(), "
                "gyroscope=(), magnetometer=(), microphone=(), "
                "payment=(), usb=()"
            ),
            
            # Remove server header
            "X-Powered-By": "Triverse Solutions",
        }
    
    def _add_security_headers(self, response: Response) -> Response:
        """Add security headers to response."""
        for key, value in self._get_security_headers().items():
            response.headers[key] = value
        return response


class IPWhitelistMiddleware(BaseHTTPMiddleware):
    """
    Middleware to restrict access to whitelisted IPs only.
    
    Use for admin endpoints or internal APIs.
    """
    
    def __init__(self, app, allowed_ips: List[str], paths: List[str]):
        """
        Initialize middleware.
        
        Args:
            app: FastAPI application
            allowed_ips: List of allowed IP addresses/CIDR ranges
            paths: Paths to protect with whitelist
        """
        super().__init__(app)
        self.allowed_networks = [ipaddress.ip_network(ip, strict=False) for ip in allowed_ips]
        self.protected_paths = paths
    
    async def dispatch(self, request: Request, call_next):
        """Check if IP is whitelisted for protected paths."""
        # Check if path is protected
        if not any(request.url.path.startswith(path) for path in self.protected_paths):
            return await call_next(request)
        
        # Get client IP
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            client_ip = forwarded.split(",")[0].strip()
        else:
            client_ip = request.client.host if request.client else "unknown"
        
        try:
            client_addr = ipaddress.ip_address(client_ip)
            
            # Check if IP is in allowed networks
            if any(client_addr in network for network in self.allowed_networks):
                return await call_next(request)
            
        except ValueError:
            pass
        
        return JSONResponse(
            status_code=403,
            content={"detail": "Access denied: IP not whitelisted"}
        )


def log_security_event(event_type: str, ip: str, details: str):
    """
    Log security event.
    
    Args:
        event_type: Type of security event
        ip: IP address
        details: Event details
    """
    # TODO: Implement proper logging to file or monitoring service
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    print(f"[SECURITY] {timestamp} - {event_type} - IP: {ip} - {details}")
