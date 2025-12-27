import httpx
from app.providers.base import LLMProvider
from app.api.v1.schemas import ChatRequest, ChatResponse, Usage
from app.core.config import settings
import uuid

class OllamaProvider(LLMProvider):
    @property
    def name(self) -> str:
        return "ollama"
    
    async def chat(self, request: ChatRequest) -> ChatResponse:
        """
        Execute a chat completion request against a local Ollama instance.
        """
        url = f"{settings.OLLAMA_BASE_URL}/api/chat"
        
        # Convert ChatRequest messages to Ollama format
        ollama_messages = [
            {"role": msg.role, "content": msg.content} 
            for msg in request.messages
        ]
        
        
        target_model = request.model if request.model not in ["ollama", "local", None] else "llama3.1"
        
        payload = {
            "model": target_model,
            "messages": ollama_messages,
            "stream": False
        }
        
        async with httpx.AsyncClient(timeout=settings.PROVIDER_TIMEOUT_SECONDS) as client:
            try:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                data = response.json()
                
                return ChatResponse(
                    id = str(uuid.uuid4()),
                    provider = self.name,
                    content = data["message"]["content"],
                    usage = Usage(
                        prompt_tokens = data.get("prompt_eval_count", 0),
                        completion_tokens = data.get("eval_count", 0),
                        total_tokens = data.get("prompt_eval_count", 0) + data.get("eval_count", 0)
                    )
                )
            except Exception as e:
                print(f"[OLLAMA ERROR] {e}")
                raise