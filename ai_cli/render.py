from __future__ import annotations

from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax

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
        risk_styles = {
            "read_only": ("READ-ONLY", "green"),
            "mutation": ("SYSTEM CHANGE", "yellow"),
            "destructive": ("DESTRUCTIVE", "red"),
        }

        for index, step in enumerate(steps, start=1):
            console.print(f"\n[bold cyan]{index}. {step.get('title', 'Step')}[/bold cyan]")
            command = step.get("command")
            if command:
                risk = str(step.get("risk", "mutation"))
                risk_label, risk_color = risk_styles.get(risk, ("UNCLASSIFIED", "yellow"))
                console.print(
                    Panel(
                        Syntax(f"$ {command}", "bash", theme="ansi_dark", word_wrap=True, background_color="default"),
                        title="[bold white]COMMAND[/bold white]",
                        subtitle=f"[bold {risk_color}]{risk_label}[/bold {risk_color}]",
                        border_style=risk_color,
                        padding=(0, 1),
                        expand=False,
                    )
                )

            explanation = step.get("explanation")
            if explanation:
                console.print(f"[dim]{explanation}[/dim]")

    notes = plan.get("notes", [])
    if notes:
        console.print()
        console.print("[bold]Notes[/bold]")
        for item in notes:
            console.print(f"  • {item}")
    console.print()
    console.rule(style="dim")
    console.print()

def render_error(message: str) -> None:
    console.print(f"[bold red]Error:[/bold red] {message}", style="red")


def render_context(values: dict[str, str]) -> None:
    console.print(Panel("[bold cyan]Detected system context[/bold cyan]", border_style="cyan"))
    for key, value in values.items():
        console.print(f"[bold]{key.replace('_', ' ').title():<22}[/bold] {value}")
