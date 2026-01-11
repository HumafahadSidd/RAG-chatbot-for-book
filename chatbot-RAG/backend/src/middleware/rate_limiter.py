import time
from collections import defaultdict
from fastapi import HTTPException
from ..config.settings import settings


class RateLimiter:
    def __init__(self):
        # Dictionary to store request timestamps for each IP
        self.requests = defaultdict(list)
    
    def is_allowed(self, client_ip: str) -> bool:
        """
        Check if a request from the given IP is allowed based on rate limits
        """
        current_time = time.time()
        
        # Clean old requests (older than 1 hour)
        self.requests[client_ip] = [
            req_time for req_time in self.requests[client_ip] 
            if current_time - req_time < 3600  # 1 hour in seconds
        ]
        
        # Check hourly limit
        if len(self.requests[client_ip]) >= settings.RATE_LIMIT_PER_HOUR:
            return False
        
        # Check if the last 10 requests were made in the last minute
        recent_requests = [
            req_time for req_time in self.requests[client_ip] 
            if current_time - req_time < 60  # 1 minute in seconds
        ]
        
        if len(recent_requests) >= settings.RATE_LIMIT_PER_MINUTE:
            return False
        
        # Add current request timestamp
        self.requests[client_ip].append(current_time)
        
        return True


# Global rate limiter instance
rate_limiter = RateLimiter()


def check_rate_limit(client_ip: str):
    """
    Function to check rate limit for a given client IP
    """
    if not rate_limiter.is_allowed(client_ip):
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Please try again later."
        )