"""Base provider interface for AI model interactions."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from enum import Enum


class ModelType(Enum):
    CLAUDE = "claude"
    GPT = "gpt"
    OLLAMA = "ollama"
    GEMINI = "gemini"
    OPENROUTER = "openrouter"


@dataclass
class Message:
    """Represents a conversation message."""
    role: str  # "user", "assistant", or "system"
    content: str
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class ModelResponse:
    """Represents a model's response."""
    content: str
    model: str
    tokens_used: int = 0
    stop_reason: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class BaseProvider(ABC):
    """Abstract base class for AI model providers."""

    def __init__(self, model_name: str, api_key: Optional[str] = None):
        self.model_name = model_name
        self.api_key = api_key

    @abstractmethod
    async def generate(
        self,
        messages: List[Message],
        system_prompt: str,
        max_tokens: int = 1024,
        temperature: float = 0.7
    ) -> ModelResponse:
        """Generate a response from the model."""
        pass

    @abstractmethod
    def get_model_type(self) -> ModelType:
        """Return the type of model provider."""
        pass

    @property
    @abstractmethod
    def supports_streaming(self) -> bool:
        """Whether this provider supports streaming responses."""
        pass
