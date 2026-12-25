#!/usr/bin/env python3
import json, urllib.request

# Build a ~2000-word passage by repeating a base paragraph, with a keyword near the end.
base = (
    "The DroidTown project is a local-first, GPU-accelerated town of AI droids that runs on "
    "Ollama (local or cloud) and Claude Code interchangeably. Each droid is a context slice "
    "stored under .factory/droids/, including reviewer, cli, browser, gpu, planner, and "
    "researcher. The shared state board lives in context.md and is updated by droids after "
    "completing tasks. GPU tuning uses OLLAMA_NUM_GPU=-1 to offload all layers to the GPU, "
    "OLLAMA_FLASH_ATTENTION=1 for faster attention on Ampere+, and OLLAMA_KV_CACHE_TYPE=q8_0 "
    "for a compressed KV cache that saves VRAM. The RTX 4090 Laptop GPU provides 16 GB VRAM, "
    "and qwen3:14b Q4_K_M runs at about 9.3 GB VRAM with roughly 22.7 tokens per second. "
)
keyword = "BLUEPRINT-99"
tail = (
    "The deployment checksum for the headless toolchain is " + keyword + ". "
    "This checksum must be recorded in the handoff log before closing the task. "
    "All dimensional checks for the parametric Blender scene must be 0.0 within tolerance 0.01. "
)

passage = base * 22  # roughly 2000+ words
passage += tail
question = "Based on the passage above, what is the deployment checksum for the headless toolchain?"

prompt = passage + "\n\n" + question

payload = json.dumps({"model": "qwen3:14b", "messages": [{"role": "user", "content": prompt}], "stream": False}).encode()
req = urllib.request.Request("http://localhost:11434/api/chat", data=payload, headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=180) as r:
    d = json.load(r)
print("PASSAGE_WORDS_APPROX:", len(passage.split()))
print("MODEL_ANSWER:", d.get("message", {}).get("content", ""))
print("KEYWORD_PRESENT_IN_ANSWER:", keyword in d.get("message", {}).get("content", ""))
