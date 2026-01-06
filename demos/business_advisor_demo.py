"""
Business Advisor Team Demo

Demonstrates the 4-persona business advisory system in action with a real
Maryland AI consulting business challenge.
"""
import asyncio
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

from src.agents import (
    BackroomsAgent,
    AgentPersona,
    HiveMindOrchestrator,
    ConversationMode,
    ConversationConfig,
)
from src.providers import AnthropicProvider, OllamaProvider, OpenAIProvider
from src.memory import PersistentMemory


console = Console()


def print_banner():
    """Print demo banner."""
    banner = """
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║        BUSINESS ADVISOR TEAM - LIVE DEMONSTRATION             ║
    ║                                                               ║
    ║     Maryland AI Consulting: Go-to-Market Strategy             ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """
    console.print(banner, style="bright_blue bold")


async def run_business_consultation():
    """Run a full business advisory consultation."""

    print_banner()

    console.print("\n[cyan]Initializing Business Advisory Team...[/cyan]\n")

    # Initialize memory and orchestrator
    memory = PersistentMemory()
    orchestrator = HiveMindOrchestrator(memory=memory, log_dir="demos/logs")

    # Create business challenge
    challenge = """
    Challenge: Create a go-to-market strategy for an AI consulting business
    targeting Maryland small businesses (10-100 employees).

    Context:
    - Offering custom AI models for business automation
    - Outcome-based pricing (pay for savings, not hours)
    - Target verticals: Healthcare, Professional Services, E-commerce
    - Competition: 4 Maryland firms (mostly enterprise-focused)
    - Unique advantage: Custom models vs. off-the-shelf solutions

    Deliverables needed:
    1. Market positioning strategy
    2. Pricing model recommendation
    3. Marketing campaign plan
    4. 90-day execution roadmap
    """

    console.print(Panel(
        challenge,
        title="Business Challenge",
        border_style="yellow"
    ))
    console.print()

    # Add business advisor agents
    # Using OpenAI GPT-4o-mini for reliable multi-agent consultation
    provider = OpenAIProvider(model_name="gpt-4o-mini")

    console.print("[green]+ Adding The Strategist[/green]")
    strategist = orchestrator.add_agent(
        name="The Strategist",
        persona=AgentPersona.STRATEGIST,
        provider=provider
    )

    console.print("[green]+ Adding The Researcher[/green]")
    researcher = orchestrator.add_agent(
        name="The Researcher",
        persona=AgentPersona.RESEARCHER,
        provider=provider
    )

    console.print("[green]+ Adding The Creative[/green]")
    creative = orchestrator.add_agent(
        name="The Creative",
        persona=AgentPersona.CREATIVE,
        provider=provider
    )

    console.print("[green]+ Adding The Operator[/green]")
    operator = orchestrator.add_agent(
        name="The Operator",
        persona=AgentPersona.OPERATOR,
        provider=provider
    )

    console.print("\n[bright_blue]Team assembled! Starting consultation...[/bright_blue]\n")
    console.print("=" * 80)
    console.print()

    # Configure consultation
    config = ConversationConfig(
        mode=ConversationMode.ROUND_ROBIN,  # Each agent contributes in sequence
        max_turns=12,  # 3 rounds of 4 agents
        topic="Go-to-market strategy for Maryland AI consulting",
        enable_memory=True
    )

    orchestrator.start_session(config=config)

    # Run consultation with custom turn handler
    def on_turn(turn):
        """Display each turn with rich formatting."""
        colors = {
            "strategist": "cyan",
            "researcher": "bright_cyan",
            "creative": "bright_magenta",
            "operator": "green",
        }

        icons = {
            "strategist": "🎯",
            "researcher": "🔍",
            "creative": "🎨",
            "operator": "⚙️",
        }

        color = colors.get(turn.persona, "white")
        icon = icons.get(turn.persona, "💼")

        panel = Panel(
            turn.content,
            title=f"{icon} {turn.agent_name}",
            border_style=color,
            subtitle=f"Turn {turn.turn_number} | {turn.tokens_used} tokens"
        )
        console.print(panel)
        console.print()

        return True

    # Execute consultation
    turns = await orchestrator.run_conversation(
        seed_message=challenge,
        on_turn=on_turn
    )

    console.print("=" * 80)
    console.print(f"\n[green]✓ Consultation complete![/green]")
    console.print(f"Total turns: {len(turns)}")
    console.print(f"Session ID: {orchestrator.session_id}")

    # Export results
    export_path = orchestrator.export_html()
    console.print(f"\n[cyan]📄 Full report exported to:[/cyan] {export_path}")

    # Summary
    console.print("\n[bold bright_blue]KEY DELIVERABLES:[/bold bright_blue]")
    console.print("1. ✅ Market positioning strategy")
    console.print("2. ✅ Pricing model recommendation")
    console.print("3. ✅ Marketing campaign plan")
    console.print("4. ✅ 90-day execution roadmap")
    console.print()


async def main():
    """Main entry point."""
    try:
        await run_business_consultation()
    except KeyboardInterrupt:
        console.print("\n[red]Demo interrupted by user[/red]")
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        raise


if __name__ == "__main__":
    asyncio.run(main())
