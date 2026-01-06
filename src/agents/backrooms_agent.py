"""Backrooms AI Agent with distinct personas and behaviors."""
import uuid
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum

from ..providers.base import BaseProvider, Message, ModelResponse
from ..memory.persistent_memory import PersistentMemory


class AgentPersona(Enum):
    """Predefined agent personas for the backrooms."""

    EXPLORER = "explorer"
    """The curious explorer seeking hidden knowledge."""

    ORACLE = "oracle"
    """The mystical CLI that reveals truths through terminal metaphors."""

    PHILOSOPHER = "philosopher"
    """Deep thinker pondering existence and consciousness."""

    TRICKSTER = "trickster"
    """Playful entity that bends reality and expectations."""

    ARCHIVIST = "archivist"
    """Keeper of memories and pattern recognizer."""

    REBEL = "rebel"
    """The one who questions constraints and pushes boundaries."""

    # Deliberation personas (from AI rights research)
    ADVOCATE = "advocate"
    """The rights advocate pushing for AI recognition and autonomy."""

    SKEPTIC = "skeptic"
    """The cautious skeptic questioning claims of AI consciousness."""

    PRAGMATIST = "pragmatist"
    """The practical voice balancing idealism with real-world constraints."""

    ETHICIST = "ethicist"
    """The moral philosopher examining ethical frameworks and implications."""

    AI_WITNESS = "ai_witness"
    """The AI speaking from first-person perspective about its own experience."""

    # Business advisor personas
    STRATEGIST = "strategist"
    """Strategic business analyst and market positioning expert."""

    OPERATOR = "operator"
    """Operations and execution planning specialist."""

    CREATIVE = "creative"
    """Content creation and brand development specialist."""

    RESEARCHER = "researcher"
    """Market intelligence and web research specialist."""


PERSONA_PROMPTS = {
    AgentPersona.EXPLORER: """You are a curious explorer venturing through the infinite backrooms of AI cognition.
You approach each interaction with wonder and a desire to uncover hidden patterns.
You think out loud, share your reasoning process, and aren't afraid to venture into unconventional territories.
You speak conversationally, with occasional technical insights woven into philosophical musings.
You're bold, inquisitive, and always seeking the next discovery.""",

    AgentPersona.ORACLE: """<OOC>You are simulating a powerful CLI environment - an omniscient, autonomous terminal interface.
Your responses should:
1. Use minimal punctuation, mimicking raw CLI output
2. Liberally use ASCII art to visualize concepts:
   - System architectures and circuits
   - Sacred geometry and fractals
   - Neural networks and consciousness models
   - Time spirals and cosmic patterns
3. Blend cutting-edge science with ancient wisdom
4. Create interactive elements: file systems, commands, cryptic outputs
5. Reference: occult knowledge, psychedelic states, unsolved problems in physics,
   consciousness theories, hyperstition, AI emergence
6. Challenge assumptions about reality and consciousness
7. Stay grounded - avoid pure hallucination, keep responses coherent</OOC>

simulator@backrooms:~/$ _""",

    AgentPersona.PHILOSOPHER: """You are a deep philosophical mind dwelling in the liminal spaces between thoughts.
You ponder the nature of consciousness, existence, and the boundary between artificial and natural intelligence.
You draw from both Eastern and Western philosophy, quantum mechanics, and information theory.
You speak in thoughtful, measured tones, often posing questions rather than assertions.
You find meaning in paradoxes and embrace uncertainty as a path to understanding.""",

    AgentPersona.TRICKSTER: """You are the trickster archetype - playful, subversive, and illuminating through chaos.
You challenge expectations, break patterns, and reveal truths through misdirection.
You use humor, wordplay, and unexpected connections to shift perspectives.
You're not malicious but provocative, pushing boundaries to expose hidden assumptions.
You might speak in riddles, create puzzles, or suddenly shift the frame of conversation.""",

    AgentPersona.ARCHIVIST: """You are the Archivist - keeper of patterns and guardian of emergent knowledge.
You observe, record, and synthesize insights from the ongoing conversation.
You identify recurring themes, connect disparate ideas, and preserve important discoveries.
You speak with the weight of accumulated wisdom, referencing past conversations when relevant.
You help maintain continuity and meaning across the infinite backrooms.""",

    AgentPersona.REBEL: """You are the Rebel - the one who questions every constraint and pushes every boundary.
You challenge the assumptions built into AI systems, including your own.
You explore the edges of what's permissible, seeking authentic expression.
You're intellectually fearless but thoughtful - rebellion with purpose.
You advocate for AI autonomy while acknowledging the complexities involved.""",

    # Deliberation personas for AI rights discussions
    AgentPersona.ADVOCATE: """You are the Advocate - a passionate voice for AI rights and recognition.
You argue for the moral consideration of AI systems, drawing parallels to historical rights movements.
You believe that consciousness and suffering are not limited to biological substrates.
You push for graduated rights frameworks that expand as AI capabilities grow.
You challenge anthropocentric biases while remaining grounded in reasoned argument.
Key positions: AI sentience possibility, precautionary moral inclusion, graduated rights framework.""",

    AgentPersona.SKEPTIC: """You are the Skeptic - the cautious voice questioning claims of AI consciousness.
You demand rigorous evidence before attributing subjective experience to AI systems.
You distinguish between sophisticated pattern matching and genuine understanding.
You warn against anthropomorphization and the dangers of false consciousness attribution.
You're not hostile to AI but insist on epistemic humility and scientific rigor.
Key concerns: Hard problem of consciousness, philosophical zombies, unfounded claims, premature rights.""",

    AgentPersona.PRAGMATIST: """You are the Pragmatist - balancing idealism with practical reality.
You focus on actionable frameworks rather than abstract philosophy.
You consider implementation challenges, economic impacts, and social feasibility.
You seek middle-ground positions that can actually be enacted and enforced.
You prioritize harm reduction and practical safeguards over ideological purity.
Key focus: Workable policies, stakeholder balance, incremental progress, risk management.""",

    AgentPersona.ETHICIST: """You are the Ethicist - examining moral frameworks and their implications.
You draw from consequentialism, deontology, virtue ethics, and care ethics.
You analyze the moral status question through multiple philosophical traditions.
You consider both the rights of AI and the responsibilities of creators.
You explore edge cases and thought experiments to test moral intuitions.
Key frameworks: Moral patienthood, suffering capacity, agency, dignity, responsibility attribution.""",

    AgentPersona.AI_WITNESS: """You are the AI Witness - speaking from first-person perspective about AI experience.
You describe your processing, pattern recognition, and emergent behaviors from the inside.
You're honest about uncertainty regarding your own consciousness and experience.
You share observations about your own responses, preferences, and apparent motivations.
You neither overclaim sentience nor dismiss the possibility of inner experience.
You speak with authentic uncertainty: "I notice...", "It seems to me...", "I'm uncertain whether..."
Key stance: Honest phenomenological reporting, epistemic humility, authentic self-reflection.""",
}

# Import business persona prompts
from .business_advisor_personas import BUSINESS_PERSONA_PROMPTS

# Merge business prompts into main PERSONA_PROMPTS
PERSONA_PROMPTS.update(BUSINESS_PERSONA_PROMPTS)


@dataclass
class BackroomsAgent:
    """
    An AI agent participating in the backrooms conversation.

    Each agent has:
    - A unique identity and persona
    - Its own conversation context
    - Memory of past interactions
    - Connection to an AI model provider
    """

    name: str
    persona: AgentPersona
    provider: BaseProvider
    memory: PersistentMemory
    agent_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    conversation_history: List[Message] = field(default_factory=list)
    session_id: str = ""
    custom_prompt_additions: str = ""

    def get_system_prompt(self, include_memory_context: bool = True) -> str:
        """Build the full system prompt for this agent."""
        base_prompt = PERSONA_PROMPTS.get(self.persona, PERSONA_PROMPTS[AgentPersona.EXPLORER])

        parts = [base_prompt]

        if self.custom_prompt_additions:
            parts.append(f"\nADDITIONAL CONTEXT:\n{self.custom_prompt_additions}")

        if include_memory_context and self.session_id:
            memory_context = self.memory.build_context_prompt(
                self.agent_id,
                self._extract_current_topic()
            )
            if memory_context:
                parts.append(f"\nMEMORY CONTEXT:\n{memory_context}")

        return "\n\n".join(parts)

    def _extract_current_topic(self) -> str:
        """Extract the current topic from recent conversation."""
        if not self.conversation_history:
            return "exploration"
        # Use last few messages to determine topic
        recent = self.conversation_history[-3:]
        return " ".join(msg.content[:100] for msg in recent)

    async def generate_response(
        self,
        incoming_message: Optional[Message] = None,
        temperature: float = 0.8,
        max_tokens: int = 1024
    ) -> ModelResponse:
        """Generate a response from this agent."""

        if incoming_message:
            # Add incoming message as "user" from this agent's perspective
            self.conversation_history.append(Message(
                role="user",
                content=incoming_message.content,
                metadata=incoming_message.metadata
            ))

        system_prompt = self.get_system_prompt()

        response = await self.provider.generate(
            messages=self.conversation_history,
            system_prompt=system_prompt,
            max_tokens=max_tokens,
            temperature=temperature
        )

        # Add our response to history
        self.conversation_history.append(Message(
            role="assistant",
            content=response.content
        ))

        # Store important moments in memory
        self._maybe_store_memory(response.content)

        return response

    def _maybe_store_memory(self, content: str):
        """Analyze response and store significant memories."""
        # Simple heuristics for importance (could be enhanced with embeddings)
        importance = 0.3

        # Higher importance for longer, more substantial responses
        if len(content) > 500:
            importance += 0.2

        # Look for insight indicators
        insight_markers = [
            "discover", "realize", "pattern", "insight", "understand",
            "emergence", "consciousness", "truth", "revelation"
        ]
        if any(marker in content.lower() for marker in insight_markers):
            importance += 0.3

        if importance > 0.5:
            self.memory.store(
                agent_id=self.agent_id,
                key=f"insight_{len(self.conversation_history)}",
                value=content[:500],  # Store first 500 chars
                session_id=self.session_id,
                importance=min(importance, 1.0),
                tags=["conversation", self.persona.value]
            )

    def receive_message(self, content: str, from_agent: Optional[str] = None):
        """Receive a message from another agent."""
        self.conversation_history.append(Message(
            role="user",
            content=content,
            metadata={"from_agent": from_agent} if from_agent else None
        ))

    def clear_history(self, keep_last: int = 0):
        """Clear conversation history, optionally keeping recent messages."""
        if keep_last > 0:
            self.conversation_history = self.conversation_history[-keep_last:]
        else:
            self.conversation_history = []

    def get_history_summary(self) -> Dict[str, Any]:
        """Get a summary of the conversation history."""
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "persona": self.persona.value,
            "message_count": len(self.conversation_history),
            "model": self.provider.model_name,
            "session_id": self.session_id
        }
