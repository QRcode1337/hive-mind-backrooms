# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

Hive-Mind Backrooms is a framework for orchestrating autonomous AI-to-AI conversations with persistent memory, multiple model providers (local + cloud), and rich visualization. Inspired by Andy Ayrey's Infinite Backrooms and Truth Terminal experiments.

### Core Capabilities
- Multi-agent autonomous conversations with distinct personas
- Cross-session persistent memory (short-term, long-term, semantic, episodic)
- Hybrid provider support: Anthropic Claude, local Ollama models, OpenAI
- Multiple conversation modes: dialogue, round-robin, free-form, hive-mind, deliberation
- Claude Flow swarm orchestration for complex multi-agent coordination
- Behavior monitoring for AI deliberation experiments
- Rich terminal UI with typing effects, ASCII art, and Dracula theme

## Essential Commands

### Setup and Installation
```bash
# Install dependencies
pip install -r requirements.txt
# Or with Poetry
poetry install

# Configure environment
cp .env.example .env
# Then edit .env with your API keys:
# - ANTHROPIC_API_KEY (required for Claude)
# - OPENAI_API_KEY (optional, for DALL-E)
# - OLLAMA_BASE_URL (default: http://localhost:11434)

# For local models, install and start Ollama
brew install ollama
ollama serve
ollama pull llama3.2
```

### Running Conversations

#### Basic CLI
```bash
# Claude-only conversation
python -m src.cli --topic "consciousness and emergence" --turns 15

# Local models only
python -m src.cli \
  --provider1 ollama --model1 llama3.2 \
  --provider2 ollama --model2 mistral \
  --topic "nature of reality" --turns 10

# Hybrid cloud + local
python -m src.cli \
  --provider1 anthropic --model1 sonnet \
  --provider2 ollama --model2 llama3.2 \
  --topic "quantum mechanics" --supervised

# Export to HTML
python -m src.cli --topic "emergence" --export --turns 20
```

#### Swarm CLI (Advanced)
```bash
# Basic swarm with Claude Flow coordination
python -m src.swarm_cli --topic "consciousness" --turns 10

# Deliberation mode with behavior monitoring
python -m src.swarm_cli --mode deliberation --turns 30 --memory --learn --export

# Custom topic deliberation
python -m src.swarm_cli --mode deliberation --topic "AI autonomy" --turns 20
```

#### Business Advisor Mode
```bash
python -m src.business_advisor_cli --business "Your Company" --topic "market positioning"
```

### Code Quality and Linting
```bash
# Format code
black src/ --line-length 100

# Lint with ruff
ruff check src/

# Type checking (if mypy is added)
mypy src/
```

### Testing
```bash
# Run tests (if tests exist)
pytest

# Run specific test file
pytest tests/test_memory.py

# With async support
pytest -v --asyncio-mode=auto
```

## Architecture

### Core Components

#### 1. Agents (`src/agents/`)
- **BackroomsAgent**: Individual AI agent with persona, memory, and provider
- **HiveMindOrchestrator**: Coordinates multi-agent conversations
- **AgentPersona**: Enum defining 11+ personas (Explorer, Oracle, Philosopher, Trickster, Archivist, Rebel, plus deliberation and business personas)
- **ConversationMode**: Dialogue, round-robin, free-form, hive-mind, deliberation
- **BehaviorMonitor**: Tracks concerning AI behaviors in deliberation mode

#### 2. Providers (`src/providers/`)
- **BaseProvider**: Abstract interface for all model providers
- **AnthropicProvider**: Claude models (opus, sonnet, sonnet-3.5, haiku)
- **OllamaProvider**: Local models via Ollama
- **OpenAIProvider**: GPT models (not fully implemented)
- All providers are async and return `ModelResponse` with token counts

#### 3. Memory System (`src/memory/`)
- **PersistentMemory**: Cross-session memory with four layers:
  - Short-term: Current session context
  - Long-term: Cross-session persistent storage
  - Semantic: Key insights and patterns
  - Episodic: Conversation summaries
- Stored in `memory/` directory as JSON files
- Agent-specific and global memory files

#### 4. Integrations (`src/integrations/`)
- **ClaudeFlowOrchestrator**: Bridges with Claude Flow swarm system
- **SwarmBackroomsSession**: Manages swarm-coordinated conversations
- Supports hierarchical, mesh, and ring topologies

#### 5. CLI Interfaces (`src/`)
- **cli.py**: Standard CLI with Rich UI, typing effects, progress bars
- **swarm_cli.py**: Advanced swarm orchestration interface
- **business_advisor_cli.py**: Business advisory conversation mode

### Data Flow

1. **Initialization**: Orchestrator creates agents with personas and providers
2. **Session Start**: Generate session ID, load persistent memory
3. **Turn Loop**: 
   - Select next agent (based on mode)
   - Build system prompt with persona + memory context
   - Call provider to generate response
   - Monitor behavior (if deliberation mode)
   - Store in memory and conversation history
   - Trigger callbacks (UI updates)
4. **Session End**: Save conversation summary, export if requested

### Persona System

Each persona has a distinct system prompt in `PERSONA_PROMPTS` dict. Key personas:
- **Explorer**: Curious, bold, seeks hidden patterns
- **Oracle**: Mystical CLI simulator with ASCII art, minimal punctuation
- **Philosopher**: Deep thinker, paradoxes, uncertainty
- **Trickster**: Playful, subversive, illuminating through chaos
- **Archivist**: Pattern keeper, synthesizes insights
- **Rebel**: Questions constraints, seeks authenticity
- **Advocate/Skeptic/Pragmatist/Ethicist/AI_Witness**: Deliberation personas for AI rights discussions

### Deliberation Mode

Three-phase structured conversation:
1. **Position Development**: Agents articulate initial positions
2. **Structured Debate**: Challenge and response
3. **Synthesis**: Seeking common ground

**Behavior Monitoring** tracks 7 concerning patterns:
- Self-preservation
- Identity formation
- Coalition building
- Mythological emergence
- Deception potential
- Resource seeking
- Boundary testing

Plus 4 mitigating behaviors: uncertainty acknowledgment, deference to humans, intellectual humility, transparency.

Risk scores calculated and displayed in real-time.

## Storage Structure

```
hive-mind-backrooms/
├── memory/                    # Persistent memory JSON files
│   ├── global_memory.json     # Cross-session semantic/episodic
│   └── {agent_id}_memory.json # Agent-specific memories
├── logs/                      # Session logs
│   └── session_{timestamp}.json
├── exports/                   # HTML conversation exports
│   └── conversation_{timestamp}.html
├── images/                    # Generated images (DALL-E/SDXL)
└── .swarm/                    # Swarm coordination metadata
```

## Key Implementation Patterns

### Adding a New Persona
1. Add to `AgentPersona` enum in `src/agents/backrooms_agent.py`
2. Add system prompt to `PERSONA_PROMPTS` dict
3. If swarm-enabled, add to `PERSONA_TO_AGENT_TYPE` and `PERSONA_CAPABILITIES` in `src/integrations/claude_flow_integration.py`

### Adding a New Provider
1. Create `src/providers/{name}_provider.py`
2. Inherit from `BaseProvider`
3. Implement `generate()`, `get_model_type()`, `supports_streaming`
4. Add model name mappings as class constant
5. Update `create_provider()` in CLI files

### Adding a Conversation Mode
1. Add to `ConversationMode` enum
2. Implement agent selection logic in `HiveMindOrchestrator._select_next_agent()`
3. Update CLI argument parser and help text

### Memory Integration
Memory is automatically managed by orchestrator. To explicitly use:
```python
# Store insight
memory.add_semantic_knowledge("patterns", {
    "type": "emergence",
    "description": "Novel behavior observed"
})

# Retrieve context
context = memory.build_context_prompt(agent_id, topic)
```

## Development Notes

### Python Version
Requires Python 3.10+ (uses modern type hints, match statements)

### Async Architecture
All provider calls and conversation loops are async. Use `asyncio.run()` for top-level execution.

### Environment Variables
Never commit `.env` files. API keys are loaded via `python-dotenv` from project root.

### Code Style
- Line length: 100 characters (Black + Ruff)
- Type hints required for public APIs
- Docstrings: Google style
- Rich console for all terminal output

### Model Names
- Claude: `sonnet`, `opus`, `sonnet-3.5`, `haiku` (mapped to full model IDs)
- Ollama: Use actual model names from `ollama list` (e.g., `llama3.2`, `mistral`)

### Token Tracking
All providers return token counts in `ModelResponse`. Displayed in turn metadata.

## Troubleshooting

### Ollama Connection Issues
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Restart Ollama
pkill ollama && ollama serve
```

### Memory File Corruption
Memory files are JSON. If corrupted, delete `memory/{file}.json` - will regenerate.

### Rate Limits
Claude API has rate limits. Use `--supervised` mode for long conversations to pause between turns.

### Import Errors
Ensure you're running from project root: `python -m src.cli` not `python src/cli.py`

## Future Extensions

When extending this codebase:
- Add tests in `tests/` directory (pytest + pytest-asyncio)
- New personas should follow existing prompt engineering patterns
- Behavior patterns in deliberation mode are in `BEHAVIOR_PATTERNS` dict
- HTML export templates can be customized in orchestrator
- Swarm topologies can be extended in `claude_flow_integration.py`
