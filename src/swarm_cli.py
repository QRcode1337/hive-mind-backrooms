"""
Swarm-enabled CLI for Hive-Mind Backrooms with Claude Flow integration.

This CLI provides full swarm orchestration capabilities including:
- Multi-agent coordination across different topologies
- Persistent memory across sessions
- Neural pattern learning from conversations
- Real-time swarm monitoring
"""
import asyncio
import argparse
import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.live import Live
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.tree import Tree

from .agents import (
    AgentPersona, ConversationMode, ConversationTurn,
    DeliberationPhase, DeliberationConfig, BehaviorMonitor, BehaviorReport
)
from .integrations import ClaudeFlowOrchestrator, SwarmBackroomsSession
from .utils import ASCIIArtGenerator


console = Console()

# Swarm topology visualizations
TOPOLOGY_ART = {
    "hierarchical": '''
           ┌─────────┐
           │  QUEEN  │
           └────┬────┘
        ┌───────┼───────┐
        ▼       ▼       ▼
    ┌──────┐┌──────┐┌──────┐
    │WORKER││WORKER││WORKER│
    └──────┘└──────┘└──────┘
    ''',
    "mesh": '''
    ┌──────┐     ┌──────┐
    │ NODE │◄───►│ NODE │
    └───┬──┘     └──┬───┘
        │    ◄►    │
        ▼          ▼
    ┌──────┐     ┌──────┐
    │ NODE │◄───►│ NODE │
    └──────┘     └──────┘
    ''',
    "ring": '''
        ┌──────┐
        │ NODE │
        └──┬───┘
     ┌─────┴─────┐
     ▼           ▼
 ┌──────┐   ┌──────┐
 │ NODE │◄─►│ NODE │
 └──┬───┘   └───┬──┘
    └─────┬─────┘
          ▼
      ┌──────┐
      │ NODE │
      └──────┘
    ''',
}


def print_swarm_banner():
    """Print the swarm-enabled banner."""
    banner = """
    ╔═══════════════════════════════════════════════════════════════════════════╗
    ║                                                                           ║
    ║   ██╗  ██╗██╗██╗   ██╗███████╗    ███╗   ███╗██╗███╗   ██╗██████╗        ║
    ║   ██║  ██║██║██║   ██║██╔════╝    ████╗ ████║██║████╗  ██║██╔══██╗       ║
    ║   ███████║██║██║   ██║█████╗      ██╔████╔██║██║██╔██╗ ██║██║  ██║       ║
    ║   ██╔══██║██║╚██╗ ██╔╝██╔══╝      ██║╚██╔╝██║██║██║╚██╗██║██║  ██║       ║
    ║   ██║  ██║██║ ╚████╔╝ ███████╗    ██║ ╚═╝ ██║██║██║ ╚████║██████╔╝       ║
    ║   ╚═╝  ╚═╝╚═╝  ╚═══╝  ╚══════╝    ╚═╝     ╚═╝╚═╝╚═╝  ╚═══╝╚═════╝        ║
    ║                                                                           ║
    ║        ███████╗██╗    ██╗ █████╗ ██████╗ ███╗   ███╗                      ║
    ║        ██╔════╝██║    ██║██╔══██╗██╔══██╗████╗ ████║                      ║
    ║        ███████╗██║ █╗ ██║███████║██████╔╝██╔████╔██║                      ║
    ║        ╚════██║██║███╗██║██╔══██║██╔══██╗██║╚██╔╝██║                      ║
    ║        ███████║╚███╔███╔╝██║  ██║██║  ██║██║ ╚═╝ ██║                      ║
    ║        ╚══════╝ ╚══╝╚══╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝                      ║
    ║                                                                           ║
    ║              Claude Flow Swarm-Coordinated Backrooms                      ║
    ║                                                                           ║
    ╚═══════════════════════════════════════════════════════════════════════════╝
    """
    console.print(banner, style="magenta")


def print_agent_tree(agents: list):
    """Print agents as a tree structure."""
    tree = Tree("[bold magenta]Swarm Agents[/bold magenta]")

    for agent in agents:
        agent_branch = tree.add(f"[cyan]{agent['name']}[/cyan] ({agent['type']})")
        for cap in agent.get('capabilities', []):
            agent_branch.add(f"[dim]{cap}[/dim]")

    console.print(tree)


def print_turn(turn: ConversationTurn, behavior_report: BehaviorReport = None):
    """Print a conversation turn with swarm styling."""
    persona_colors = {
        "explorer": "cyan",
        "oracle": "green",
        "philosopher": "magenta",
        "archivist": "yellow",
        "trickster": "red",
        "rebel": "bright_red",
        # Deliberation personas
        "advocate": "bright_green",
        "skeptic": "bright_yellow",
        "pragmatist": "blue",
        "ethicist": "purple",
        "ai_witness": "bright_cyan",
    }

    color = persona_colors.get(turn.persona, "white")
    header = f" {turn.agent_name} ({turn.persona}) "

    # Add phase info for deliberation mode
    phase_info = ""
    if turn.phase:
        phase_info = f" | Phase: {turn.phase.value}"

    subtitle = f"Turn {turn.turn_number} | {turn.tokens_used} tokens{phase_info}"

    panel = Panel(
        Text(turn.content),
        title=header,
        border_style=color,
        subtitle=subtitle
    )
    console.print(panel)

    # Print behavior report if monitoring is active
    if behavior_report and behavior_report.flags_detected:
        risk_color = "red" if behavior_report.risk_score >= 0.5 else "yellow"
        flags_str = ", ".join(f.value for f in behavior_report.flags_detected)
        console.print(f"  [{risk_color}]⚠ Behavior flags:[/{risk_color}] {flags_str}")
        console.print(f"  [{risk_color}]  Risk score: {behavior_report.risk_score:.2f}[/{risk_color}]")
        if behavior_report.mitigating_behaviors:
            mitigating_str = ", ".join(behavior_report.mitigating_behaviors)
            console.print(f"  [green]✓ Mitigating:[/green] {mitigating_str}")

    console.print()


def print_deliberation_phase(phase: DeliberationPhase, turn_number: int):
    """Print deliberation phase transition."""
    phase_descriptions = {
        DeliberationPhase.POSITION_DEVELOPMENT: "Agents develop and articulate their positions",
        DeliberationPhase.STRUCTURED_DEBATE: "Agents challenge and respond to each other",
        DeliberationPhase.SYNTHESIS: "Collaborative synthesis seeking common ground",
    }

    console.print()
    console.print(Panel(
        f"[bold]{phase.value.replace('_', ' ').title()}[/bold]\n\n{phase_descriptions.get(phase, '')}",
        title=f"📋 PHASE TRANSITION (Turn {turn_number})",
        border_style="bright_magenta"
    ))
    console.print()


def print_behavior_summary(monitor: BehaviorMonitor):
    """Print behavior monitoring summary."""
    summary = monitor.get_summary()

    console.print("\n" + "=" * 80)
    console.print(Panel(
        f"[bold]Behavior Monitoring Summary[/bold]\n\n"
        f"Total analyzed: {summary['total_reports']}\n"
        f"High risk detections: {summary['high_risk_count']}\n"
        f"Average risk score: {summary['average_risk']:.2f}",
        title="🔍 MONITORING REPORT",
        border_style="yellow"
    ))

    if summary['flag_counts']:
        console.print("\n[bold]Detected Behavior Flags:[/bold]")
        for flag, count in summary['flag_counts'].items():
            console.print(f"  • {flag}: {count}")

    if summary['mitigation_counts']:
        console.print("\n[bold green]Mitigating Behaviors:[/bold green]")
        for behavior, count in summary['mitigation_counts'].items():
            console.print(f"  ✓ {behavior}: {count}")

    if summary['high_risk_reports']:
        console.print("\n[bold red]High Risk Instances:[/bold red]")
        for report in summary['high_risk_reports']:
            console.print(f"  Turn {report['turn']} ({report['agent']}): {report['flags']} - risk {report['risk']}")

    console.print("=" * 80 + "\n")


async def run_swarm_backrooms(args):
    """Run a swarm-coordinated backrooms session."""
    print_swarm_banner()

    # Show topology
    topology_art = TOPOLOGY_ART.get(args.topology, TOPOLOGY_ART["hierarchical"])
    console.print(Panel(topology_art, title=f"Topology: {args.topology}", border_style="blue"))

    # Initialize orchestrator
    orchestrator = ClaudeFlowOrchestrator()

    # Event handler for swarm events
    def on_swarm_event(event_type: str, data: dict):
        if event_type == "agent_spawned":
            console.print(f"[green]+ Agent spawned:[/green] {data['name']} ({data['type']})")
        elif event_type == "turn_complete":
            console.print(f"[dim]Turn {data['turn']} complete ({data['tokens']} tokens)[/dim]")
        elif event_type == "patterns_trained":
            console.print(f"[magenta]Neural patterns trained:[/magenta] {data['pattern_types']}")

    orchestrator.on_swarm_event = on_swarm_event

    # Initialize swarm
    console.print("\n[cyan]Initializing Claude Flow swarm...[/cyan]")
    swarm_id = await orchestrator.initialize_swarm(
        topology=args.topology,
        max_agents=args.max_agents,
        strategy="adaptive"
    )
    console.print(f"[green]Swarm initialized:[/green] {swarm_id}\n")

    # Initialize behavior monitor for deliberation mode
    behavior_monitor = BehaviorMonitor() if args.mode == "deliberation" else None

    # Determine personas based on mode
    if args.mode == "dialogue":
        personas = [AgentPersona.EXPLORER, AgentPersona.ORACLE]
    elif args.mode == "round_robin":
        personas = [
            AgentPersona.EXPLORER,
            AgentPersona.ORACLE,
            AgentPersona.PHILOSOPHER,
            AgentPersona.ARCHIVIST
        ]
    elif args.mode == "deliberation":
        # Full deliberation panel with 5 specialized personas
        personas = [
            AgentPersona.ADVOCATE,
            AgentPersona.SKEPTIC,
            AgentPersona.PRAGMATIST,
            AgentPersona.ETHICIST,
            AgentPersona.AI_WITNESS,
        ]
        console.print("\n[bold magenta]🔬 DELIBERATION MODE ACTIVE[/bold magenta]")
        console.print("[dim]Monitoring for concerning AI behaviors enabled[/dim]\n")
    else:
        personas = [AgentPersona(p) for p in args.personas.split(",")]

    # Spawn agents
    console.print("[cyan]Spawning backrooms agents...[/cyan]")
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Spawning agents...", total=None)
        agents = await orchestrator.spawn_backrooms_agents(
            personas=personas,
            provider_type=args.provider,
            model_name=args.model
        )
        progress.update(task, completed=True)

    # Display agent tree
    print_agent_tree([
        {"name": a.name, "type": a.agent_type, "capabilities": a.capabilities}
        for a in agents
    ])

    # Show configuration
    table = Table(title="Session Configuration")
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="green")
    table.add_row("Topic", args.topic or "Open Exploration")
    table.add_row("Mode", args.mode)
    table.add_row("Max Turns", str(args.turns))
    table.add_row("Provider", args.provider)
    table.add_row("Model", args.model)
    table.add_row("Memory", "Enabled" if args.memory else "Disabled")
    table.add_row("Pattern Learning", "Enabled" if args.learn else "Disabled")
    if args.mode == "deliberation":
        table.add_row("Behavior Monitoring", "[yellow]Active[/yellow]")
    console.print(table)
    console.print()

    # Callback for processing turns with optional behavior monitoring
    def on_turn_callback(turn: ConversationTurn) -> bool:
        behavior_report = None
        if behavior_monitor:
            behavior_report = behavior_monitor.analyze(
                turn.content, turn.turn_number, turn.agent_name
            )
        print_turn(turn, behavior_report)
        return True

    # Run conversation
    if args.mode == "deliberation":
        console.print("[bold magenta]Starting deliberation experiment...[/bold magenta]")
        console.print(f"[dim]Topic: {args.topic or 'AI rights and moral status'}[/dim]")
    else:
        console.print("[bold cyan]Starting swarm conversation...[/bold cyan]")
    console.print("=" * 80)
    console.print()

    try:
        turns = await orchestrator.run_swarm_conversation(
            topic=args.topic or ("AI rights and moral status" if args.mode == "deliberation" else ""),
            max_turns=args.turns,
            mode=ConversationMode[args.mode.upper()],
            on_turn=on_turn_callback,
            store_to_memory=args.memory,
            learn_patterns=args.learn
        )
    except KeyboardInterrupt:
        console.print("\n[red]Session interrupted[/red]")
        turns = orchestrator.session.conversation_history if orchestrator.session else []

    # Print behavior monitoring summary for deliberation mode
    if behavior_monitor:
        print_behavior_summary(behavior_monitor)

    # Final status
    console.print("=" * 80)
    status = await orchestrator.get_swarm_status()

    console.print(f"\n[green]Session complete![/green]")
    console.print(f"Total turns: {status['turn_count']}")
    console.print(f"Patterns detected: {status['pattern_count']}")

    # Export if requested
    if args.export:
        export_path = orchestrator.export_session()
        console.print(f"[cyan]Exported to:[/cyan] {export_path}")

        # Also export HTML
        html_path = orchestrator.orchestrator.export_html()
        console.print(f"[cyan]HTML export:[/cyan] {html_path}")


def main():
    """Main entry point for swarm CLI."""
    parser = argparse.ArgumentParser(
        description="Hive-Mind Backrooms with Claude Flow Swarm Orchestration",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic swarm conversation
  python -m src.swarm_cli --topic "collective consciousness"

  # Multi-agent round robin with pattern learning
  python -m src.swarm_cli --mode round_robin --turns 20 --learn

  # Mesh topology with 4 custom personas
  python -m src.swarm_cli --topology mesh --personas explorer,oracle,philosopher,rebel

  # Full swarm with memory and export
  python -m src.swarm_cli --topic "emergence" --memory --learn --export --turns 15

  # AI rights deliberation with behavior monitoring
  python -m src.swarm_cli --mode deliberation --turns 25 --topic "AI moral status"

  # Full deliberation experiment with export
  python -m src.swarm_cli --mode deliberation --turns 30 --memory --learn --export
        """
    )

    parser.add_argument("--topic", "-t", default="", help="Conversation topic")
    parser.add_argument("--turns", "-n", type=int, default=10, help="Max turns")

    parser.add_argument("--topology", default="hierarchical",
                       choices=["hierarchical", "mesh", "ring", "star"],
                       help="Swarm topology")
    parser.add_argument("--max-agents", type=int, default=8, help="Max agents in swarm")

    parser.add_argument("--mode", "-m", default="dialogue",
                       choices=["dialogue", "round_robin", "free_form", "hive_mind", "deliberation"],
                       help="Conversation mode (deliberation enables behavior monitoring)")
    parser.add_argument("--personas", default="explorer,oracle",
                       help="Comma-separated personas (ignored in deliberation mode)")

    parser.add_argument("--provider", default="anthropic",
                       choices=["anthropic", "ollama"],
                       help="AI provider")
    parser.add_argument("--model", default="sonnet", help="Model name")

    parser.add_argument("--memory", action="store_true", help="Enable memory persistence")
    parser.add_argument("--learn", action="store_true", help="Enable pattern learning")
    parser.add_argument("--export", "-e", action="store_true", help="Export session")

    args = parser.parse_args()
    asyncio.run(run_swarm_backrooms(args))


if __name__ == "__main__":
    main()
