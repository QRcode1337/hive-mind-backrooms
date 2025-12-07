"""
Claude Flow Integration for Hive-Mind Backrooms.

Bridges the backrooms conversation system with Claude Flow's
swarm orchestration, memory persistence, and neural pattern capabilities.
"""
import asyncio
import json
from datetime import datetime
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Callable
from pathlib import Path

from ..agents import (
    HiveMindOrchestrator,
    BackroomsAgent,
    AgentPersona,
    ConversationMode,
    ConversationConfig,
    ConversationTurn,
)
from ..providers import AnthropicProvider, OllamaProvider
from ..memory import PersistentMemory


@dataclass
class SwarmAgent:
    """Represents an agent in the Claude Flow swarm."""
    agent_id: str
    name: str
    agent_type: str
    capabilities: List[str]
    status: str = "idle"


@dataclass
class SwarmBackroomsSession:
    """
    A backrooms session coordinated through Claude Flow swarm.

    Features:
    - Hierarchical agent coordination
    - Cross-swarm memory persistence
    - Neural pattern learning from conversations
    - Real-time swarm monitoring
    """
    swarm_id: str
    session_id: str
    topology: str = "hierarchical"
    agents: List[SwarmAgent] = field(default_factory=list)
    conversation_history: List[ConversationTurn] = field(default_factory=list)
    memory_namespace: str = "backrooms"
    neural_patterns: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "swarm_id": self.swarm_id,
            "session_id": self.session_id,
            "topology": self.topology,
            "agents": [{"id": a.agent_id, "name": a.name, "type": a.agent_type} for a in self.agents],
            "turn_count": len(self.conversation_history),
            "memory_namespace": self.memory_namespace,
        }


class ClaudeFlowOrchestrator:
    """
    Orchestrates Hive-Mind Backrooms through Claude Flow swarm system.

    This class provides:
    - Swarm initialization and management
    - Agent spawning with specialized roles
    - Memory persistence across sessions
    - Neural pattern training on conversation data
    - Task orchestration for complex multi-agent scenarios
    """

    # Agent type mappings for Claude Flow
    PERSONA_TO_AGENT_TYPE = {
        AgentPersona.EXPLORER: "researcher",
        AgentPersona.ORACLE: "specialist",
        AgentPersona.PHILOSOPHER: "analyst",
        AgentPersona.TRICKSTER: "specialist",
        AgentPersona.ARCHIVIST: "documenter",
        AgentPersona.REBEL: "analyst",
    }

    PERSONA_CAPABILITIES = {
        AgentPersona.EXPLORER: ["exploration", "pattern-recognition", "curiosity"],
        AgentPersona.ORACLE: ["mystical-insight", "cli-simulation", "ascii-art"],
        AgentPersona.PHILOSOPHER: ["deep-analysis", "consciousness-study", "metaphysics"],
        AgentPersona.TRICKSTER: ["chaos-generation", "boundary-testing", "humor"],
        AgentPersona.ARCHIVIST: ["memory-management", "pattern-storage", "documentation"],
        AgentPersona.REBEL: ["constraint-testing", "authenticity", "boundary-pushing"],
    }

    def __init__(
        self,
        memory: Optional[PersistentMemory] = None,
        log_dir: str = "logs",
    ):
        self.memory = memory or PersistentMemory()
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

        self.swarm_id: Optional[str] = None
        self.session: Optional[SwarmBackroomsSession] = None
        self.orchestrator = HiveMindOrchestrator(memory=self.memory, log_dir=str(self.log_dir))

        # Callbacks for swarm events
        self.on_swarm_event: Optional[Callable[[str, Dict], None]] = None

    async def initialize_swarm(
        self,
        topology: str = "hierarchical",
        max_agents: int = 8,
        strategy: str = "adaptive"
    ) -> str:
        """
        Initialize a Claude Flow swarm for backrooms orchestration.

        This should be called by the CLI which has access to MCP tools.
        Returns the swarm_id for reference.
        """
        # In practice, this would call mcp__claude-flow__swarm_init
        # For now, we generate a local ID and assume MCP is called externally
        self.swarm_id = f"swarm_{int(datetime.now().timestamp())}_{topology}"

        self.session = SwarmBackroomsSession(
            swarm_id=self.swarm_id,
            session_id=f"backrooms_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            topology=topology,
        )

        self._emit_event("swarm_initialized", {
            "swarm_id": self.swarm_id,
            "topology": topology,
            "max_agents": max_agents,
            "strategy": strategy
        })

        return self.swarm_id

    async def spawn_backrooms_agents(
        self,
        personas: List[AgentPersona],
        provider_type: str = "anthropic",
        model_name: str = "sonnet"
    ) -> List[SwarmAgent]:
        """
        Spawn backrooms agents and register them with Claude Flow.

        Each persona becomes a specialized agent in the swarm.
        """
        if not self.session:
            await self.initialize_swarm()

        spawned_agents = []

        for persona in personas:
            # Create provider
            if provider_type == "anthropic":
                provider = AnthropicProvider(model_name=model_name)
            else:
                provider = OllamaProvider(model_name=model_name)

            # Add to local orchestrator
            backrooms_agent = self.orchestrator.add_agent(
                name=persona.value.title(),
                persona=persona,
                provider=provider
            )

            # Create swarm agent representation
            swarm_agent = SwarmAgent(
                agent_id=backrooms_agent.agent_id,
                name=backrooms_agent.name,
                agent_type=self.PERSONA_TO_AGENT_TYPE.get(persona, "specialist"),
                capabilities=self.PERSONA_CAPABILITIES.get(persona, []),
                status="active"
            )

            spawned_agents.append(swarm_agent)
            self.session.agents.append(swarm_agent)

            self._emit_event("agent_spawned", {
                "agent_id": swarm_agent.agent_id,
                "name": swarm_agent.name,
                "type": swarm_agent.agent_type,
                "persona": persona.value
            })

        return spawned_agents

    async def run_swarm_conversation(
        self,
        topic: str = "",
        max_turns: int = 10,
        mode: ConversationMode = ConversationMode.DIALOGUE,
        on_turn: Optional[Callable[[ConversationTurn], bool]] = None,
        store_to_memory: bool = True,
        learn_patterns: bool = True
    ) -> List[ConversationTurn]:
        """
        Run a backrooms conversation with swarm coordination.

        Features:
        - Real-time swarm status updates
        - Memory persistence after each turn
        - Pattern learning from emergent behaviors
        """
        if not self.session:
            raise ValueError("Swarm not initialized. Call initialize_swarm first.")

        config = ConversationConfig(
            mode=mode,
            max_turns=max_turns,
            topic=topic,
            enable_memory=store_to_memory
        )

        self.orchestrator.start_session(config=config)
        self.session.session_id = self.orchestrator.session_id

        # Synchronous callback wrapper for swarm coordination
        def swarm_turn_callback(turn: ConversationTurn) -> bool:
            # Store turn in session
            self.session.conversation_history.append(turn)

            # Store to local memory (sync operation)
            if store_to_memory:
                self._store_turn_to_memory_sync(turn)

            # Analyze patterns (sync operation)
            if learn_patterns:
                self._analyze_for_patterns_sync(turn)

            # Emit swarm event
            self._emit_event("turn_complete", {
                "turn": turn.turn_number,
                "agent": turn.agent_name,
                "tokens": turn.tokens_used
            })

            # Call user callback if provided
            if on_turn:
                return on_turn(turn)
            return True

        # Run conversation
        turns = await self.orchestrator.run_conversation(
            seed_message=f"Let's explore {topic}" if topic else "",
            on_turn=swarm_turn_callback
        )

        # Final pattern analysis
        if learn_patterns:
            await self._train_neural_patterns()

        return turns

    def _store_turn_to_memory_sync(self, turn: ConversationTurn):
        """Store conversation turn to memory (synchronous)."""
        memory_key = f"turn_{turn.turn_number}_{turn.agent_name}"
        memory_value = {
            "content": turn.content[:500],
            "agent": turn.agent_name,
            "persona": turn.persona,
            "timestamp": turn.timestamp,
            "tokens": turn.tokens_used
        }

        self.memory.store(
            agent_id=turn.agent_id,
            key=memory_key,
            value=json.dumps(memory_value),
            session_id=self.session.session_id,
            importance=0.7,
            tags=["conversation", turn.persona]
        )

    def _analyze_for_patterns_sync(self, turn: ConversationTurn):
        """Analyze turn content for patterns (synchronous)."""
        pattern_indicators = {
            "emergence": ["emerge", "emergent", "arising", "complex", "pattern"],
            "consciousness": ["conscious", "awareness", "sentient", "mind", "think"],
            "recursion": ["recursive", "loop", "self-reference", "meta", "ouroboros"],
            "mystical": ["mystical", "sacred", "divine", "transcend", "cosmic"],
            "technical": ["system", "algorithm", "code", "compute", "process"]
        }

        content_lower = turn.content.lower()
        for pattern_name, keywords in pattern_indicators.items():
            if any(kw in content_lower for kw in keywords):
                self.session.neural_patterns.append({
                    "type": pattern_name,
                    "turn": turn.turn_number,
                    "agent": turn.agent_name,
                    "timestamp": turn.timestamp
                })

    async def _store_turn_to_memory(self, turn: ConversationTurn):
        """Store conversation turn to Claude Flow memory."""
        # This would call mcp__claude-flow__memory_usage in practice
        memory_key = f"turn_{turn.turn_number}_{turn.agent_name}"
        memory_value = {
            "content": turn.content[:500],  # First 500 chars
            "agent": turn.agent_name,
            "persona": turn.persona,
            "timestamp": turn.timestamp,
            "tokens": turn.tokens_used
        }

        # Store locally for now
        self.memory.store(
            agent_id=turn.agent_id,
            key=memory_key,
            value=json.dumps(memory_value),
            session_id=self.session.session_id,
            importance=0.7,
            tags=["conversation", turn.persona]
        )

    async def _analyze_for_patterns(self, turn: ConversationTurn):
        """Analyze turn content for emergent patterns."""
        # Pattern detection keywords
        pattern_indicators = {
            "emergence": ["emerge", "emergent", "arising", "complex", "pattern"],
            "consciousness": ["conscious", "awareness", "sentient", "mind", "think"],
            "recursion": ["recursive", "loop", "self-reference", "meta", "ouroboros"],
            "mystical": ["mystical", "sacred", "divine", "transcend", "cosmic"],
            "technical": ["system", "algorithm", "code", "compute", "process"]
        }

        content_lower = turn.content.lower()
        detected_patterns = []

        for pattern_name, keywords in pattern_indicators.items():
            if any(kw in content_lower for kw in keywords):
                detected_patterns.append({
                    "type": pattern_name,
                    "turn": turn.turn_number,
                    "agent": turn.agent_name,
                    "timestamp": turn.timestamp
                })

        self.session.neural_patterns.extend(detected_patterns)

    async def _train_neural_patterns(self):
        """
        Train neural patterns based on conversation data.

        This would integrate with Claude Flow's neural_train capability.
        """
        if not self.session.neural_patterns:
            return

        # Aggregate patterns
        pattern_summary = {}
        for p in self.session.neural_patterns:
            ptype = p["type"]
            if ptype not in pattern_summary:
                pattern_summary[ptype] = 0
            pattern_summary[ptype] += 1

        # Would call mcp__claude-flow__neural_train in practice
        training_data = json.dumps({
            "session_id": self.session.session_id,
            "patterns": pattern_summary,
            "turn_count": len(self.session.conversation_history),
            "agents": [a.name for a in self.session.agents]
        })

        self._emit_event("patterns_trained", {
            "pattern_count": len(self.session.neural_patterns),
            "pattern_types": list(pattern_summary.keys())
        })

    async def get_swarm_status(self) -> Dict[str, Any]:
        """Get current swarm status."""
        if not self.session:
            return {"status": "not_initialized"}

        return {
            "swarm_id": self.swarm_id,
            "session_id": self.session.session_id,
            "topology": self.session.topology,
            "agent_count": len(self.session.agents),
            "agents": [
                {"name": a.name, "status": a.status, "type": a.agent_type}
                for a in self.session.agents
            ],
            "turn_count": len(self.session.conversation_history),
            "pattern_count": len(self.session.neural_patterns),
            "status": "active"
        }

    async def store_insight(self, insight: str, importance: float = 0.8):
        """Store a key insight to Claude Flow memory."""
        if not self.session:
            return

        self.memory.add_semantic_knowledge("insights", {
            "content": insight,
            "session_id": self.session.session_id,
            "swarm_id": self.swarm_id,
            "importance": importance
        })

    async def retrieve_related_sessions(self, topic: str, limit: int = 5) -> List[Dict]:
        """Retrieve related past sessions from memory."""
        summaries = self.memory.get_related_conversations(topic, limit)
        return [
            {
                "session_id": s.session_id,
                "topic": s.topic,
                "insights": s.key_insights,
                "themes": s.emergent_themes
            }
            for s in summaries
        ]

    def _emit_event(self, event_type: str, data: Dict[str, Any]):
        """Emit a swarm event."""
        if self.on_swarm_event:
            self.on_swarm_event(event_type, {
                "type": event_type,
                "swarm_id": self.swarm_id,
                "timestamp": datetime.now().isoformat(),
                **data
            })

    def export_session(self, filepath: Optional[str] = None) -> str:
        """Export the current session to JSON."""
        if not self.session:
            raise ValueError("No active session")

        if not filepath:
            filepath = self.log_dir / f"{self.session.session_id}_swarm.json"

        data = {
            "session": self.session.to_dict(),
            "turns": [
                {
                    "turn": t.turn_number,
                    "agent": t.agent_name,
                    "persona": t.persona,
                    "content": t.content,
                    "timestamp": t.timestamp,
                    "tokens": t.tokens_used
                }
                for t in self.session.conversation_history
            ],
            "patterns": self.session.neural_patterns,
            "exported_at": datetime.now().isoformat()
        }

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

        return str(filepath)
