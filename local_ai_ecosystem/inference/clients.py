"""Thin clients over the two local inference backends.

Ollama (:11434) runs qwen3:14b Q4_K_M with full GPU offload (OLLAMA_NUM_GPU=-1).
llama-server (:11435) runs Qwen4-35B-A3B Q4_K_M GGUF on CPU.

Interface (both clients):
    chat(messages, model=None, options=None, timeout=120) -> str
    available() -> bool
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Iterable, Mapping

OLLAMA_URL = "http://localhost:11434"
LLAMA_SERVER_URL = "http://localhost:11435"


class InferenceError(RuntimeError):
    """Raised when an inference backend cannot satisfy a request."""


@dataclass
class Message:
    role: str
    content: str

    def to_dict(self) -> dict:
        return {"role": self.role, "content": self.content}


@dataclass
class InferenceBackend:
    name: str
    base_url: str
    default_model: str | None = None
    timeout: int = 120
    gpu: bool = False

    def chat(
        self,
        messages: Iterable[Mapping[str, str]],
        model: str | None = None,
        options: Mapping | None = None,
        timeout: int | None = None,
    ) -> str:
        raise NotImplementedError

    def available(self) -> bool:
        raise NotImplementedError


def _http_post(url: str, payload: dict, timeout: int) -> str:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8")
    except urllib.error.URLError as exc:
        raise InferenceError(f"backend unreachable at {url}: {exc}") from exc
    except urllib.error.HTTPError as exc:
        raise InferenceError(
            f"backend error {exc.code} at {url}: {exc.read().decode('utf-8', 'replace')[:500]}"
        ) from exc
    return body


class OllamaClient(InferenceBackend):
    """Client for Ollama REST API (/api/chat)."""

    def __init__(
        self,
        base_url: str = OLLAMA_URL,
        default_model: str = "qwen3:14b",
        timeout: int = 120,
    ):
        super().__init__(
            name="ollama",
            base_url=base_url,
            default_model=default_model,
            timeout=timeout,
            gpu=True,
        )

    def available(self) -> bool:
        try:
            req = urllib.request.Request(f"{self.base_url}/api/tags")
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status == 200
        except Exception:  # noqa: BLE001
            return False

    def chat(
        self,
        messages: Iterable[Mapping[str, str]],
        model: str | None = None,
        options: Mapping | None = None,
        timeout: int | None = None,
    ) -> str:
        payload: dict = {
            "model": model or self.default_model,
            "messages": [dict(m) for m in messages],
            "stream": False,
        }
        if options:
            payload["options"] = dict(options)
        body = _http_post(
            f"{self.base_url}/api/chat", payload, timeout or self.timeout
        )
        try:
            data = json.loads(body)
        except json.JSONDecodeError as exc:
            raise InferenceError(f"invalid JSON from ollama: {body[:200]}") from exc
        msg = data.get("message", {})
        content = msg.get("content", "") or ""
        thinking = msg.get("thinking", "") or ""
        # qwen3-family models stream reasoning into `thinking` and the final
        # answer into `content`; prefer content, fall back to thinking when
        # the model emitted nothing else.
        text = content if content else thinking
        if not text:
            raise InferenceError(f"empty response from ollama: {body[:300]}")
        return text


class LlamaServerClient(InferenceBackend):
    """Client for llama-server OpenAI-compatible API (/v1/chat/completions)."""

    def __init__(
        self,
        base_url: str = LLAMA_SERVER_URL,
        default_model: str | None = None,
        timeout: int = 300,
    ):
        super().__init__(
            name="llama-server",
            base_url=base_url,
            default_model=default_model,
            timeout=timeout,
            gpu=False,
        )

    def available(self) -> bool:
        try:
            req = urllib.request.Request(f"{self.base_url}/v1/models")
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status == 200
        except Exception:  # noqa: BLE001
            return False

    def _resolve_model(self, model: str | None) -> str:
        if model:
            return model
        if self.default_model:
            return self.default_model
        # Discover first available model on the server.
        try:
            body = _http_post(f"{self.base_url}/v1/models", {}, 5)
            data = json.loads(body)
            models = data.get("data", [])
            if models:
                return models[0]["id"]
        except Exception:  # noqa: BLE001
            pass
        raise InferenceError("no model specified and none available on llama-server")

    def chat(
        self,
        messages: Iterable[Mapping[str, str]],
        model: str | None = None,
        options: Mapping | None = None,
        timeout: int | None = None,
    ) -> str:
        resolved = self._resolve_model(model)
        payload: dict = {
            "model": resolved,
            "messages": [dict(m) for m in messages],
            "stream": False,
        }
        if options:
            payload.update(dict(options))
        body = _http_post(
            f"{self.base_url}/v1/chat/completions", payload, timeout or self.timeout
        )
        try:
            data = json.loads(body)
        except json.JSONDecodeError as exc:
            raise InferenceError(
                f"invalid JSON from llama-server: {body[:200]}"
            ) from exc
        choices = data.get("choices", [])
        if not choices:
            raise InferenceError(f"no choices from llama-server: {body[:300]}")
        content = choices[0].get("message", {}).get("content", "")
        if content is None:
            content = ""
        if not content:
            raise InferenceError(f"empty response from llama-server: {body[:300]}")
        return content
