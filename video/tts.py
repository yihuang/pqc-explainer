"""Synthesize narration and build the master timeline.

Outputs
-------
out/tts/*.aiff      one clip per line
out/timing.json     absolute + per-act timings used by the animation
out/voice.wav       48 kHz mono speech bed, padded to the full duration
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import wave

import numpy as np

from narration import ACTS, TITLE

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out")
ENGINE = os.environ.get("TTS_ENGINE", "deepseek")
TTS = os.path.join(OUT, "tts_ds" if ENGINE == "deepseek" else "tts")
VOICE = "stella" if ENGINE == "deepseek" else "Daniel"
RATE = 155
SR = 48000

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


def synth_deepseek(text: str, path: str) -> None:
    import json
    import time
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


def synth(text: str, path: str) -> None:
    if os.path.exists(path):
        return
    if ENGINE == "deepseek":
        synth_deepseek(text, path)
        return
    tmp = path + ".tmp"
    run(["say", "-v", VOICE, "-r", str(RATE), "-o", tmp, text])
    os.replace(tmp, path)


def duration(path: str) -> float:
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "csv=p=0", path])
    return float(out.strip())


def decode(path: str) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def build() -> dict:
    os.makedirs(TTS, exist_ok=True)
    seq = [ACTS[0], TITLE] + ACTS[1:]

    cursor = 0.0
    plan = []
    total_lines = 0
    for act in seq:
        lines = act["lines"]
        if not lines:
            dur = act.get("hold", 3.0)
            plan.append({"id": act["id"], "num": act.get("num", ""),
                         "title": act["title"], "start": cursor, "dur": dur,
                         "lines": []})
            cursor += dur
            continue
        lead = LEAD_IN
        cursor += lead
        start = cursor
        timings = []
        for i, text in enumerate(lines):
            total_lines += 1
            ext = ".wav" if ENGINE == "deepseek" else ".aiff"
            path = os.path.join(TTS, f"{total_lines:03d}_{act['id']}{ext}")
            synth(text, path)
            d = duration(path)
            timings.append({"text": text, "start": cursor - start, "dur": d, "abs": cursor})
            cursor += d + (ACT_TAIL if i == len(lines) - 1 else GAP)
        plan.append({"id": act["id"], "num": act.get("num", ""),
                     "title": act["title"], "start": start - lead,
                     "dur": cursor - (start - lead), "lines": timings})
    total = cursor + TAIL

    # ---- speech bed -------------------------------------------------------
    buf = np.zeros(int(round(total * SR)) + SR, dtype=np.float32)
    n = 0
    for act in plan:
        for line in act["lines"]:
            n += 1
            ext = ".wav" if ENGINE == "deepseek" else ".aiff"
            path = os.path.join(TTS, f"{n:03d}_{act['id']}{ext}")
            sig = decode(path)
            a = int(round(line["abs"] * SR))
            # 6 ms click guards
            g = min(len(sig), int(0.006 * SR))
            if g > 0:
                r = np.linspace(0.0, 1.0, g, dtype=np.float32)
                sig[:g] *= r
                sig[-g:] *= r[::-1]
            buf[a:a + len(sig)] += sig
    # gentle limiting of the speech bed
    peak = float(np.max(np.abs(buf))) or 1.0
    if peak > 0.98:
        buf *= 0.98 / peak
    with wave.open(os.path.join(OUT, "voice.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(buf, -1, 1) * 32767).astype("<i2").tobytes())

    timing = {"duration": total, "acts": plan, "voice": VOICE, "engine": ENGINE, "rate": RATE}
    with open(os.path.join(OUT, "timing.json"), "w") as f:
        json.dump(timing, f, indent=1)

    # human readable
    for a in plan:
        print(f"{a['start']:7.2f}  +{a['dur']:6.2f}  {a['id']:10s} {len(a['lines'])} lines")
    print(f"total {total:.2f}s  ({total/60:.2f} min), {total_lines} lines")
    return timing


if __name__ == "__main__":
    build()
