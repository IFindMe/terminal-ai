"""Dispatch bare requests to the default `ask` command."""

import sys

from .main import app

COMMANDS = {"ask", "setup", "context", "config", "explain", "update"}
ROOT_OPTIONS = {"--help", "-h", "--version", "-V"}

def main() -> None:
    args = sys.argv[1:]
    if args and args[0] == "--context":
        args[0] = "context"
    elif args and args[0] not in COMMANDS and args[0] not in ROOT_OPTIONS:
        args.insert(0, "ask")

    sys.argv = [sys.argv[0], *args]
    app()
