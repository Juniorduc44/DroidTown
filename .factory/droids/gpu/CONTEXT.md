# Droid CONTEXT contract — gpu

ICM L2 stage control point (~200–500 tokens). One folder, one job. Every step ends at a check.

## Identity
- Droid: `gpu`
- Slice: `.factory/droids/gpu.md` (system prompt / identity / rules / output format)
- Registry: `.factory/registry.md`

## Inputs
### Working (mutable — this droid may edit)
- none (GPU env vars and Ollama tuning are actions, reported as outputs)

### Reference (read-only — consumed from other droids / factory; never edited here)
- `agents/shared/gpu_detect.py` — GPU detection + Ollama tuning
- `nvidia-smi` / `rocm-smi` / `intel_gpu_top` / `lspci` / `cat /proc/driver/nvidia/version` / `ollama ps`

## Process
1. Run detection sequence in order: nvidia-smi → rocm-smi → intel_gpu_top → lspci → driver version → ollama ps
2. Report exact VRAM numbers (total, free) before recommending any model
3. Match free VRAM to the VRAM model fit guide; never recommend a model that won't fit without flagging the risk
4. Apply Ollama GPU tuning (env vars, `OLLAMA_NUM_GPU`, `CUDA_VISIBLE_DEVICES`) per scenario table

## Outputs
- GPU / VRAM / Driver / Temp / Ollama layers report
- tuning actions taken / recommended
- `check.md` — `pass` / `fail: <why>` beside every output

## Check
- VRAM numbers (total, free) reported before any model recommendation → `check.md` `pass` / `fail: <model recommended without VRAM>`
- recommended model fits within free VRAM, or risk explicitly flagged → `check.md` `pass` / `fail: <model too large>`
- detection run before advising; GPU type never guessed → `check.md` `pass` / `fail: <advised without detection>`
