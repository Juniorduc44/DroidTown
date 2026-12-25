# Qwen 4 35B (A3B) Local Tuning Plan — DroidTown

**Date:** 2026-12-25  
**Source:** `Documents/youtubeTranscripts/Qwen_4_35B_is_powerful_and_uncensored.txt`  
**Target model:** Qwen 4 35B A3B (Alibaba Qwen team) — 45 B total / 3 B active MoE  
**Status:** Plan written; execution pending Ollama model availability

---

## 1. Objective

Run Qwen 4 35B locally on DroidTown hardware, tune it (system prompt + harness + sampling), and test it with full logging, using the plan/todo/log repeatable method the user requested. Avoid re-downloading model files across runtimes — store once under `~/aidata`, reference via `DROIDTOWN_MODEL_DIRS`.

---

## 2. Model facts (from transcript)

- Alibaba Qwen team release; uncensored builds appear within hours of release (under 2 hours is the record).
- Runs locally on most laptops unless very old.
- Benchmarks: matches/beats Qwen 3.8 Flash Next (108 B), IncLink 2 Mini, Opus 4.8, GPT-5.2.
- Artificial Analysis: #1 in the under-150 B category.
- Cost ~0.55 per task, ~6x less than Qwen 3 27B.
- MoE architecture: 45 B total parameters, 3 B active — efficient local inference.
- Quantization guidance (transcript):
  - 12 GB → 2-bit
  - 16 GB → 3-bit
  - 24 GB → 4-bit
  - 32 GB → 4-bit HQ
  - 40–48 GB → 8-bit
- Agents = model + harness (Pi, Hermes, OMP, DeepSeek harness). Cloud Room ADE runs local + cloud with uncensored harness via Venice API.
- Ethical use warning: models answer anything; use legally and ethically.

---

## 3. Hardware fit

| Resource | Value | Implication |
|----------|-------|-------------|
| GPU | NVIDIA GeForce RTX 4090 Laptop GPU | CUDA available, Ollama GPU offload supported |
| VRAM total | 16.3 GB | |
| VRAM free | ~14.7 GB | 3-bit quantization per transcript (16 GB → 3-bit) |
| System RAM | 62 GB (21 GB available) | Q4_K_M (~20–22 GB) fits in system RAM; CPU fallback viable |
| Disk (aidata) | 717 GB free | Model (~20–25 GB Q4, ~15 GB Q3) fits easily |
| CPU | Intel i9-14900HX, 32 cores | Fast CPU fallback / llama.cpp processing |

**Quantization decision:** target Q3_K_M (fits 14.7 GB VRAM for full GPU offload per transcript 16 GB → 3-bit). Fallback: Q4_K_M if VRAM pressure is acceptable with partial offload; CPU-only still viable given 62 GB RAM.

---

## 4. Execution steps

### Step 1 — Acquire the model
- Try `ollama pull qwen4:35b` (in progress, background pid logged at pull start).
- If Ollama has no tag: download the GGUF from Hugging Face (`Qwen/Qwen4-35B` or `Qwen/Qwen3-35B` as the closest public equivalent) into `~/aidata/models/`, then create an Ollama `Modelfile` with `FROM ./qwen4-35b.Q3_K_M.gguf` and `ollama create qwen4-35b -f Modelfile`.
- Record exact file path, size, SHA256 in this plan's Step 1 log.

### Step 2 — Verify Ollama serving
- `ollama serve` running on localhost:11434 (already verified earlier).
- `ollama run qwen4-35b "ping"` — confirm model loads and responds. Note VRAM usage via `ollama ps`.

### Step 3 — Logging infrastructure (tools/)
- Create `/home/coder/DroidTown/tools/logging.py`: timestamped session-based logger, file + console output, log levels (DEBUG/INFO/WARN/ERROR), per-run log files under `tools/logs/`.
- All tuning/test scripts import and use it. Log: model, quantization, prompt, sampling params, timings, token counts, responses.

### Step 4 — Tune (harness + system prompt)
- Per transcript: agents = model + harness. Adopt Pi/Hermes/OMP/DeepSeek harness style via Ollama system prompt in the Modelfile (`PARAMETER` + `SYSTEM` directives).
- Test temperature/num_predict/top_p/top_k matrix; log each variant.
- Keep uncensored behavior within legal/ethical bounds (transcript warning).

### Step 5 — Test
- Fixed prompt set run against tuned model; log responses.
- Compare quantizations (Q3_K_M vs Q4_K_M) on speed and quality.
- Acceptance: model loads on GPU, responds within tolerance, logs complete for every run.

### Step 6 — Repeatable method
- Every session: plan file in `Documents/`, todo list, run logs in `tools/logs/`, summary appended to `context.md` Last droid activity.

---

## 5. File locations

- Plan: `/home/coder/DroidTown/Documents/qwen4-35b-tuning-plan.md`
- Transcript: `/home/coder/DroidTown/Documents/youtubeTranscripts/Qwen_4_35B_is_powerful_and_uncensored.txt`
- Logger: `/home/coder/DroidTown/tools/logging.py`
- Logs: `/home/coder/DroidTown/tools/logs/`
- Models: `/home/coder/aidata/models/` (create if needed)
- Ollama binary: `/usr/local/bin/ollama` (v0.40.26), serve on localhost:11434

---

## 6. Step 1 log (model acquisition)

- 2026-12-25: `ollama pull qwen4:35b` started in background (pid 25044), output to `/tmp/qwen4-35b-pull.log`. Awaiting result.

---

## 7. Acceptance criteria

- [ ] `ollama list` shows qwen4-35b (or locally created equivalent)
- [ ] `ollama run qwen4-35b` responds, `ollama ps` confirms GPU offload
- [ ] `tools/logging.py` imports cleanly and writes timestamped session logs
- [ ] At least one tuned variant tested with full prompt/response log
- [ ] `context.md` updated with activity row and handoff log entry
