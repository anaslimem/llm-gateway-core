from abc import ABC, abstractmethod
from app.api.v1.schemas import ChatRequest, ChatResponse

class LLMProvider(ABC):
    """
    Abstract base class for LLM providers.
    """
    
    @abstractmethod
    async def chat(self, request: ChatRequest) -> ChatResponse:
        """
        Execute a chat completion request.
        """
        pass 

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Get the name of the LLM provider.
        """
        pass