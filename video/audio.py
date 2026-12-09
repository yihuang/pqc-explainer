"""Ambient bed + speech mix.

The pad is deliberately quiet: it is there to keep silence from sounding like
a mistake, not to compete with the voice.
"""

from __future__ import annotations

import json
import os
import subprocess
import wave

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out")
SFX = "_zh" if os.environ.get("FILM_LANG") == "zh" else ""
SR = 48000


def read_wav(path):
    with wave.open(path, "rb") as w:
        n = w.getnframes()
        data = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float32) / 32768
        return data, w.getframerate()


def chord(root, ratios, dur, sr=SR):
    t = np.arange(int(dur * sr), dtype=np.float32) / sr
    out = np.zeros_like(t)
    for i, r in enumerate(ratios):
        f = root * r
        amp = 1.0 / (1.0 + i * 0.7)
        # slow chorus by summing two slightly detuned sines
        out += amp * 0.5 * np.sin(2 * np.pi * f * t)
        out += amp * 0.5 * np.sin(2 * np.pi * f * 1.003 * t + 0.7)
        out += amp * 0.18 * np.sin(2 * np.pi * 2 * f * t + 1.1)
    # slow amplitude breathing
    out *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.05 * t + 0.3)
    return out


def build_pad(total):
    # D minor colour: i - VI - III - VII
    roots = [73.42, 58.27, 87.31, 65.41]      # D2, Bb1, F2, C2
    ratios = [[1, 1.5, 2, 2.5], [1, 1.25, 1.5, 2], [1, 1.5, 2, 2.67], [1, 1.5, 2, 2.25]]
    seg = 10.0
    n = int(total * SR) + SR * 12
    pad = np.zeros(n, dtype=np.float32)
    t0 = 0.0
    k = 0
    while t0 < total:
        c = chord(roots[k % 4], ratios[k % 4], seg + 4)
        a = int(t0 * SR)
        b = min(n, a + len(c))
        # equal-power crossfade over 3 s
        fade = int(3 * SR)
        env = np.ones(len(c), dtype=np.float32)
        env[:fade] = np.linspace(0, 1, fade) ** 2
        env[-fade:] *= np.linspace(1, 0, fade) ** 2
        pad[a:b] += (c * env)[:b - a]
        t0 += seg
        k += 1
    # low-pass-ish smoothing (FFT convolution; the pad is minutes long)
    k = np.hanning(96).astype(np.float64)
    k /= k.sum()
    m = len(pad) + len(k) - 1
    nfft = 1 << int(np.ceil(np.log2(m)))
    pad = np.fft.irfft(np.fft.rfft(pad, nfft) * np.fft.rfft(k, nfft), nfft)[:len(pad)]
    return pad.astype(np.float32)[:n]


def moving_avg(x, win):
    c = np.cumsum(np.concatenate(([0.0], x)))
    out = (c[win:] - c[:-win]) / win
    return np.pad(out, (win // 2, len(x) - len(out) - win // 2), mode="edge")


def build(total):
    voice, _ = read_wav(os.path.join(OUT, f"voice{SFX}.wav"))
    n = int(total * SR)
    voice = np.pad(voice, (0, max(0, n - len(voice))))[:n]
    pad = build_pad(total)[:n]

    # duck the pad under speech
    env = moving_avg(np.abs(voice).astype(np.float64), int(0.25 * SR))
    env = np.clip(env / (np.percentile(env[env > 0.0001], 90) + 1e-6), 0, 1.2)
    gain = 0.018 / (1.0 + 2.2 * env)
    mix = voice * 0.92 + pad * gain

    # gentle limiter
    peak = np.max(np.abs(mix))
    if peak > 0.98:
        mix *= 0.98 / peak
    mix = np.tanh(mix * 1.05) * 0.97

    out = os.path.join(OUT, "mix_raw.wav")
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())

    final = os.path.join(OUT, f"final{SFX}.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", out,
         "-af", "highpass=f=55,acompressor=threshold=-16dB:ratio=3:attack=8:release=220,"
                "loudnorm=I=-16:TP=-1.5:LRA=11",
         "-ar", str(SR), "-ac", "1", final], check=True)
    print("audio:", final, f"{total:.2f}s")
    return final


if __name__ == "__main__":
    T = json.load(open(os.path.join(OUT, f"timing{SFX}.json")))
    build(T["duration"])
