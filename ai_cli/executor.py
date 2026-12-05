from __future__ import annotations

import re
import shlex
import subprocess
from typing import Any

import typer
from rich.console import Console

console = Console(highlight=False, soft_wrap=True)

# These commands are only auto-run when they are used in a read-only form.
READ_ONLY_COMMANDS = {
    "uname", "ls", "pwd", "whoami", "id", "hostname", "date",
    "df", "free", "uptime", "ps", "top", "lscpu", "lsblk",
    "blkid", "findmnt", "mount", "which", "whereis",
    "dpkg", "apt-cache", "rpm", "pacman", "apk", "systemctl",
    "ss", "ip", "docker", "podman",
}

# Tokens/options that make otherwise inspect-oriented commands unsafe.
DANGEROUS_PATTERNS = [
    re.compile(r"(^|/)rm$"),
    re.compile(r"(^|/)dd$"),
    re.compile(r"(^|/)mkfs"),
    re.compile(r"(^|/)fdisk$"),
    re.compile(r"(^|/)parted$"),
    re.compile(r"(^|/)shutdown$"),
    re.compile(r"(^|/)reboot$"),
    re.compile(r"(^|/)poweroff$"),
]

SHELL_OPERATORS = re.compile(r"&&|\|\||[;|<>`]|\$\(")


def parse_command(command: str) -> list[str]:
    command = command.strip()
    if not command:
        raise ValueError("Empty command.")
    if "\n" in command or "\r" in command:
        raise ValueError("Only one command per step is allowed.")
    if SHELL_OPERATORS.search(command):
        raise ValueError("Shell operators and command chaining are not allowed.")
    try:
        argv = shlex.split(command)
    except ValueError as exc:
        raise ValueError(f"Cannot parse command: {exc}") from exc
    if not argv:
        raise ValueError("Empty command.")
    return argv


def is_safe_read_only(command: str) -> bool:
    try:
        argv = parse_command(command)
    except ValueError:
        return False

    executable = argv[0].rsplit("/", 1)[-1]
    if executable == "sudo" or executable not in READ_ONLY_COMMANDS:
        return False
    if any(pattern.search(executable) for pattern in DANGEROUS_PATTERNS):
        return False

    args = argv[1:]
    if executable in {"dpkg"} and not any(arg in {"-l", "--list", "-s", "--status"} for arg in args):
        return False
    if executable == "systemctl":
        allowed = {"status", "is-active", "is-enabled", "list-units", "list-unit-files", "show"}
        if not args or args[0] not in allowed:
            return False
    if executable == "ip":
        if not args or args[0] not in {"address", "addr", "link", "route", "neigh"}:
            return False
        if any(arg in {"add", "del", "delete", "set", "flush", "replace"} for arg in args):
            return False
    if executable in {"docker", "podman"}:
        if not args or args[0] not in {"version", "info", "ps", "images"}:
            return False
    if executable == "apt-cache" and (not args or args[0] not in {"policy", "show", "search", "depends", "rdepends"}):
        return False
    if executable == "rpm" and (not args or args[0] not in {"-q", "-qa", "-qi", "-qf"}):
        return False
    if executable == "pacman" and (not args or args[0] not in {"-Q", "-Qi", "-Qs"}):
        return False
    if executable == "apk" and (not args or args[0] not in {"info", "search"}):
        return False
    if executable == "mount" and args:
        return False
    if executable == "date" and args and not args[0].startswith("+"):
        return False
    if executable == "find" and any(arg in {"-delete", "-exec", "-execdir", "-ok", "-okdir"} for arg in args):
        return False
    if any(arg in {"-i", "--in-place", "--delete", "clean", "prune", "remove", "rm"} for arg in args):
        if executable in {"sed", "git", "docker", "podman", "apt", "apt-get", "dnf", "yum", "pacman"}:
            return False
    return True


def execute_plan(plan: dict[str, Any], auto_only: bool = False) -> None:
    steps = plan.get("steps", [])
    if not steps:
        console.print("[yellow]No executable steps in this plan.[/yellow]")
        return

    for index, step in enumerate(steps, start=1):
        command = step.get("command")
        if not command:
            continue

        console.print(f"\n[bold]Step {index}: {step.get('title', 'Command')}[/bold]")
        console.print(f"$ {command}")

        try:
            argv = parse_command(str(command))
        except ValueError as exc:
            console.print(f"[red]Skipped: {exc}[/red]")
            continue

        safe = is_safe_read_only(str(command))
        if auto_only and not safe:
            console.print("[yellow]Skipped: --auto only runs locally allowlisted read-only commands.[/yellow]")
            continue

        if not safe:
            console.print("[yellow]This command may modify the system or execute an unreviewed operation.[/yellow]")
            if not typer.confirm("Execute this exact command?", default=False):
                console.print("[dim]Skipped.[/dim]")
                continue

        try:
            completed = subprocess.run(
                argv,
                check=False,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=300,
            )
        except FileNotFoundError:
            console.print(f"[red]Command not found: {argv[0]}[/red]")
            continue
        except subprocess.TimeoutExpired:
            console.print("[red]Command timed out after 300 seconds.[/red]")
            continue
        except OSError as exc:
            console.print(f"[red]Could not execute command: {exc}[/red]")
            continue

        output = completed.stdout.rstrip()
        if output:
            console.print(output)
        console.print(f"[green]Exit code: {completed.returncode}[/green]" if completed.returncode == 0
                      else f"[red]Exit code: {completed.returncode}[/red]")
        if completed.returncode != 0:
            console.print("[yellow]Stopped after a failed command. Review the error before continuing.[/yellow]")
            break
