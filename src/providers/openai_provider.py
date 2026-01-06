"""OpenAI GPT provider for cloud-based AI interactions."""
import os
from typing import List, Optional
from openai import OpenAI

from .base import BaseProvider, Message, ModelResponse, ModelType


class OpenAIProvider(BaseProvider):
    """Provider for OpenAI GPT models."""

    MODELS = {
        "gpt-4o": "gpt-4o",
        "gpt-4o-mini": "gpt-4o-mini",
        "gpt-4-turbo": "gpt-4-turbo",
        "gpt-3.5-turbo": "gpt-3.5-turbo",
    }

    def __init__(self, model_name: str = "gpt-4o-mini", api_key: Optional[str] = None):
        super().__init__(model_name, api_key or os.getenv("OPENAI_API_KEY"))
        self.client = OpenAI(api_key=self.api_key)
        self._model_id = self.MODELS.get(model_name, model_name)

    async def generate(
        self,
        messages: List[Message],
        system_prompt: str,
        max_tokens: int = 1024,
        temperature: float = 0.7
    ) -> ModelResponse:
        """Generate a response using OpenAI GPT."""
        formatted_messages = [{"role": "system", "content": system_prompt}]
        formatted_messages.extend([
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ])

        response = self.client.chat.completions.create(
            model=self._model_id,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=formatted_messages
        )

        return ModelResponse(
            content=response.choices[0].message.content,
            model=self._model_id,
            tokens_used=response.usage.total_tokens if response.usage else 0,
            stop_reason=response.choices[0].finish_reason,
            metadata={"usage": {
                "input": response.usage.prompt_tokens if response.usage else 0,
                "output": response.usage.completion_tokens if response.usage else 0
            }}
        )

    def get_model_type(self) -> ModelType:
        return ModelType.GPT

    @property
    def supports_streaming(self) -> bool:
        return True
