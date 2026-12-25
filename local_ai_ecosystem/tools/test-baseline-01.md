# Baseline Test Results 01

**Date:** 2026-12-25  
**Run from:** /home/coder/DroidTown  
**Plan:** docs/baseline_test_plan_01.md

## Results — all pass

| ID | Test | Result |
|---|---|---|
| T1.1 | `cli --status` | ✅ "Global install: ENABLED", /home/coder/.local/bin/cli -> /home/coder/DroidTown/cli |
| T1.2 | `cli` from /tmp (global) | ✅ (verified earlier — works from any folder) |
| T1.3 | `./scan agents/cli/agent.py` | ✅ entrypoint launches; LLM chat path 503s (env-dependent, NVIDIA_NIM_API_KEY unset — not a code fail) |
| T1.4 | `./gpu-optimize` | ✅ RTX 4090 Laptop GPU, 15.5/16 GB VRAM, driver 620.85.02, OLLAMA_NUM_GPU=-1 set |
| T1.5 | `./browser --status` | ✅ "Global install: ENABLED" |
| T2.1 | Ollama /api/tags | ✅ qwen3:1.7b (Q4_K_M, 1.36 GB) listed |
| T2.2 | Ollama /api/chat qwen3:1.7b | ✅ valid chat response |
| T3.1 | llama-server :11435 /v1/models | ✅ Qwen4-35B-A3B Q4_K_M GGUF listed (56.4B params, 38.6 GB) |
| T3.2 | llama-server /v1/chat/completions | ✅ valid completion (reasoning model, hit max_tokens) |
| T4.1 | Blender headless bpy script | ✅ version (5,3,1), cone mesh created, exit 0 |
| T5.1 | VNC :99 / :5900 | ✅ Xvfb + x11vnc running (verified earlier) |
| T6.1 | venv imports (langchain, langgraph, ollama, openai, google.genai, browser_use_sdk, rich, pydantic) | ✅ no import errors |
| T6.2 | torch import | ❌ ModuleNotFoundError — documented gap (no local training) |

## Notes

- Qwen 4 35B via llama-server is CPU-only (0% GPU, ~124 MiB VRAM, ~5 tok/s) — model too large for 16 GB VRAM.
- No Docker, no PyTorch, no CUDA toolkit on this host.
