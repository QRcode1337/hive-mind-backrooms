"""Ollama provider for local AI model interactions."""
import os
import aiohttp
from typing import List, Optional

from .base import BaseProvider, Message, ModelResponse, ModelType


class OllamaProvider(BaseProvider):
    """Provider for local Ollama models."""

    DEFAULT_MODELS = [
        "llama3.2",
        "mistral",
        "codellama",
        "deepseek-coder",
        "qwen2.5",
        "phi3",
    ]

    def __init__(
        self,
        model_name: str = "llama3.2",
        base_url: str = "http://localhost:11434"
    ):
        super().__init__(model_name)
        self.base_url = base_url

    async def generate(
        self,
        messages: List[Message],
        system_prompt: str,
        max_tokens: int = 1024,
        temperature: float = 0.7
    ) -> ModelResponse:
        """Generate a response using local Ollama model."""

        # Build conversation with system prompt
        full_messages = [{"role": "system", "content": system_prompt}]
        full_messages.extend([
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ])

        payload = {
            "model": self.model_name,
            "messages": full_messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.base_url}/api/chat",
                json=payload
            ) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"Ollama error: {error_text}")

                data = await response.json()

                return ModelResponse(
                    content=data["message"]["content"],
                    model=self.model_name,
                    tokens_used=data.get("eval_count", 0),
                    stop_reason="stop",
                    metadata={
                        "total_duration": data.get("total_duration"),
                        "load_duration": data.get("load_duration"),
                        "prompt_eval_count": data.get("prompt_eval_count")
                    }
                )

    async def list_models(self) -> List[str]:
        """List available local models."""
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{self.base_url}/api/tags") as response:
                if response.status == 200:
                    data = await response.json()
                    return [m["name"] for m in data.get("models", [])]
                return []

    async def pull_model(self, model_name: str) -> bool:
        """Pull a model from Ollama registry."""
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.base_url}/api/pull",
                json={"name": model_name}
            ) as response:
                return response.status == 200

    def get_model_type(self) -> ModelType:
        return ModelType.OLLAMA

    @property
    def supports_streaming(self) -> bool:
        return True
