"""Build the web edition: one HTML file + the rendered film.

The page is a player, not a re-implementation: it uses the same pixels as the
video, and adds live subtitles, chapters, a clickable transcript and keyboard
control so the film can be reviewed and published without a video editor.
"""

from __future__ import annotations

import json
import os
import shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out")
WEB = os.path.join(ROOT, "web")

TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>A Signature From Nothing — hash-based signatures</title>
<style>
  :root{
    --bg:#0b0e14; --panel:#111621; --line:#1e2633; --text:#ecebe6; --dim:#8b96a8;
    --blue:#58c4dd; --yellow:#ffd866; --purple:#b181db; --green:#83c167; --red:#fc6255;
    --serif: "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, "Times New Roman", serif;
    --mono: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
  }
  *{box-sizing:border-box}
  html,body{margin:0;background:var(--bg);color:var(--text);font-family:var(--serif)}
  body{min-height:100vh;background:
      radial-gradient(1200px 600px at 50% -10%, #131a26 0%, transparent 60%),
      linear-gradient(180deg,#0b0e14,#0d1118 40%,#0b0e14);}
  header{max-width:1560px;margin:0 auto;padding:38px 34px 18px}
  .kicker{font-family:var(--mono);font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:var(--dim)}
  h1{font-size:clamp(28px,3.4vw,48px);font-weight:500;letter-spacing:-.01em;margin:10px 0 8px}
  .meta{font-family:var(--mono);font-size:12px;color:var(--dim);display:flex;gap:14px;flex-wrap:wrap}
  .meta b{color:var(--text);font-weight:400}
  main{max-width:1560px;margin:0 auto;padding:8px 34px 60px;display:grid;
       grid-template-columns:minmax(0,1fr) 380px;gap:26px;align-items:start}
  .stage{min-width:0}
  .player{position:relative;aspect-ratio:16/9;background:#000;border:1px solid var(--line);
          border-radius:12px;overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,.55)}
  video{width:100%;height:100%;display:block;background:#000}
  .captionband{min-height:76px;display:flex;align-items:center;justify-content:center;
        padding:12px 8px 2px}
  .subs{text-align:center;max-width:1000px;transition:opacity .18s}
  .subs span{display:inline-block;padding:.25em .4em;
        font-size:clamp(14px,1.25vw,19px);line-height:1.4;color:#e9e7e1}
  .subs.hidden{opacity:0}
  .chapname{font-family:var(--mono);font-size:10.5px;letter-spacing:.16em;text-transform:uppercase;
        color:#6f7c90;margin:14px 0 8px;height:14px}
  .chapters{display:flex;gap:3px;margin:0}
  .chapters button{flex:1;height:26px;border:0;background:#1a2230;border-radius:4px;cursor:pointer;
        position:relative;overflow:hidden;padding:0}
  .chapters button:hover{background:#243044}
  .chapters button.on{background:#31405c}
  .chapters button i{position:absolute;left:0;top:0;bottom:0;background:var(--blue);opacity:.55;width:0}
  .chapters button.done i{opacity:.8}
  .chapters button span{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;
        font-family:var(--mono);font-size:10px;color:#aab6c8;letter-spacing:.06em}
  .bar{display:flex;align-items:center;gap:12px;margin-top:10px;font-family:var(--mono);font-size:12px;color:var(--dim)}
  .bar .grow{flex:1}
  button.ctl{background:#151c28;border:1px solid var(--line);color:var(--text);border-radius:7px;
        height:32px;min-width:34px;padding:0 10px;cursor:pointer;font-family:var(--mono);font-size:12px}
  button.ctl:hover{border-color:#31405c;background:#1b2434}
  button.ctl.on{color:var(--yellow);border-color:#3a4560}
  input[type=range]{-webkit-appearance:none;appearance:none;height:4px;border-radius:2px;
        background:#26303f;outline:none;cursor:pointer}
  input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:12px;height:12px;border-radius:50%;
        background:var(--yellow);border:0}
  input[type=range]::-moz-range-thumb{width:12px;height:12px;border-radius:50%;background:var(--yellow);border:0}
  aside{background:var(--panel);border:1px solid var(--line);border-radius:12px;overflow:hidden;
        position:sticky;top:20px;display:flex;flex-direction:column;max-height:calc(100vh - 40px)}
  .thead{display:flex;align-items:center;justify-content:space-between;padding:14px 16px;
        border-bottom:1px solid var(--line);font-family:var(--mono);font-size:11px;
        letter-spacing:.14em;text-transform:uppercase;color:var(--dim)}
  .thead button{background:none;border:1px solid var(--line);color:var(--dim);border-radius:6px;
        padding:5px 9px;font-family:var(--mono);font-size:10px;cursor:pointer}
  .thead button:hover{color:var(--text);border-color:#31405c}
  #lines{overflow:auto;padding:6px 0 14px;flex:1 1 auto;min-height:0}
  .ln{display:grid;grid-template-columns:52px 1fr;gap:10px;padding:9px 16px;cursor:pointer;
        border-left:2px solid transparent}
  .ln:hover{background:#151c28}
  .ln .t{font-family:var(--mono);font-size:10.5px;color:#5f6b7e;padding-top:3px}
  .ln .x{font-size:14.5px;line-height:1.42;color:#c7ccd6}
  .ln.on{background:#151d2b;border-left-color:var(--yellow)}
  .ln.on .x{color:#f2f0ea}
  .ln.on .t{color:var(--yellow)}
  .foot{max-width:1560px;margin:0 auto;padding:0 34px 50px;font-family:var(--mono);
        font-size:11px;color:#5f6b7e;line-height:1.7}
  .foot a{color:#7d8ba0}
  @media (max-width:1120px){
    main{grid-template-columns:1fr}
    aside{position:static;max-height:420px}
    header,main,.foot{padding-left:18px;padding-right:18px}
  }
</style>
</head>
<body>
<header>
  <div class="kicker">hash-based cryptography · from first principles</div>
  <h1>A Signature From Nothing</h1>
  <div class="meta">
    <span><b>__DURATION__</b> runtime</span>
    <span><b>__NCHAPTERS__</b> chapters</span>
    <span><b>__NLINES__</b> narrated lines</span>
    <span>1920×1080 · 30 fps</span>
    <span><a href="zh.html">中文</a></span>
  </div>
</header>
<main>
  <section class="stage">
    <div class="player" id="player">
      <video id="v" src="film.mp4" poster="poster.png" preload="metadata" playsinline></video>
    </div>
    <div class="captionband"><div class="subs" id="subs"><span id="subtxt"></span></div></div>
    <div class="chapname"><span id="chapname"></span></div>
    <div class="chapters" id="chapters"></div>
    <div class="bar">
      <button class="ctl" id="play" aria-label="play">▶</button>
      <span id="clock">0:00 / __DURATION__</span>
      <span class="grow"></span>
      <input id="scrub" type="range" min="0" max="1000" value="0" aria-label="seek" style="width:38%">
      <button class="ctl on" id="cc" aria-label="subtitles">CC</button>
      <button class="ctl" id="rate" aria-label="speed">1×</button>
      <button class="ctl" id="fs" aria-label="fullscreen">⛶</button>
    </div>
  </section>
  <aside>
    <div class="thead"><span>Transcript</span>
      <span><button id="copy">copy</button> <button id="vtt">.vtt</button></span>
    </div>
    <div id="lines"></div>
  </aside>
</main>
<div class="foot">
  Source: FIPS 205 (SLH-DSA), RFC 8391 (XMSS), Lamport 1979, Merkle 1979.
  &nbsp;·&nbsp; <a href="film.mp4" download>download the film</a>
  &nbsp;·&nbsp; space play/pause · ← → ±5 s · C subtitles · F fullscreen · 0–9 chapters
</div>
<script>
const CHAPTERS = __CHAPTERS__;
const LINES = __LINES__;
const DURATION = __DURATION_S__;

const v = document.getElementById('v');
const subs = document.getElementById('subs');
const subtxt = document.getElementById('subtxt');
const playBtn = document.getElementById('play');
const clock = document.getElementById('clock');
const scrub = document.getElementById('scrub');
const ccBtn = document.getElementById('cc');
const rateBtn = document.getElementById('rate');
const fsBtn = document.getElementById('fs');
const linesBox = document.getElementById('lines');
const chaptersBox = document.getElementById('chapters');

const fmt = s => { s = Math.max(0, s|0); return Math.floor(s/60) + ':' + String(s%60).padStart(2,'0'); };
const findLine = t => {
  let lo = 0, hi = LINES.length - 1, k = -1;
  while (lo <= hi) { const m = (lo+hi)>>1; if (LINES[m].s <= t) { k = m; lo = m+1; } else hi = m-1; }
  return k;
};

// chapters ------------------------------------------------------------------
CHAPTERS.forEach((c, i) => {
  const b = document.createElement('button');
  b.title = c.n + '. ' + c.t;
  b.style.flexGrow = c.d;
  b.innerHTML = '<i></i><span>' + (i+1) + '</span>';
  b.onclick = () => { v.currentTime = c.s + 0.01; v.play(); };
  chaptersBox.appendChild(b);
});
const chapBtns = [...chaptersBox.children];

// transcript ----------------------------------------------------------------
LINES.forEach((l, i) => {
  const d = document.createElement('div');
  d.className = 'ln'; d.dataset.i = i;
  d.innerHTML = '<span class="t">' + fmt(l.s) + '</span><span class="x"></span>';
  d.querySelector('.x').textContent = l.x;
  d.onclick = () => { v.currentTime = l.s + 0.02; v.play(); };
  linesBox.appendChild(d);
});
const lineEls = [...linesBox.children];
let userScrollUntil = 0;
linesBox.addEventListener('wheel', () => userScrollUntil = performance.now() + 4000, {passive:true});
linesBox.addEventListener('touchmove', () => userScrollUntil = performance.now() + 4000, {passive:true});

let cur = -2, curChap = -1;
function tick() {
  const t = v.currentTime;
  const i = findLine(t);
  if (i !== cur) {
    cur = i;
    lineEls.forEach((el, j) => el.classList.toggle('on', j === i));
    if (i >= 0 && t < LINES[i].s + LINES[i].d + 0.4) {
      subtxt.textContent = LINES[i].x;
      subs.classList.toggle('hidden', !ccOn || t > LINES[i].s + LINES[i].d + 0.4);
    } else {
      subs.classList.add('hidden');
    }
    if (i >= 0 && performance.now() > userScrollUntil) {
      const el = lineEls[i];
      const box = linesBox.getBoundingClientRect();
      const r = el.getBoundingClientRect();
      linesBox.scrollTop += (r.top - box.top) - (box.height - r.height) / 2;
    }
  }
  // chapter progress
  let ci = 0;
  for (let k=0;k<CHAPTERS.length;k++) if (t >= CHAPTERS[k].s) ci = k;
  if (ci !== curChap) {
    curChap = ci;
    chapBtns.forEach((b,j)=>b.classList.toggle('on', j===ci));
    document.getElementById('chapname').textContent = CHAPTERS[ci].n + ' · ' + CHAPTERS[ci].t;
  }
  chapBtns.forEach((b,j) => {
    const c = CHAPTERS[j];
    const p = Math.min(1, Math.max(0, (t - c.s) / c.d));
    b.querySelector('i').style.width = (p*100) + '%';
    b.classList.toggle('done', p >= 1);
  });
  clock.textContent = fmt(t) + ' / ' + fmt(DURATION);
  scrub.value = (t / DURATION) * 1000;
  requestAnimationFrame(tick);
}

let ccOn = true;
playBtn.onclick = () => v.paused ? v.play() : v.pause();
v.onplay = () => playBtn.textContent = '❚❚';
v.onpause = () => playBtn.textContent = '▶';
v.onclick = () => v.paused ? v.play() : v.pause();
v.ontimeupdate = () => { if (Math.abs(scrub.value/1000*DURATION - v.currentTime) > 1) scrub.value = v.currentTime/DURATION*1000; };
scrub.oninput = () => { v.currentTime = scrub.value/1000 * DURATION; };
ccBtn.onclick = () => { ccOn = !ccOn; ccBtn.classList.toggle('on', ccOn); subs.classList.toggle('hidden', !ccOn); };
const rates = [1, 1.25, 1.5, 0.75];
let ri = 0;
rateBtn.onclick = () => { ri = (ri+1) % rates.length; v.playbackRate = rates[ri]; rateBtn.textContent = rates[ri] + '×'; };
fsBtn.onclick = () => { if (document.fullscreenElement) document.exitFullscreen(); else document.getElementById('player').requestFullscreen(); };

// deep link: index.html?t=176 opens at 2:56
const Q = new URLSearchParams(location.search);
if (Q.has('t')) {
  const go = () => { v.currentTime = Math.max(0, Math.min(DURATION, parseFloat(Q.get('t')) || 0)); };
  v.addEventListener('loadedmetadata', go);
  go();
}

document.addEventListener('keydown', e => {
  if (e.target.tagName === 'INPUT') return;
  if (e.code === 'Space') { e.preventDefault(); v.paused ? v.play() : v.pause(); }
  if (e.code === 'ArrowLeft') v.currentTime = Math.max(0, v.currentTime - 5);
  if (e.code === 'ArrowRight') v.currentTime = Math.min(DURATION, v.currentTime + 5);
  if (e.code === 'KeyJ') v.currentTime = Math.max(0, v.currentTime - 10);
  if (e.code === 'KeyL') v.currentTime = Math.min(DURATION, v.currentTime + 10);
  if (e.code === 'KeyC') ccBtn.click();
  if (e.code === 'KeyF') fsBtn.click();
  if (/^Digit[0-9]$/.test(e.code)) { const k = +e.code.slice(5); if (CHAPTERS[k]) { v.currentTime = CHAPTERS[k].s + 0.01; v.play(); } }
});

document.getElementById('copy').onclick = async () => {
  const txt = LINES.map(l => '[' + fmt(l.s) + '] ' + l.x).join('\n\n');
  try { await navigator.clipboard.writeText(txt); document.getElementById('copy').textContent = 'copied'; }
  catch(e) { document.getElementById('copy').textContent = 'ctrl+c'; }
  setTimeout(()=>document.getElementById('copy').textContent='copy', 1400);
};
document.getElementById('vtt').onclick = () => {
  const pad = n => String(n).padStart(2,'0');
  const t = s => `00:${pad(Math.floor(s/60))}:${pad(Math.floor(s%60))}.${String(Math.floor(s%1*1000)).padStart(3,'0')}`;
  let out = 'WEBVTT\n\n';
  LINES.forEach(l => { out += t(l.s) + ' --> ' + t(l.s + l.d) + '\n' + l.x + '\n\n'; });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([out], {type:'text/vtt'}));
  a.download = 'a-signature-from-nothing.vtt'; a.click();
};

requestAnimationFrame(tick);
</script>
</body>
</html>
"""


def main():
    os.makedirs(WEB, exist_ok=True)
    T = json.load(open(os.path.join(OUT, "timing.json")))
    chapters, lines = [], []
    for a in T["acts"]:
        if a["id"] != "title":
            chapters.append({"n": a["num"], "t": a["title"], "s": round(a["start"], 3),
                             "d": round(a["dur"], 3)})
        for l in a["lines"]:
            lines.append({"s": round(a["start"] + l["start"], 3),
                          "d": round(l["dur"] + 0.35, 3),
                          "x": l["text"]})
    total = T["duration"]
    mm, ss = int(total // 60), int(total % 60)
    html = (TEMPLATE
            .replace("__CHAPTERS__", json.dumps(chapters, ensure_ascii=False))
            .replace("__LINES__", json.dumps(lines, ensure_ascii=False))
            .replace("__DURATION_S__", f"{total:.2f}")
            .replace("__DURATION__", f"{mm}:{ss:02d}")
            .replace("__NLINES__", str(len(lines)))
            .replace("__NCHAPTERS__", str(len(chapters))))
    with open(os.path.join(WEB, "index.html"), "w") as f:
        f.write(html)
    shutil.copyfile(os.path.join(OUT, "hash-based-signatures.mp4"), os.path.join(WEB, "film.mp4"))
    shutil.copyfile(os.path.join(OUT, "poster.png"), os.path.join(WEB, "poster.png"))
    print("web/index.html", len(html) // 1024, "KB")


if __name__ == "__main__":
    main()
