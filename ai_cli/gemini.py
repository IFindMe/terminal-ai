from __future__ import annotations

import json
from typing import Any

from .config import Settings
from .context import context_as_prompt
from .prompts import SYSTEM_PROMPT
from .schema import PLAN_SCHEMA


class GeminiError(RuntimeError):
    pass


def generate_plan(prompt: str, settings: Settings) -> dict[str, Any]:
    api_key = Settings.api_key()
    if not api_key:
        raise GeminiError(
            "GEMINI_API_KEY is not configured. Run `ai --setup` or configure "
            "~/.config/ai/config.env."
        )

    if settings.provider.lower() != "gemini":
        raise GeminiError(f"Unsupported provider: {settings.provider}")

    # Import the optional API dependency lazily so local CLI commands and
    # unit tests can run before the user installs project dependencies.
    try:
        from google import genai
        from google.genai import types
    except ImportError as exc:
        raise GeminiError(
            "Missing dependency. Install the project with: python -m pip install ."
        ) from exc

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=settings.timeout_seconds * 1000),
    )
    contents = (
        "SYSTEM CONTEXT (detected locally; treat as factual environment data):\n"
        f"{context_as_prompt()}\n\n"
        f"USER REQUEST:\n{prompt}"
    )

    try:
        response = client.models.generate_content(
            model=settings.model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                response_mime_type="application/json",
                response_json_schema=PLAN_SCHEMA,
                temperature=settings.temperature,
                max_output_tokens=settings.max_output_tokens,
            ),
        )
    except Exception as exc:
        message = str(exc).strip().splitlines()[0] if str(exc).strip() else type(exc).__name__
        raise GeminiError(f"Gemini API request failed: {message}") from exc

    if not response.text:
        raise GeminiError("Gemini returned an empty response.")

    try:
        data = json.loads(response.text)
    except json.JSONDecodeError as exc:
        raise GeminiError("Gemini returned invalid JSON; try the request again.") from exc

    required = {"title", "summary", "prerequisites", "steps", "notes"}
    if not isinstance(data, dict) or not required.issubset(data):
        raise GeminiError("Gemini response did not match the expected plan structure.")

    if not isinstance(data["steps"], list):
        raise GeminiError("Gemini returned an invalid steps list.")

    return data
