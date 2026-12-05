from __future__ import annotations

import json
import shutil
import subprocess

import typer
from rich.console import Console
from rich.panel import Panel

from . import __version__
from .config import CONFIG_DIR, CONFIG_FILE, ENV_FILE, Settings
from .context import detect_system_context
from .executor import execute_plan
from .gemini import GeminiError, generate_plan
from .render import render_context, render_error, render_plan

app = typer.Typer(
    name="ai",
    help="Terminal-native Linux assistant powered by Google Gemini.",
    add_completion=False,
    no_args_is_help=True,
)
console = Console(highlight=False)

UPDATE_SOURCE = "git+https://github.com/IFindMe/terminal-ai.git@main"


def _write_default_config() -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_FILE.exists():
        CONFIG_FILE.write_text(
            '[provider]\n'
            'name = "gemini"\n'
            'model = "gemini-3.1-flash-lite"\n'
            'temperature = 0.2\n'
            'max_output_tokens = 4096\n'
            'timeout_seconds = 90\n\n'
            '[terminal]\n'
            'stream = false\n'
            'color = true\n\n'
            '[execution]\n'
            'auto_execute_readonly = true\n'
            'require_approval_for_mutations = true\n',
            encoding="utf-8",
        )
    if not ENV_FILE.exists():
        ENV_FILE.write_text(
            "# Google AI Studio API key. Keep this file private.\n"
            "GEMINI_API_KEY=\n",
            encoding="utf-8",
        )
        ENV_FILE.chmod(0o600)


@app.callback()
def main(
    version: bool = typer.Option(False, "--version", "-V", help="Show version and exit."),
) -> None:
    if version:
        console.print(f"terminal-ai {__version__}")
        raise typer.Exit()


@app.command("setup")
def setup() -> None:
    """Create the user configuration files."""
    _write_default_config()
    console.print(f"[green]Created configuration directory:[/green] {CONFIG_DIR}")
    console.print(f"Edit [bold]{ENV_FILE}[/bold] and set GEMINI_API_KEY.")
    console.print(f"Model configuration: {CONFIG_FILE}")


@app.command("context")
def context() -> None:
    """Show detected local system information without calling Gemini."""
    render_context(detect_system_context())


@app.command("config")
def show_config() -> None:
    """Show configuration paths and the selected model (never the API key)."""
    _write_default_config()
    settings = Settings.load()
    console.print(f"Config: {CONFIG_FILE}")
    console.print(f"Credentials: {ENV_FILE}")
    console.print(f"Provider: {settings.provider}")
    console.print(f"Model: {settings.model}")
    console.print(f"API key configured: {'yes' if Settings.api_key() else 'no'}")


@app.command("update")
def update() -> None:
    """Update the global pipx installation from the official GitHub repository."""
    pipx_path = shutil.which("pipx")
    if pipx_path is None:
        render_error("pipx was not found. Install pipx first, then run 'ai update' again.")
        raise typer.Exit(code=1)

    console.print(
        Panel(
            f"Installed version: [bold]{__version__}[/bold]\n"
            "Target: latest version on the official GitHub main branch",
            title="[bold cyan]Update terminal-ai[/bold cyan]",
            border_style="cyan",
        )
    )
    if shutil.which("git") is None:
        render_error("git was not found. Install Git first, then run 'ai update' again.")
        raise typer.Exit(code=1)

    console.print("[dim]Updating the global pipx installation...[/dim]")

    try:
        result = subprocess.run(
            [pipx_path, "install", "--global", "--force", UPDATE_SOURCE],
            check=False,
        )
    except OSError as exc:
        render_error(f"Could not start pipx: {exc}")
        raise typer.Exit(code=1) from exc

    if result.returncode != 0:
        render_error(f"Update failed (pipx exit code {result.returncode}).")
        raise typer.Exit(code=result.returncode)

    console.print(
        "[bold green]Update installed successfully.[/bold green] "
        "Run 'ai --version' to verify the installed version."
    )


@app.command()
def ask(
    prompt: list[str] = typer.Argument(..., help='Request, e.g. "how install docker".'),
    execute: bool = typer.Option(False, "--execute", "-e", help="Execute plan commands; mutations require confirmation."),
    auto: bool = typer.Option(False, "--auto", help="Run only locally allowlisted read-only commands; skip mutations."),
    json_output: bool = typer.Option(False, "--json", help="Print raw structured JSON instead of terminal formatting."),
) -> None:
    """Ask Gemini for terminal-friendly instructions."""
    if execute and auto:
        raise typer.BadParameter("Choose either --execute or --auto, not both.")

    request = " ".join(prompt).strip()
    if not request:
        raise typer.BadParameter("A request is required.")

    settings = Settings.load()
    try:
        plan = generate_plan(request, settings)
    except GeminiError as exc:
        render_error(str(exc))
        raise typer.Exit(code=1) from exc
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted.[/yellow]")
        raise typer.Exit(code=130)

    if json_output:
        console.print_json(json.dumps(plan, ensure_ascii=False))
    else:
        render_plan(plan)

    if execute or auto:
        execute_plan(plan, auto_only=auto)


@app.command("explain")
def explain(
    command: list[str] = typer.Argument(..., help="Shell command to explain."),
) -> None:
    """Explain a shell command."""
    request = "Explain this shell command. Do not execute it:\n" + " ".join(command)
    settings = Settings.load()
    try:
        plan = generate_plan(request, settings)
    except GeminiError as exc:
        render_error(str(exc))
        raise typer.Exit(code=1) from exc
    render_plan(plan)


if __name__ == "__main__":
    app()
