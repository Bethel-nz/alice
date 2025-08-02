from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI
import instructor

from llm_providers.base import BaseLLMProvider
from config import Settings

class OllamaProvider(BaseLLMProvider):
    """
    An LLM provider that connects to a local Ollama instance.
    This class handles the specifics of communicating with Ollama via an
    OpenAI-compatible API endpoint.
    """
    def __init__(self, settings: Settings):
        self.settings = settings
        self.model = settings.MODEL_NAME
        
        self.client = instructor.from_openai(
            AsyncOpenAI(
                base_url=self.settings.OLLAMA_BASE_URL,
                api_key=self.settings.OLLAMA_API_KEY,
            ),
            mode=instructor.Mode.JSON_SCHEMA,
        )

    async def chat_completion(
        self,
        messages: List[Dict[str, Any]],
        response_model: Optional[Any] = None,
        **kwargs
    ) -> Any:
        """
        Generates a chat completion using the configured Ollama model.
        It can optionally structure the response using a Pydantic model.
        """
        completion_kwargs = {"model": self.model, "messages": messages, **kwargs}
        
        if response_model:
            completion_kwargs["response_model"] = response_model

        return await self.client.chat.completions.create(**completion_kwargs) 