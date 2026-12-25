#!/usr/bin/env python3
"""Tandem test: Ollama chat + window-geometry tool use, combined into one JSON report."""
import json
import os
import subprocess
import sys
import urllib.request

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:1.7b"  # lighter model to keep GPU load modest
DISPLAY = os.environ.get("DISPLAY", ":99")


def ollama_chat(prompt):
    payload = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }).encode()
    req = urllib.request.Request(
        OLLAMA_URL, data=payload, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.load(r)
    return data.get("message", {}).get("content", "")


def window_geometry():
    """Query active window geometry via xdotool (DISPLAY passed via env, not --display flag)."""
    env = os.environ.copy()
    env["DISPLAY"] = DISPLAY
    try:
        out = subprocess.run(
            ["xdotool", "getactivewindow", "getwindowgeometry"],
            capture_output=True, text=True, timeout=10, env=env,
        )
        if out.returncode != 0:
            return {"ok": False, "error": out.stderr.strip() or "xdotool failed"}
        # parse "Geometry: WxH+X+Y"
        geom = {}
        for line in out.stdout.splitlines():
            if line.startswith("Geometry:"):
                spec = line.split(":", 1)[1].strip()
                wh, xy = spec.split("+")
                w, h = wh.split("x")
                geom = {"width": int(w), "height": int(h), "x": int(xy.split("+")[0]) if "+" in spec else int(xy), "y": int(xy.split("+")[1]) if "+" in spec else 0}
        return {"ok": True, "geometry": geom, "raw": out.stdout.strip()}
    except FileNotFoundError:
        return {"ok": False, "error": "xdotool not installed"}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": str(exc)}


def main():
    model_text = ollama_chat("Say hello in one sentence and name one Python strength.")
    geometry = window_geometry()
    report = {
        "model": MODEL,
        "model_text": model_text,
        "window_geometry": geometry,
    }
    os.makedirs("out", exist_ok=True)
    with open("out/tandem_report.json", "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
