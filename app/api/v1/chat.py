from fastapi import APIRouter, Depends, Request, HTTPException
from .schemas import ChatRequest, ChatResponse
from core.service import ChatService
from core.rate_limiter import InMemoryRateLimiter
from core.metrics import RATE_LIMIT_ALLOWED, RATE_LIMIT_BLOCKED
from core.config import settings

app = APIRouter(prefix="/chat", tags=["chat"])

# Initialize the rate limiter
rate_limiter = InMemoryRateLimiter(
    capacity=settings.RATE_LIMITER_CAPACITY,
    refill_rate=settings.RATE_LIMITER_REFILL_RATE
)

def get_client_key(request: Request) -> str:
    """Extracts a unique key for the client (API Key or IP)."""
    return request.headers.get("X-API-Key") or request.client.host

async def rate_limit_dependency(request: Request):
    """
    FastAPI dependency to enforce rate limiting and record metrics.
    """
    key = get_client_key(request)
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
