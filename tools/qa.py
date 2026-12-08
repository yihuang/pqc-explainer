#!/usr/bin/env python3
"""把 figures/*.svg 按步骤定格成 PNG，用于目检与后续视频抽帧。

用法:
    python3 tools/qa.py              # 全部图, 全部步骤
    python3 tools/qa.py bit-anatomy  # 指定图
产物: build/qa/<name>-step<N>.png
"""
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIGS = ROOT / "figures"
OUT = ROOT / "build" / "qa"

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)


def tag(el):
    return el.tag.split("}")[-1]


def max_step(root):
    n = 1
    for el in root.iter():
        for k in ("data-at", "data-until"):
            v = el.get(k)
            if v and v.isdigit():
                n = max(n, int(v))
    return n


def render_step(src: Path, step: int, out: Path):
    tree = ET.parse(src)
    root = tree.getroot()
    for el in root.iter():
        at = el.get("data-at")
        until = el.get("data-until")
        if at is None and until is None:
            continue
        at = int(at) if at and at.isdigit() else 1
        until = int(until) if until and until.isdigit() else 10**6
        if not (at <= step <= until):
            el.set("style", (el.get("style") or "") + ";display:none")
    for el in root.iter():
        el.set("data-at", "0") if el.get("data-at") else None
        el.attrib.pop("data-at", None)
        el.attrib.pop("data-until", None)
    tmp = OUT / f".{src.stem}-{step}.svg"
    tree.write(tmp, encoding="utf-8", xml_declaration=True)
    subprocess.run(
        ["magick", "-background", "#0e131c", str(tmp), "-resize", "1400x", str(out)],
        check=True,
    )
    tmp.unlink()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    only = sys.argv[1] if len(sys.argv) > 1 else None
    files = sorted(FIGS.glob("*.svg"))
    if only:
        files = [f for f in files if only in f.name]
    if not files:
        print("no figures found")
        return 1
    for src in files:
        root = ET.parse(src).getroot()
        steps = max_step(root)
        for s in range(1, steps + 1):
            out = OUT / f"{src.stem}-step{s}.png"
            render_step(src, s, out)
        print(f"{src.name}: {steps} steps -> {OUT.name}/{src.stem}-step*.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
