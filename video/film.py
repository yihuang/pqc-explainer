"""Composer: turns acts into frames and frames into a film."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

import eng
import stage as S
if os.environ.get("FILM_LANG") == "zh":
    import acts_zh as A
else:
    import acts as A

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
LANG = os.environ.get("FILM_LANG", "en")
if LANG == "zh":
    import zh_text
    eng.set_lang("zh", zh_text.tr)
SUFFIX = "_zh" if LANG == "zh" else ""
T = json.load(open(os.path.join(OUT, f"timing{SUFFIX}.json")))
ACTS = T["acts"]
DURATION = T["duration"]
FPS = 30

REG = {
    "title": A.act_title,
    "intro": A.act_intro,
    "commit": A.act_commit,
    "onebit": A.act_onebit,
    "lamport": A.act_lamport,
    "chains": A.act_chains,
    "trees": A.act_trees,
    "state": A.act_state,
    "hypertree": A.act_hypertree,
    "fors": A.act_fors,
    "signature": A.act_signature,
    "bill": A.act_bill,
    "close": A.act_close,
}


class L:
    def __init__(self, act):
        self.a = act

    def __call__(self, i, f=0.0):
        l = self.a["lines"][i]
        return l["start"] + f * l["dur"]

    def dur(self, i):
        return self.a["lines"][i]["dur"]

    def end(self):
        return self.a["dur"]


def locate(t):
    for a in ACTS:
        if t < a["start"] + a["dur"]:
            return a
    return ACTS[-1]


def apply_fade(img, act, t):
    k = 1.0
    t_in, t_out = 0.42, 0.55
    if t < t_in:
        k = t / t_in
    if t > act["dur"] - t_out:
        k = min(k, max(0.0, (act["dur"] - t) / t_out))
    if k < 0.999:
        base = eng._background()
        img = Image.blend(base, img, max(0.0, k))
    return img


def act_label(g, act, alpha=1.0):
    if act["id"] == "title" or not act["num"]:
        return
    g.text(120, 78, f"{act['num']}   ·   {act['title']}", 18, eng.FAINT, alpha)


def frame(t):
    act = locate(t)
    local = t - act["start"]
    g = eng.G()
    REG[act["id"]](g, local, L(act))
    act_label(g, act, 0.9)
    img = apply_fade(g.img, act, local)
    return img.convert("RGB").resize((eng.W, eng.H), Image.LANCZOS)


def still(t, path):
    frame(t).save(path)
    print(path)


# ----------------------------------------------------------------------------
# video
# ----------------------------------------------------------------------------
def _encode_range(idx, f0, f1, path):
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{eng.W}x{eng.H}", "-r", str(FPS), "-i", "-",
           "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
           "-pix_fmt", "yuv420p", "-g", "60", "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit(f"encode failed for chunk {idx}")
    return path


def render(workers=12, out=None):
    import multiprocessing as mp
    n = int(round(DURATION * FPS))
    os.makedirs(os.path.join(OUT, "seg"), exist_ok=True)
    bounds = np.linspace(0, n, workers + 1).astype(int)
    jobs = [(i, int(bounds[i]), int(bounds[i + 1]),
             os.path.join(OUT, "seg", f"seg_{i:02d}.mp4")) for i in range(workers)]
    ctx = mp.get_context("fork")
    with ctx.Pool(workers) as pool:
        paths = pool.starmap(_encode_range, jobs)
    lst = os.path.join(OUT, "seg", "list.txt")
    with open(lst, "w") as f:
        for p in paths:
            f.write(f"file '{p}'\n")
    silent = os.path.join(OUT, f"silent{SUFFIX}.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                    "-i", lst, "-c", "copy", silent], check=True)
    print("silent:", silent)
    return silent


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s1 = sub.add_parser("still")
    s1.add_argument("t", type=float)
    s1.add_argument("path")
    s2 = sub.add_parser("render")
    s2.add_argument("--workers", type=int, default=12)
    args = ap.parse_args()
    if args.cmd == "still":
        still(args.t, args.path)
    else:
        render(args.workers)
