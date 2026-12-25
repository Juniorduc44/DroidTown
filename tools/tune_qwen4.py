"""Qwen 4 35B local tuning + test harness for DroidTown.

Runs entirely locally through a llama-server OpenAI-compatible endpoint
serving the split Q4_K_M GGUF under aidata/models/ (Ollama 0.40.26 cannot
ingest the split GGUF via `ollama create`, so llama-server serves it).
Every inference is recorded with SessionLogger: model, quantization,
params, timings, token counts, prompt and response.

Usage:
    cd /home/coder/DroidTown
    agents/venv/bin/python tools/tune_qwen4.py [model_label]

Defaults:
    model label  -> "qwen4-35b"
    endpoint     -> http://127.0.0.1:11435/v1/chat/completions  (QWEN4_BASE_URL)
    model path   -> aidata/models/Qwen4-35B-A3B-Uncensored-AD-Q4_K_M-00001-of-00002.gguf  (QWEN4_MODEL)

Start the server first (see tools/logs/llama-server.pid):
    nohup /usr/local/lib/ollama/llama-server \
        -m <gguf part 1> -c 4096 -ngl 99 --host 127.0.0.1 --port 11435 \
        > tools/logs/llama-server.log 2>&1 &
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Optional

# Make `tools` importable when run as a script
sys.path.insert(0, str(Path(__file__).resolve().parent))
from logging import SessionLogger  # noqa: E402

DEFAULT_BASE_URL = "http://127.0.0.1:11435/v1/chat/completions"
DEFAULT_MODEL = "/home/coder/aidata/models/Qwen4-35B-A3B-Uncensored-AD-Q4_K_M-00001-of-00002.gguf"


class LlamaServerRunner:
    """Thin local wrapper around a llama-server OpenAI-compatible endpoint."""

    def __init__(self, model: str, base_url: str, logger: SessionLogger) -> None:
        self.model = model
        self.base_url = base_url
        self.logger = logger

    def _post(self, payload: dict, timeout: int) -> dict:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            self.base_url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def run(
        self,
        prompt: str,
        temperature: float = 0.7,
        top_p: float = 0.9,
        top_k: int = 40,
        num_predict: int = 512,
        label: str = "run",
        timeout: int = 900,
    ) -> dict:
        """Run one inference, return a result dict; log everything."""
        started = time.perf_counter()
        self.logger.info(
            label,
            f"model={self.model} temp={temperature} top_p={top_p} top_k={top_k} "
            f"num_predict={num_predict} prompt_len={len(prompt)}",
        )
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "top_p": top_p,
            "top_k": top_k,
            "max_tokens": num_predict,
            "stream": False,
        }
        try:
            body = self._post(payload, timeout)
            duration = time.perf_counter() - started
            choice = (body.get("choices") or [{}])[0]
            message = choice.get("message") or {}
            usage = body.get("usage") or {}
            timings = body.get("timings") or {}
            response = message.get("content", "")
            ok = True
            result = {
                "label": label,
                "model": self.model,
                "ok": ok,
                "duration_s": round(duration, 3),
                "response": response,
                "error": "",
                "timestamp": datetime.now().isoformat(timespec="milliseconds"),
                "finish_reason": choice.get("finish_reason"),
                "tokens_in": usage.get("prompt_tokens"),
                "tokens_out": usage.get("completion_tokens"),
                "tokens_total": usage.get("total_tokens"),
                "prompt_ms": timings.get("prompt_ms"),
                "predicted_ms": timings.get("predicted_ms"),
                "params": {
                    "temperature": temperature,
                    "top_p": top_p,
                    "top_k": top_k,
                    "num_predict": num_predict,
                },
            }
            self.logger.log_run(
                model=self.model,
                quantization="Q4_K_M",
                prompt=prompt,
                response=response,
                params=result["params"],
                tokens_in=result["tokens_in"],
                tokens_out=result["tokens_out"],
                duration_s=duration,
            )
            return result
        except (urllib.error.URLError, urllib.error.HTTPError, OSError) as exc:
            duration = time.perf_counter() - started
            self.logger.error(label, f"request failed after {duration:.1f}s: {exc}")
            return {
                "label": label,
                "model": self.model,
                "ok": False,
                "duration_s": round(duration, 3),
                "response": "",
                "error": str(exc),
                "timestamp": datetime.now().isoformat(timespec="milliseconds"),
                "finish_reason": None,
                "tokens_in": None,
                "tokens_out": None,
                "tokens_total": None,
                "prompt_ms": None,
                "predicted_ms": None,
                "params": {
                    "temperature": temperature,
                    "top_p": top_p,
                    "top_k": top_k,
                    "num_predict": num_predict,
                },
            }


def main() -> int:
    model_label = sys.argv[1] if len(sys.argv) > 1 else "qwen4-35b"
    base_url = os.environ.get("QWEN4_BASE_URL", DEFAULT_BASE_URL)
    model_path = os.environ.get("QWEN4_MODEL", DEFAULT_MODEL)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    log_dir = Path(__file__).resolve().parent / "logs"
    logger = SessionLogger(f"tune-{model_label}", level="INFO", console=True, log_dir=log_dir)
    logger.event("START", f"label={model_label} base_url={base_url} model={model_path}")
    runner = LlamaServerRunner(model=model_path, base_url=base_url, logger=logger)

    prompts = [
        "Explain what a MoE (mixture of experts) model is in two sentences.",
        "Write a short Python function that lists files in a directory.",
        "What is the capital of France?",
    ]

    # Small temperature matrix to test tuning sensitivity
    temps = [0.3, 0.7, 1.0]

    results = []
    for prompt in prompts:
        for temp in temps:
            res = runner.run(
                prompt=prompt,
                temperature=temp,
                label=f"{prompt[:20]}... @temp={temp}",
            )
            results.append(res)
            status = "OK" if res["ok"] else "FAIL"
            toks = f"{res['tokens_in']}in/{res['tokens_out']}out" if res["tokens_in"] is not None else "-"
            print(f"[{status}] {res['label']} {res['duration_s']}s tokens={toks}")

    # Save summary
    out = log_dir / f"tune-summary-{stamp}.json"
    with open(out, "w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=2)
    logger.event("SUMMARY", f"wrote {out} ({len(results)} runs)")
    logger.close()

    failures = [r for r in results if not r["ok"]]
    if failures:
        print(f"\n{len(failures)} run(s) failed. Check logs under tools/logs/")
        return 1
    print(f"\nAll {len(results)} runs logged. Summary: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
