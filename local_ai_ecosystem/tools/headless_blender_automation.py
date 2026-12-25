"""Headless Blender automation: parametric scene builder with dimensional validation.

Usage:
    blender --background --factory-startup --python-exit-code 1 --python \
        tools/headless_blender_automation.py -- --width 2.0 --depth 1.5 --height 1.0 \
        --save-copy out/parametric_scene.blend --report out/blender_report.json

Builds a parametric enclosure (box base + lid + central pillar) whose dimensions
are driven by CLI arguments, validates the resulting mesh bounds against the
requested dimensions within a tolerance, and writes a JSON report. Pure bpy,
no GPU dependencies (Cycles unavailable on this host — CPU render only).
"""

import argparse
import bpy
import json
import math
import os
import sys

TOLERANCE = 0.01  # Blender units


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat)


def add_box(name, location, dimensions, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location, rotation=rotation)
    obj = bpy.context.active_object
    obj.name = name
    obj.dimensions = dimensions
    return obj


def add_cylinder(name, location, dimensions, rotation=(0, 0, 0)):
    # Blender cylinder primitive: depth along Z, radius = diameter/2
    bpy.ops.mesh.primitive_cylinder_add(
        radius=dimensions[0] / 2,
        depth=dimensions[2],
        location=location,
        rotation=rotation,
    )
    obj = bpy.context.active_object
    obj.name = name
    return obj


def world_bounds(obj):
    """Return (min, max) world-space corners of the object's mesh bounds."""
    corners = [obj.matrix_world @ mathutils.Vector(c) for c in obj.bound_box]
    xs = [c.x for c in corners]
    ys = [c.y for c in corners]
    zs = [c.z for c in corners]
    return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


import mathutils  # noqa: E402  (bpy must be imported first)


def build_scene(width, depth, height):
    clear_scene()

    base_thickness = 0.1
    lid_thickness = 0.05
    pillar_radius = min(width, depth) * 0.15

    base = add_box("base", (0, 0, base_thickness / 2), (width, depth, base_thickness))
    lid = add_box(
        "lid", (0, 0, base_thickness + lid_thickness / 2),
        (width * 1.02, depth * 1.02, lid_thickness),
    )
    pillar_depth = height - base_thickness
    pillar = add_cylinder(
        "pillar", (0, 0, base_thickness + pillar_depth / 2),
        (pillar_radius * 2, pillar_radius * 2, pillar_depth),
    )

    # Simple diffuse materials so the scene is visually distinct
    for obj, color in ((base, (0.2, 0.4, 0.8)), (lid, (0.8, 0.4, 0.2)),
                       (pillar, (0.4, 0.8, 0.4))):
        mat = bpy.data.materials.new(name=obj.name + "_mat")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        obj.data.materials.append(mat)

    return {"base": base, "lid": lid, "pillar": pillar}


def validate(objects, width, depth, height):
    base_min, base_max = world_bounds(objects["base"])
    _, pillar_max = world_bounds(objects["pillar"])

    checks = {
        "base_width": abs((base_max[0] - base_min[0]) - width),
        "base_depth": abs((base_max[1] - base_min[1]) - depth),
        "base_height": abs((base_max[2] - base_min[2]) - 0.1),
        "pillar_top": abs(pillar_max[2] - height),
    }
    passed = all(v <= TOLERANCE for v in checks.values())
    return passed, checks


def main():
    parser = argparse.ArgumentParser(description="Parametric Blender scene")
    parser.add_argument("--width", type=float, default=2.0)
    parser.add_argument("--depth", type=float, default=1.5)
    parser.add_argument("--height", type=float, default=1.0)
    parser.add_argument("--save-copy", default=None)
    parser.add_argument("--report", default=None)
    # Blender forwards the whole command line (including the "--" separator)
    # as sys.argv; argparse treats "--" as an options terminator, so strip
    # everything up to and including it before parsing our own args.
    argv = sys.argv[1:]
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    args, _ = parser.parse_known_args(argv)

    objects = build_scene(args.width, args.depth, args.height)
    passed, checks = validate(objects, args.width, args.depth, args.height)

    report = {
        "ok": passed,
        "tolerance": TOLERANCE,
        "requested": {"width": args.width, "depth": args.depth, "height": args.height},
        "dimensional_checks": {k: round(v, 6) for k, v in checks.items()},
        "objects": list(objects),
        "blender": bpy.app.version_string,
    }

    if args.save_copy:
        directory = os.path.dirname(os.path.abspath(args.save_copy))
        if directory:
            os.makedirs(directory, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=args.save_copy)

    if args.report:
        directory = os.path.dirname(os.path.abspath(args.report))
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(args.report, "w") as f:
            json.dump(report, f, indent=2)

    print(json.dumps(report, indent=2))
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
