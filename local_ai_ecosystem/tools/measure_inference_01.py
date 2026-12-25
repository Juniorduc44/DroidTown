#!/usr/bin/env python3
"""Measure Ollama inference: TTFT, tok/s, VRAM, GPU layers.

Usage:
  python3 measure_inference_01.py <model> <prompt> [num_predict]

Requires: agents/venv (ollama python client), nvidia-smi.
Outputs JSON to stdout.
"""
import json
import subprocess
import sys
import time

try:
    import ollama  # type: ignore
except ImportError:
    print(json.dumps({"error": "ollama python client not installed; run in agents/venv"}))
    sys.exit(1)


def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return r.stdout.strip(), r.returncode


def vram():
    out, _ = run(
        "nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu,temperature.gpu "
        "--format=csv,noheader 2>/dev/null || echo n/a"
    )
    return out


def main():
    model = sys.argv[1]
    prompt = sys.argv[2]
    num_predict = int(sys.argv[3]) if len(sys.argv) > 3 else 256

    result = {
        "model": model,
        "prompt_chars": len(prompt),
        "num_predict": num_predict,
        "vram_before": vram(),
    }

    # Warmup / load check: ensure model loaded and report GPU layers via ollama ps
    ps, _ = run("ollama ps 2>/dev/null")
    result["ollama_ps"] = ps

    start = time.time()
    first_token = None
    tokens = 0
    text = ""

    try:
        stream = ollama.chat(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            stream=True,
            options={"num_predict": num_predict, "temperature": 0.7},
        )
        for chunk in stream:
            if first_token is None:
                first_token = time.time()
            msg = chunk.get("message", {})
            content = msg.get("content", "") or ""
            thinking = msg.get("thinking", "") or ""
            piece = thinking + content
            if piece:
                text += piece
                tokens += len(piece.split())
            if chunk.get("done"):
                break
    except Exception as exc:  # noqa: BLE001
        result["error"] = str(exc)
        result["vram_after"] = vram()
        print(json.dumps(result, indent=2))
        return

    elapsed = time.time() - start
    ttft = (first_token - start) if first_token else None

    result.update({
        "elapsed_s": round(elapsed, 3),
        "ttft_s": round(ttft, 3) if ttft else None,
        "tokens_approx": tokens,
        "tok_s": round(tokens / elapsed, 3) if elapsed else None,
        "response_preview": text[:200],
        "vram_after": vram(),
    })

    ps2, _ = run("ollama ps 2>/dev/null")
    result["ollama_ps_after"] = ps2

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
