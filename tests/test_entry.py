import sys

from ai_cli import entry


def test_bare_prompt_gets_ask(monkeypatch):
    captured = {}
    monkeypatch.setattr(sys, "argv", ["ai", "how install docker"])
    monkeypatch.setattr(entry, "app", lambda: captured.setdefault("argv", sys.argv[:]))
    entry.main()
    assert captured["argv"] == ["ai", "ask", "how install docker"]


def test_context_alias(monkeypatch):
    captured = {}
    monkeypatch.setattr(sys, "argv", ["ai", "--context"])
    monkeypatch.setattr(entry, "app", lambda: captured.setdefault("argv", sys.argv[:]))
    entry.main()
    assert captured["argv"] == ["ai", "context"]
