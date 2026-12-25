# Hardware Audit 01 — DroidTown Local AI Ecosystem

**Date:** 2026-12-25  
**Scope:** Headless Debian host (DroidTown project) — non-destructive read-only audit  
**Directive:** local_ai_ecosystem_directive_01.md, Phase 0

## 1. Operating system

| Property | Value |
|---|---|
| OS | Debian GNU/Linux 13 (trixie) |
| Kernel | Linux 56a6a82133c2 7.2.15-76070215-generic |
| Shell | zsh |

## 2. CPU

| Property | Value |
|---|---|
| Model | Intel Core i9-14900HX |
| Topology | 24 physical cores, 32 logical threads (hyperthreading) |
| Vector extensions | AVX2, AVX-VNNI |
| CPU only (no native GPU compute libraries installed) | — |

## 3. Memory

| Property | Value |
|---|---|
| RAM total | 62 GiB |
| RAM available | ~31 GiB |
| RAM free | ~8.4 GiB |
| Swap total | 19 GiB |
| Swap used | ~15 GiB |

## 4. GPU

| Property | Value |
|---|---|
| GPU | NVIDIA GeForce RTX 4090 Laptop GPU |
| Driver | 620.85.02 |
| CUDA toolkit | NOT installed (no /usr/local/cuda, no nvcc) |
| VRAM total | 16376 MiB (~16 GB) |
| VRAM free (idle) | 15872 MiB (~15.5 GB) |
| Temperature | 37.35 °C |
| PyTorch | NOT installed (system python or venv) |

## 5. Storage

| Mount | Size | Used | Avail | Use |
|---|---|---|---|---|
| overlay (root) | 3.6 TiB | 92% | 305 GiB | system |
| /home/coder/aidata | 1.9 TiB | 64% | 681 GiB | models, Blender, stacks |
| Disk read speed | ~992 MB/s (measured) | — | — | — |

## 6. Containerization

| Property | Value |
|---|---|
| Docker | NOT installed (`docker ps` unavailable) |

## 7. Python environment

| Property | Value |
|---|---|
| Python | 3.13.5 |
| venv | /home/coder/DroidTown/agents/venv (langchain, langgraph, ollama, openai, google-genai, browser-use-sdk, rich, pydantic, ...) |
| Root requirements.txt | created (`-r agents/requirements.txt`) |
| setup.sh | verified one-click setup (venv + deps + symlinks to ~/.local/bin) |
| Torch | absent — no local fine-tuning/training possible without install |

## 8. Inference backends

| Backend | Endpoint | Models | Status |
|---|---|---|---|
| Ollama | http://localhost:11434 | qwen3:1.7b only | Running, responsive |
| llama.cpp llama-server | http://localhost:11435 | Qwen4-35B-A3B Q4_K_M GGUF (2 shards, ~38.5 GB) | Running, OpenAI-compatible API |
| freeclaude (FCC-Claude proxy) | http://127.0.0.1:8082 | routes Claude Code via CLAUDE_CONFIG_DIR | Running |

### Measured Qwen 4 35B inference (llama-server :11435)

- Inference works: chat/completions API responsive
- GPU utilization: 0% — model runs entirely on CPU despite `-ngl 99`
- VRAM used during inference: ~124 MiB
- Generation speed: ~5.25 tok/s (~124 ms/prompt token)
- Cause: 38.5 GB model exceeds 16 GB VRAM — cannot offload layers
- Workaround in place: served via llama-server since `ollama create` is blocked by split-GGUF shard-count bug

## 9. Automation & tooling

| Tool | Version | Status |
|---|---|---|
| Blender | 5.3.1 (headless, /home/coder/aidata/blender/) | `bpy` imports OK, headless script execution OK; Cycles GPU rendering unavailable (no OptiX/CUDA libs) — CPU only |
| VNC | Xvfb :99 + x11vnc :5900 (localhost, nopw) | Running |
| git | branch `claude`, remote origin git@github.com:Juniorduc44/DroidTown.git | Modified + untracked files present |

## 10. Entry points (verified)

`cli`, `scan`, `browser`, `gpu-optimize`, `start.sh` launch from project root via `agents/venv/bin/python`; globally available via ~/.local/bin symlinks.

## 11. Secrets

- `.env` exists at project root containing `GEMINI_API_KEY` — not read, never committed (.gitignore protects it).

## 12. Findings summary

1. Headless Debian host with strong CPU (i9-14900HX) and ample RAM (62 GiB), but GPU-bound inference is limited: the only large model (Qwen 4 35B) must run CPU-only via llama-server (~5 tok/s) because it does not fit in 16 GB VRAM.
2. No PyTorch and no CUDA toolkit → local fine-tuning/training is not currently possible; quantized CPU inference or smaller GPU-fitting models are the practical path.
3. Ollama runs qwen3:1.7b only; larger Ollama models would exceed VRAM unless heavily quantized (Q4_K_M or lower, ≤ ~13B for 16 GB VRAM).
4. Automation stack (Blender headless, VNC, browser-use-sdk) is operational.
5. Git repo on branch `claude` with uncommitted changes — needs commit + push.
