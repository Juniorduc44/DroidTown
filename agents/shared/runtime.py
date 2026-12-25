"""
DroidTown unified runtime shim.

Detects which AI is available on the system and returns a LangChain chat
model (or None when Claude Code itself is the runtime).

Detection priority:
  1. Claude Code          (CLAUDE_CODE / ANTHROPIC_TOOL_USE) — shell handles it
  2. Anthropic-compatible (CLAUDE_API_KEY / ANTHROPIC_API_KEY / ANTHROPIC_AUTH_TOKEN,
     base URL from ANTHROPIC_BASE_URL — covers real Anthropic and local gateways
     such as NVIDIA NIM at 127.0.0.1:8082)
  3. Gemini               (GEMINI_API_KEY)
  4. OpenAI-compatible    (OPENAI_API_KEY / OPENAI_BASE_URL — llama.cpp, TGI, vLLM …)
  5. Ollama               (localhost:11434 — reuses models already pulled)

The backend abstraction lives in backend.py; this module keeps the stable API
that agents import (Runtime, detect_runtime, get_llm, …).
"""

from __future__ import annotations

import os
import sys
import pathlib
from enum import Enum
from typing import Any

import httpx
from rich.console import Console
from rich.panel import Panel

# Load .env from the project root (DroidTown/) without overwriting shell vars
try:
    from dotenv import load_dotenv
    _proj_root = pathlib.Path(__file__).resolve().parent.parent.parent
    load_dotenv(_proj_root / ".env", override=False)
except ImportError:
    pass  # dotenv not installed yet — keys must be set in the shell

from backend import build_llm_for_model, select_and_build, discover_backends

console = Console()


class Runtime(str, Enum):
    CLAUDE_CODE = "claude-code"   # running inside Claude Code — no LLM object needed
    CLAUDE_API  = "claude-api"    # Anthropic-compatible API via CLAUDE_API_KEY
    GEMINI      = "gemini"        # Google Gemini API via GEMINI_API_KEY
    OPENAI      = "openai"        # OpenAI-compatible server via OPENAI_*
    OLLAMA      = "ollama"        # local or cloud Ollama


OLLAMA_URL = "http://localhost:11434"

ENV_PRIORITY = [
    "CLAUDE_CODE",
    "ANTHROPIC_TOOL_USE",
    "CLAUDE_API_KEY",
    "ANTHROPIC_API_KEY",
    "ANTHROPIC_AUTH_TOKEN",
    "GEMINI_API_KEY",
    "OPENAI_API_KEY",
    "OPENAI_BASE_URL",
]


def _ollama_reachable(timeout: float = 3.0) -> bool:
    try:
        httpx.get(f"{OLLAMA_URL}/api/tags", timeout=timeout)
        return True
    except Exception:
        return False


# Env var → Runtime (kept separate because names don't match the enum values)
ENV_BACKEND_MAP = {
    "CLAUDE_CODE": Runtime.CLAUDE_CODE,
    "ANTHROPIC_TOOL_USE": Runtime.CLAUDE_CODE,
    "CLAUDE_API_KEY": Runtime.CLAUDE_API,
    "ANTHROPIC_API_KEY": Runtime.CLAUDE_API,
    "ANTHROPIC_AUTH_TOKEN": Runtime.CLAUDE_API,
    "GEMINI_API_KEY": Runtime.GEMINI,
    "OPENAI_API_KEY": Runtime.OPENAI,
    "OPENAI_BASE_URL": Runtime.OPENAI,
}


def detect_runtime() -> Runtime:
    """Return the highest-priority runtime detected on this system."""
    for env_var in ENV_PRIORITY:
        if os.environ.get(env_var):
            return ENV_BACKEND_MAP[env_var]
    if _ollama_reachable():
        return Runtime.OLLAMA
    return Runtime.OLLAMA  # default assumption — get_llm will report if missing


# Runtime in effect for this process
RUNTIME: Runtime = detect_runtime()


def get_llm(droid: str = "default", require_tools: bool = True) -> Any | None:
    """
    Return the appropriate LLM object for the detected runtime.

    - CLAUDE_CODE  → returns None (Claude Code IS the agent; no LLM object needed)
    - otherwise    → discovers every AI on the system, shows a unified menu,
      builds the picked model. Auto-selects when stdin is not a TTY or only one
      candidate exists.

    Sets DROIDTOWN_MODEL in os.environ for downstream consumers (reporter,
    scans, …).
    """
    if RUNTIME == Runtime.CLAUDE_CODE:
        console.print(Panel(
            "[bold cyan]Running inside Claude Code.[/bold cyan]\n"
            "Droids are loaded from [bold].factory/droids/[/bold] via CLAUDE.md.\n"
            "No Ollama process is needed.",
            title="🤖 DroidTown — Claude Code Runtime", border_style="cyan"
        ))
        return None

    return select_and_build(droid=droid, require_tools=require_tools,
                            non_interactive=not sys.stdin.isatty())


def print_runtime_banner() -> None:
    """Print a one-line runtime banner at agent startup."""
    badges = {
        Runtime.CLAUDE_CODE: "[bold cyan]Claude Code[/bold cyan]",
        Runtime.CLAUDE_API:  "[bold green]Claude API[/bold green]",
        Runtime.GEMINI:      "[bold blue]Gemini[/bold blue]",
        Runtime.OPENAI:      "[bold yellow]OpenAI-compatible[/bold yellow]",
        Runtime.OLLAMA:      "[bold magenta]Ollama[/bold magenta]",
    }
    models = discover_backends()
    names = ", ".join(m.name for m in models if m.backend.value != "claude-code") or "none detected"
    console.print(
        f"[dim]DroidTown runtime:[/dim] {badges[RUNTIME]}  "
        f"[dim]·[/dim] [bold cyan]Model:[/bold cyan] "
        f"{os.environ.get('DROIDTOWN_MODEL', names)}"
    )


# ---------------------------------------------------------------------------
# Back-compat aliases (previous names agents/scripts may have imported)
# ---------------------------------------------------------------------------

def get_claude_llm(model_name: str = "claude-sonnet-4-6", **kwargs: Any) -> Any | None:
    """Build a Claude-compatible LLM by name (NIM gateways included)."""
    return build_llm_for_model(model_name, **kwargs)


def get_anthropic_llm(model_name: str = "claude-sonnet-4-6", **kwargs: Any) -> Any | None:
    return get_claude_llm(model_name, **kwargs)


def get_ollama_llm(model_name: str, **kwargs: Any) -> Any | None:
    return build_llm_for_model(model_name, **kwargs)


def get_available_models() -> list[dict]:
    """Lightweight listing of discovered models for tools/reporters."""
    out = []
    for m in discover_backends():
        if m.backend.value == "claude-code":
            continue
        out.append({
            "name": m.name,
            "backend": m.backend.value,
            "source": m.source,
            "has_tools": m.has_tools,
            "size_hint": m.size_hint,
        })
    return out


if __name__ == "__main__":
    print_runtime_banner()
    llm = get_llm(droid="runtime-check")
    if llm is None:
        sys.exit(0)
    console.print(f"[green]LLM ready:[/green] {type(llm).__name__}")
