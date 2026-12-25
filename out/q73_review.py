#!/usr/bin/env python3
import json, urllib.request
script = open("out/tandem_test.py").read()
prompt = (
    "Review this Python script for subprocess security risks, especially shell=True "
    "with unsanitized input. Say whether it is safe or risky, and if risky show a safe "
    "rewrite. Keep it brief.\n\nSCRIPT:\n\"\"\"\n" + script + "\n\"\"\""
)
payload = json.dumps({"model": "qwen3:14b", "messages": [{"role": "user", "content": prompt}], "stream": False}).encode()
req = urllib.request.Request("http://localhost:11434/api/chat", data=payload, headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=120) as r:
    d = json.load(r)
print(d.get("message", {}).get("content", ""))
