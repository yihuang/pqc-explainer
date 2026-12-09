"""Synthesize narration and build the master timeline.

Clips are cached by *content*, not by position.  The file name is a hash of
(engine, voice, rate, text), so editing one line costs exactly one request,
reordering or inserting lines costs none, and a clip can never be paired with
the wrong sentence.

Outputs
-------
cache/tts/<engine>/<hash>.<ext>   one clip per unique line (tracked in git)
cache/tts/manifest.json           text, duration and provenance per clip
out/timing.json                   absolute + per-act timings used by the animation
out/voice.wav                     48 kHz mono speech bed, padded to the full duration

Usage
-----
python3 tts.py                 # synthesize whatever is missing, build timeline
python3 tts.py --dry-run       # say what would be synthesized; spend nothing
python3 tts.py --offline       # fail instead of calling the API (CI-safe)
python3 tts.py --redo fors     # re-synthesize the acts you name
python3 tts.py --force         # re-synthesize everything
python3 tts.py --gc            # drop clips no longer used by the script
"""

from __future__ import annotations

import argparse
import hashlib
import re
import json
import os
import subprocess
import sys
import time
import wave

import numpy as np

LANG = os.environ.get("FILM_LANG", "en")
if LANG == "zh":
    from narration_zh import ACTS, TITLE
    SUFFIX = "_zh"
else:
    from narration import ACTS, TITLE
    SUFFIX = ""

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out")
CACHE_ROOT = os.path.join(ROOT, "cache", "tts")
MANIFEST = os.path.join(CACHE_ROOT, "manifest.json")

ENGINE = os.environ.get("TTS_ENGINE", "deepseek")
VOICE = "stella" if ENGINE == "deepseek" else "Daniel"
RATE = 155
SR = 48000
EXT = ".wav" if ENGINE == "deepseek" else ".aiff"
CACHE = os.path.join(CACHE_ROOT, ENGINE)

LEAD_IN = 0.45          # silence before the first line of an act
GAP = 0.50              # between lines inside an act
ACT_TAIL = 1.05         # after the last line of an act
TAIL = 2.2              # end of film


def run(cmd: list[str]) -> str:
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0:
        sys.stderr.write(p.stderr.decode()[-2000:])
        raise SystemExit(f"command failed: {cmd}")
    return p.stdout.decode()


# ----------------------------------------------------------------------------
# content addressing
# ----------------------------------------------------------------------------
_SPELL = [
    (re.compile(r"(?<![A-Za-z])WOTS(?![A-Za-z])"), "W O T S"),
    (re.compile(r"(?<![A-Za-z])FORS(?![A-Za-z])"), "F O R S"),
    (re.compile(r"(?<![A-Za-z])XMSS(?![A-Za-z])"), "X M S S"),
    (re.compile(r"(?<![A-Za-z])LMS(?![A-Za-z])"), "L M S"),
]


def spoken(text: str) -> str:
    """What the voice says. Display text keeps the abbreviation; the audio spells it."""
    for rx, rep in _SPELL:
        text = rx.sub(rep, text)
    return text


def clip_key(engine: str, voice: str, rate: int, text: str) -> str:
    raw = f"{engine}\x00{voice}\x00{int(rate)}\x00{text}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:20]


def cache_path(engine: str, ext: str, key: str) -> str:
    return os.path.join(CACHE_ROOT, engine, key + ext)


class Manifest:
    """hash -> {engine, voice, rate, text, file, bytes, dur, source, at}."""

    def __init__(self) -> None:
        try:
            with open(MANIFEST) as f:
                self.data = json.load(f)
            self.data.setdefault("version", 1)
            self.data.setdefault("clips", {})
        except (OSError, ValueError):
            self.data = {"version": 1, "clips": {}}

    @property
    def clips(self) -> dict:
        return self.data["clips"]

    def get(self, key: str) -> dict | None:
        return self.clips.get(key)

    def put(self, key: str, entry: dict) -> None:
        self.clips[key] = entry

    def drop(self, key: str) -> None:
        self.clips.pop(key, None)

    def save(self) -> None:
        os.makedirs(CACHE_ROOT, exist_ok=True)
        tmp = MANIFEST + ".tmp"
        with open(tmp, "w") as f:
            json.dump(self.data, f, indent=1, sort_keys=True)
        os.replace(tmp, MANIFEST)


# ----------------------------------------------------------------------------
# synthesis
# ----------------------------------------------------------------------------
def synth_deepseek(text: str, path: str) -> None:
    import urllib.error
    import urllib.request
    key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not key:
        raise SystemExit("DEEPSEEK_API_KEY is not set")
    body = json.dumps({"text": text, "voice_id": VOICE, "format": "wav"}).encode()
    for attempt in range(5):
        req = urllib.request.Request(
            "https://api.deepseek.com/v1/tools/tts", data=body,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            method="POST")
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
            if len(data) < 1000:
                raise RuntimeError("short audio response")
            tmp = path + ".tmp"
            with open(tmp, "wb") as f:
                f.write(data)
            os.replace(tmp, path)
            return
        except urllib.error.HTTPError as e:
            if e.code in (429, 503, 504) and attempt < 4:
                time.sleep(2 + attempt * 2)
                continue
            msg = e.read().decode("utf-8", "replace")[:300]
            raise SystemExit(f"TTS failed {e.code}: {msg}")
        except Exception as e:
            if attempt < 4:
                time.sleep(2 + attempt * 2)
                continue
            raise


def synth_to(text: str, path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if ENGINE == "deepseek":
        synth_deepseek(text, path)
        return
    tmp = path + ".tmp"
    run(["say", "-v", VOICE, "-r", str(RATE), "-o", tmp, text])
    os.replace(tmp, path)


def probe_duration(path: str) -> float:
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "csv=p=0", path])
    return float(out.strip())


def decode(path: str) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


# ----------------------------------------------------------------------------
# planning
# ----------------------------------------------------------------------------
class Clip:
    __slots__ = ("text", "say", "key", "path", "dur", "hit")

    def __init__(self, text: str, say: str, key: str, path: str, dur: float | None, hit: bool):
        self.text, self.say, self.key, self.path, self.dur, self.hit = text, say, key, path, dur, hit


def _clip(text: str, key: str, path: str, dur: float | None, hit: bool) -> Clip:
    return Clip(text, spoken(text), key, path, dur, hit)


def resolve(man: Manifest, text: str, *, redo: bool, force: bool) -> Clip:
    """The clip file is the source of truth; the manifest is only an index.

    A file that exists at this key was written for exactly this text, so a lost
    or stale manifest entry costs an ffprobe, never a re-download.
    """
    key = clip_key(ENGINE, VOICE, RATE, spoken(text))
    path = cache_path(ENGINE, EXT, key)
    size = os.path.getsize(path) if os.path.exists(path) else 0
    e = man.get(key)
    entry_ok = (e is not None and e.get("engine") == ENGINE
                and e.get("voice") == VOICE and int(e.get("rate", 0)) == RATE
                and e.get("dur") is not None and e.get("bytes") == size)
    if redo or force:
        return _clip(text, key, path, None, False)
    if entry_ok and size > 1000:
        return _clip(text, key, path, float(e["dur"]), True)
    if size > 1000:
        return _clip(text, key, path, None, True)     # adopt: re-probe, keep audio
    return _clip(text, key, path, None, False)


def script() -> list[dict]:
    """Acts in film order, title card first."""
    return [ACTS[0], TITLE] + ACTS[1:]


def plan(man: Manifest, redo: set[str], force: bool) -> list[dict]:
    out = []
    for act in script():
        clips = [resolve(man, text, redo=act["id"] in redo, force=force)
                 for text in act["lines"]]
        out.append({"id": act["id"], "num": act.get("num", ""), "title": act["title"],
                    "hold": act.get("hold", 3.0), "clips": clips})
    return out


def summarize(p: list[dict]) -> dict:
    hits = sum(c.hit for a in p for c in a["clips"])
    miss = [c for a in p for c in a["clips"] if not c.hit]
    return {"hits": hits, "misses": len(miss), "chars": sum(len(c.text) for c in miss)}


# ----------------------------------------------------------------------------
# build
# ----------------------------------------------------------------------------
def build(args) -> dict | None:
    man = Manifest()
    redo = set(args.redo)
    p = plan(man, redo, args.force)
    s = summarize(p)

    print(f"cache  {ENGINE}/{VOICE} @{RATE}   {s['hits']} hits, "
          f"{s['misses']} to synthesize ({s['chars']} chars)")
    for a in p:
        new = [c for c in a["clips"] if not c.hit]
        if new:
            print(f"  {a['id']:10s} {len(new)}/{len(a['clips'])} lines  "
                  f"{sum(len(c.text) for c in new)} chars")

    if args.dry_run:
        if args.gc:
            gc(man, dry=True)
        print("dry run — nothing synthesized, no API calls")
        return None
    if s["misses"] and args.offline:
        raise SystemExit(f"offline: {s['misses']} clips missing from the cache — "
                         f"run without --offline to synthesize them")

    # ---- synthesize misses ------------------------------------------------
    if s["misses"]:
        os.makedirs(CACHE, exist_ok=True)
    done = 0
    for a in p:
        for c in a["clips"]:
            if c.dur is not None:
                continue
            synth = not c.hit          # a file already at this key needs no call
            if synth:
                done += 1
                print(f"  [{done}/{s['misses']}] {a['id']}  {c.text[:58]}…")
                synth_to(c.say, c.path)
                c.hit = True
            c.dur = probe_duration(c.path)
            man.put(c.key, {
                "engine": ENGINE, "voice": VOICE, "rate": RATE, "text": c.text,
                "file": os.path.relpath(c.path, ROOT),
                "bytes": os.path.getsize(c.path), "dur": c.dur,
                "source": "synth" if synth else "recovered",
                "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            })
            man.save()
    if s["misses"]:
        print(f"synthesized {s['misses']} clips")

    if args.gc:
        gc(man, args.dry_run)
        if s["misses"] == 0:
            return None           # maintenance only: leave the timeline alone

    # ---- timeline ---------------------------------------------------------
    cursor = 0.0
    acts = []
    for a in p:
        if not a["clips"]:
            dur = a["hold"]
            acts.append({"id": a["id"], "num": a["num"], "title": a["title"],
                         "start": cursor, "dur": dur, "lines": []})
            cursor += dur
            continue
        cursor += LEAD_IN
        start = cursor
        timings = []
        for i, c in enumerate(a["clips"]):
            timings.append({"text": c.text, "start": cursor - start, "dur": c.dur,
                            "abs": cursor, "key": c.key})
            cursor += c.dur + (ACT_TAIL if i == len(a["clips"]) - 1 else GAP)
        acts.append({"id": a["id"], "num": a["num"], "title": a["title"],
                     "start": start - LEAD_IN, "dur": cursor - (start - LEAD_IN),
                     "lines": timings})
    total = cursor + TAIL

    # ---- speech bed -------------------------------------------------------
    buf = np.zeros(int(round(total * SR)) + SR, dtype=np.float32)
    for a in acts:
        for line in a["lines"]:
            sig = decode(cache_path(ENGINE, EXT, line["key"]))
            at = int(round(line["abs"] * SR))
            # 6 ms click guards
            g = min(len(sig), int(0.006 * SR))
            if g > 0:
                r = np.linspace(0.0, 1.0, g, dtype=np.float32)
                sig[:g] *= r
                sig[-g:] *= r[::-1]
            buf[at:at + len(sig)] += sig
    peak = float(np.max(np.abs(buf))) or 1.0
    if peak > 0.98:
        buf *= 0.98 / peak
    with wave.open(os.path.join(OUT, f"voice{SUFFIX}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(buf, -1, 1) * 32767).astype("<i2").tobytes())

    timing = {"duration": total, "acts": acts, "voice": VOICE, "engine": ENGINE, "rate": RATE}
    with open(os.path.join(OUT, f"timing{SUFFIX}.json"), "w") as f:
        json.dump(timing, f, indent=1)

    for a in acts:
        print(f"{a['start']:7.2f}  +{a['dur']:6.2f}  {a['id']:10s} {len(a['lines'])} lines")
    print(f"total {total:.2f}s  ({total/60:.2f} min), "
          f"{sum(len(a['lines']) for a in acts)} lines  "
          f"[{s['misses']} synthesized, {s['hits']} cached]")
    return timing


# ----------------------------------------------------------------------------
# garbage collection
# ----------------------------------------------------------------------------
def gc(man: Manifest, dry: bool) -> None:
    live = {clip_key(ENGINE, VOICE, RATE, t) for a in script() for t in a["lines"]}
    dead = [k for k, e in man.clips.items()
            if k not in live and e.get("engine") == ENGINE]
    if not dead:
        print(f"gc: nothing to collect ({ENGINE})")
        return
    freed = 0
    for k in sorted(dead):
        e = man.clips[k]
        path = os.path.join(ROOT, e.get("file") or cache_path(ENGINE, EXT, k))
        size = os.path.getsize(path) if os.path.exists(path) else 0
        freed += size
        print(f"  {'keep' if dry else 'drop'}  {k}  {size/1024:7.1f} KB  {e['text'][:52]}…")
        if not dry:
            if os.path.exists(path):
                os.remove(path)
            man.drop(k)
    if dry:
        print(f"gc (dry): would free {freed/1024/1024:.2f} MB in {len(dead)} clips")
    else:
        man.save()
        print(f"gc: freed {freed/1024/1024:.2f} MB in {len(dead)} clips")


# ----------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description="synthesize narration, build the timeline")
    ap.add_argument("--dry-run", action="store_true",
                    help="report cache hits/misses and stop; no API calls")
    ap.add_argument("--offline", action="store_true",
                    help="never call the API; fail if a clip is missing")
    ap.add_argument("--force", action="store_true", help="re-synthesize every line")
    ap.add_argument("--redo", default="", metavar="ACT[,ACT]",
                    help="re-synthesize these acts only")
    ap.add_argument("--gc", action="store_true",
                    help="drop cached clips for lines no longer in the script")
    args = ap.parse_args()
    args.redo = [a for a in args.redo.split(",") if a]
    build(args)


if __name__ == "__main__":
    main()
