from typing import List 
from app.providers.base import LLMProvider
from app.providers.gemini import GeminiProvider
from app.providers.ollama import OllamaProvider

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
        # Prioritize explicit model selection
        target = request.model or request.model_hint
        
        if target == "online" or target == "gemini" or target == "fast":
            return [self.providers["gemini"]]
        elif target == "ollama" or target == "local" or target == "secure":
            return [self.providers["ollama"]]
            
        # Default fallback
        return [self.providers["ollama"]]