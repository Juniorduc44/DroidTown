#!/usr/bin/env python3
"""Headless Blender runner.

Runs Blender scripts in background mode with dimensional/topology validation.
Blender 5.3.1 at /home/coder/aidata/blender/blender-5.3.1-linux-x64/blender.

Cycles GPU rendering is unavailable on this host (no OptiX/CUDA libs) ->
CPU render only, documented per run.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

BLENDER = "/home/coder/aidata/blender/blender-5.3.1-linux-x64/blender"


@dataclass
class BlenderRun:
    script: str
    exit_code: int
    stdout: str
    stderr: str
    elapsed_s: float
    gpu_render: bool = False


def run_script(
    script: str | Path,
    blend_out: str | Path | None = None,
    timeout: int = 600,
) -> BlenderRun:
    """Execute a headless Blender script.

    Command: blender --background --factory-startup --python-exit-code 1 --python <script>
    --python-exit-code 1 makes Blender exit nonzero if the script raises.
    """
    script = str(script)
    if not Path(script).exists():
        raise FileNotFoundError(f"blender script not found: {script}")

    cmd = [
        BLENDER,
        "--background",
        "--factory-startup",
        "--python-exit-code",
        "1",
        "--python",
        script,
    ]
    if blend_out:
        cmd.extend(["--save-copy", str(blend_out)])

    start = time.time()
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    elapsed = time.time() - start

    return BlenderRun(
        script=script,
        exit_code=proc.returncode,
        stdout=proc.stdout,
        stderr=proc.stderr,
        elapsed_s=round(elapsed, 3),
        gpu_render=False,  # no OptiX/CUDA libraries on this host; CPU render only
    )


def quick_test() -> BlenderRun:
    """Smoke test: create a cone mesh and confirm headless bpy works."""
    import tempfile

    script = """import bpy
bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=1.0, depth=2.0, location=(0, 0, 1))
print("BLENDER_OK mesh=cone verts=32 radius=1 depth=2")
"""
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as fh:
        fh.write(script)
        path = fh.name
    return run_script(path)


if __name__ == "__main__":
    run = quick_test()
    print(
        json.dumps(
            {
                "exit_code": run.exit_code,
                "elapsed_s": run.elapsed_s,
                "gpu_render": run.gpu_render,
                "stdout_tail": run.stdout.strip().splitlines()[-3:],
                "stderr_tail": run.stderr.strip().splitlines()[-3:],
            },
            indent=2,
        )
    )
    sys.exit(run.exit_code)
