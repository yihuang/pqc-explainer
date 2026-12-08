"""One-time import of the old index-named clips into the content-addressed cache.

The previous scheme named clips `out/tts*/NNN_act.ext`, where NNN was the line's
position in the whole script.  To keep that audio we have to recover which text
each file was spoken from: we replay every revision of narration.py (newest
first), and claim file NNN for the first revision where line NNN has that act.

Run once:

    python3 migrate_cache.py            # import, report
    python3 migrate_cache.py --dry-run  # report only

Claims are best-effort but cheap to audit: every manifest entry records the
revision and line index it came from, and a wrong claim costs nothing but a
re-read of that one line (`tts.py --redo <act>`).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import tts as T
import narration as CUR

ROOT = T.ROOT

ENGINES = [
    {"engine": "deepseek", "dir": "out/tts_ds", "ext": ".wav", "voice": "stella", "rate": 155},
    {"engine": "say", "dir": "out/tts", "ext": ".aiff", "voice": "Daniel", "rate": 155},
]


def lines_of(mod) -> list[tuple[int, str, str]]:
    out = []
    for act in [mod.TITLE] + mod.ACTS:
        for text in act["lines"]:
            out.append((len(out) + 1, act["id"], text))
    return out


def revisions(limit: int = 80) -> list[str]:
    p = subprocess.run(["git", "-C", ROOT, "log", f"-{limit}", "--format=%H", "--",
                        "narration.py"], capture_output=True, text=True)
    if p.returncode != 0:
        sys.stderr.write(p.stderr)
        raise SystemExit("git log failed")
    return [r for r in p.stdout.split() if r]


def load_rev(rev: str):
    p = subprocess.run(["git", "-C", ROOT, "show", f"{rev}:video/narration.py"],
                       capture_output=True, text=True)
    if p.returncode != 0 or "ACTS" not in p.stdout:
        return None
    d = tempfile.mkdtemp(prefix="nar_")
    path = os.path.join(d, "narration.py")
    with open(path, "w") as f:
        f.write(p.stdout)
    spec = importlib.util.spec_from_file_location("nar_" + rev[:12], path)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception as e:                                   # noqa: BLE001
        print(f"  ! cannot import {rev[:8]}: {e}")
        return None
    return mod


def candidates() -> list[tuple[str, object]]:
    out = [("WORKING", CUR)]
    for rev in revisions():
        mod = load_rev(rev)
        if mod is not None:
            out.append((rev[:8], mod))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    man = T.Manifest()
    revs = candidates()
    print(f"revisions to replay: {len(revs)}")
    cur = {(a, t) for _, a, t in lines_of(CUR)}
    cur_keys = {T.clip_key(e["engine"], e["voice"], e["rate"], t)
                for e in ENGINES for _, _, t in lines_of(CUR)}

    for cfg in ENGINES:
        engine, voice, rate, ext = cfg["engine"], cfg["voice"], cfg["rate"], cfg["ext"]
        srcdir = os.path.join(ROOT, cfg["dir"])
        if not os.path.isdir(srcdir):
            print(f"\n{engine}: no {cfg['dir']}, skipping")
            continue
        files = {}
        for fn in os.listdir(srcdir):
            m = re.match(r"(\d+)_([a-z_]+)\.(aiff|wav)$", fn)
            if m:
                files[int(m.group(1))] = (m.group(2), os.path.join(srcdir, fn))
        print(f"\n{engine}: {len(files)} files in {cfg['dir']}")

        # newest revision wins for each line index
        claimed: dict[int, tuple[str, str, str, str]] = {}
        for rev, mod in revs:
            for idx, act, text in lines_of(mod):
                if idx in files and idx not in claimed and files[idx][0] == act:
                    claimed[idx] = (act, text, rev, files[idx][1])

        imported = reused = 0
        available: set[str] = set()
        unclaimed = sorted(set(files) - set(claimed))
        for idx, (act, text, rev, src) in sorted(claimed.items()):
            key = T.clip_key(engine, voice, rate, text)
            dest = T.cache_path(engine, ext, key)
            available.add(key)
            entry = man.get(key)
            if entry and os.path.exists(dest) and entry.get("bytes") == os.path.getsize(dest):
                reused += 1
                continue
            if not args.dry_run:
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                shutil.copyfile(src, dest)
                man.put(key, {
                    "engine": engine, "voice": voice, "rate": rate, "text": text,
                    "file": os.path.relpath(dest, ROOT),
                    "bytes": os.path.getsize(dest), "dur": T.probe_duration(dest),
                    "source": f"migrated {rev} idx={idx:03d} {act}",
                })
            imported += 1
        if not args.dry_run and imported:
            man.save()

        covered = sum(1 for _, _, t in lines_of(CUR)
                      if T.clip_key(engine, voice, rate, t) in available)
        total = len(lines_of(CUR))
        print(f"  imported {imported}, already present {reused}, "
              f"unclaimed files {len(unclaimed)}")
        print(f"  current script coverage: {covered}/{total} lines")
        if unclaimed:
            print("  unclaimed (index/act match no known revision — left alone):")
            for idx in unclaimed[:12]:
                print(f"    {idx:03d}_{files[idx][0]}  {os.path.basename(files[idx][1])}")
            if len(unclaimed) > 12:
                print(f"    … and {len(unclaimed)-12} more")

    if not args.dry_run:
        print(f"\nmanifest: {os.path.relpath(T.MANIFEST, ROOT)}  "
              f"({len(man.clips)} clips)")
        print("next: python3 tts.py --dry-run")


if __name__ == "__main__":
    main()
