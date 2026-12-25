# Research 01 — Local AI Ecosystem Phase 1

**Date:** 2026-12-25  
**Directive:** local_ai_ecosystem_directive_01.md §5  
**Method:** Canonical sources only (HuggingFace model cards, GitHub repos). No assumptions.

## 1. Candidate models

### Qwen4-35B-A3B (initial candidate, already deployed locally)

| Property | Value |
|---|---|
| Canonical repo | Qwen/Qwen4-35B-A3B (base) |
| Evaluated GGUF | AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF |
| License | Apache-2.0 |
| Architecture | Multimodal mixture-of-experts (MoE), tag "qwen4exp", NOT dense |
| Advertised params | 35B (A3B hints 3B active experts) |
| Measured local file | Qwen4-35B-A3B-Uncensored-AD-Q4_K_M-0000{1,2}-of-00002.gguf |
| Quantization | Q4_K_M |
| Size | 38.5 GB total, 2 shards |
| llama.cpp meta | 56.4B params, Q4_K, n_ctx 4096 |
| Deployed at | http://localhost:11435/v1 (llama-server, OpenAI-compatible) |
| Measured inference | CPU-only, 0% GPU, ~124 MiB VRAM, ~5.25 tok/s |
| Source | https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF |

**VRAM fit (16 GB):** 38.5 GB weights ≫ 16 GB VRAM → cannot GPU-offload. Confirmed CPU-only by measurement. Kept as heavy-reasoning CPU option; not a primary interactive model.

### Muse Glimmer 1.5 30B (initial candidate, not yet deployed)

| Property | Value |
|---|---|
| Evaluated GGUF | unsloth/Muse-Glimmer-1.5-30B-GGUF |
| License | Apache-2.0 |
| Architecture | Dense causal transformer with perception encoder (~29.6B incl. vision encoder), NOT MoE |
| Modality | Image-text-to-text multimodal (text, image, video input; text output) |
| Base/source | meta-models/Muse-Glimmer-1.5-30B (Meta Superintelligence Labs) |
| Quantizations | UD-Q4_K_XL 15.7 GB, NVFP4 16.4 GB, Q8_0 29.6 GB, BF16 55.7 GB, plus tiny DFLASH stubs |
| Trust-remote-code | None indicated |
| Source | https://huggingface.co/unsloth/Muse-Glimmer-1.5-30B-GGUF |

**VRAM fit (16 GB):** UD-Q4_K_XL 15.7 GB weights leaves essentially no KV-cache headroom on 16 GB VRAM → not practical for GPU offload at useful context. Would be CPU-only and slow (~3–4 tok/s expected). Evaluated; deployment deferred pending a measured vision-task need (render/screenshot review).

### Practical alternative for GPU-accelerated inference

| Property | Value |
|---|---|
| Model | qwen3:14b Q4_K_M (~8.6 GB weights) |
| Runtime | Ollama localhost:11434 |
| Rationale | Fits 16 GB VRAM with KV-cache headroom; recommended by GPU droid for 16 GB class; enables measured GPU inference (~full speed) vs CPU-only 5 tok/s |
| Status | To be pulled in Phase 2 |

## 2. Inference runtimes

| Runtime | Status | Notes |
|---|---|---|
| Ollama | ✅ Running :11434; qwen3:1.7b pulled | REST API /api/chat, /api/tags; llama.cpp backend; global CLI |
| llama.cpp (llama-server) | ✅ Running :11435; serving Qwen4-35B Q4_K_M | OpenAI-compatible /v1/chat/completions, /v1/models; v1.0.0 upstream |
| LiteRT-LM | Evaluated, not selected | No installed presence; no measured benefit over llama.cpp/Ollama on this stack |
| vLLM | Not evaluated | Requires CUDA toolkit (absent) and large VRAM; not suitable here |

Chosen stack: Ollama (GPU-fitting models) + llama-server (oversized CPU models). Both verified working. Sources: https://github.com/ollama/ollama, https://github.com/ggerganov/llama.cpp

## 3. Training / fine-tuning

| Approach | Feasible here? | Rationale |
|---|---|---|
| LoRA / QLoRA (Unsloth, LLaMA-Factory, Axolotl) | ❌ No | Requires PyTorch + CUDA toolkit; neither installed; GPU VRAM 16 GB too small for 30B+ adapters with optimizer states |
| Full fine-tuning | ❌ No | Same; 62 GiB RAM insufficient for 30B+ training workloads |
| DPO / distillation / pruning | ❌ No | Same hardware constraints; no licensed task-specific datasets on hand |
| CPU-only small-model training | ⚠️ Marginal | torch CPU wheel installable; 62 GiB RAM allows small models only; low value, deferred |

Directive §9 priority applied: RAG + structured knowledge + tools + skills first; training deferred/unsupported with rationale until hardware/datasets justify it.

## 4. RAG / local knowledge

- Candidate embeddings: sentence-transformers all-MiniLM-L6-v2 (CPU, ~80 MB) via torch CPU wheel — feasible but adds a 200 MB+ torch install.
- Zero-dependency baseline: BM25/tfidf over repo docs (markdown) using only stdlib + installed venv packages.
- Decision: implement BM25-based local RAG first (stdlib-only), upgrade to embeddings only if retrieval quality measured as insufficient.

## 5. MCP / orchestration

- Directive §7: MCP is an integration mechanism, not mandatory; direct CLI access must be maintained.
- Plan: thin stdio MCP server over the capability registry (optional layer), CLI/API primary.
- Sources: modelcontextprotocol.io (spec); no local install yet.

## 6. Coding agents / integrations

- FCC-Claude (freeclaude proxy): ✅ existing at http://127.0.0.1:8082, routes Claude Code; preserved, not modified.
- OpenCode / Aider: evaluated — require cloud API keys typically; no paid fallback without approval; noted, not adopted.
- Decision: keep existing DroidTown droids (reviewer, cli, browser, gpu, planner, researcher) + FCC-Claude as the agent layer; no new agent framework installed.

## 7. Headless Blender

- Blender 5.3.1 at /home/coder/aidata/blender/blender-5.3.1-linux-x64/blender ✅
- `bpy` imports in headless mode ✅; mesh generation works ✅
- Cycles GPU rendering ❌ (no OptiX/CUDA libraries) → CPU render only
- Command verified: `blender --background --factory-startup --python-exit-code 1 --python <script>`

## 8. VNC / graphical automation

- Xvfb :99 + x11vnc :5900 (localhost, nopw) ✅ running
- Installed: xdotool, Xvfb, x11vnc, wget, curl, jq
- Missing: tesseract (OCR), ffmpeg, opencv/python-opencv, PyAutoGUI, vncdotool/VNCDoTool
- Plan: use xdotool + Xvfb/x11vnc for VNC automation; add Tesseract/OpenCV only if a visual task requires them (capability acquisition procedure, §4)

## 9. Environment constraints (measured)

- OS: Debian GNU/Linux 13 trixie, kernel 7.2.15-76070215-generic
- CPU: Intel Core i9-14900HX, 24 physical / 32 logical, AVX2 + AVX-VNNI
- RAM: 62 GiB total, ~31 GiB available, ~8.4 GiB free
- GPU: NVIDIA GeForce RTX 4090 Laptop, driver 620.85.02, 16376 MiB VRAM (~15.5 GB free idle), 37.35 °C
- No Docker, no CUDA toolkit, no PyTorch, no torch
- Storage: aidata 1.9 TiB, 681 GiB free; disk ~992 MB/s
- Python 3.13.5 venv at agents/venv (langchain, langgraph, ollama, openai, google-genai, browser-use-sdk, rich, pydantic; no torch)

## 10. Research conclusions

1. Qwen4-35B-A3B Q4_K_M is already deployed (CPU-only, ~5 tok/s) — do not redeploy; accept as measured heavy-reasoning option.
2. Add qwen3:14b Q4_K_M to Ollama for GPU-accelerated primary inference (fits VRAM).
3. Muse Glimmer 1.5 30B evaluated; fits only with no KV-cache headroom → deferred.
4. No PyTorch/CUDA toolkit → fine-tuning deferred; RAG + tools + skills first.
5. Ollama + llama-server runtime stack is sufficient; no additional engine needed.
