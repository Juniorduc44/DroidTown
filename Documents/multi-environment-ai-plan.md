# DroidTown — Multi-Environment Dynamic AI Support Plan

**Goal:** Make DroidTown work in any environment (local machine outside Docker invoked via `chatbot`, Docker, cloned repos, other computers) with ANY AI/LLM available on the local system — no more Ollama-only lock-in, no duplicate downloads of the same model across runtimes.

## Background

DroidTown was originally Ollama-centric: `cli/agent.py`, `security/agent.py`, `security/reporter.py`, `gpu/agent.py` each hardcoded `ChatOllama`, and `runtime.py` defaulted to Ollama. `model_select.py` only queried Ollama `/api/tags`.

That has been abstracted. The backend layer now discovers every AI on the system:

1. Claude Code (CLAUDE_CODE / ANTHROPIC_TOOL_USE — shell handles it, no Python process)
2. Anthropic-compatible API (CLAUDE_API_KEY / ANTHROPIC_API_KEY, base URL from ANTHROPIC_BASE_URL — covers real Anthropic and local gateways such as NVIDIA NIM)
3. Gemini (GEMINI_API_KEY)
4. Ollama (localhost:11434 — reuses models already pulled)
5. OpenAI-compatible (OPENAI_BASE_URL — llama.cpp, TGI, vLLM …)
6. Local model files (*.gguf, *.safetensors on disk)

`DROIDTOWN_MODEL_DIRS` (os.pathsep-separated) lets anyone add extra model-file scan directories manually — e.g. `~/aidata`, `/home/coder/aidata`, or any other pool.

Two venv designations must both keep working:
- **venvChatBot** — this assistant's environment (invoked via `chatbot`, outside Docker)
- **venv** — the user's own environment

Secrets stay out of git: `.env` (GEMINI_API_KEY) and `browser/entrypoint` (BROWSER_USE_API_KEY) are credentials and must never be committed or shared.

## Files changed (already done)

- `agents/shared/backend.py` — CREATED: Backend enum, DiscoveredModel, discover_backends(), find_model(), guess_backend(), build_llm() factory, build_llm_for_model(), select_and_build(), pick_interactive(), DROIDTOWN_MODEL_DIRS support
- `agents/shared/runtime.py` — REWRITTEN: delegates to backend.py, loads .env from project root, `get_llm(droid, require_tools)`, `print_runtime_banner()`, back-compat aliases
- `agents/shared/model_select.py` — REWRITTEN: `select_model()` wraps select_and_build(), sets DROIDTOWN_MODEL, `get_local_models()` fetches Ollama /api/tags, `get_cloud_models()` returns []
- `agents/shared/token_counter.py` — OllamaTokenCallback → TokenCallback alias kept; docstring updated to `build_llm(model, callbacks=[...])`
- `agents/cli/agent.py` — build_agent(llm) takes LLM object; main uses TokenCallback + get_llm(droid="cli")
- `agents/security/agent.py` — build_agent(llm); get_agent() uses select_and_build(droid="reviewer", ...); handles active_agent None (Claude Code exit)
- `agents/security/reporter.py` — _get_reporter(llm=None), generate_professional_report(findings_list, llm=None) threads llm
- `agents/gpu/agent.py` — build_agent(llm); main block llm = select_and_build(droid="gpu", ...), handles None
- `agents/requirements.txt` — pinned: langchain==1.2.15, langchain-core==1.2.28, langchain-ollama==1.1.0, langgraph==1.1.6, ollama==0.6.1, rich==13.9.4, langchain-anthropic==1.4.0, langchain-openai==1.1.12, langchain-google-genai>=2.0.0, python-dotenv>=1.0.0, pydantic==2.12.5, PyYAML==6.0.3, httpx==0.28.1, browser-use-sdk>=3.4.3
- `context.md` — cli row updated; rest idle
- `agents/venv/` — recreated with system python3 (3.13.5), requirements installed

## Execution plan

| Step | Droid | Action |
|------|-------|--------|
| 1 | planner (this doc) | Write this plan into `Documents/`; mark Active tasks in context.md |
| 2 | cli | Verify CLI agent entrypoint works under both venv designations; confirm DROIDTOWN_MODEL_DIRS manual path addition works |
| 3 | reviewer | Security-scan the changed files (no hardcoded secrets, no new injection vectors) |
| 4 | gpu | Verify GPU detection path still works; confirm Ollama GPU tuning env vars are set when GPU present |
| 5 | researcher | Verify `.env` handling and credential rules documented (no committing .env or browser/entrypoint) |
| 6 | cli | End-to-end test: run `./cli` and `./scan` under CLAUDE_CODE=1 and with Ollama; confirm clean exit and correct model selection |
| 7 | planner | Update context.md Active tasks + Last droid activity table; hand off summary |

## Immediate next step

**Handoff → cli:** "Verify the CLI agent entrypoint (`./cli`) works under both venv designations (venvChatBot for this assistant, venv for the user). Confirm `DROIDTOWN_MODEL_DIRS` lets a user manually add a model-file path (e.g. `~/aidata` or `/home/coder/aidata`) when no set path exists in the environment. Report what works and what needs fixing."
