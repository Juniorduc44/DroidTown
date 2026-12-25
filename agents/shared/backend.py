"""
DroidTown AI backend discovery & abstraction.

Discovers every AI available on the local system so DroidTown is never
locked to a single provider:

  - Claude Code          (CLAUDE_CODE env — Claude Code itself is the model,
    no Python process needed)
  - Anthropic-compatible (CLAUDE_API_KEY / ANTHROPIC_API_KEY, base URL from
    ANTHROPIC_BASE_URL — covers real Anthropic, NVIDIA NIM gateways, proxies)
  - Gemini               (GEMINI_API_KEY — Google AI Studio / Vertex)
  - Ollama               (localhost:11434 — reuses models already pulled,
    no duplicate downloads)
  - OpenAI-compatible    (OPENAI_BASE_URL — llama.cpp server, TGI, vLLM, …)
  - Local model files    (*.gguf, *.safetensors on disk — reusable without
    re-downloading; register them with Ollama or point a server at them)

build_llm() returns a LangChain chat model for any discovered backend, or
None for Claude Code (handled by the shell directly).
"""

from __future__ import annotations

import os
import pathlib
import sys
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

import httpx

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()

# ---------------------------------------------------------------------------
# Backend enum
# ---------------------------------------------------------------------------

class Backend(str, Enum):
    CLAUDE_CODE = "claude-code"   # Claude Code itself — no Python LLM object
    CLAUDE_API  = "claude-api"    # Anthropic-compatible API (incl. local NIM)
    GEMINI      = "gemini"        # Google Gemini API
    OLLAMA      = "ollama"        # local Ollama (already-pulled models)
    OPENAI      = "openai"        # generic OpenAI-compatible server
    LOCAL_FILE  = "local-file"    # model file on disk (gguf / safetensors)


BACKEND_LABELS = {
    Backend.CLAUDE_CODE: "claude-code",
    Backend.CLAUDE_API:  "claude-api",
    Backend.GEMINI:      "gemini",
    Backend.OLLAMA:      "ollama",
    Backend.OPENAI:      "openai",
    Backend.LOCAL_FILE:  "local-file",
}

# Default (real Anthropic) base URL — overridable via ANTHROPIC_BASE_URL
ANTHROPIC_DEFAULT_BASE = "https://api.anthropic.com"
OPENAI_DEFAULT_BASE = "https://api.openai.com/v1"
OLLAMA_DEFAULT_URL = "http://localhost:11434"
GEMINI_DEFAULT_BASE = "https://generativelanguage.googleapis.com/v1beta"

# Model-name prefixes used to guess the backend when only a name is known
BACKEND_PREFIXES = {
    "gemini": Backend.GEMINI,
    "claude": Backend.CLAUDE_API,
    "gpt": Backend.OPENAI,
}


@dataclass
class DiscoveredModel:
    """One AI discovered on the system."""
    backend: Backend
    name: str
    label: str                 # human-readable menu line
    source: str                # where it was found (env, endpoint, path)
    size_hint: str = ""        # e.g. "7B", "4.2 GB", "already pulled"
    has_tools: bool = False    # known tool-calling support
    context: str = ""

    @property
    def menu_label(self) -> str:
        parts = [self.label]
        if self.size_hint:
            parts.append(f"[{self.size_hint}]")
        return "  ".join(parts)


# ---------------------------------------------------------------------------
# Discovery
# ---------------------------------------------------------------------------

def _http_get_json(url: str, headers: dict | None = None, timeout: float = 8.0) -> Any:
    try:
        resp = httpx.get(url, headers=headers or {}, timeout=timeout)
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return None


def discover_claude_code() -> list[DiscoveredModel]:
    if os.environ.get("CLAUDE_CODE") or os.environ.get("ANTHROPIC_TOOL_USE"):
        return [
            DiscoveredModel(
                Backend.CLAUDE_CODE, "claude-code",
                "Claude Code (this session — no Python process)",
                "env CLAUDE_CODE=1",
            )
        ]
    return []


def discover_claude_api() -> list[DiscoveredModel]:
    key = os.environ.get("CLAUDE_API_KEY") or os.environ.get("ANTHROPIC_API_KEY") \
        or os.environ.get("ANTHROPIC_AUTH_TOKEN")
    if not key:
        return []
    base_url = os.environ.get("ANTHROPIC_BASE_URL") or ANTHROPIC_DEFAULT_BASE
    base_url = base_url.rstrip("/")
    models: list[DiscoveredModel] = []
    # Try to list models from the endpoint (works for Anthropic & OpenAI-compatible
    # gateways such as NVIDIA NIM at 127.0.0.1:8082)
    listed = _http_get_json(
        f"{base_url}/v1/models",
        headers={"x-api-key": key, "Authorization": f"Bearer {key}"},
    )
    if listed:
        seen: set[str] = set()
        for item in (listed.get("data") or listed.get("models") or []):
            mid = item.get("id") or item.get("name")
            if mid and mid not in seen:
                seen.add(mid)
                models.append(DiscoveredModel(
                    Backend.CLAUDE_API, mid,
                    f"{mid} (Anthropic-compatible API)",
                    f"ANTHROPIC_BASE_URL={base_url}",
                    has_tools=True,
                ))
    else:
        # Endpoint not listable — suggest common names (marked as examples)
        for mid in ("claude-sonnet-4-6", "claude-opus-5-6", "claude-haiku-5-5",
                    "claude-fable-5-2", "claude-3-7-sonnet-20250219"):
            models.append(DiscoveredModel(
                Backend.CLAUDE_API, mid,
                f"{mid} (Anthropic-compatible API · suggested)",
                f"ANTHROPIC_BASE_URL={base_url}",
                has_tools=True,
            ))
    return models


def discover_gemini() -> list[DiscoveredModel]:
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return []
    models: list[DiscoveredModel] = []
    listed = _http_get_json(
        f"{GEMINI_DEFAULT_BASE}/models?key={key}",
    )
    if listed:
        for item in listed if isinstance(listed, list) else listed.get("models", []):
            mid = item.get("name", "").replace("models/", "") if isinstance(item, dict) else str(item)
            if mid:
                models.append(DiscoveredModel(
                    Backend.GEMINI, mid,
                    f"{mid} (Google Gemini)",
                    "env GEMINI_API_KEY",
                    has_tools=True,
                ))
    else:
        for mid in ("gemini-2.0-flash", "gemini-2.0-flash-lite", "gemini-2.5-flash-preview",
                    "gemini-1.5-flash", "gemini-1.5-pro"):
            models.append(DiscoveredModel(
                Backend.GEMINI, mid,
                f"{mid} (Google Gemini · suggested)",
                "env GEMINI_API_KEY",
                has_tools=True,
            ))
    return models


def discover_ollama() -> list[DiscoveredModel]:
    listed = _http_get_json(f"{OLLAMA_DEFAULT_URL}/api/tags")
    models: list[DiscoveredModel] = []
    if listed:
        for m in listed.get("models", []):
            name = m.get("name", "")
            if not name:
                continue
            size = m.get("size", 0)
            size_hint = f"{size / 1e9:.1f} GB" if size else "already pulled"
            caps = m.get("capabilities", []) or []
            models.append(DiscoveredModel(
                Backend.OLLAMA, name,
                f"{name} (Ollama — already pulled)",
                f"Ollama {OLLAMA_DEFAULT_URL}",
                size_hint=size_hint,
                has_tools="tools" in caps,
                context=str(m.get("details", {}).get("context_length", "")),
            ))
    return models


def discover_openai() -> list[DiscoveredModel]:
    base_url = os.environ.get("OPENAI_BASE_URL") or OPENAI_DEFAULT_BASE
    base_url = base_url.rstrip("/")
    key = os.environ.get("OPENAI_API_KEY") or "not-needed"
    models: list[DiscoveredModel] = []
    listed = _http_get_json(
        f"{base_url}/v1/models",
        headers={"Authorization": f"Bearer {key}"},
    )
    if listed:
        for item in listed.get("data", []):
            mid = item.get("id")
            if mid:
                models.append(DiscoveredModel(
                    Backend.OPENAI, mid,
                    f"{mid} (OpenAI-compatible)",
                    f"OPENAI_BASE_URL={base_url}",
                    has_tools=True,
                ))
    return models


_MODEL_EXTENSIONS = {".gguf", ".safetensors", ".bin", ".pt", ".pth", ".model"}


def discover_local_files() -> list[DiscoveredModel]:
    """Scan common model stores for model files already on disk."""
    default_dirs = [
        os.path.expanduser("~/.ollama/models"),
        os.path.expanduser("~/aidata"),
        os.path.expanduser("~/models"),
        os.path.expanduser("~/.cache/huggingface"),
        "/home/coder/aidata",
    ]
    extra = os.environ.get("DROIDTOWN_MODEL_DIRS", "")
    for d in extra.split(os.pathsep):
        if d:
            default_dirs.append(d)

    found: list[DiscoveredModel] = []
    seen_paths: set[str] = set()
    max_files = 40

    for root_dir in default_dirs:
        if not os.path.isdir(root_dir):
            continue
        count = 0
        for dirpath, dirnames, filenames in os.walk(root_dir):
            # prune deep nesting
            depth = dirpath[len(root_dir):].count(os.sep)
            if depth > 3:
                dirnames[:] = []
                continue
            for fn in sorted(filenames):
                if fn.endswith(tuple(_MODEL_EXTENSIONS)) and count < max_files:
                    full = os.path.join(dirpath, fn)
                    if full in seen_paths:
                        continue
                    seen_paths.add(full)
                    count += 1
                    found.append(DiscoveredModel(
                        Backend.LOCAL_FILE, fn,
                        f"{fn} (model file on disk)",
                        full,
                        size_hint="local file — no download needed",
                        has_tools=False,
                    ))
                if count >= max_files:
                    break
    return found


def discover_backends() -> list[DiscoveredModel]:
    """Return every AI discovered on the system, in priority order."""
    found: list[DiscoveredModel] = []
    found += discover_claude_code()
    found += discover_claude_api()
    found += discover_gemini()
    found += discover_ollama()
    found += discover_openai()
    found += discover_local_files()

    # De-duplicate by (backend, name)
    seen: set[tuple[str, str]] = set()
    deduped: list[DiscoveredModel] = []
    for m in found:
        key = (m.backend.value, m.name)
        if key in seen:
            continue
        seen.add(key)
        deduped.append(m)
    return deduped


# ---------------------------------------------------------------------------
# Selection helpers
# ---------------------------------------------------------------------------

def find_model(model_name: str) -> DiscoveredModel | None:
    """Look up a discovered model by exact name."""
    for m in discover_backends():
        if m.name == model_name:
            return m
    return None


def guess_backend(model_name: str) -> Backend:
    """Guess the backend from a model name when it isn't discovered."""
    lower = model_name.lower()
    for prefix, backend in BACKEND_PREFIXES.items():
        if lower.startswith(prefix):
            return backend
    return Backend.OLLAMA


def print_discovery_table(models: list[DiscoveredModel]) -> None:
    """Pretty-print the discovery results grouped by backend."""
    if not models:
        console.print(Panel(
            "[bold red]No AI backends detected on this system.[/bold red]\n\n"
            "Set one of:\n"
            "  • [bold cyan]CLAUDE_API_KEY[/bold cyan] (+ [bold cyan]ANTHROPIC_BASE_URL[/bold cyan] for local gateways)\n"
            "  • [bold cyan]GEMINI_API_KEY[/bold cyan]\n"
            "  • Run [bold cyan]ollama serve[/bold cyan] with models pulled\n"
            "  • [bold cyan]OPENAI_BASE_URL[/bold cyan] for llama.cpp / TGI / vLLM servers\n",
            title="❌ Nothing to run", border_style="red"
        ))
        return

    grouped: dict[Backend, list[DiscoveredModel]] = {}
    for m in models:
        grouped.setdefault(m.backend, []).append(m)

    table = Table(title="🤖 AI backends discovered on this system", border_style="cyan")
    table.add_column("#", style="bold yellow", width=4)
    table.add_column("Backend", style="bold cyan", width=14)
    table.add_column("Model", style="bold white")
    table.add_column("Source", style="dim")
    table.add_column("Details", style="dim")

    for i, (backend, items) in enumerate(grouped.items(), 1):
        for j, m in enumerate(items):
            num = str(i) if j == 0 else ""
            details = []
            if m.size_hint:
                details.append(m.size_hint)
            if m.context:
                details.append(f"ctx {m.context}")
            if not m.has_tools:
                details.append("no tools")
            table.add_row(num, BACKEND_LABELS[backend], m.menu_label, m.source, " · ".join(details))

    console.print(table)
    console.print()


def pick_interactive(models: list[DiscoveredModel], droid: str = "default") -> DiscoveredModel | None:
    """Show the discovery menu and return the user's pick, or None on abort."""
    print_discovery_table(models)
    if not models:
        return None

    while True:
        try:
            choice = console.input(
                f"[bold yellow]Select AI for the {droid} droid (number, or Enter for #1): [/bold yellow]"
            ).strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Aborted.[/dim]")
            return None

        if not choice:
            choice = "1"
        if not choice.isdigit() or int(choice) < 1 or int(choice) > len(models):
            console.print(f"[red]Enter a number between 1 and {len(models)}[/red]")
            continue

        selected = models[int(choice) - 1]
        console.print(f"\n[bold green]Using:[/bold green] {selected.menu_label}\n")
        return selected


# ---------------------------------------------------------------------------
# LLM factory
# ---------------------------------------------------------------------------

def _attach_gpu_env() -> None:
    """Configure Ollama GPU env vars if a GPU is present (Ollama path only)."""
    try:
        from gpu_detect import setup as gpu_setup
        gpu_setup(silent=True)
    except Exception:
        pass


def build_llm(model: DiscoveredModel, temperature: float = 0.0,
              callbacks: list | None = None) -> Any | None:
    """
    Build a LangChain chat model for a DiscoveredModel.

    Returns None for Claude Code (handled by the shell) or when the backend
    cannot be instantiated (missing package, missing credentials).
    """
    if model.backend == Backend.CLAUDE_CODE:
        return None

    if model.backend == Backend.CLAUDE_API:
        try:
            from langchain_anthropic import ChatAnthropic
        except ImportError:
            console.print(Panel(
                "[bold red]langchain-anthropic is not installed.[/bold red]\n\n"
                "Install: [bold cyan]pip install langchain-anthropic[/bold cyan]",
                title="Missing dependency", border_style="red"
            ))
            return None
        key = (os.environ.get("CLAUDE_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")
               or os.environ.get("ANTHROPIC_AUTH_TOKEN") or "")
        base_url = os.environ.get("ANTHROPIC_BASE_URL") or ANTHROPIC_DEFAULT_BASE
        return ChatAnthropic(
            model=model.name,
            api_key=key or None,
            base_url=base_url,
            temperature=temperature,
            callbacks=callbacks or [],
        )

    if model.backend == Backend.GEMINI:
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
        except ImportError:
            console.print(Panel(
                "[bold red]langchain-google-genai is not installed.[/bold red]\n\n"
                "Install: [bold cyan]pip install langchain-google-genai[/bold cyan]",
                title="Missing dependency", border_style="red"
            ))
            return None
        key = os.environ.get("GEMINI_API_KEY") or ""
        return ChatGoogleGenerativeAI(
            model=model.name,
            google_api_key=key or None,
            temperature=temperature,
            callbacks=callbacks or [],
        )

    if model.backend == Backend.OLLAMA:
        _attach_gpu_env()
        try:
            from langchain_ollama import ChatOllama
        except ImportError:
            console.print(Panel(
                "[bold red]langchain-ollama is not installed.[/bold red]\n\n"
                "Install: [bold cyan]pip install langchain-ollama[/bold cyan]",
                title="Missing dependency", border_style="red"
            ))
            return None
        return ChatOllama(
            model=model.name,
            temperature=temperature,
            callbacks=callbacks or [],
        )

    if model.backend == Backend.OPENAI:
        try:
            from langchain_openai import ChatOpenAI
        except ImportError:
            console.print(Panel(
                "[bold red]langchain-openai is not installed.[/bold red]\n\n"
                "Install: [bold cyan]pip install langchain-openai[/bold cyan]",
                title="Missing dependency", border_style="red"
            ))
            return None
        key = os.environ.get("OPENAI_API_KEY") or "not-needed"
        base_url = os.environ.get("OPENAI_BASE_URL") or OPENAI_DEFAULT_BASE
        return ChatOpenAI(
            model=model.name,
            api_key=key,
            base_url=base_url,
            temperature=temperature,
            callbacks=callbacks or [],
        )

    # LOCAL_FILE — a file on disk isn't a chat endpoint by itself.
    console.print(Panel(
        f"[bold yellow]{model.name}[/bold yellow] is a model file on disk.\n\n"
        "Register it with Ollama first:\n"
        "  [bold cyan]ollama create my-model -f Modelfile[/bold cyan]\n"
        "Or point a server at it (llama.cpp / TGI / vLLM) and set\n"
        "  [bold cyan]OPENAI_BASE_URL[/bold cyan] to its endpoint.",
        title="Model file — not directly runnable", border_style="yellow"
    ))
    return None


def build_llm_for_model(model_name: str, temperature: float = 0.0,
                        callbacks: list | None = None) -> Any | None:
    """Look up a discovered model by name and build it."""
    model = find_model(model_name)
    if model is None:
        backend = guess_backend(model_name)
        model = DiscoveredModel(
            backend, model_name, f"{model_name} (guessed backend)", "name guess",
            has_tools=True,
        )
    return build_llm(model, temperature=temperature, callbacks=callbacks)


# ---------------------------------------------------------------------------
# High-level: discover + select + build
# ---------------------------------------------------------------------------

def select_and_build(droid: str = "default", require_tools: bool = True,
                     non_interactive: bool = False) -> Any | None:
    """
    Discover all AIs, let the user pick one (interactively), build it.

    Returns the LangChain chat model, or None when running under Claude Code
    (no Python agent needed) or when nothing is available.
    Sets DROIDTOWN_MODEL in the environment for downstream consumers.
    """
    models = discover_backends()

    # Claude Code present → handled by the shell; nothing for Python to run
    claude_code = [m for m in models if m.backend == Backend.CLAUDE_CODE]
    if claude_code and len(models) == 1:
        console.print(
            "[cyan]Claude Code runtime detected — the "
            f"{droid} droid runs from .factory/droids/ directly.[/cyan]\n"
        )
        return None

    candidates = [m for m in models if m.backend != Backend.CLAUDE_CODE]
    if require_tools:
        tool_candidates = [m for m in candidates if m.has_tools]
        if tool_candidates:
            candidates = tool_candidates

    if not candidates:
        console.print(Panel(
            f"[bold red]No tool-capable AI backend found for the {droid} droid.[/bold red]\n\n"
            "Add a key ([bold cyan]CLAUDE_API_KEY[/bold cyan], [bold cyan]GEMINI_API_KEY[/bold cyan]),\n"
            "run [bold cyan]ollama serve[/bold cyan] with models pulled, or set [bold cyan]OPENAI_BASE_URL[/bold cyan].",
            title="❌ No AI available", border_style="red"
        ))
        return None

    if non_interactive or not sys.stdin.isatty() or len(candidates) == 1:
        selected = candidates[0]
        console.print(f"[bold green]Using:[/bold green] {selected.menu_label} (auto-selected)\n")
    else:
        selected = pick_interactive(candidates, droid)
        if selected is None:
            return None

    os.environ["DROIDTOWN_MODEL"] = selected.name
    llm = build_llm(selected)
    return llm
