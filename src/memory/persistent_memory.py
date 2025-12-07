"""Persistent memory system for cross-session continuity."""
import os
import json
import hashlib
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass
class MemoryEntry:
    """A single memory entry."""
    key: str
    value: Any
    timestamp: str
    agent_id: str
    session_id: str
    importance: float = 0.5  # 0-1 scale
    tags: List[str] = None

    def __post_init__(self):
        if self.tags is None:
            self.tags = []


@dataclass
class ConversationSummary:
    """Summary of a conversation for long-term memory."""
    session_id: str
    participants: List[str]
    topic: str
    key_insights: List[str]
    emergent_themes: List[str]
    timestamp: str
    turn_count: int


class PersistentMemory:
    """
    Persistent memory system that maintains state across sessions.

    Features:
    - Short-term: Current session context
    - Long-term: Cross-session persistent storage
    - Semantic: Key insights and patterns
    - Episodic: Specific conversation memories
    """

    def __init__(self, storage_path: str = "memory"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)

        # Memory layers
        self.short_term: Dict[str, List[MemoryEntry]] = {}
        self.semantic: Dict[str, Any] = {}
        self.episodic: List[ConversationSummary] = []

        # Load existing memories
        self._load_memories()

    def _get_memory_file(self, agent_id: str) -> Path:
        """Get the memory file path for an agent."""
        return self.storage_path / f"{agent_id}_memory.json"

    def _get_global_file(self) -> Path:
        """Get the global memory file path."""
        return self.storage_path / "global_memory.json"

    def _load_memories(self):
        """Load memories from persistent storage."""
        global_file = self._get_global_file()
        if global_file.exists():
            with open(global_file, 'r') as f:
                data = json.load(f)
                self.semantic = data.get("semantic", {})
                self.episodic = [
                    ConversationSummary(**s) for s in data.get("episodic", [])
                ]

    def _save_memories(self):
        """Save memories to persistent storage."""
        global_file = self._get_global_file()
        with open(global_file, 'w') as f:
            json.dump({
                "semantic": self.semantic,
                "episodic": [asdict(e) for e in self.episodic],
                "last_updated": datetime.now().isoformat()
            }, f, indent=2)

    def store(
        self,
        agent_id: str,
        key: str,
        value: Any,
        session_id: str,
        importance: float = 0.5,
        tags: List[str] = None
    ):
        """Store a memory entry."""
        entry = MemoryEntry(
            key=key,
            value=value,
            timestamp=datetime.now().isoformat(),
            agent_id=agent_id,
            session_id=session_id,
            importance=importance,
            tags=tags or []
        )

        if agent_id not in self.short_term:
            self.short_term[agent_id] = []
        self.short_term[agent_id].append(entry)

        # Save agent-specific memory
        self._save_agent_memory(agent_id)

    def _save_agent_memory(self, agent_id: str):
        """Save agent-specific memories."""
        memory_file = self._get_memory_file(agent_id)
        entries = self.short_term.get(agent_id, [])
        with open(memory_file, 'w') as f:
            json.dump({
                "agent_id": agent_id,
                "entries": [asdict(e) for e in entries[-100:]],  # Keep last 100
                "last_updated": datetime.now().isoformat()
            }, f, indent=2)

    def retrieve(
        self,
        agent_id: str,
        limit: int = 10,
        tags: List[str] = None,
        min_importance: float = 0.0
    ) -> List[MemoryEntry]:
        """Retrieve memories for an agent."""
        # Load from file if not in memory
        if agent_id not in self.short_term:
            memory_file = self._get_memory_file(agent_id)
            if memory_file.exists():
                with open(memory_file, 'r') as f:
                    data = json.load(f)
                    self.short_term[agent_id] = [
                        MemoryEntry(**e) for e in data.get("entries", [])
                    ]
            else:
                self.short_term[agent_id] = []

        entries = self.short_term[agent_id]

        # Filter by tags
        if tags:
            entries = [e for e in entries if any(t in e.tags for t in tags)]

        # Filter by importance
        entries = [e for e in entries if e.importance >= min_importance]

        # Sort by importance and recency
        entries.sort(key=lambda x: (x.importance, x.timestamp), reverse=True)

        return entries[:limit]

    def store_conversation_summary(self, summary: ConversationSummary):
        """Store a conversation summary for long-term memory."""
        self.episodic.append(summary)
        self._save_memories()

    def get_related_conversations(
        self,
        topic: str,
        limit: int = 5
    ) -> List[ConversationSummary]:
        """Find conversations related to a topic."""
        # Simple keyword matching (could be enhanced with embeddings)
        related = []
        topic_words = set(topic.lower().split())

        for conv in self.episodic:
            conv_words = set(conv.topic.lower().split())
            conv_words.update(
                word.lower()
                for theme in conv.emergent_themes
                for word in theme.split()
            )
            if topic_words & conv_words:
                related.append(conv)

        return related[:limit]

    def add_semantic_knowledge(self, category: str, knowledge: Dict[str, Any]):
        """Add semantic knowledge (patterns, insights, facts)."""
        if category not in self.semantic:
            self.semantic[category] = []
        self.semantic[category].append({
            **knowledge,
            "timestamp": datetime.now().isoformat()
        })
        self._save_memories()

    def get_semantic_knowledge(self, category: str) -> List[Dict[str, Any]]:
        """Retrieve semantic knowledge by category."""
        return self.semantic.get(category, [])

    def build_context_prompt(self, agent_id: str, current_topic: str) -> str:
        """Build a context prompt from memories for an agent."""
        context_parts = []

        # Recent memories
        recent = self.retrieve(agent_id, limit=5, min_importance=0.3)
        if recent:
            context_parts.append("RECENT MEMORIES:")
            for mem in recent:
                context_parts.append(f"  - {mem.key}: {mem.value}")

        # Related conversations
        related = self.get_related_conversations(current_topic, limit=3)
        if related:
            context_parts.append("\nRELATED PAST CONVERSATIONS:")
            for conv in related:
                context_parts.append(f"  - Topic: {conv.topic}")
                context_parts.append(f"    Insights: {', '.join(conv.key_insights[:3])}")

        # Semantic knowledge
        for category in ["patterns", "insights", "discoveries"]:
            knowledge = self.get_semantic_knowledge(category)
            if knowledge:
                context_parts.append(f"\n{category.upper()}:")
                for k in knowledge[-3:]:
                    context_parts.append(f"  - {k.get('content', k)}")

        return "\n".join(context_parts) if context_parts else ""
