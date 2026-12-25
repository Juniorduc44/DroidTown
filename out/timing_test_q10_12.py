#!/usr/bin/env python3
"""Re-run the 3 failed timing questions (Q10, Q11, Q12) against qwen3:14b."""
import json
import time
import urllib.request

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:14b"
TIMEOUT = 300

PROJECT_CONTEXT = (
    "You are in DroidTown, a local-first GPU-accelerated town of AI droids running on Ollama. "
    "Droid roster: planner (orchestrates multi-droid tasks), reviewer (security auditor), "
    "cli (filesystem/shell), browser (web automation), gpu (GPU/Ollama tuning), researcher. "
    "Answer project-specific questions using this context."
)

QUESTIONS = [
    {
        "id": "Q10",
        "category": "Code generation",
        "question": "Write a Python function that lists all .py files in a directory tree, excluding any venv or __pycache__ folders. Return the list of paths.",
    },
    {
        "id": "Q11",
        "category": "Documentation (architecture)",
        "question": PROJECT_CONTEXT + "\n\nQuestion: What are the three main components of the universal headless tool architecture from Phase 3?",
    },
    {
        "id": "Q12",
        "category": "Research",
        "question": "What is Ollama's default REST API port, and name two endpoints it exposes?",
    },
]

RESULTS_PATH = "/home/coder/DroidTown/out/timing_results_q10_12.json"


def ask(question: str) -> dict:
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": question}],
        "stream": False,
        "keep_alive": 0,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_URL, data=data, headers={"Content-Type": "application/json"}
    )
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        t1 = time.time()
        answer = body.get("message", {}).get("content", "")
        return {
            "elapsed_sec": round(t1 - t0, 2),
            "answer": answer,
            "answer_len": len(answer),
            "status": "ok",
        }
    except Exception as exc:  # noqa: BLE001
        t1 = time.time()
        return {
            "elapsed_sec": round(t1 - t0, 2),
            "answer": f"ERROR: {exc}",
            "answer_len": 0,
            "status": "error",
        }


def main():
    results = []
    for q in QUESTIONS:
        print(f"[{q['id']}] {q['category']}: asking {MODEL} ... ", end="", flush=True)
        r = ask(q["question"])
        results.append({**q, **r})
        print(f"done in {r['elapsed_sec']}s ({r['answer_len']} chars, {r['status']})")

    with open(RESULTS_PATH, "w") as f:
        json.dump(results, f, indent=2)

    ok = [r for r in results if r["status"] == "ok"]
    avg = sum(r["elapsed_sec"] for r in ok) / len(ok) if ok else 0
    print(f"\nCompleted: {len(ok)}/3 | Average: {round(avg,2)}s")
    print(f"Results saved to {RESULTS_PATH}")


if __name__ == "__main__":
    main()
