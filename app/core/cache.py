from typing import Any, Optional
import redis
from app.core.config import settings
from app.core.metrics import CACHE_HITS, CACHE_MISSES
from app.api.v1.schemas import ChatResponse

class RedisCache:
    def __init__(self, ttl_seconds: int = settings.CACHE_TTL_SECONDS):
        self.ttl = ttl_seconds
        self.client = redis.from_url(settings.REDIS_URL, decode_responses=True)
    
    def get(self, key: str) -> Optional[ChatResponse]:
        try:
            data = self.client.get(key)
            if not data:
                CACHE_MISSES.inc()
                return None
            
            CACHE_HITS.inc()
            # Parse back into ChatResponse
            return ChatResponse.model_validate_json(data)
        except Exception as e:
            print(f"[CACHE ERROR] get key={key}: {e}")
            CACHE_MISSES.inc()
            return None
    
    def set(self, key: str, value: ChatResponse):
        try:
            # Serialize ChatResponse to JSON
            serialized_value = value.model_dump_json()
            self.client.set(key, serialized_value, ex=self.ttl)
        except Exception as e:
            print(f"[CACHE ERROR] set key={key}: {e}")