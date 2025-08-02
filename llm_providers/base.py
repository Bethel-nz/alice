from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class BaseLLMProvider(ABC):
    """
    Abstract base class for a generic LLM provider.
    This defines the standard interface for interacting with different LLM backends.
    """
    @abstractmethod
    async def chat_completion(
        self,
        messages: List[Dict[str, Any]],
        response_model: Optional[Any] = None,
        **kwargs
    ) -> Any:
        """
        Generates a chat completion.

        Args:
            messages: A list of message dictionaries (e.g., [{"role": "user", "content": ...}]).
            response_model: An optional Pydantic model to structure the response.
            **kwargs: Additional provider-specific arguments.

        Returns:
            The response from the LLM, which could be a string or a Pydantic model instance.
        """
        pass 