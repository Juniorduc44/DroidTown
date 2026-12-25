# Architecture 01 — Local AI Ecosystem Phase 1

**Date:** 2026-12-25  
**Directive:** local_ai_ecosystem_directive_01.md §5, §7

## Design principles

Headless-first, model-agnostic, local-first, free-first, modular, measured improvement, reversibility/security. Core tools accessible via CLI/API; MCP is an optional integration layer, not mandatory.

## Component diagram (text)

```
┌─────────────────────────────────────────────────────────────────┐
│                      Agents (DroidTown droids)                  │
│  reviewer | cli | browser | gpu | planner | researcher          │
│  agents/*.py in /home/coder/DroidTown                           │
└──────────────────────┬──────────────────────────────────────────┘
                       │ CLI / SDK calls
┌──────────────────────▼──────────────────────────────────────────┐
│  local_ai_ecosystem/core/     (tool wrappers, orchestrator)     │
│  local_ai_ecosystem/inference/  (model clients: Ollama, llama)  │
│  local_ai_ecosystem/tools/      (blender, vnc, rag, validation) │
│  local_ai_ecosystem/orchestration/ (multi-model routing)        │
│  local_ai_ecosystem/interfaces/cli/                             │
│  local_ai_ecosystem/interfaces/mcp/ (optional stdio server)     │
└──────────────────────┬──────────────────────────────────────────┘
                       │ HTTP / stdio
┌──────────────────────▼──────────────────────────────────────────┐
│ Inference backends                                              │
│  Ollama        http://localhost:11434  (qwen3:14b GPU target)   │
│  llama-server  http://localhost:11435  (Qwen4-35B CPU-only)     │
│  FCC-Claude    http://127.0.0.1:8082  (preserved, untouched)    │
└──────────────────────┬──────────────────────────────────────────┘
                       │ local files
┌──────────────────────▼──────────────────────────────────────────┐
│ Knowledge / state                                               │
│  local_ai_ecosystem/state/checkpoint_*.json                     │
│  local_ai_ecosystem/state/capability_registry_*.json            │
│  knowledge_base/  (repo docs + BM25 index)                      │
│  models/ referenced by path: /home/coder/aidata/models/*.gguf   │
└─────────────────────────────────────────────────────────────────┘
```

## Ports

| Port | Service | Owner | Change control |
|---|---|---|---|
| 11434 | Ollama API | existing | do not reconfigure |
| 11435 | llama-server API | existing | do not reconfigure |
| 8082 | FCC-Claude proxy | existing | preserved, do not touch |
| 5900 | x11vnc | existing | localhost only, nopw, do not expose |
| 99 | Xvfb | existing | internal |

## Paths

| Path | Purpose |
|---|---|
| /home/coder/DroidTown | DroidTown repo root (existing) |
| /home/coder/DroidTown/local_ai_ecosystem | Phase 0–10 deliverables (this project) |
| /home/coder/aidata/models | Qwen 4 35B GGUF shards (existing, do not move) |
| /home/coder/aidata/blender/blender-5.3.1-linux-x64/blender | Blender headless binary |
| /home/coder/DroidTown/agents/venv | Python venv (existing) |
| /home/coder/.local/bin | cli/browser/global symlinks (existing) |

## Resource allocation

| Resource | Budget | Policy |
|---|---|---|
| VRAM | 16 GB | One large model (≥10 GB) at a time; qwen3:14b Q4 ~8.6 GB + KV cache; Qwen4-35B CPU-only |
| RAM | 62 GiB | Reserve ≥8 GiB free for OS; avoid concurrent large-model residency |
| Disk | 681 GiB free (aidata) | Models stored under aidata; no weight files committed to git |
| CPU | i9-14900HX 24c/32t | CPU inference acceptable for oversized models; measure tok/s |

## Model loading/unloading

- Ollama :11434 — `ollama pull`/`ollama stop`/`ollama run`; one model loaded at a time.
- llama-server :11435 — single model per server process; restart to swap Qwen 4 ↔ Muse Glimmer; bounded downtime (~30 s).
- No concurrent large residency; if both needed, sequence tasks.

## Privacy boundaries

- Local inference preferred for sensitive material (code, screenshots, logs).
- FCC-Claude may route to external providers — do not send secrets through it; preserve existing config.
- No model weights, logs with internals, or screenshots sent to cloud models without explicit approval.

## Compatibility

- llama-server build on this host serves Qwen4-35B MoE GGUF (verified).
- Ollama serves qwen3:1.7b (verified); qwen3:14b to be verified in Phase 2.
- Blender headless verified; CPU render only (no OptiX/CUDA libs).
- Python venv: langchain, langgraph, ollama, openai, google-genai, browser-use-sdk available; torch absent.
