from app.api.v1.schemas import ChatRequest, ChatResponse
from app.core.router import Router
from app.core.config import settings
from app.core.cache import RedisCache
from app.core.cache_key import build_cache_key
from app.core.metrics import PROVIDER_CALLS, PROVIDER_FAILURES, PROVIDER_LATENCY, REQUEST_TOTAL, REQUEST_LATENCY, ACTIVE_REQUESTS
import asyncio, time

class ChatService:
    """
    Core execution layer.
    """
    def __init__(self):
        self.router = Router()
        self.cache = RedisCache(ttl_seconds=settings.CACHE_TTL_SECONDS)

    async def _call_provider(self, provider, request):
        """
        Call a provider and record metrics.
        """
        PROVIDER_CALLS.labels(provider=provider.name).inc()
        start = time.time()
        try: 
            print(f"[PROVIDER CALL] {provider.name} | Timeout: {settings.PROVIDER_TIMEOUT_SECONDS}s")
            response = await asyncio.wait_for(provider.chat(request), timeout=settings.PROVIDER_TIMEOUT_SECONDS)
            return response
        except asyncio.TimeoutError:
            print(f"[PROVIDER TIMEOUT] {provider.name}")
            PROVIDER_FAILURES.labels(provider=provider.name).inc()
            raise
        except Exception as e:
            print(f"[PROVIDER ERROR] {provider.name}: {str(e)}")
            PROVIDER_FAILURES.labels(provider=provider.name).inc()
            raise 
        finally:
            duration = time.time() - start
            PROVIDER_LATENCY.labels(provider=provider.name).observe(duration)

    async def chat(self, request: ChatRequest) -> ChatResponse:
        """
        Execute a chat completion request.
        Check cache first, then route to providers with retries.
        """
        REQUEST_TOTAL.inc()
        start = time.time()
        try: 
            ACTIVE_REQUESTS.inc()
            cache_key = build_cache_key(request)
            cached_response = self.cache.get(cache_key)
            if cached_response:
                print(f"[CACHE HIT] key={cache_key}")
                return cached_response.model_copy(update={"cached": True})
            print(f"[CACHE MISS] key={cache_key}")

            providers = self.router.route(request)
            last_exception = None
            
            for provider in providers:
                for attempt in range(settings.PROVIDER_MAX_RETRIES):
                    try:
                        response = await self._call_provider(provider, request)
                        self.cache.set(cache_key, response)
                        return response
                    except Exception as e:
                        last_exception = e
                        continue
            raise last_exception if last_exception else Exception("No providers available")
        finally:
            duration = time.time() - start
            REQUEST_LATENCY.observe(duration)
            ACTIVE_REQUESTS.dec()