"""Phase 9: VNC desktop automation smoke test (graphical fallback).

Runs entirely on the virtual display :99 (Xvfb) served by x11vnc on localhost:5900.
Harmless target: xmessage (a dialog that exits on interaction). No login walls,
no guessed coordinates — click target comes from an observed geometry step.
"""

import json
import re
import subprocess
import sys
import time

sys.path.insert(0, "tools")
from vnc_runner import (  # noqa: E402
    launch,
    window_focus,
    click_at,
    search_windows,
    _xdotool,
)

MATCH_NAME = "xmessage"
MESSAGE = "VNC graphical fallback smoke test — harmless xmessage dialog"


def parse_geometry(geo_text: str) -> tuple[int, int, int, int]:
    # xdotool getwindowgeometry prints:
    #   Window id: 0x...
    #   position: 123, 456
    #   geometry: 320x240
    x = y = w = h = 0
    for line in geo_text.splitlines():
        low = line.lstrip().lower()
        if low.startswith("position:"):
            x, y = (int(v) for v in re.findall(r"-?\d+", low.split(":", 1)[1])[:2])
        elif low.startswith("geometry:"):
            w, h = (int(v) for v in re.findall(r"-?\d+", low.split(":", 1)[1])[:2])
    return x, y, w, h


def main() -> int:
    results = []

    # Clean up any xmessage windows left from earlier runs so the final
    # "window closed" check is unambiguous.
    subprocess.run(["pkill", "-f", "xmessage"], capture_output=True)
    time.sleep(0.3)

    # 1. Launch harmless app on :99
    r = launch("xmessage", ["-center", MESSAGE])
    results.append(r.__dict__)
    assert r.ok, f"launch failed: {r.detail}"
    time.sleep(0.5)

    # 2. Focus the window by observed name (no window manager on :99, so
    #    xdotool windowactivate aborts; windowfocus works directly)
    ids = search_windows(MATCH_NAME)
    assert ids, "no matching window found"
    f = window_focus(ids[0])
    results.append(f.__dict__)
    assert f.ok, f"window focus failed: {f.detail}"

    # 3. Observe geometry before any interaction (required by safety rule)
    win_id = ids[0]
    code, geo, err = _xdotool(["getwindowgeometry", win_id])
    assert code == 0, f"geometry query failed: {err}"
    x, y, w, h = parse_geometry(geo)
    results.append({"observe": {"window": win_id, "x": x, "y": y, "w": w, "h": h}})

    # 4. Click at observed center — never guessed coordinates (input focus was
    #    set in step 2, so this click is delivered to the observed window)
    c = click_at(x + w // 2, y + h // 2)
    results.append(c.__dict__)
    assert c.ok, f"click failed: {c.detail}"

    # 5. Close the window deterministically and verify it is gone.
    #    xmessage does not dismiss on arbitrary clicks, so close via xdotool
    #    windowclose on the observed window id (harmless, no login wall).
    code, out, err = _xdotool(["windowclose", win_id])
    results.append({"close": {"window": win_id, "ok": code == 0, "err": err}})
    assert code == 0, f"window close failed: {err}"
    time.sleep(0.5)
    code, out, _ = _xdotool(["search", "--name", MATCH_NAME])
    closed = out == ""
    results.append({"window_closed": closed})
    assert closed, "window still present after close"

    print(json.dumps({"ok": True, "steps": results}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
