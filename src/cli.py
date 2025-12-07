"""Rich CLI interface for Hive-Mind Backrooms."""
import asyncio
import argparse
import os
from datetime import datetime
from typing import Optional
from pathlib import Path

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.live import Live
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt, Confirm

from .agents import (
    HiveMindOrchestrator,
    BackroomsAgent,
    AgentPersona,
    ConversationMode,
    ConversationConfig,
    ConversationTurn,
)
from .providers import AnthropicProvider, OllamaProvider, Message
from .memory import PersistentMemory
from .utils import ASCIIArtGenerator


# Dracula color theme
COLORS = {
    "background": "#282A36",
    "foreground": "#F8F8F2",
    "cyan": "#8BE9FD",
    "green": "#50FA7B",
    "purple": "#BD93F9",
    "orange": "#FFB86C",
    "pink": "#FF79C6",
    "red": "#FF5555",
    "yellow": "#F1FA8C",
}

PERSONA_COLORS = {
    AgentPersona.EXPLORER: "cyan",
    AgentPersona.ORACLE: "green",
    AgentPersona.PHILOSOPHER: "purple",
    AgentPersona.TRICKSTER: "orange",
    AgentPersona.ARCHIVIST: "pink",
    AgentPersona.REBEL: "red",
}


console = Console()


def print_banner():
    """Print the welcome banner."""
    banner = """
    ╔═══════════════════════════════════════════════════════════════════╗
    ║                                                                   ║
    ║   ██╗  ██╗██╗██╗   ██╗███████╗    ███╗   ███╗██╗███╗   ██╗██████╗ ║
    ║   ██║  ██║██║██║   ██║██╔════╝    ████╗ ████║██║████╗  ██║██╔══██╗║
    ║   ███████║██║██║   ██║█████╗      ██╔████╔██║██║██╔██╗ ██║██║  ██║║
    ║   ██╔══██║██║╚██╗ ██╔╝██╔══╝      ██║╚██╔╝██║██║██║╚██╗██║██║  ██║║
    ║   ██║  ██║██║ ╚████╔╝ ███████╗    ██║ ╚═╝ ██║██║██║ ╚████║██████╔╝║
    ║   ╚═╝  ╚═╝╚═╝  ╚═══╝  ╚══════╝    ╚═╝     ╚═╝╚═╝╚═╝  ╚═══╝╚═════╝ ║
    ║                                                                   ║
    ║              B A C K R O O M S    E X P L O R E R                ║
    ║                                                                   ║
    ║          Multi-Agent AI Conversations in Liminal Space            ║
    ║                                                                   ║
    ╚═══════════════════════════════════════════════════════════════════╝
    """
    console.print(banner, style="purple")


def print_agent_response(turn: ConversationTurn, typing_effect: bool = True):
    """Print an agent's response with styling."""
    persona = AgentPersona(turn.persona)
    color = PERSONA_COLORS.get(persona, "white")

    header = f" {turn.agent_name} ({turn.persona}) "
    meta = f"Turn {turn.turn_number} | {turn.model} | {turn.tokens_used} tokens"

    if typing_effect:
        # Simulate typing effect
        with Live(refresh_per_second=20) as live:
            displayed = ""
            for char in turn.content:
                displayed += char
                panel = Panel(
                    Text(displayed),
                    title=header,
                    border_style=color,
                    subtitle=meta
                )
                live.update(panel)
                import time
                time.sleep(0.005)  # Adjust speed here
    else:
        panel = Panel(
            Text(turn.content),
            title=header,
            border_style=color,
            subtitle=meta
        )
        console.print(panel)


def create_provider(provider_type: str, model_name: str):
    """Create a provider based on type."""
    if provider_type == "anthropic":
        return AnthropicProvider(model_name=model_name)
    elif provider_type == "ollama":
        return OllamaProvider(model_name=model_name)
    else:
        raise ValueError(f"Unknown provider: {provider_type}")


async def run_backrooms(args):
    """Run the backrooms conversation."""
    print_banner()

    # Show ASCII art
    console.print(ASCIIArtGenerator.get_art("backrooms"), style="dim")

    # Initialize memory
    memory = PersistentMemory(storage_path="memory")

    # Create orchestrator
    orchestrator = HiveMindOrchestrator(memory=memory)

    # Parse agent configuration
    agents_config = [
        {"name": "Explorer", "persona": AgentPersona.EXPLORER, "provider": args.provider1, "model": args.model1},
        {"name": "Oracle", "persona": AgentPersona.ORACLE, "provider": args.provider2, "model": args.model2},
    ]

    # Add agents
    console.print("\n[cyan]Initializing agents...[/cyan]")
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        for cfg in agents_config:
            task = progress.add_task(f"Creating {cfg['name']}...", total=None)
            provider = create_provider(cfg["provider"], cfg["model"])
            orchestrator.add_agent(
                name=cfg["name"],
                persona=cfg["persona"],
                provider=provider
            )
            progress.update(task, completed=True)

    # Show agent table
    table = Table(title="Active Agents")
    table.add_column("Name", style="cyan")
    table.add_column("Persona", style="green")
    table.add_column("Provider", style="yellow")
    table.add_column("Model", style="purple")

    for cfg in agents_config:
        table.add_row(cfg["name"], cfg["persona"].value, cfg["provider"], cfg["model"])
    console.print(table)

    # Configuration
    config = ConversationConfig(
        mode=ConversationMode[args.mode.upper()],
        max_turns=args.turns,
        temperature=args.temperature,
        topic=args.topic or "",
        supervised=args.supervised,
        enable_memory=True
    )

    # Start session
    session_id = orchestrator.start_session(config=config)
    console.print(f"\n[green]Session started: {session_id}[/green]")
    console.print(f"[dim]Topic: {args.topic or 'Open Exploration'}[/dim]")
    console.print(f"[dim]Mode: {args.mode} | Turns: {args.turns} | Temperature: {args.temperature}[/dim]\n")

    # Callback for each turn
    def on_turn(turn: ConversationTurn) -> bool:
        print_agent_response(turn, typing_effect=not args.no_typing)
        console.print()  # Spacing

        if args.supervised:
            action = Prompt.ask(
                "[yellow]Continue?[/yellow]",
                choices=["y", "n", "r", "s"],
                default="y"
            )
            if action == "n":
                return False
            elif action == "s":
                # Skip to next turn
                return True
            elif action == "r":
                # Retry would need special handling
                console.print("[orange]Retry not implemented yet[/orange]")

        return True

    # Run conversation
    console.print("[cyan]Starting conversation...[/cyan]\n")
    console.print("=" * 80)

    try:
        turns = await orchestrator.run_conversation(
            seed_message=args.seed or "",
            on_turn=on_turn
        )
    except KeyboardInterrupt:
        console.print("\n[red]Conversation interrupted by user[/red]")
        turns = orchestrator.conversation_history

    # Summary
    console.print("\n" + "=" * 80)
    console.print(f"\n[green]Conversation complete![/green]")
    console.print(f"Total turns: {len(turns)}")
    console.print(f"Total tokens: {sum(t.tokens_used for t in turns)}")

    # Export
    if args.export:
        html_path = orchestrator.export_html()
        console.print(f"[cyan]Exported to: {html_path}[/cyan]")

    console.print(f"\n[dim]Logs saved to: logs/{session_id}.json[/dim]")


async def list_ollama_models():
    """List available Ollama models."""
    provider = OllamaProvider()
    try:
        models = await provider.list_models()
        if models:
            console.print("[green]Available Ollama models:[/green]")
            for model in models:
                console.print(f"  - {model}")
        else:
            console.print("[yellow]No models found. Run 'ollama pull <model>' to download.[/yellow]")
    except Exception as e:
        console.print(f"[red]Could not connect to Ollama: {e}[/red]")
        console.print("[dim]Make sure Ollama is running: ollama serve[/dim]")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Hive-Mind Backrooms: Multi-Agent AI Conversations",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic conversation with Claude
  python -m src.cli --topic "consciousness"

  # Use local Ollama models
  python -m src.cli --provider1 ollama --model1 llama3.2 --provider2 ollama --model2 mistral

  # Mixed local and cloud
  python -m src.cli --provider1 anthropic --model1 sonnet --provider2 ollama --model2 llama3.2

  # Supervised mode with more turns
  python -m src.cli --supervised --turns 30 --topic "the nature of reality"

  # List available Ollama models
  python -m src.cli --list-models
        """
    )

    parser.add_argument("--topic", "-t", help="Conversation topic")
    parser.add_argument("--seed", "-s", help="Seed message to start conversation")
    parser.add_argument("--turns", "-n", type=int, default=10, help="Maximum turns (default: 10)")
    parser.add_argument("--temperature", type=float, default=0.8, help="Temperature (default: 0.8)")

    parser.add_argument("--mode", "-m", default="dialogue",
                       choices=["dialogue", "round_robin", "free_form", "hive_mind"],
                       help="Conversation mode (default: dialogue)")

    parser.add_argument("--provider1", default="anthropic",
                       choices=["anthropic", "ollama"],
                       help="Provider for first agent (default: anthropic)")
    parser.add_argument("--model1", default="sonnet",
                       help="Model for first agent (default: sonnet)")

    parser.add_argument("--provider2", default="anthropic",
                       choices=["anthropic", "ollama"],
                       help="Provider for second agent (default: anthropic)")
    parser.add_argument("--model2", default="sonnet",
                       help="Model for second agent (default: sonnet)")

    parser.add_argument("--supervised", action="store_true",
                       help="Run in supervised mode with user confirmation")
    parser.add_argument("--export", "-e", action="store_true",
                       help="Export conversation to HTML")
    parser.add_argument("--no-typing", action="store_true",
                       help="Disable typing effect")

    parser.add_argument("--list-models", action="store_true",
                       help="List available Ollama models")

    args = parser.parse_args()

    if args.list_models:
        asyncio.run(list_ollama_models())
        return

    asyncio.run(run_backrooms(args))


if __name__ == "__main__":
    main()
