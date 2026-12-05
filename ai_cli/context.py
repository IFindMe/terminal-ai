from __future__ import annotations

import os
import platform
import shutil
from pathlib import Path


def _read_os_release() -> dict[str, str]:
    result: dict[str, str] = {}
    path = Path("/etc/os-release")
    if not path.is_file():
        return result

    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if "=" not in line or line.startswith("#"):
            continue
        key, value = line.split("=", 1)
        result[key] = value.strip().strip('"')
    return result


def detect_system_context() -> dict[str, str]:
    release = _read_os_release()
    package_manager = "unknown"
    for candidate in ("apt", "dnf", "yum", "pacman", "zypper", "apk"):
        if shutil.which(candidate):
            package_manager = candidate
            break

    return {
        "os": platform.system(),
        "distribution": release.get("PRETTY_NAME", platform.platform()),
        "distribution_id": release.get("ID", "unknown"),
        "version": release.get("VERSION_ID", "unknown"),
        "kernel": platform.release(),
        "architecture": platform.machine(),
        "package_manager": package_manager,
        "shell": os.environ.get("SHELL", "unknown"),
        "working_directory": os.getcwd(),
        "user": os.environ.get("USER", "unknown"),
    }


def context_as_prompt() -> str:
    values = detect_system_context()
    return "\n".join(f"{key}: {value}" for key, value in values.items())
