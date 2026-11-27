#!/usr/bin/env python3
"""Check an asset library catalog and write the page the agent reads.

Put every asset you own into library.json (one entry per asset, see
templates/library.json). The agent reads LIBRARY.md before it builds a shot,
so it places the ship you bought instead of modelling one from formulas, and
it knows the scale, the pivot and the known problems of each file.

The check reports:
  - entries without a file on disk, files on disk without an entry
  - missing fields: what it is, real height in metres, units of the file,
    license, source, engine
  - licenses that are unknown, personal-use only or editorial
  - duplicate ids

Usage:
  python library_check.py library.json [--root .] [--scan assets] [--md LIBRARY.md]
--scan lists model files (.fbx .obj .glb .gltf .blend .usd .usdz .uasset) under
that folder that have no entry. --md writes the readable catalog.
Exit code 1 when anything is reported.
"""
import argparse
import json
import os
import sys

REQUIRED = ["id", "path", "what", "height_m", "units", "license", "source", "engine"]
MODEL_EXT = (".fbx", ".obj", ".glb", ".gltf", ".blend", ".usd", ".usdz", ".usda", ".uasset", ".umap")
RISKY = ("unknown", "personal", "editorial", "non-commercial", "noncommercial", "nc")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("catalog")
    ap.add_argument("--root", default=None, help="folder the paths are relative to (default: the catalog's folder)")
    ap.add_argument("--scan", help="folder to scan for model files without an entry")
    ap.add_argument("--md", help="write a readable catalog here")
    a = ap.parse_args()

    root = a.root or os.path.dirname(os.path.abspath(a.catalog))
    lib = json.load(open(a.catalog, encoding="utf-8"))
    assets = lib["assets"] if isinstance(lib, dict) else lib
    errors, warns, seen, paths = [], [], set(), set()

    for k, e in enumerate(assets):
        name = e.get("id") or f"entry {k + 1}"
        for f in REQUIRED:
            if e.get(f) in (None, ""):
                errors.append(f"{name}: no '{f}'")
        if name in seen:
            errors.append(f"{name}: duplicate id")
        seen.add(name)
        p = e.get("path")
        if p:
            full = os.path.normpath(os.path.join(root, p))
            paths.add(full.lower())
            if not os.path.exists(full):
                errors.append(f"{name}: file not found: {p}")
        lic = str(e.get("license", "")).lower()
        if any(r == lic or lic.startswith(r) or f" {r}" in lic for r in RISKY):
            warns.append(f"{name}: license '{e.get('license')}' - check it before commercial use")
        h = e.get("height_m")
        if isinstance(h, (int, float)) and not (0.001 <= h <= 1000):
            warns.append(f"{name}: height_m {h} looks like a unit mistake")

    if a.scan:
        for d, _, files in os.walk(a.scan):
            for f in files:
                if f.lower().endswith(MODEL_EXT):
                    full = os.path.normpath(os.path.abspath(os.path.join(d, f)))
                    if full.lower() not in paths and not any(full.lower().startswith(x + os.sep) for x in paths):
                        warns.append(f"not in the catalog: {os.path.relpath(full, root)}")

    if a.md:
        lines = ["# Asset library", "", "Read this before building a shot. Place these assets; do not model them again.", "",
                 "| id | what | height | units | engine | license | known problems | path |", "|---|---|---|---|---|---|---|---|"]
        for e in assets:
            lines.append("| {} | {} | {} m | {} | {} | {} | {} | `{}` |".format(
                e.get("id", ""), e.get("what", ""), e.get("height_m", "?"), e.get("units", "?"), e.get("engine", ""),
                e.get("license", ""), e.get("issues", "") or "", e.get("path", "")))
        open(a.md, "w", encoding="utf-8").write("\n".join(lines) + "\n")
        print(f"wrote {a.md}")

    for m in errors:
        print("ERROR ", m)
    for m in warns:
        print("WARN  ", m)
    print(f"{len(assets)} assets, {len(errors)} errors, {len(warns)} warnings")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
