# A Signature From Nothing

An English, 3blue1brown-style film about **hash-based signatures** — built from a
hash function alone, following one construction from Lamport (1979) to
SLH-DSA (FIPS 205, 2024).

- `out/hash-based-signatures.mp4` — 1920×1080, 30 fps, 12:37, H.264 + AAC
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
| IX | FORS | the bottom of the hypertree needs a message but a WOTS key signs 16 B once; a stateless scheme can pick the same leaf twice, so signing H(M) would make WOTS sign two values; it signs another public key F instead (seed+address, not the message); FORS signs the message — Lamport's pair per bit becomes a tree per chunk; digest's first 168 bits → 14 chunks, rest → leaf index; 12 choices → leaf + 12 siblings; 14 roots → F; few-time with (q/4096)^14 |
| X | The Signature | 7 rungs of WOTS + 9 nodes = 704 B each; verify upward; 7 856 B |
| XI | The Bill | 7 856 vs 64 B, hash-only assumption, Grover 2²⁵⁶ → 2¹²⁸ |
| XII | Close | secret → chain → tree → stack; signature = a path from message to public root |

## Rebuild

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
python3 tts.py       # narration: synthesize only what is missing → out/timing.json + voice.wav
python3 audio.py     # ambient pad, ducking, mix, loudness master → out/final.wav
python3 film.py render --workers 10
ffmpeg -i out/silent.mp4 -i out/final.wav -c:v copy -c:a aac -b:a 192k \
       -shortest -movflags +faststart out/hash-based-signatures.mp4
python3 make_web.py  # build web/index.html + copy film.mp4 + poster
```

Only the step whose input changed needs re-running: `acts.py`/`eng.py` edits need
`film.py render` alone (the timeline is unchanged, so the audio is still valid);
`narration.py` edits need `tts.py` → `audio.py` → render.

## Narration cache

DeepSeek TTS is a paid API, so clips are cached by **content**, not by position:
`cache/tts/<engine>/<hash>.<ext>`, where the hash covers engine, voice, rate and
the line's exact text. Editing one line re-synthesizes one line; inserting,
reordering or reverting lines costs nothing; a clip can never be paired with the
wrong sentence. `cache/tts/manifest.json` maps each hash to its text, duration
and provenance (`migrated <rev> idx=NNN` or `synth`), and is meant to be committed
together with the clips so a fresh clone never pays for audio it already has.

```bash
python3 tts.py --dry-run          # cache hits / misses and character count; spends nothing
python3 tts.py --offline          # refuse to call the API; non-zero exit if a clip is missing
python3 tts.py --redo fors        # re-synthesize the acts you name
python3 tts.py --force            # re-synthesize everything
python3 tts.py --gc               # list (and with --dry-run, only list) unused clips
```

`TTS_ENGINE=deepseek` (default, `stella`, paid, needs `DEEPSEEK_API_KEY`) and
`TTS_ENGINE=say` (macOS `say`, `Daniel`, free) have separate caches keyed by
engine, so the free engine can iterate on wording and layout without touching the
paid one. Durations differ between engines, so the timeline shifts: use `say` for
pacing and stills, deepseek for the master.

`migrate_cache.py` was the one-time import that carried the old index-named clips
(`out/tts*/NNN_act.ext`) into the content-addressed cache; it stays as a record of
how each clip's text was recovered, and is safe to re-run (it skips what is
already there). Those legacy directories have been deleted.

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
- Narration is synthesized per line and cached by content (see above). If a human
  voice track is supplied, replace `out/voice.wav` and re-run `audio.py` and the
  render.
