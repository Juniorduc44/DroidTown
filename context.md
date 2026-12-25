# DroidTown — Town Context Board

Shared state visible to all droids and Claude Code. Updated by droids after completing tasks.

## Active tasks

- Qwen 4 35B local tuning: COMPLETE — AtomicChat Q4_K_M GGUF (2 shards, ~36 GB) at ~/aidata/models/; served via llama-server on :11435 (Ollama `ollama create` blocked by split-GGUF shard-count bug); 9-run temperature matrix (0.3/0.7/1.0 × 3 prompts) executed and logged; summary at tools/logs/tune-summary-20261225-091742.json
- Phase 5 rag_pipeline: COMPLETE — tools/rag_query.py BM25 over knowledge_base/ (3 docs); baseline measured at state/rag-baseline-01.json — 5 queries, ~17ms avg, top-scored doc matches query intent
- Local AI Ecosystem directive Phases 0-10: Phase 0 COMPLETE (hardware audit, capability matrix, baseline test plan, all tests pass); Phase 1 COMPLETE — docs/research_01.md, model_compatibility_01.md, architecture_01.md, implementation_plan_01.md written; Qwen 4 35B CPU-only confirmed; no PyTorch/CUDA toolkit — gaps logged. Phase 2 COMPLETE — qwen3:14b Q4_K_M on Ollama :11434 with OLLAMA_NUM_GPU=-1: 100% GPU, 9.3 GB VRAM, ~22.7 tok/s (≈4.5× vs Qwen4-35B CPU baseline ~5 tok/s); benchmark at local_ai_ecosystem/state/qwen3-14b-benchmark-01.json. Phase 3 COMPLETE — universal headless tool architecture: inference/ (OllamaClient, LlamaServerClient, InferenceError), core/ (Orchestrator with routing/fallback/structured JSON), tools/blender_runner.py, tools/vnc_runner.py, tools/rag_query.py (BM25); all smoke-tested against live backends (qwen3:14b chat + structured JSON extraction, blender quick_test exit 0, VNC window geometry query OK).

## Last droid activity

| Droid | Last task | Status | Output location |
|-------|-----------|--------|-----------------|
| reviewer | — | idle | — |
| cli | Built ./setup.sh one-click setup: venv at agents/venv, deps at agents/requirements.txt + root requirements.txt, global cli/browser installs; ./cli, ./scan, ./browser, ./gpu-optimize all launch from root; global cli works from any folder | idle | setup.sh, requirements.txt, agents/venv |
| browser | — | idle | — |
| gpu | Verified GPU detection (NVIDIA GeForce RTX 4090 Laptop GPU, CUDA available, recommended qwen3:14b/llama3.1:13b/mistral:12b) | idle | agents/shared/gpu_detect.py |
| planner | Local AI Ecosystem directive Phases 0-3 complete; Phase 3 tool architecture tested end-to-end (orchestrator chat/structured JSON on qwen3:14b, blender headless quick_test, VNC geometry query, BM25 RAG smoke tests) | idle | local_ai_ecosystem/ |
| researcher | — | idle | — |

## Environment snapshot

| Property | Value |
|----------|-------|
| Runtime | _detect on startup_ |
| GPU | _detect on startup — see `agents/shared/gpu_detect.py`_ |
| Ollama | `http://localhost:11434` |
| Agent workspace | `agent-workspace/` |
| Reports out | cwd where command was invoked |

## Droid handoff log

_Droids append here when passing work to another droid._

- planner → (complete) Multi-environment dynamic AI support: plan written to Documents/multi-environment-ai-plan.md, all steps executed. cli/scan verified under Claude Code; DROIDTOWN_MODEL_DIRS manual path works; GPU detection OK; fixed backend.py menu_label property bug and scan.py None check.
- planner → (complete) Qwen 4 35B local tuning: AtomicChat Q4_K_M GGUF served via llama-server:11435 (ollama create blocked by split-GGUF shard bug); tune_qwen4.py rewritten for llama-server OpenAI API; 9-run temperature matrix executed & logged; summary at tools/logs/tune-summary-20261225-091742.json
- planner → (complete) setup.sh one-click: venv at agents/venv, requirements installed, cli/browser symlinked to ~/.local/bin; ./cli, ./scan, ./browser verified from root; ~/.local/bin on PATH
- planner → (complete) Local AI Ecosystem Phase 0: hardware_audit_01.md, capability_matrix_01.md, baseline_test_plan_01.md written; all baseline tests pass (cli/browser/gpu-optimize entrypoints, Ollama :11434 qwen3:1.7b, llama-server :11435 Qwen 4 35B, Blender headless, VNC, venv imports); torch/Docker absent — gaps logged
- planner → (complete) Phase 3 universal headless tool architecture: inference clients, orchestrator, blender_runner, vnc_runner, rag_query written and smoke-tested against live backends; committed to branch claude

---

## How to update this file

After completing a task, update the relevant row in **Last droid activity** and append to **Droid handoff log** if passing work on. Keep entries brief — one line each. This file is loaded into every session context so token weight matters.
