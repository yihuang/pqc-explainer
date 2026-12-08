# A Signature From Nothing

An English, 3blue1brown-style film about **hash-based signatures** — built from a
hash function alone, following one construction from Lamport (1979) to
SLH-DSA (FIPS 205, 2024).

- `out/hash-based-signatures.mp4` — 1920×1080, 30 fps, 11:40, H.264 + AAC
- `out/script.md` — narration with timestamps
- `out/poster.png` — 120 s frame
- `web/index.html` — **web edition**: same film, live subtitles, chapters,
  clickable transcript, keyboard control; no server needed (open the folder)

## Structure

| # | Act | What it establishes |
|---|---|---|
| I | The Construction | scope: Lamport → WOTS⁺ → Merkle/XMSS → SLH-DSA, each step forced by the previous failure |
| II | The Commitment | `h(s)` as a binding, hiding seal |
| III | One Bit | two secrets, two hashes, reveal one; forgery = preimage |
| IV | Lamport | 512 secrets, 16 KB key, 8 KB signature; sign twice → 8-bit toy → all secrets out |
| V | Chains | **the iteration is animated**: empty slots → `h` applied 15 times, one value at a time → 64 chains, 2 144 B; forward leak; checksum 960; `0x130 → 0x12F` borrow proof |
| VI | Trees | Merkle root = 32 B public key; auth path 3×32 B; h = 10 → 1 024 signatures, 2.5 KB |
| VII | State | index reuse after clone/restore → one-time key signs twice |
| VIII | Hypertree | PRF(seed, address); why one 2⁶³ tree is impossible; 512-leaf trees; each layer certifies the root below |
| IX | FORS | why not sign a bare 16-byte digest (WOTS-forward grinding, ≈2³²); one tree per chunk commits to 4096 leaves; digest → 168 bits → 14 × 12-bit chunks; 12 bits = 12 left/right choices to one leaf; leaf + 12 siblings; 14 roots → F; few-time |
| X | The Signature | 7 rungs of WOTS + 9 nodes = 704 B each; verify upward; 7 856 B |
| XI | The Bill | 7 856 vs 64 B, hash-only assumption, Grover 2²⁵⁶ → 2¹²⁸ |
| XII | Close | secret → chain → tree → stack; signature = a path from message to public root |

## Rebuild

```bash
python3 tts.py       # synthesize narration, build out/timing.json + voice.wav
python3 audio.py     # ambient pad, ducking, mix, loudness master → out/final.wav
python3 film.py render --workers 10
ffmpeg -i out/silent.mp4 -i out/final.wav -c:v copy -c:a aac -b:a 192k \
       -shortest -movflags +faststart out/hash-based-signatures.mp4
python3 make_web.py  # build web/index.html + copy film.mp4 + poster
```

The web edition is a player around the rendered film (so the pixels are
identical); subtitles, chapters and transcript are generated from the same
`out/timing.json`. Deep link to any second: `web/index.html?t=176`.

`film.py still <seconds> <path.png>` renders any frame for inspection.

## Notes

- The animation engine (`eng.py`) is a small immediate-mode canvas: 2× supersampled,
  cached text sprites with STIX Two Text / STIX Two Math, camera, glow, and per-line
  timing driven by the narration audio.
- All numbers on screen are the FIPS 205 / RFC 8391 values: 7 856 B for
  SLH-DSA-128s = 16 × (1 + 14·13 + 7·(35 + 9)).
- Narration is system TTS (Daniel). If a human voice track is supplied, replace
  `out/voice.wav` and re-run `audio.py` and the render.
