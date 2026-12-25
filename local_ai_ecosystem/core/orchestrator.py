"""Task router for local inference.

Routing policy (model-agnostic, local-first):
  qwen3:14b (Ollama :11434, GPU)  -> default for structured extraction, CLI
                                     automation, coding help, summarization
  Qwen4-35B (llama-server :11435, CPU) -> heavy reasoning only, on demand
  Deterministic/local tools        -> math, parsing, validation (no model)

Routing is configurable per task kind; failures fall back to the other backend
only when the task kind allows it (never silently upgrade sensitive material
to the slower CPU model without a record).
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from typing import Iterable, Mapping

from inference.clients import (
    InferenceError,
    LlamaServerClient,
    OllamaClient,
)


@dataclass
class TaskRoute:
    kind: str
    preferred: str  # backend name
    fallback: str | None
    sensitive: bool = False
    max_retries: int = 2


@dataclass
class ModelProfile:
    name: str
    backend: str
    gpu: bool
    context: int
    strengths: list[str]
    measured_tok_s: float | None = None


# Canonical model capability profiles (measured where indicated).
MODEL_PROFILES: dict[str, ModelProfile] = {
    "qwen3:14b": ModelProfile(
        name="qwen3:14b",
        backend="ollama",
        gpu=True,
        context=4096,
        strengths=[
            "structured extraction",
            "CLI automation",
            "coding help",
            "summarization",
        ],
        measured_tok_s=22.7,
    ),
    "Qwen4-35B-A3B": ModelProfile(
        name="Qwen4-35B-A3B",
        backend="llama-server",
        gpu=False,
        context=4096,
        strengths=["complex reasoning", "multimodal MoE"],
        measured_tok_s=5.25,
    ),
}

# Default routing table: task kind -> route.
DEFAULT_ROUTES: dict[str, TaskRoute] = {
    "extract": TaskRoute("extract", "ollama", "llama-server"),
    "summarize": TaskRoute("summarize", "ollama", None),
    "code": TaskRoute("code", "ollama", None),
    "cli_automation": TaskRoute("cli_automation", "ollama", None),
    "reasoning": TaskRoute("reasoning", "llama-server", "ollama"),
    "default": TaskRoute("default", "ollama", None),
}

SENSITIVE_KINDS = {"code", "cli_automation", "extract"}  # keep local; never log content


class Orchestrator:
    """Routes chat tasks to the best available local backend."""

    def __init__(
        self,
        routes: Mapping[str, TaskRoute] | None = None,
        ollama_url: str = "http://localhost:11434",
        llama_url: str = "http://localhost:11435",
    ):
        self.backends = {
            "ollama": OllamaClient(base_url=ollama_url),
            "llama-server": LlamaServerClient(base_url=llama_url),
        }
        self.routes = dict(DEFAULT_ROUTES)
        if routes:
            self.routes.update(routes)
        self._last_backend: str | None = None

    def available_backends(self) -> dict[str, bool]:
        return {name: b.available() for name, b in self.backends.items()}

    def route_for(self, kind: str) -> TaskRoute:
        return self.routes.get(kind, self.routes["default"])

    def chat(
        self,
        messages: Iterable[Mapping[str, str]],
        kind: str = "default",
        model: str | None = None,
        options: Mapping | None = None,
        timeout: int | None = None,
        allow_fallback: bool = True,
    ) -> dict:
        """Chat with automatic backend selection.

        Returns {"text", "backend", "model", "route", "attempts", "sensitive",
        "fallback"}.
        """
        route = self.route_for(kind)
        backend_name = (
            self._backend_for_model(model) if model else route.preferred
        )

        attempts = 0
        last_error: str | None = None
        sensitive = route.sensitive or kind in SENSITIVE_KINDS

        candidates = [backend_name]
        if (
            allow_fallback
            and route.fallback
            and route.fallback != backend_name
            and not sensitive
        ):
            # Never fall back sensitive tasks to the CPU model silently;
            # any fallback is recorded explicitly in the result.
            candidates.append(route.fallback)

        for name in candidates:
            backend = self.backends[name]
            if not backend.available():
                last_error = f"{name} unavailable"
                continue
            chosen_model = model or backend.default_model
            retries = route.max_retries if name == backend_name else 1
            for attempt in range(1, retries + 1):
                attempts += 1
                try:
                    text = backend.chat(
                        messages, model=chosen_model, options=options, timeout=timeout
                    )
                    self._last_backend = name
                    return {
                        "text": text,
                        "backend": name,
                        "model": chosen_model,
                        "route": route,
                        "attempts": attempts,
                        "sensitive": sensitive,
                        "fallback": name != route.preferred,
                    }
                except InferenceError as exc:
                    last_error = str(exc)
                    time.sleep(0.5 * attempt)

        raise InferenceError(
            f"no backend could serve task kind={kind}; last error: {last_error}"
        )

    def structured(
        self,
        messages: Iterable[Mapping[str, str]],
        kind: str = "default",
        options: Mapping | None = None,
        timeout: int | None = None,
    ) -> dict:
        """Chat that must return JSON; raises InferenceError on invalid JSON."""
        msgs = [dict(m) for m in messages]
        if not any(m.get("role") == "system" for m in msgs):
            msgs.insert(
                0,
                {
                    "role": "system",
                    "content": "You are a JSON API. Reply with only valid raw JSON, no reasoning, no markdown fences, no extra text.",
                },
            )
        result = self.chat(msgs, kind=kind, options=options, timeout=timeout)
        text = result["text"].strip()
        # Strip fenced code blocks if the model wrapped JSON in ```json ... ```.
        if text.startswith("```"):
            parts = text.split("```", 2)
            text = parts[1] if len(parts) > 1 else ""
            if text.startswith("json"):
                text = text[4:]
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise InferenceError(
                f"model did not return valid JSON: {text[:300]}"
            ) from exc
        result["json"] = data
        return result

    def _backend_for_model(self, model: str) -> str | None:
        profile = MODEL_PROFILES.get(model)
        return profile.backend if profile else None

    def last_backend(self) -> str | None:
        return self._last_backend


# Module-level convenience router (single shared instance).
_DEFAULT_ORCHESTRATOR: Orchestrator | None = None


def route(
    messages: Iterable[Mapping[str, str]],
    kind: str = "default",
    **kwargs,
) -> dict:
    global _DEFAULT_ORCHESTRATOR
    if _DEFAULT_ORCHESTRATOR is None:
        _DEFAULT_ORCHESTRATOR = Orchestrator()
    return _DEFAULT_ORCHESTRATOR.chat(messages, kind=kind, **kwargs)
