# Capability Matrix 01 — DroidTown Local AI Ecosystem

**Date:** 2026-12-25  
**Directive:** local_ai_ecosystem_directive_01.md, Phase 0

Legend: ✅ available / ⚠️ partial / ❌ unavailable / 🚫 blocked

| Capability | Status | Detail |
|---|---|---|
| Ollama chat (qwen3:1.7b) | ✅ | localhost:11434, responsive |
| Large model serving (Qwen 4 35B Q4_K_M) | ⚠️ | localhost:11435 via llama-server, CPU-only, ~5 tok/s |
| GPU-accelerated inference (16 GB VRAM) | ⚠️ | VRAM insufficient for Qwen 4 35B; small quantized models (≤13B Q4) fit |
| Local fine-tuning / training | ❌ | No PyTorch, no CUDA toolkit |
| Quantized CPU inference | ✅ | llama-server Q4_K_M works, slow |
| CLI agent (agents/cli/agent.py) | ✅ | `cli` entrypoint, global install |
| Security scanner (agents/security/) | ✅ | `scan` entrypoint |
| GPU diagnostics (agents/gpu/agent.py) | ✅ | `gpu-optimize` entrypoint |
| Browser automation (browser-use-sdk + VNC) | ✅ | Xvfb :99 + x11vnc :5900 running |
| Blender headless automation (bpy) | ✅ | Blender 5.3.1, headless scripts OK, CPU render only |
| Research / web fetch | ✅ | WebFetch available |
| Git version control | ✅ | branch `claude`, remote origin |
| One-click setup (setup.sh) | ✅ | venv + deps + symlinks verified |
| Python deps (langchain, langgraph, ollama, openai, google-genai) | ✅ | agents/venv |
| Docker / containers | ❌ | Docker not installed |
| FCC-Claude proxy | ✅ | localhost:8082, routes Claude Code |

## Gaps to address (Phases 1+)

1. Qwen 4 35B is CPU-bound — investigate smaller alternative (qwen3:14b/llama3.1:13b/mistral:12b per GPU droid guidance) or quantization/offload strategies; 16 GB VRAM caps local GPU models at ~13B Q4.
2. No PyTorch → install torch (+ CPU-only wheel) if local training/fine-tuning becomes required; CUDA toolkit absent means no GPU training on this host.
3. Ollama model catalog minimal (qwen3:1.7b) — pull additional small quantized models for GPU testing.
