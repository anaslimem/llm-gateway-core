import time
from typing import Dict

class TokenBucket:
    def __init__(self, capacity: int, refill_rate: float):
        """
        Capacity: Maximum number of tokens
        Refill rate: Number of tokens added per second
        """
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.tokens = capacity
        self.last_refill = time.time()
    
    def allow_request(self) -> bool:
        now = time.time()
        elapsed = now - self.last_refill
        refill = elapsed * self.refill_rate

        if refill > 0:
            self.tokens = min(self.capacity, self.tokens + refill)
            self.last_refill = now
        
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False

class InMemoryRateLimiter:
    def __init__(self, capacity: int, refill_rate: float):
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.buckets: Dict[str, TokenBucket] = {}
    
    def allow(self, key: str) -> bool:
        if key not in self.buckets:
            self.buckets[key] = TokenBucket(self.capacity, self.refill_rate)
        return self.buckets[key].allow_request()