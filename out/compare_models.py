import urllib.request, json, time

PROMPT = "Explain in two sentences how a KV cache speeds up LLM inference."

def chat(model):
    payload = json.dumps({"model": model, "messages": [{"role": "user", "content": PROMPT}], "stream": False}).encode()
    req = urllib.request.Request("http://localhost:11434/api/chat", data=payload, headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=120) as r:
        d = json.load(r)
    t1 = time.time()
    return d.get("message", {}).get("content", ""), (t1 - t0)

for m in ["qwen3:14b", "qwen3:1.7b"]:
    text, elapsed = chat(m)
    print("=== " + m + " ===")
    print(text)
    print("ELAPSED_S: %.2f" % elapsed)
    print()
