# Implementation Plan 01 — Local AI Ecosystem Phase 1+

**Date:** 2026-12-25  
**Directive:** local_ai_ecosystem_directive_01.md §5  
**Status:** Plan saved; implementation begins immediately (Phase 2). Checkpoint: state/checkpoint_01.json.

## Phase summary

| Phase | Name | Status | Entry criteria |
|---|---|---|---|
| 0 | Hardware/environment audit | COMPLETE | docs/hardware_audit_01.md, capability_matrix_01.md, baseline_test_plan_01.md, test-baseline-01.md (all tests pass) |
| 1 | Research, architecture, plan | COMPLETE | this doc + research_01.md + model_compatibility_01.md + architecture_01.md |
| 2 | Model deployment & measured optimization | STARTING | qwen3:14b pulled to Ollama; GPU tok/s measured vs Qwen4 CPU baseline |
| 3 | Universal headless tool architecture | PENDING | core/ tool wrappers + capability registry v2 |
| 4 | Autonomous capability acquisition | PENDING | as gaps arise (Tesseract/ffmpeg/opencv only if needed) |
| 5 | VNC graphical fallback | PENDING | tested VNC automation with harmless app |
| 6 | Modern headless software engineering | PENDING | dev workflow templates + tests |
| 7 | Headless Blender specialization | PENDING | parametric asset + scene with dimensional validation |
| 8 | Multi-model orchestration | PENDING | routing qwen3:14b (light) ↔ Qwen4-35B (heavy reasoning) |
| 9 | Fine-tuning / knowledge / skills | PENDING | RAG BM25 baseline; skills library |
| 10 | Benchmarks & acceptance | PENDING | baseline vs optimized results |

## Phase 2 — Model deployment & measured optimization (now)

Steps:

1. Pull qwen3:14b into Ollama (`ollama pull qwen3:14b`).
2. Verify GPU offload: `OLLAMA_NUM_GPU=-1`, `ollama ps` shows GPU layers.
3. Measure: prompt processing tok/s, generation tok/s, VRAM use, context behavior.
4. Compare against Qwen4-35B CPU baseline (~5.25 tok/s, 0% GPU).
5. Record exact model revision, quantization, source URL, size, runtime version (directive §6).
6. Decide: keep qwen3:14b as primary GPU model; Qwen4-35B stays CPU-only heavy option.

## Phase 3 — Universal headless tool architecture

- `local_ai_ecosystem/core/orchestrator.py` — task router: lightweight model (qwen3:14b) for structured extraction/simple automation; Qwen4-35B for complex reasoning; deterministic software for math/parsing/validation.
- `local_ai_ecosystem/inference/` — clients for Ollama (:11434) and llama-server (:11435), JSON output, retry/timeout, exit codes.
- `local_ai_ecosystem/tools/` — blender runner, VNC runner, RAG query, validation scripts.
- Capability registry v2 (state/capability_registry_02.json) with discovery command/API.
- Model-facing docs in small task-specific units (skills/).

## Phase 4 — Autonomous capability acquisition

Apply §4 procedure when a gap blocks a task. Candidates pre-evaluated: Tesseract (OCR), ffmpeg, opencv — install only if a visual task requires them.

## Phase 5 — VNC graphical fallback

- Test xdotool + Xvfb/x11vnc with a harmless application.
- Structured output + post-action validation; no blind clicks.
- Do not weaken auth, do not expose VNC publicly, no screenshots to cloud models.

## Phase 6 — Headless software engineering workflow

- Templates: inspect → plan → implement → test → review → document.
- Deterministic tools for mechanical tasks; model reasoning where it adds value.

## Phase 7 — Headless Blender

- Wrapper around `blender --background --factory-startup --python-exit-code 1 --python <script>`.
- Deliverables: parametric asset with numeric tolerances; procedural scene with render/export validation; mesh topology checks; preview renders.

## Phase 8 — Multi-model orchestration

- Model capability profiles (modality, context, tool calling, size, measured performance, locality).
- Routing rules; graceful failure on inference outage; local-first for sensitive material.

## Phase 9 — Fine-tuning / knowledge / skills

- RAG: BM25 baseline over repo docs; sentence-transformers upgrade only if measured insufficient.
- Fine-tuning: deferred/unsupported (no PyTorch/CUDA, 16 GB VRAM) — rationale recorded.
- Skills library: tool discovery, task decomposition, prompts, examples, error correction.

## Phase 10 — Benchmarks & acceptance

Compare configurations:
1. Base model without tools
2. Model + headless tools
3. Model + tools + retrieved knowledge
4. Model + tools + skills + feedback/validation
5. Multi-model routing/review
6. Fine-tuned (if feasible — currently not)

Tasks: multi-file feature/bug fix, Linux CLI automation, repo comprehension/docs, Blender parametric asset, Blender scene render/export, harmless VNC task, missing-capability integration, error recovery.

Metrics: completion rate, pass rate, correctness, tool-calling success, tok/s, TTFT, VRAM/RAM, thermals, context limits, offline capability.

Acceptance: workflows installed, documented, tested, programmatic; VNC exceptions documented; baseline vs optimized recorded; no regressions; limitations disclosed.

## Rejected alternatives (documented)

- vLLM: no CUDA toolkit, overkill for single-GPU 16 GB host.
- QLoRA/Unsloth/Axolotl fine-tuning: no PyTorch/CUDA; VRAM insufficient for 30B+.
- Two large models simultaneous: violates VRAM budget; load/unload policy instead.
- LiteRT-LM: no measured benefit over verified Ollama + llama-server stack.

## Security & rollback

- No system-wide modifications beyond venv/pip user installs; .gitignore protects .env.
- All changes in git branch `claude`; rollback via `git revert`/`git checkout`.
- Backups: state/ checkpoints versioned (_01, _02, ...).

## Next action

Execute Phase 2 step 1: pull qwen3:14b into Ollama and measure GPU inference.
