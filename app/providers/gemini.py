import uuid
from providers.base import LLMProvider
from api.v1.schemas import ChatRequest, ChatResponse, Usage

class GeminiProvider(LLMProvider):
    @property
    def name(self) -> str:
        return "gemini"
    
    async def chat(self, request: ChatRequest) -> ChatResponse:
        """
        Temporary implementation.
        Real Gemini API calls will be added later.
        """

        content = "Gemini provider stub response"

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
