import time 
from typing import Any, Optional, Dict
from core.config import settings
from core.metrics import CACHE_HITS, CACHE_MISSES

class InMemoryCache:
    def __init__(self, ttl_seconds:int=settings.CACHE_TTL_SECONDS):
        self.ttl = ttl_seconds
        self._store: Dict[str, Dict[str, Any]] = {}
    
    def get(self, key: str) -> Optional[Any]:
        entry = self._store.get(key)
        if not entry:
            CACHE_MISSES.inc()
            return None
        
        if time.time() > entry["expires_at"]:
            del self._store[key]
            CACHE_MISSES.inc()
            return None
        CACHE_HITS.inc()
        return entry["value"]
    
    def set(self, key: str, value: Any):
        self._store[key] = {
            "value": value,
            "expires_at": time.time() + self.ttl,
        }