#!/usr/bin/env python3
"""Find single bad frames in a rendered image sequence.

Game engines sometimes draw one frame wrong: water jumps to another wave set,
clouds pop, a light flickers, a texture is still loading, an effect restarts.
Played back, it is a one-frame blink that is easy to miss and hard to find
by eye in 480 frames.

For every frame and every tile of a grid, the script measures how far the
frame is from the average of its two neighbours, and compares that with the
usual level of the same tile over the whole sequence. Smooth motion, even
fast water, stays near its usual level. A bad frame spikes while its two
neighbours still agree with each other. A cut makes the neighbours disagree
too, so cuts are not reported. A glitch in the water alone is a small part
of the picture; the tiles catch it.

Usage:
  python frame_glitch.py frames/            # folder of numbered PNG/JPG/EXR->PNG frames
  python frame_glitch.py preview.mp4
  python frame_glitch.py frames/ --sheet glitches   # also save prev | frame | next strips
Options: --ratio 3 (how many times above the usual level of that spot),
         --grid 6 (tiles per side), --min-diff 4 (levels of 255; ignores small mismatches from fast eases)

Exit code 1 when bad frames were found. The last line is a comma list of
frame numbers, ready for a re-render of only those frames.
Needs: pip install numpy pillow (ffmpeg on PATH for video input)
"""
import argparse
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

W = 320  # analysis width


def frames_from_dir(d):
    files = sorted(f for f in os.listdir(d) if re.search(r"\.(png|jpe?g|tiff?|bmp)$", f, re.I))
    if not files:
        sys.exit(f"no frames in {d}")
    for f in files:
        m = re.findall(r"\d+", f)
        num = int(m[-1]) if m else None
        im = Image.open(os.path.join(d, f)).convert("L")
        im = im.resize((W, max(1, int(W * im.height / im.width))))
        yield num, f, np.asarray(im, dtype=np.float32)


def frames_from_video(path):
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True)
    w, h = map(int, probe.stdout.strip().split(",")[:2])
    hh = max(2, int(W * h / w) // 2 * 2)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{hh}", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    n = 0
    while True:
        buf = p.stdout.read(W * hh)
        if len(buf) < W * hh:
            break
        yield n, f"frame {n}", np.frombuffer(buf, np.uint8).reshape(hh, W).astype(np.float32)
        n += 1


def tile_means(diff, g):
    h, w = diff.shape
    ys = np.linspace(0, h, g + 1).astype(int)
    xs = np.linspace(0, w, g + 1).astype(int)
    return np.array([[diff[ys[i]:ys[i + 1], xs[j]:xs[j + 1]].mean() for j in range(g)] for i in range(g)])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("--ratio", type=float, default=3.0)
    ap.add_argument("--grid", type=int, default=6)
    ap.add_argument("--min-diff", type=float, default=4.0)
    ap.add_argument("--sheet", help="folder for prev|frame|next strips of every bad frame")
    a = ap.parse_args()

    src = frames_from_dir(a.input) if os.path.isdir(a.input) else frames_from_video(a.input)
    frames = list(src)
    if len(frames) < 3:
        sys.exit("need at least 3 frames")

    # For every inner frame and every tile:
    #   E = how far the frame is from the average of its two neighbours (interpolation error)
    #   S = how far the two neighbours are from each other
    # Smooth motion, even fast water, gives an E close to that tile's usual E.
    # A bad frame gives a spike in E while S stays normal. A cut raises S too.
    E, S, J = [], [], []
    for i in range(1, len(frames) - 1):
        p, c, n = frames[i - 1][2], frames[i][2], frames[i + 1][2]
        E.append(tile_means(np.abs(c - (p + n) / 2), a.grid))
        S.append(tile_means(np.abs(n - p), a.grid))
        J.append(np.minimum(tile_means(np.abs(c - p), a.grid), tile_means(np.abs(c - n), a.grid)))
    E, S, J = np.array(E), np.array(S), np.array(J)
    e_med = np.median(E, axis=0) + 0.5
    s_med = np.median(S, axis=0) + 0.5
    bad = []
    for k in range(len(E)):
        score = E[k] / e_med                      # spike against this tile's usual level
        calm = S[k] / s_med < a.ratio             # neighbours agree with each other as usual
        ok = (E[k] >= a.min_diff) & calm
        if not ok.any():
            continue
        t = np.unravel_index(np.argmax(np.where(ok, score, 0)), score.shape)
        whole = E[k].mean() / e_med.mean()
        if score[t] >= a.ratio:
            i = k + 1
            bad.append((i, frames[i][0], frames[i][1], float(score[t]), float(E[k][t]), t, float(whole)))

    # A bad frame also spoils the check of the frames next to it (their neighbour
    # average contains it). Keep a flagged frame only if no adjacent flagged frame
    # scores clearly higher.
    by_i = {b[0]: b for b in bad}
    bad = [b for b in bad if not any(j in by_i and by_i[j][3] >= 1.5 * b[3] for j in (b[0] - 1, b[0] + 1))]

    for i, num, name, s, j, (ty, tx), whole in bad:
        where = f"tile row {ty + 1} col {tx + 1} of {a.grid}x{a.grid}"
        print(f"BAD  {name:<28} {j:5.1f} levels off the average of its neighbours, {s:4.1f}x the usual for that spot ({where}; whole frame {whole:.1f}x)")
        if a.sheet:
            os.makedirs(a.sheet, exist_ok=True)
            strip = np.concatenate([frames[i - 1][2], frames[i][2], frames[i + 1][2]], axis=1)
            Image.fromarray(strip.clip(0, 255).astype(np.uint8)).save(os.path.join(a.sheet, f"glitch_{i:06d}.png"))
    print(f"{len(frames)} frames checked, {len(bad)} bad")
    if bad:
        nums = [str(b[1] if b[1] is not None else b[0]) for b in bad]
        print("re-render: " + ",".join(nums))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
