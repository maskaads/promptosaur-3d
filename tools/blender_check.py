"""Check a Blender scene before it is lit and rendered.

Assets from different packs arrive in different units, with odd pivots and
broken pieces. This script reports, for every visible mesh object:
  - FLOAT       its lowest point hangs more than --tol above whatever is under
                it (the ground or another prop it stands on)
  - SUNK        the ground surface is more than --tol above its lowest point
  - INTERSECT   its surfaces cut through another object (a lantern sunk into
                the deck, a rock through the hull). Measured on the real
                triangles, shrunk by --tol so faces that only touch are fine,
                and a prop standing inside a big model's bounding box is fine
  - SCALE       larger than --max-size metres or smaller than 1 mm, the usual
                result of a cm/m/inch mix-up; or more than 25% off the custom
                property "s3d_height_m" (put the catalog height there)
  - UNAPPLIED   object scale is not 1 or is negative (normals, physics and
                exports break)
  - NO MATERIAL an empty material slot renders as default gray

Mark objects with custom properties:
  "s3d_float": 1   allowed to hang or float (birds, a hull on the water, lamps on cables)
  "s3d_skip": 1    ignored completely (helpers, volumes, the sky)
  "s3d_group": "x" parts of one asset; parts of the same group (or with the same
                   top parent) may cut through each other, like a body inside a suit

Usage (Blender 4.x or 5.x):
  blender -b scene.blend --python blender_check.py -- [--ground Ground] [--tol 0.01] [--max-size 500] [--json report.json]

Ground objects: names given in --ground (comma list), or by default any object
whose name contains "ground", "terrain" or "floor". Exit code 1 on problems.
"""
import json
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    o = {"ground": None, "tol": "0.01", "max-size": "500", "json": None}
    for i in range(0, len(argv) - 1, 2):
        o[argv[i].lstrip("-")] = argv[i + 1]
    o["tol"], o["max-size"] = float(o["tol"]), float(o["max-size"])
    return o


def group_of(obj):
    if obj.get("s3d_group"):
        return str(obj["s3d_group"])
    root = obj
    while root.parent:
        root = root.parent
    return root.name if root is not obj else None


def world_mesh(obj, depsgraph, shrink):
    """World-space points, polygons, and points pulled inward by `shrink` metres
    (so faces that only touch do not count as cutting through each other)."""
    ev = obj.evaluated_get(depsgraph)
    me = ev.to_mesh()
    try:
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        pts = [mw @ v.co for v in me.vertices]
        inner = [p - (nm @ v.normal).normalized() * shrink for p, v in zip(pts, me.vertices)]
        return pts, [tuple(p.vertices) for p in me.polygons], inner
    finally:
        ev.to_mesh_clear()


def main():
    a = parse_args()
    scene = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    meshes = [o for o in scene.objects if o.type == "MESH" and not o.get("s3d_skip") and o.visible_get()]
    if a["ground"]:
        names = {n.strip() for n in a["ground"].split(",")}
        ground = [o for o in meshes if o.name in names]
    else:
        ground = [o for o in meshes if any(w in o.name.lower() for w in ("ground", "terrain", "floor"))]
    props = [o for o in meshes if o not in ground]
    problems = []

    def add(kind, name, msg):
        problems.append({"kind": kind, "object": name, "message": msg})

    support = {}  # full-size BVH of every mesh, for "what is under me" ray casts
    for o in meshes:
        pts, polys, _ = world_mesh(o, dg, 0.0)
        if polys:
            support[o.name] = BVHTree.FromPolygons(pts, polys)

    info = {}
    for o in props:
        pts, polys, inner = world_mesh(o, dg, a["tol"])
        if not pts:
            continue
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        info[o.name] = dict(obj=o, lo=lo, hi=hi, low=min(pts, key=lambda p: p.z),
                            tree=BVHTree.FromPolygons(inner, polys) if polys else None)
        size = hi - lo
        if max(size) > a["max-size"] or max(size) < 0.001:
            add("SCALE", o.name, f"size {size.x:.3f} x {size.y:.3f} x {size.z:.3f} m; check the import units (cm vs m is 100x, inch vs m is 39.4x)")
        want = o.get("s3d_height_m")
        if want and abs(size.z - float(want)) > 0.25 * float(want):
            add("SCALE", o.name, f"height {size.z:.2f} m, the catalog says {float(want):.2f} m")
        if any(abs(s - 1) > 1e-4 for s in o.scale):
            add("UNAPPLIED", o.name, f"object scale {tuple(round(s, 4) for s in o.scale)}; apply it (Ctrl+A > Scale)")
        if not o.material_slots or any(s.material is None for s in o.material_slots):
            add("NO MATERIAL", o.name, "empty material slot; it renders as default gray")

    # surfaces cutting through each other
    cut = set()
    names = [n for n, v in info.items() if v["tree"] and not v["obj"].get("s3d_float")]
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            A, B = info[names[i]], info[names[j]]
            ga, gb = group_of(A["obj"]), group_of(B["obj"])
            if ga is not None and ga == gb:
                continue  # parts of one asset
            if any(min(A["hi"][k], B["hi"][k]) < max(A["lo"][k], B["lo"][k]) for k in range(3)):
                continue
            hits = A["tree"].overlap(B["tree"])
            if hits:
                add("INTERSECT", names[i], f"surfaces cut through {names[j]} ({len(hits)} triangle pairs)")
                cut.update((names[i], names[j]))

    # standing on something: an asset made of parts is checked once, at its lowest part
    lowest_of_group = {}
    for n, v in info.items():
        g = group_of(v["obj"])
        if g is not None and (g not in lowest_of_group or v["low"].z < info[lowest_of_group[g]]["low"].z):
            lowest_of_group[g] = n
    groups = {n: group_of(v["obj"]) for n, v in info.items()}
    groups.update({o.name: group_of(o) for o in ground})
    for n, v in info.items():
        o = v["obj"]
        g = groups[n]
        if o.get("s3d_float") or n in cut or (g is not None and lowest_of_group[g] != n):
            continue
        low = v["low"]
        # nearest surface of any object outside this asset under the lowest point
        origin = low + Vector((0, 0, a["tol"]))
        ok, loc, hit_name = False, None, None
        for other, tree in support.items():
            if other == n or (g is not None and groups.get(other) == g):
                continue
            hloc, _hn, _hi, dist = tree.ray_cast(origin, Vector((0, 0, -1)))
            if hloc is not None and (loc is None or hloc.z > loc.z):
                ok, loc, hit_name = True, hloc, other
        sunk_by = None
        for g in ground:  # is the ground surface above the lowest point?
            inv = g.matrix_world.inverted()
            okg, lg, _n2, _i2 = g.ray_cast(inv @ low, (inv.to_3x3() @ Vector((0, 0, 1))).normalized())
            if okg:
                d = (g.matrix_world @ lg).z - low.z
                if d < (v["hi"].z - v["lo"].z):
                    sunk_by = d if sunk_by is None else max(sunk_by, d)
        if sunk_by is not None and sunk_by > a["tol"]:
            add("SUNK", n, f"lowest point {sunk_by * 100:.1f} cm below the ground")
        elif not ok:
            add("FLOAT", n, "nothing under its lowest point")
        elif low.z - loc.z > a["tol"]:
            add("FLOAT", n, f"lowest point {(low.z - loc.z) * 100:.1f} cm above {hit_name}")

    for p in problems:
        print(f"{p['kind']:<12} {p['object']:<28} {p['message']}")
    print(f"{len(info)} objects checked, {len(ground)} ground object(s): {len(problems)} problems")
    if a["json"]:
        with open(a["json"], "w") as f:
            json.dump(problems, f, indent=1)
    sys.stdout.flush()
    sys.exit(1 if problems else 0)


main()
