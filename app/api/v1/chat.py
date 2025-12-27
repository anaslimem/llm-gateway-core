from fastapi import APIRouter, Depends, Request, HTTPException
from .schemas import ChatRequest, ChatResponse
from app.core.service import ChatService
from app.core.rate_limiter import RedisRateLimiter
from app.core.metrics import RATE_LIMIT_ALLOWED, RATE_LIMIT_BLOCKED
from app.core.config import settings

app = APIRouter(prefix="/chat", tags=["chat"])

# Initialize the rate limiter (Redis-backed)
rate_limiter = RedisRateLimiter(
    capacity=settings.RATE_LIMITER_CAPACITY,
    refill_rate=settings.RATE_LIMITER_REFILL_RATE
)

def get_client_key(request: Request) -> str:
    """Extracts a unique key for the client (API Key or IP)."""
    return request.headers.get("X-API-Key") or request.client.host

async def rate_limit_dependency(request: Request):
    """
    FastAPI dependency to enforce rate limiting and record metrics.
    Also validates the API key if provided.
    """
    api_key = request.headers.get("X-API-Key")
    valid_keys = [k.strip() for k in settings.API_KEYS.split(",") if k.strip()]
    
    if api_key not in valid_keys:
         raise HTTPException(
            status_code=401,
            detail="Invalid or missing API Key"
        )

    key = api_key or request.client.host
    if not rate_limiter.allow(key):
        RATE_LIMIT_BLOCKED.inc()
        raise HTTPException(
            status_code=429, 
            detail="Too many requests. Please wait before trying again."
        )
    
    RATE_LIMIT_ALLOWED.inc()

chat_service = ChatService()

@app.post("", response_model=ChatResponse, dependencies=[Depends(rate_limit_dependency)])
async def chat(request: ChatRequest):
    """
    Entry point for all chat completions.
    Processes the chat request and returns a chat response.
    """
    return await chat_service.chat(request)
