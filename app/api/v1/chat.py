from fastapi import APIRouter, Depends
from .schemas import ChatRequest, ChatResponse
from core.service import ChatService

app = APIRouter(prefix="/chat", tags=["chat"])

chat_service = ChatService()

@app.post("", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Entry point for all chat completions.
    Processes the chat request and returns a chat response.
    """
    return await chat_service.chat(request)
