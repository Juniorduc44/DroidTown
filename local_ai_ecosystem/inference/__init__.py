"""Inference clients for the Local AI Ecosystem.

Backends:
  OllamaClient      -> http://localhost:11434  (qwen3:14b, GPU, primary)
  LlamaServerClient -> http://localhost:11435  (Qwen4-35B-A3B, CPU, heavy reasoning)

Both expose the same small interface: chat(messages, options) -> str.
All inference stays local; no data leaves this machine.
"""
from .clients import InferenceBackend, OllamaClient, LlamaServerClient, InferenceError

__all__ = ["InferenceBackend", "OllamaClient", "LlamaServerClient", "InferenceError"]
