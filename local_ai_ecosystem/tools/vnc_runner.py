#!/usr/bin/env python3
"""VNC / X11 automation runner over xdotool + Xvfb/x11vnc.

Environment: Xvfb :99 + x11vnc :5900 (localhost, nopw) already running.
All interaction goes through xdotool on DISPLAY=:99 — deterministic geometry,
no OCR, no cloud, no screenshots transmitted anywhere.

Safety rules:
  - Never authenticate against login walls discovered via VNC.
  - Never click at coordinates not derived from a prior observation step.
  - Keep VNC bound to localhost; never open the port.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from dataclasses import dataclass

DISPLAY = ":99"


@dataclass
class VncAction:
    action: str
    target: str
    ok: bool
    detail: str


def _xdotool(args: list[str]) -> tuple[int, str, str]:
    cmd = ["xdotool"] + args
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=30,
        env={"DISPLAY": DISPLAY, "PATH": "/usr/bin:/bin"},
    )
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def launch(app: str, args: list[str] | None = None) -> VncAction:
    """Launch a harmless application on the virtual display."""
    cmd = [app] + (args or [])
    proc = subprocess.Popen(cmd, env={"DISPLAY": DISPLAY, "PATH": "/usr/bin:/bin"})
    time.sleep(1.0)
    return VncAction("launch", app, proc.poll() is None, f"pid={proc.pid}")


def key(keys: str) -> VncAction:
    """Send a key or key combination (xdotool key syntax)."""
    code, out, err = _xdotool(["key", keys])
    return VncAction("key", keys, code == 0, out or err)


def type_text(text: str) -> VncAction:
    """Type text into the focused window."""
    code, out, err = _xdotool(["type", "--clearmodifiers", text])
    return VncAction("type", text[:40], code == 0, out or err)


def click_at(x: int, y: int) -> VncAction:
    """Click at absolute screen coordinates on :99.

    Coordinates must come from an observed geometry step (window position /
    size) — never guessed.
    """
    code, out, err = _xdotool(["mousemove", "--sync", str(x), str(y), "click", "1"])
    return VncAction("click", f"{x},{y}", code == 0, out or err)


def window_activate(title_contains: str) -> VncAction:
    """Activate the first window whose title contains the substring."""
    code, out, err = _xdotool(["search", "--name", title_contains, "windowactivate"])
    return VncAction("activate", title_contains, code == 0, out or err)


def window_focus(win_id: int | str) -> VncAction:
    """Set input focus to a window by id (works without a window manager)."""
    code, out, err = _xdotool(["windowfocus", str(win_id)])
    return VncAction("focus", str(win_id), code == 0, out or err)


def search_windows(name: str) -> list[str]:
    """Return xdotool window ids matching the given name."""
    code, out, err = _xdotool(["search", "--name", name])
    if code != 0 or not out:
        return []
    return out.splitlines()


def get_active_window() -> dict:
    """Return the active window id/name for geometry observation."""
    code, out, err = _xdotool(["getactivewindow", "getwindowname"])
    return {"ok": code == 0, "raw": out, "err": err}


if __name__ == "__main__":
    print(json.dumps({"active_window": get_active_window()}, indent=2))
