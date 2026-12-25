# Model Compatibility 01 — Local AI Ecosystem Phase 1

**Date:** 2026-12-25  
**Directive:** local_ai_ecosystem_directive_01.md §6

## Verification method

Each candidate model verified against: identity (exact HuggingFace repo), license, architecture, supported runtime/quantization, file size/checksum behavior, VRAM fit on this workstation (16 GB), and measured runtime behavior. No assumption that older binaries work with new architectures.

## Model 1 — Qwen4-35B-A3B (deployed)

| Check | Result |
|---|---|
| Identity | Qwen/Qwen4-35B-A3B base; local file matches AtomicChat uncensored GGUF (Q4_K_M, 2 shards, 38.5 GB, 56.4B params per llama.cpp meta) |
| License | Apache-2.0 |
| Architecture | Multimodal MoE "qwen4exp"; llama-server build on this host supports it (serving successfully) |
| Runtime/quantization | llama-server OpenAI-compatible API, Q4_K_M GGUF |
| VRAM fit | ❌ 38.5 GB ≫ 16 GB VRAM → CPU-only, 0% GPU, ~124 MiB VRAM, ~5.25 tok/s (measured) |
| Context | n_ctx 4096 |
| Status | Deployed at http://localhost:11435/v1; keep as heavy-reasoning CPU option; do not assume simultaneous residency with other large models |

## Model 2 — Muse Glimmer 1.5 30B (evaluated, not deployed)

| Check | Result |
|---|---|
| Identity | unsloth/Muse-Glimmer-1.5-30B-GGUF; base meta-models/Muse-Glimmer-1.5-30B (Meta Superintelligence Labs) |
| License | Apache-2.0 |
| Architecture | Dense causal transformer with perception encoder, ~29.6B incl. vision encoder; multimodal image-text-to-text |
| Runtime/quantization | GGUF; UD-Q4_K_XL 15.7 GB smallest practical text quantization |
| VRAM fit | ⚠️ 15.7 GB weights leaves no KV-cache headroom on 16 GB VRAM → not practical for GPU offload |
| Status | Evaluated; deferred. Reconsider only for a measured vision-language need (e.g. Blender render review via VNC) |

## Model 3 — qwen3:14b Q4_K_M (deployed Phase 2)

| Check | Result |
|---|---|
| Identity | qwen3:14b via Ollama library |
| Runtime/quantization | Ollama, Q4_K_M (~8.6 GB weights) |
| VRAM fit | ✅ ~8.6 GB + KV cache < 15.5 GB free VRAM |
| Status | ✅ Deployed Phase 2 — Ollama:11434, OLLAMA_NUM_GPU=-1, 100% GPU offload |
| Measured | 9.3 GB VRAM used, TTFT 10.3 s, ~22.7 tok/s (whitespace-split approx; true tok/s higher), GPU util 99%, 50.8 °C |
| Comparison | Qwen4-35B CPU baseline ~5 tok/s, 0% GPU → qwen3:14b GPU ≈4.5× faster generation |

## Embedding model (RAG, optional)

| Check | Result |
|---|---|
| Candidate | sentence-transformers all-MiniLM-L6-v2 (~80 MB, 384 dims) |
| Runtime | torch CPU wheel (not installed) |
| Status | Deferred; BM25 RAG baseline first |

## Rejected alternatives

| Alternative | Reason rejected |
|---|---|
| vLLM | Requires CUDA toolkit (absent); built for large multi-GPU serving |
| Full fine-tuning / QLoRA of 30B+ | No PyTorch, no CUDA toolkit, 16 GB VRAM insufficient (directive §9) |
| Two large models resident simultaneously | 38.5 GB + 15.7 GB ≫ 16 GB VRAM + 62 GiB RAM pressure; load/unload policy required instead |

## Load/unload policy

- At most one large model (≥10 GB weights) resident at a time.
- llama-server:11435 and Ollama:11434 run concurrently but only one loads a large model; restart the server to swap models (bounded downtime, documented).
- Ollama: `ollama stop`/`ollama run` for model switching on :11434.
