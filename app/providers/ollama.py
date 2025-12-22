from providers.base import LLMProvider
from api.v1.schemas import ChatRequest, ChatResponse, Usage
import uuid 

class OllamaProvider(LLMProvider):
    @property
    def name(self) -> str:
        return "ollama"
    
    async def chat(self, request: ChatRequest) -> ChatResponse:
        """
        Execute a chat completion request.
        """
        content = "Ollama provider stub response"

        return ChatResponse(
            id = str(uuid.uuid4()),
            provider = self.name,
            content = content,
            usage = Usage(
                prompt_tokens = 0,
                completion_tokens = 0,
                total_tokens = 0
            )
        )