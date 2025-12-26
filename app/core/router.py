from typing import List 
from providers.base import LLMProvider
from providers.gemini import GeminiProvider
from providers.ollama import OllamaProvider

class Router:
    """
    Decides which providers should handle a request.
    """
    def __init__(self):
        self.providers = {
            "gemini": GeminiProvider(),
            "ollama": OllamaProvider(),
        }
    
    def route(self, request) -> List[LLMProvider]:
        """
        Routes the request to the appropriate provider.
        """
        if request.model_hint == "fast":
            return [self.providers["gemini"]]
        elif request.model_hint == "local":
            return [self.providers["ollama"]]
        # Default
        return [self.providers["ollama"]]