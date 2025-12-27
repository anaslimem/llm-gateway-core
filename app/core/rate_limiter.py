import time
import redis
from app.core.config import settings

class RedisRateLimiter:
    def __init__(self, capacity: int, refill_rate: float):
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.client = redis.from_url(settings.REDIS_URL, decode_responses=True)
        
        # Lua script for atomic token bucket update
        self._lua_script = """
        local key = KEYS[1]
        local capacity = tonumber(ARGV[1])
        local refill_rate = tonumber(ARGV[2])
        local now = tonumber(ARGV[3])
        
        local state = redis.call('HMGET', key, 'tokens', 'last_refill')
        local tokens = tonumber(state[1]) or capacity
        local last_refill = tonumber(state[2]) or now
        
        local elapsed = math.max(0, now - last_refill)
        local refill = elapsed * refill_rate
        tokens = math.min(capacity, tokens + refill)
        
        if tokens >= 1 then
            tokens = tokens - 1
            redis.call('HMSET', key, 'tokens', tokens, 'last_refill', now)
            redis.call('EXPIRE', key, math.ceil(capacity / refill_rate) + 10)
            return 1
        else
            return 0
        end
        """
        self._script_hash = self.client.script_load(self._lua_script)

    def allow(self, key: str) -> bool:
        try:
            now = time.time()
            result = self.client.evalsha(
                self._script_hash, 
                1, 
                f"ratelimit:{key}", 
                self.capacity, 
                self.refill_rate, 
                now
            )
            return bool(result)
        except redis.exceptions.NoScriptError:
            # Reload script if it was flushed from Redis
            self._script_hash = self.client.script_load(self._lua_script)
            return self.allow(key)
        except Exception as e:
            print(f"[RATELIMIT ERROR] key={key}: {e}")
            # Fail open or closed? In real world usually fail open but log heavily
            return True 