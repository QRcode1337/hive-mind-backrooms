"""
Business Advisor CLI with Web Research Capabilities.

Specialized swarm interface for business strategy, operations, content creation, and market research.
"""
import asyncio
import argparse
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.tree import Tree
from rich.progress import Progress, SpinnerColumn, TextColumn

from .agents import (
    BusinessPersona,
    BUSINESS_PERSONA_PROMPTS,
    ConversationMode,
    ConversationTurn,
)
from .integrations import ClaudeFlowOrchestrator
from .utils.web_research import WebResearchEngine, ResearchType


console = Console()


def print_business_banner():
    """Print the business advisor banner."""
    banner = """
    ╔═══════════════════════════════════════════════════════════════════════════╗
    ║                                                                           ║
    ║   ██████╗ ██╗   ██╗███████╗██╗███╗   ██╗███████╗███████╗███████╗          ║
    ║   ██╔══██╗██║   ██║██╔════╝██║████╗  ██║██╔════╝██╔════╝██╔════╝          ║
    ║   ██████╔╝██║   ██║███████╗██║██╔██╗ ██║█████╗  ███████╗███████╗          ║
    ║   ██╔══██╗██║   ██║╚════██║██║██║╚██╗██║██╔══╝  ╚════██║╚════██║          ║
    ║   ██████╔╝╚██████╔╝███████║██║██║ ╚████║███████╗███████║███████║          ║
    ║   ╚═════╝  ╚═════╝ ╚══════╝╚═╝╚═╝  ╚═══╝╚══════╝╚══════╝╚══════╝          ║
    ║                                                                           ║
    ║        █████╗ ██████╗ ██╗   ██╗██╗███████╗ ██████╗ ██████╗               ║
    ║       ██╔══██╗██╔══██╗██║   ██║██║██╔════╝██╔═══██╗██╔══██╗              ║
    ║       ███████║██║  ██║██║   ██║██║███████╗██║   ██║██████╔╝              ║
    ║       ██╔══██║██║  ██║╚██╗ ██╔╝██║╚════██║██║   ██║██╔══██╗              ║
    ║       ██║  ██║██████╔╝ ╚████╔╝ ██║███████║╚██████╔╝██║  ██║              ║
    ║       ╚═╝  ╚═╝╚═════╝   ╚═══╝  ╚═╝╚══════╝ ╚═════╝ ╚═╝  ╚═╝              ║
    ║                                                                           ║
    ║              AI-Powered Business Strategy & Research Team                 ║
    ║                                                                           ║
    ╚═══════════════════════════════════════════════════════════════════════════╝
    """
    console.print(banner, style="bright_blue")


def print_team_structure():
    """Display the business advisor team structure."""
    tree = Tree("[bold bright_blue]Business Advisor Team[/bold bright_blue]")

    deliberation = tree.add("[yellow]💡 Deliberation Layer[/yellow]")
    strategist = deliberation.add("[cyan]🎯 The Strategist[/cyan]")
    strategist.add("[dim]Strategic planning & market analysis[/dim]")
    strategist.add("[dim]Competitive positioning & risk assessment[/dim]")

    operator = deliberation.add("[green]⚙️ The Operator[/green]")
    operator.add("[dim]Execution planning & resource allocation[/dim]")
    operator.add("[dim]Process optimization & project management[/dim]")

    action = tree.add("[magenta]🚀 Action Layer[/magenta]")
    creative = action.add("[bright_magenta]🎨 The Creative[/bright_magenta]")
    creative.add("[dim]Content creation & brand development[/dim]")
    creative.add("[dim]Copywriting & marketing campaigns[/dim]")

    researcher = action.add("[bright_cyan]🔍 The Researcher[/bright_cyan]")
    researcher.add("[dim]Market intelligence & web research[/dim]")
    researcher.add("[dim]Competitive analysis & trend spotting[/dim]")

    console.print(tree)


def print_business_turn(turn: ConversationTurn):
    """Print a conversation turn with business styling."""
    persona_colors = {
        "strategist": "cyan",
        "operator": "green",
        "creative": "bright_magenta",
        "researcher": "bright_cyan",
    }

    persona_icons = {
        "strategist": "🎯",
        "operator": "⚙️",
        "creative": "🎨",
        "researcher": "🔍",
    }

    color = persona_colors.get(turn.persona, "white")
    icon = persona_icons.get(turn.persona, "💼")
    header = f"{icon} {turn.agent_name}"

    panel = Panel(
        turn.content,
        title=header,
        border_style=color,
        subtitle=f"Turn {turn.turn_number} | {turn.tokens_used} tokens"
    )
    console.print(panel)
    console.print()


async def run_business_advisor(args):
    """Run a business advisor session."""
    print_business_banner()
    print_team_structure()

    console.print()

    # Show configuration
    table = Table(title="Session Configuration", show_header=False)
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("Challenge", args.challenge or "Strategic planning session")
    table.add_row("Topology", args.topology.upper())
    table.add_row("Max Turns", str(args.turns))
    table.add_row("Provider", args.provider)
    table.add_row("Model", args.model)
    table.add_row("Web Research", "Enabled" if args.web_research else "Disabled")
    table.add_row("Memory", "Enabled" if args.memory else "Disabled")

    console.print(table)
    console.print()

    # Initialize orchestrator
    orchestrator = ClaudeFlowOrchestrator()

    # Initialize web research engine if enabled
    research_engine: Optional[WebResearchEngine] = None
    if args.web_research:
        research_engine = WebResearchEngine(enable_mcp=True)
        console.print("[bright_cyan]🔍 Web research engine initialized[/bright_cyan]")
        console.print()

    # Event handler
    def on_swarm_event(event_type: str, data: dict):
        if event_type == "agent_spawned":
            console.print(f"[green]+ Agent spawned:[/green] {data['name']}")
        elif event_type == "patterns_trained":
            console.print(f"[magenta]💡 Insights learned:[/magenta] {data['pattern_types']}")

    orchestrator.on_swarm_event = on_swarm_event

    # Initialize swarm
    console.print("[cyan]Initializing business advisor swarm...[/cyan]")
    swarm_id = await orchestrator.initialize_swarm(
        topology=args.topology,
        max_agents=4,
        strategy="adaptive"
    )
    console.print(f"[green]✓ Swarm initialized:[/green] {swarm_id}\n")

    # Determine team composition based on focus
    if args.focus == "strategy":
        personas = [BusinessPersona.STRATEGIST, BusinessPersona.RESEARCHER, BusinessPersona.OPERATOR]
        console.print("[cyan]📊 Strategy-focused team assembled[/cyan]\n")
    elif args.focus == "marketing":
        personas = [BusinessPersona.CREATIVE, BusinessPersona.RESEARCHER, BusinessPersona.STRATEGIST]
        console.print("[magenta]📢 Marketing-focused team assembled[/magenta]\n")
    elif args.focus == "execution":
        personas = [BusinessPersona.OPERATOR, BusinessPersona.STRATEGIST, BusinessPersona.CREATIVE]
        console.print("[green]⚡ Execution-focused team assembled[/green]\n")
    else:
        # Full team
        personas = [
            BusinessPersona.STRATEGIST,
            BusinessPersona.OPERATOR,
            BusinessPersona.CREATIVE,
            BusinessPersona.RESEARCHER
        ]
        console.print("[bright_blue]👥 Full advisory team assembled[/bright_blue]\n")

    # Spawn business advisor agents
    console.print("[cyan]Building your business advisor team...[/cyan]")
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Assembling team...", total=None)

        # Note: This would need integration with the actual agent spawning
        # For now, showing the structure

        progress.update(task, completed=True)

    console.print("[green]✓ Team ready for consultation[/green]\n")

    # Start consultation
    console.print("=" * 80)
    console.print("[bold bright_blue]Starting Business Consultation[/bold bright_blue]")
    console.print("=" * 80)
    console.print()

    # Callback for processing turns
    def on_turn_callback(turn: ConversationTurn) -> bool:
        print_business_turn(turn)
        return True

    try:
        # This would integrate with the orchestrator's run_swarm_conversation
        # For now, showing the structure
        console.print("[yellow]⚠️  Integration with orchestrator pending...[/yellow]")
        console.print("[dim]This would run the full swarm conversation here[/dim]\n")

    except KeyboardInterrupt:
        console.print("\n[red]Consultation interrupted[/red]")

    # Final summary
    console.print("=" * 80)
    console.print("[green]✓ Consultation complete[/green]")

    if args.export:
        console.print(f"[cyan]📄 Exporting report...[/cyan]")
        # Would export here


def main():
    """Main entry point for business advisor CLI."""
    parser = argparse.ArgumentParser(
        description="AI-Powered Business Advisor Team with Web Research",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Strategic planning session
  python -m src.business_advisor_cli --challenge "Launch new SaaS product" --focus strategy

  # Marketing campaign development
  python -m src.business_advisor_cli --challenge "Q1 content strategy" --focus marketing --web-research

  # Full team consultation
  python -m src.business_advisor_cli --challenge "Enter European market" --turns 25 --memory --export

  # Competitive analysis
  python -m src.business_advisor_cli --challenge "Analyze top 5 competitors" --focus research --web-research
        """
    )

    parser.add_argument("--challenge", "-c", default="",
                       help="Business challenge or objective")
    parser.add_argument("--turns", "-n", type=int, default=15,
                       help="Max consultation turns")

    parser.add_argument("--topology", default="hierarchical",
                       choices=["hierarchical", "mesh", "star"],
                       help="Team coordination structure")

    parser.add_argument("--focus", default="full",
                       choices=["strategy", "marketing", "execution", "research", "full"],
                       help="Team focus area")

    parser.add_argument("--provider", default="anthropic",
                       choices=["anthropic", "ollama"],
                       help="AI provider")
    parser.add_argument("--model", default="sonnet", help="Model name")

    parser.add_argument("--web-research", action="store_true",
                       help="Enable web research capabilities")
    parser.add_argument("--memory", action="store_true",
                       help="Enable memory persistence")
    parser.add_argument("--export", "-e", action="store_true",
                       help="Export consultation report")

    args = parser.parse_args()
    asyncio.run(run_business_advisor(args))


if __name__ == "__main__":
    main()
