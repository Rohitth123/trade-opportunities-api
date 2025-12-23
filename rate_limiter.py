from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict, Tuple
import threading

class RateLimiter:
    """Rate limiter for API requests"""
    
    # Rate limits: (requests_per_window, window_size_minutes)
    LIMITS = {
        "guest": (5, 60),          # 5 requests per hour
        "authenticated": (20, 60)   # 20 requests per hour
    }
    
    def __init__(self):
        self.requests: Dict[str, list] = defaultdict(list)
        self.lock = threading.Lock()
    
    def is_allowed(self, user_id: str) -> bool:
        """Check if user is allowed to make a request"""
        with self.lock:
            now = datetime.utcnow()
            limit_type = "guest" if user_id == "guest" else "authenticated"
            max_requests, window_minutes = self.LIMITS[limit_type]
            
            # Clean old requests outside the window
            cutoff_time = now - timedelta(minutes=window_minutes)
            self.requests[user_id] = [
                req_time for req_time in self.requests[user_id]
                if req_time > cutoff_time
            ]
            
            # Check if limit exceeded
            if len(self.requests[user_id]) >= max_requests:
                return False
            
            # Record this request
            self.requests[user_id].append(now)
            return True
    
    def get_remaining(self, user_id: str) -> int:
        """Get remaining requests for user"""
        limit_type = "guest" if user_id == "guest" else "authenticated"
        max_requests, _ = self.LIMITS[limit_type]
        return max(0, max_requests - len(self.requests.get(user_id, [])))
