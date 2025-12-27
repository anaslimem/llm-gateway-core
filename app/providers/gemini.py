import google.generativeai as genai
from app.providers.base import LLMProvider
from app.api.v1.schemas import ChatRequest, ChatResponse, Usage
from app.core.config import settings
import uuid

class GeminiProvider(LLMProvider):
    def __init__(self):
        # Move configuration to chat to ensure it uses the latest .env value
        pass

    @property
    def name(self) -> str:
        return "gemini"
    
    async def chat(self, request: ChatRequest) -> ChatResponse:
        """
        Real Gemini API call.
        """
        try:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            model = genai.GenerativeModel('gemini-2.5-flash')

            # Gemini expects parts to be a list of objects with a 'text' field
            history = []
            for msg in request.messages[:-1]:
                role = "user" if msg.role == "user" else "model"
                history.append({
                    "role": role, 
                    "parts": [{"text": msg.content}]
                })
            
            last_message = request.messages[-1].content
            
            chat_session = model.start_chat(history=history)
            response = await chat_session.send_message_async(last_message)
            
            return ChatResponse(
                id = str(uuid.uuid4()),
                provider = self.name,
                content = response.text,
                usage = Usage(
                    prompt_tokens = 0, 
                    completion_tokens = 0,
                    total_tokens = 0
                )
            )
        except Exception as e:
            import traceback
            print(f"[Gemini Error Detailed]\n{traceback.format_exc()}")
            raise
