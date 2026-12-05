from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

CONFIG_DIR = Path.home() / ".config" / "ai"
CONFIG_FILE = CONFIG_DIR / "config.toml"
ENV_FILE = CONFIG_DIR / "config.env"


def _load_env_file(path: Path) -> None:
    """Load KEY=VALUE lines without overriding the process environment."""
    if not path.is_file():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("\"'")

        if key and key.replace("_", "").isalnum():
            os.environ.setdefault(key, value)


@dataclass(frozen=True)
class Settings:
    provider: str = "gemini"
    model: str = "gemini-3.1-flash-lite"
    temperature: float = 0.2
    max_output_tokens: int = 4096
    timeout_seconds: int = 90
    stream: bool = False
    color: bool = True
    auto_execute_readonly: bool = True
    require_approval_for_mutations: bool = True

    @classmethod
    def load(cls) -> "Settings":
        _load_env_file(ENV_FILE)

        raw: dict[str, Any] = {}
        if CONFIG_FILE.is_file():
            with CONFIG_FILE.open("rb") as handle:
                raw = tomllib.load(handle)

        provider = raw.get("provider", {})
        terminal = raw.get("terminal", {})
        execution = raw.get("execution", {})

        return cls(
            provider=str(provider.get("name", "gemini")),
            model=str(provider.get("model", "gemini-3.1-flash-lite")),
            temperature=float(provider.get("temperature", 0.2)),
            max_output_tokens=int(provider.get("max_output_tokens", 4096)),
            timeout_seconds=int(provider.get("timeout_seconds", 90)),
            stream=bool(terminal.get("stream", False)),
            color=bool(terminal.get("color", True)),
            auto_execute_readonly=bool(execution.get("auto_execute_readonly", True)),
            require_approval_for_mutations=bool(
                execution.get("require_approval_for_mutations", True)
            ),
        )

    @staticmethod
    def api_key() -> str | None:
        _load_env_file(ENV_FILE)
        return os.environ.get("GEMINI_API_KEY")
