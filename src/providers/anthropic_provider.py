"""Anthropic Claude provider for cloud-based AI interactions."""
import os
from typing import List, Optional
import anthropic

from .base import BaseProvider, Message, ModelResponse, ModelType


class AnthropicProvider(BaseProvider):
    """Provider for Anthropic Claude models."""

    MODELS = {
        "opus": "claude-3-opus-20240229",
        "sonnet": "claude-sonnet-4-20250514",
        "sonnet-3.5": "claude-3-5-sonnet-20241022",
        "haiku": "claude-3-5-haiku-20241022",
    }

    def __init__(self, model_name: str = "sonnet", api_key: Optional[str] = None):
        super().__init__(model_name, api_key or os.getenv("ANTHROPIC_API_KEY"))
        self.client = anthropic.Anthropic(api_key=self.api_key)
        self._model_id = self.MODELS.get(model_name, model_name)

    async def generate(
        self,
        messages: List[Message],
        system_prompt: str,
        max_tokens: int = 1024,
        temperature: float = 0.7
    ) -> ModelResponse:
        """Generate a response using Claude."""
        formatted_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

        response = self.client.messages.create(
            model=self._model_id,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt,
            messages=formatted_messages
        )

        return ModelResponse(
            content=response.content[0].text,
            model=self._model_id,
            tokens_used=response.usage.input_tokens + response.usage.output_tokens,
            stop_reason=response.stop_reason,
            metadata={"usage": {
                "input": response.usage.input_tokens,
                "output": response.usage.output_tokens
            }}
        )

    def get_model_type(self) -> ModelType:
        return ModelType.CLAUDE

    @property
    def supports_streaming(self) -> bool:
        return True
