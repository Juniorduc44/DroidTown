# Baseline Test Plan 01 — DroidTown Local AI Ecosystem

**Date:** 2026-12-25  
**Directive:** local_ai_ecosystem_directive_01.md, Phase 0  
**Goal:** Verify every component of the current system works end-to-end before changes are made. All tests non-destructive, run from /home/coder/DroidTown unless noted.

## Test groups

### T1 — Entry points
| ID | Test | Expected | Pass/Fail |
|---|---|---|---|
| T1.1 | `cli --status` from root | Runtime banner + "Global install: ENABLED" | |
| T1.2 | `cli` from /tmp (global) | Same banner | |
| T1.3 | `./scan agents/cli/agent.py` | Scanner runs (LLM path may 503 — env-dependent, not fail) | |
| T1.4 | `./gpu-optimize` | Detects RTX 4090, sets OLLAMA_NUM_GPU=-1 | |
| T1.5 | `./browser --status` | Browser droid reports | |

### T2 — Ollama backend (:11434)
| ID | Test | Expected |
|---|---|---|
| T2.1 | `curl localhost:11434/api/tags` | Lists qwen3:1.7b |
| T2.2 | `curl localhost:11434/api/chat` with qwen3:1.7b | Valid chat response |

### T3 — llama-server backend (:11435)
| ID | Test | Expected |
|---|---|---|
| T3.1 | `curl localhost:11435/v1/models` | Lists served model |
| T3.2 | `curl localhost:11435/v1/chat/completions` | Valid completion; measure tok/s (~5 expected, CPU-bound) |

### T4 — Blender headless
| ID | Test | Expected |
|---|---|---|
| T4.1 | `blender --background --factory-startup --python-exit-code 1 --python /tmp/bpy_test.py` | Exits 0, creates cone mesh, prints version (5,3,1) |

### T5 — VNC / automation
| ID | Test | Expected |
|---|---|---|
| T5.1 | `xdpyinfo -display :99` or VNC port check | :99 and :5900 listening |

### T6 — Python environment
| ID | Test | Expected |
|---|---|---|
| T6.1 | `agents/venv/bin/python -c "import langchain, langgraph, ollama, openai, google.genai"` | No import errors |
| T6.2 | `python3 -c "import torch"` | Fails (torch not installed — documented gap) |

## Acceptance

All T1–T5 tests pass; T6.1 passes; T6.2 confirmed absent (gap recorded). Results logged to local_ai_ecosystem/tools/test-baseline-01.md after execution.
