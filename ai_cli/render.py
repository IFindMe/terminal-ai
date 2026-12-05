from __future__ import annotations

from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.text import Text

console = Console(highlight=False, soft_wrap=True)


def render_plan(plan: dict[str, Any]) -> None:
    title = str(plan.get("title", "AI response"))
    summary = str(plan.get("summary", ""))
    console.print()
    console.print(Panel(summary, title=f"[bold cyan]{title}[/bold cyan]", border_style="cyan"))

    prerequisites = plan.get("prerequisites", [])
    if prerequisites:
        console.print("[bold]Prerequisites[/bold]")
        for item in prerequisites:
            console.print(f"  • {item}")

    steps = plan.get("steps", [])
    if steps:
        console.print()
        console.print("[bold]Steps[/bold]")
        for index, step in enumerate(steps, start=1):
            console.print(f"\n[bold cyan]{index}. {step.get('title', 'Step')}[/bold cyan]")
            explanation = step.get("explanation")
            if explanation:
                console.print(f"   {explanation}")

            command = step.get("command")
            if command:
                console.print(Syntax(str(command), "bash", theme="ansi_dark", word_wrap=True))
                risk = step.get("risk", "mutation")
                label = {
                    "read_only": "[green]read-only[/green]",
                    "mutation": "[yellow]system change[/yellow]",
                    "destructive": "[bold red]destructive[/bold red]",
                }.get(risk, "[yellow]unclassified[/yellow]")
                console.print(f"   Risk: {label}")

    notes = plan.get("notes", [])
    if notes:
        console.print()
        console.print("[bold]Notes[/bold]")
        for item in notes:
            console.print(f"  • {item}")
    console.print()


def render_error(message: str) -> None:
    console.print(f"[bold red]Error:[/bold red] {message}", style="red")


def render_context(values: dict[str, str]) -> None:
    console.print(Panel("[bold cyan]Detected system context[/bold cyan]", border_style="cyan"))
    for key, value in values.items():
        console.print(f"[bold]{key.replace('_', ' ').title():<22}[/bold] {value}")
