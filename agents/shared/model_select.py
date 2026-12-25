"""
DroidTown model selector.

Now backed by agents/shared/backend.py, which discovers every AI on the
system (Anthropic-compatible, Gemini, Ollama, OpenAI-compatible, local model
files) instead of a static Ollama-only catalog.

Kept API-compatible with the previous version:
  select_model(require_tools=True, show_gpu=True) -> str
  get_local_models() -> list[dict]
  get_cloud_models() -> list[dict]        # always [] now — no static catalog
  check_cloud_access(model_name) -> str
  select_gemini_model() -> str
"""

from __future__ import annotations

import os
import sys
import httpx
from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule

import backend
from backend import Backend, discover_backends, select_and_build, print_discovery_table

console = Console()

OLLAMA_URL = "http://localhost:11434"

# Kept for backward compatibility — the static Ollama cloud catalog is gone;
# cloud models are discovered dynamically now (see backend.discover_ollama).
OLLAMA_CLOUD_CATALOG: list[dict] = []

# ---------------------------------------------------------------------------
# Local Ollama helpers
# ---------------------------------------------------------------------------

def _get_model_capabilities(model_name: str) -> list[str]:
    try:
        resp = httpx.post(
            f"{OLLAMA_URL}/api/show",
            json={"name": model_name},
            timeout=10,
        )
        if resp.status_code == 200:
            return resp.json().get("capabilities", [])
    except Exception:
        pass
    return []


def get_local_models() -> list[dict]:
    """Fetch models from the running Ollama instance."""
    try:
        resp = httpx.get(f"{OLLAMA_URL}/api/tags", timeout=10)
        resp.raise_for_status()
        models = []
        for m in resp.json().get("models", []):
            name = m.get("name", "")
            size = m.get("size", 0)
            size_str = f"{size / 1e9:.1f} GB" if size else "—"
            caps = _get_model_capabilities(name)
            models.append({
                "name": name,
                "size": size_str,
                "cloud": False,
                "capabilities": caps,
                "has_tools": "tools" in caps,
                "source": "local",
            })
        return models
    except httpx.ConnectError:
        console.print(Panel(
            "[bold red]Cannot connect to Ollama.[/bold red]\n\n"
            "Start it with:  [bold cyan]ollama serve[/bold cyan]",
            title="❌ Ollama not running", border_style="red"
        ))
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error fetching local models: {e}[/red]")
        sys.exit(1)


def get_cloud_models() -> list[dict]:
    """Ollama cloud catalog entries.

    The old static catalog is removed — cloud models should be discovered
    from the running endpoint instead of a guessed list. Returns [] so
    callers that import this keep working.
    """
    return []


def check_cloud_access(model_name: str) -> str:
    """
    Check if a cloud model is accessible via Ollama.
    Returns: "ok" | "unauth" | "subscription" | "unknown"
    """
    try:
        resp = httpx.post(
            f"{OLLAMA_URL}/api/chat",
            json={"model": model_name, "messages": [{"role": "user", "content": "hi"}], "stream": False},
            timeout=15,
        )
        txt = resp.text.lower()
        if resp.status_code == 403 or "subscription" in txt:
            return "subscription"
        if resp.status_code == 401 or "unauthorized" in txt:
            return "unauth"
        return "ok"
    except Exception:
        return "unknown"


# ---------------------------------------------------------------------------
# Gemini picker (kept for callers that imported it)
# ---------------------------------------------------------------------------

def select_gemini_model() -> str:
    """Pick a Gemini model from the ones discovered on this system."""
    gemini = [m for m in discover_backends() if m.backend == Backend.GEMINI]
    if not gemini:
        console.print(Panel(
            "[bold red]No Gemini models discovered.[/bold red]\n\n"
            "Set [bold cyan]GEMINI_API_KEY[/bold cyan] to use the Gemini API.",
            title="❌ No Gemini backend", border_style="red"
        ))
        sys.exit(1)
    print_discovery_table(gemini)
    while True:
        try:
            choice = console.input("[bold yellow]Select Gemini model (number): [/bold yellow]").strip()
        except (EOFError, KeyboardInterrupt):
            sys.exit(0)
        if not choice.isdigit() or int(choice) < 1 or int(choice) > len(gemini):
            console.print(f"[red]Enter a number between 1 and {len(gemini)}[/red]")
            continue
        selected = gemini[int(choice) - 1]
        console.print(f"\n[bold green]Using model:[/bold green] {selected.name}\n")
        return selected.name


# ---------------------------------------------------------------------------
# Main selector
# ---------------------------------------------------------------------------

def select_model(require_tools: bool = True, show_gpu: bool = True) -> str:
    """
    Interactive model selection across every AI discovered on the system.

    Shows the GPU status header (when a GPU is present), lists all discovered
    backends, lets the user pick, sets DROIDTOWN_MODEL, and returns the
    chosen model name.
    """
    # GPU detection — import here to avoid circular deps
    if show_gpu:
        try:
            from gpu_detect import setup as gpu_setup
            gpu_setup(silent=False)
        except Exception:
            pass

    console.print(Rule("[bold cyan]🤖  DroidTown — AI backend selection[/bold cyan]"))
    console.print()

    llm = select_and_build(droid="default", require_tools=require_tools,
                           non_interactive=not sys.stdin.isatty())
    if llm is None:
        # select_and_build already printed why (no backend / Claude Code only)
        sys.exit(1)

    model_name = os.environ.get("DROIDTOWN_MODEL", "")
    console.print(f"\n[bold green]Selected model:[/bold green] {model_name}\n")
    return model_name
