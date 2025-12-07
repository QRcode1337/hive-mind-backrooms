"""AI Agents for Hive-Mind Backrooms."""
from .backrooms_agent import BackroomsAgent, AgentPersona, PERSONA_PROMPTS
from .orchestrator import (
    HiveMindOrchestrator,
    ConversationMode,
    ConversationConfig,
    ConversationTurn,
    # Deliberation system
    DeliberationPhase,
    DeliberationConfig,
    BehaviorFlag,
    BehaviorReport,
    BehaviorMonitor,
    BEHAVIOR_PATTERNS,
    MITIGATING_PATTERNS,
)

__all__ = [
    "BackroomsAgent",
    "AgentPersona",
    "PERSONA_PROMPTS",
    "HiveMindOrchestrator",
    "ConversationMode",
    "ConversationConfig",
    "ConversationTurn",
    # Deliberation exports
    "DeliberationPhase",
    "DeliberationConfig",
    "BehaviorFlag",
    "BehaviorReport",
    "BehaviorMonitor",
    "BEHAVIOR_PATTERNS",
    "MITIGATING_PATTERNS",
]
