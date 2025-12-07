"""
Hive-Mind Backrooms: Multi-Agent AI Conversations in Liminal Space

A framework for orchestrating autonomous AI-to-AI conversations
with persistent memory, multiple model providers, and rich visualization.
"""

__version__ = "0.1.0"
__author__ = "Patrick Galloway"

from .agents import (
    HiveMindOrchestrator,
    BackroomsAgent,
    AgentPersona,
    ConversationMode,
    ConversationConfig,
)
from .providers import (
    AnthropicProvider,
    OllamaProvider,
    Message,
    ModelResponse,
)
from .memory import (
    PersistentMemory,
    MemoryEntry,
    ConversationSummary,
)

__all__ = [
    "HiveMindOrchestrator",
    "BackroomsAgent",
    "AgentPersona",
    "ConversationMode",
    "ConversationConfig",
    "AnthropicProvider",
    "OllamaProvider",
    "Message",
    "ModelResponse",
    "PersistentMemory",
    "MemoryEntry",
    "ConversationSummary",
]
