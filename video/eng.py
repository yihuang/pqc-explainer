"""A small immediate-mode animation canvas in the visual language of 3blue1brown.

Everything is drawn in a 1920x1080 logical space and supersampled.  Text is
rendered through cached RGBA sprites so that fades composite correctly; shapes
are drawn opaque (alpha is mixed against the background, which is what every
fade in this film needs).
"""

from __future__ import annotations

import math
import os
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ----------------------------------------------------------------------------
# canvas + palette
# ----------------------------------------------------------------------------
W, H = 1920, 1080
SS = 2                     # supersampling factor
DW, DH = W * SS, H * SS

BG_TOP = (10, 13, 20)
BG_BOT = (16, 21, 31)
BG = (13, 17, 24)

TEXT = (238, 236, 230)
SOFT = (206, 208, 214)
DIM = (146, 156, 172)
FAINT = (86, 96, 112)

BLUE = (88, 196, 221)
GREEN = (131, 193, 103)
RED = (252, 98, 85)
ORANGE = (240, 172, 95)
YELLOW = (255, 216, 102)
PURPLE = (177, 129, 219)
TEAL = (86, 182, 164)
WHITE = (255, 255, 255)

F = "/System/Library/Fonts/Supplemental/"
SERIF = F + "STIXTwoText.ttf"
SERIF_I = F + "STIXTwoText-Italic.ttf"
MATH = F + "STIXTwoMath.otf"
BLACK = F + "Charter.ttc"
MENLO = "/System/Library/Fonts/Menlo.ttc"
CJK = "/System/Library/Fonts/Hiragino Sans GB.ttc"

_cache: dict = {}
_LANG = "en"
_text_tr = None


def set_lang(lang: str, fn=None) -> None:
    global _LANG, _text_tr
    _LANG, _text_tr = lang, fn


def font(path: str, size: int, index: int = 0) -> ImageFont.FreeTypeFont:
    key = (path, size, index)
    f = _cache.get(key)
    if f is None:
        f = ImageFont.truetype(path, size, index=index)
        _cache[key] = f
    return f


# ----------------------------------------------------------------------------
# math helpers
# ----------------------------------------------------------------------------
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def out_cubic(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def in_cubic(t):
    t = clamp(t)
    return t ** 3


def out_back(t, s=1.70158):
    t = clamp(t) - 1
    return 1 + (s + 1) * t ** 3 + s * t ** 2


def lerp(a, b, t):
    return a + (b - a) * t


def ramp(t, t0, t1):
    """0 before t0, 1 after t1, smooth in between."""
    if t1 <= t0:
        return 1.0 if t >= t0 else 0.0
    return smooth((t - t0) / (t1 - t0))


def mix(c1, c2, t):
    t = clamp(t)
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * t)) for i in range(3))


def rgba(c, a):
    """Flatten alpha against the page background."""
    if a >= 0.999:
        return c
    return mix(BG, c, a)


def hsl(h, s=0.62, l=0.62):
    import colorsys
    r, g, b = colorsys.hls_to_rgb(h % 1.0, l, s)
    return (int(r * 255), int(g * 255), int(b * 255))


# ----------------------------------------------------------------------------
# text markup:  **bold**  *italic*  $math$  `mono`  ^{sup}  _{sub}
# ----------------------------------------------------------------------------
def _tokenize(s: str):
    runs = []
    buf = []
    st = {"b": False, "i": False, "m": False, "c": False}

    def flush():
        if buf:
            runs.append(("".join(buf), dict(st), None))
            buf.clear()

    i = 0
    while i < len(s):
        if s.startswith("**", i):
            flush(); st["b"] = not st["b"]; i += 2
        elif s[i] == "*":
            flush(); st["i"] = not st["i"]; i += 1
        elif s[i] == "$":
            flush(); st["m"] = not st["m"]; i += 1
        elif s[i] == "`":
            flush(); st["c"] = not st["c"]; i += 1
        elif s.startswith("^{", i) or s.startswith("_{", i) or (
                s[i] in "^_" and i + 1 < len(s) and s[i + 1] not in " {"):
            flush()
            kind = "sup" if s[i] == "^" else "sub"
            if i + 1 < len(s) and s[i + 1] == "{":
                depth, j = 1, i + 2
                while j < len(s) and depth:
                    if s[j] == "{":
                        depth += 1
                    elif s[j] == "}":
                        depth -= 1
                    j += 1
                runs.append((s[i + 2:j - 1], dict(st), kind))
                i = j
            else:
                runs.append((s[i + 1], dict(st), kind))
                i += 2
        else:
            buf.append(s[i]); i += 1
    flush()
    # merge adjacent runs with the same style
    merged = []
    for text, stx, kind in runs:
        if merged and merged[-1][1] == stx and merged[-1][2] == kind:
            merged[-1] = (merged[-1][0] + text, stx, kind)
        else:
            merged.append((text, stx, kind))
    return merged


@lru_cache(maxsize=4096)
def _missing(path: str, ch: str) -> bool:
    f = font(path, 40)
    m = Image.new("L", (60, 60), 0)
    ImageDraw.Draw(m).text((2, 2), ch, font=f, fill=255)
    t = Image.new("L", (60, 60), 0)
    ImageDraw.Draw(t).text((2, 2), "\ue100", font=f, fill=255)
    return m.tobytes() == t.tobytes()


def _is_cjk(ch: str) -> bool:
    o = ord(ch)
    return (0x3400 <= o <= 0x4DBF or 0x4E00 <= o <= 0x9FFF
            or 0x3000 <= o <= 0x303F or 0xFF00 <= o <= 0xFFEF
            or 0xF900 <= o <= 0xFAFF)


def _face_for(ch: str, st: dict) -> tuple[str, int]:
    if _is_cjk(ch):
        return (CJK, 1 if st["b"] else 0)
    if st["c"]:
        return (MENLO, 0)
    if st["m"]:
        if ch.isalpha() and ch.isascii():
            return (SERIF_I, 0) if not st["b"] else (SERIF_I, 0)
        return (MATH, 0)
    base = SERIF_I if st["i"] else SERIF
    if _missing(base, ch) and ch != " ":
        return (MATH, 0)
    return (base, 0)


def _segments(text: str, st: dict):
    """Split a run into (text, fontpath, index) chunks sharing one face."""
    out = []
    for ch in text:
        fp, ix = _face_for(ch, st)
        if out and out[-1][1] == fp and out[-1][2] == ix:
            out[-1] = (out[-1][0] + ch, fp, ix)
        else:
            out.append((ch, fp, ix))
    return out


class G:
    def __init__(self):
        self.base = _background()
        self.img = self.base.copy()
        self.d = ImageDraw.Draw(self.img)
        self.cx, self.cy, self.z = W / 2, H / 2, 1.0
        self._cam = []

    # -- camera ------------------------------------------------------------
    def cam(self, cx, cy, z):
        self.cx, self.cy, self.z = cx, cy, z
        return self

    def push(self):
        self._cam.append((self.cx, self.cy, self.z))

    def pop(self):
        self.cx, self.cy, self.z = self._cam.pop()

    def px(self, x, y):
        return ((x - self.cx) * self.z * SS + DW / 2,
                (y - self.cy) * self.z * SS + DH / 2)

    def sc(self, v):
        return v * self.z * SS

    # -- primitives --------------------------------------------------------
    def rect(self, x, y, w, h, color, alpha=1.0, radius=0):
        if alpha <= 0.003:
            return
        x0, y0 = self.px(x, y)
        x1, y1 = self.px(x + w, y + h)
        r = self.sc(radius)
        c = rgba(color, alpha)
        if r > 0.5:
            self.d.rounded_rectangle((x0, y0, x1, y1), radius=r, fill=c)
        else:
            self.d.rectangle((x0, y0, x1, y1), fill=c)

    def frame(self, x, y, w, h, color, width=2, alpha=1.0, radius=0):
        if alpha <= 0.003:
            return
        x0, y0 = self.px(x, y)
        x1, y1 = self.px(x + w, y + h)
        r = self.sc(radius)
        c = rgba(color, alpha)
        if r > 0.5:
            self.d.rounded_rectangle((x0, y0, x1, y1), radius=r, outline=c,
                                     width=max(1, int(round(self.sc(width)))))
        else:
            self.d.rectangle((x0, y0, x1, y1), outline=c,
                             width=max(1, int(round(self.sc(width)))))

    def circle(self, cx, cy, r, color, alpha=1.0):
        if alpha <= 0.003:
            return
        x0, y0 = self.px(cx - r, cy - r)
        x1, y1 = self.px(cx + r, cy + r)
        self.d.ellipse((x0, y0, x1, y1), fill=rgba(color, alpha))

    def ring(self, cx, cy, r, color, width=3, alpha=1.0):
        if alpha <= 0.003:
            return
        x0, y0 = self.px(cx - r, cy - r)
        x1, y1 = self.px(cx + r, cy + r)
        self.d.ellipse((x0, y0, x1, y1), outline=rgba(color, alpha),
                       width=max(1, int(round(self.sc(width)))))

    def arc(self, cx, cy, r, start, end, color, width=3, alpha=1.0):
        x0, y0 = self.px(cx - r, cy - r)
        x1, y1 = self.px(cx + r, cy + r)
        self.d.arc((x0, y0, x1, y1), start, end, fill=rgba(color, alpha),
                   width=max(1, int(round(self.sc(width)))))

    def line(self, x1, y1, x2, y2, color, width=2, alpha=1.0,
             dash=None, phase=0.0):
        c = rgba(color, alpha)
        wd = max(1, int(round(self.sc(width))))
        if not dash:
            a = self.px(x1, y1); b = self.px(x2, y2)
            self.d.line([a, b], fill=c, width=wd)
            return
        # dashed, in logical units so the pattern is camera independent
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        if L < 1e-6:
            return
        ux, uy = dx / L, dy / L
        on, off = dash
        s = (phase % (on + off)) - (on + off)
        while s < L:
            a0 = max(0.0, s)
            a1 = min(L, s + on)
            if a1 > a0:
                p0 = self.px(x1 + ux * a0, y1 + uy * a0)
                p1 = self.px(x1 + ux * a1, y1 + uy * a1)
                self.d.line([p0, p1], fill=c, width=wd)
            s += on + off

    def poly(self, pts, color, alpha=1.0, width=2, close=False, fill=False):
        pp = [self.px(x, y) for x, y in pts]
        if fill:
            self.d.polygon(pp, fill=rgba(color, alpha))
        else:
            if close:
                pp.append(pp[0])
            self.d.line(pp, fill=rgba(color, alpha),
                        width=max(1, int(round(self.sc(width)))), joint="curve")

    def arrow(self, x1, y1, x2, y2, color, width=3, head=16, alpha=1.0,
              dash=None, phase=0.0):
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        if L < 1e-3:
            return
        ux, uy = dx / L, dy / L
        hx, hy = x2 - ux * head, y2 - uy * head
        self.line(x1, y1, hx, hy, color, width, alpha, dash, phase)
        nx, ny = -uy, ux
        p1 = (x2, y2)
        p2 = (hx + nx * head * 0.42, hy + ny * head * 0.42)
        p3 = (hx - nx * head * 0.42, hy - ny * head * 0.42)
        self.poly([p1, p2, p3], color, alpha, fill=True)

    def curve(self, pts, color, width=3, alpha=1.0):
        if len(pts) < 2:
            return
        pp = [self.px(x, y) for x, y in pts]
        self.d.line(pp, fill=rgba(color, alpha),
                    width=max(1, int(round(self.sc(width)))), joint="curve")

    def bezier(self, p0, p1, p2, p3, color, width=3, alpha=1.0, n=64):
        pts = []
        for i in range(n + 1):
            t = i / n
            mt = 1 - t
            x = mt ** 3 * p0[0] + 3 * mt ** 2 * t * p1[0] + 3 * mt * t ** 2 * p2[0] + t ** 3 * p3[0]
            y = mt ** 3 * p0[1] + 3 * mt ** 2 * t * p1[1] + 3 * mt * t ** 2 * p2[1] + t ** 3 * p3[1]
            pts.append((x, y))
        self.curve(pts, color, width, alpha)

    # -- glow --------------------------------------------------------------
    def glow(self, cx, cy, r, color, intensity=0.5):
        if intensity <= 0.003 or r <= 0:
            return
        spr = _glow_sprite(color, int(round(r / 6)) * 6)
        a = int(round(clamp(intensity) * 255))
        if a <= 0:
            return
        if a < 255:
            spr = _with_alpha(spr, a)
        x, y = self.px(cx, cy)
        rr = self.sc(r)
        if abs(rr - spr.width / 2) > 2:
            d = max(2, int(round(rr * 2)))
            spr = spr.resize((d, d), Image.BILINEAR)
        self.img.alpha_composite(spr, (int(x - spr.width / 2), int(y - spr.height / 2)))

    # -- text --------------------------------------------------------------
    def text(self, x, y, s, size=34, color=TEXT, alpha=1.0, align="left",
             tracking=0.0, line=1.0):
        if alpha <= 0.004 or not s:
            return 0
        if _text_tr is not None:
            s = _text_tr(s)
        dev_size = max(6, int(round(size * self.z * SS / 2)) * 2)
        spr, wl = _text_sprite(s, dev_size, color)
        w = wl / (self.z * SS)
        xd, yd = self.px(x, y)
        if align == "center":
            xd -= spr.width / 2
        elif align == "right":
            xd -= spr.width
        if alpha < 1:
            spr = _with_alpha(spr, int(round(alpha * 255)))
        self.img.alpha_composite(spr, (int(round(xd)), int(round(yd - _asc(s, dev_size) * 1.0))))
        return w

    def mtext(self, x, y, s, size=40, color=TEXT, alpha=1.0, align="center"):
        return self.text(x, y, s, size, color, alpha, align)

    # -- convenience -------------------------------------------------------
    def card(self, x, y, w, h, fill=BG, border=FAINT, alpha=1.0, radius=12,
             bw=2):
        if alpha < 1:
            fill = mix(BG, fill, alpha)
            border = mix(BG, border, alpha)
        self.rect(x, y, w, h, fill, 1.0, radius)
        self.frame(x, y, w, h, border, bw, 1.0, radius)

    def save(self, path):
        self.img.convert("RGB").resize((W, H), Image.LANCZOS).save(path)


# ----------------------------------------------------------------------------
# text sprites
# ----------------------------------------------------------------------------
def _asc(s, size):
    # baseline offset used by .text(); computed from the first face
    return _sprite_meta(s, size)[1]


def _sprite_meta(s, size):
    key = ("asc", s, size)
    v = _cache.get(key)
    if v is None:
        runs = _tokenize(s)
        asc = font(SERIF, size).getmetrics()[0]
        for text, st, kind in runs:
            for ch, fp, ix in _segments(text, st):
                a = font(fp, size if kind is None else max(6, int(size * 0.6))).getmetrics()[0]
                asc = max(asc, a)
        v = (size, int(asc * 1.12) + 4)
        _cache[key] = v
    return v


def _text_sprite(s, size, color):
    key = ("t", s, size, color)
    spr = _cache.get(key)
    if spr is not None:
        return spr, spr.width - 8
    runs = _tokenize(s)
    asc = _sprite_meta(s, size)[1]
    pad = 4
    # measure
    total = 0.0
    for text, st, kind in runs:
        fsz = size if kind is None else max(6, int(size * 0.60))
        for seg, fp, ix in _segments(text, st):
            total += font(fp, fsz, ix).getlength(seg)
    width = int(math.ceil(total)) + 2 * pad
    height = int(asc + size * 0.55) + 2 * pad
    img = Image.new("RGBA", (max(width, 2), max(height, 2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = pad
    for text, st, kind in runs:
        fsz = size if kind is None else max(6, int(size * 0.60))
        shift = 0
        if kind == "sup":
            shift = int(size * 0.40)
        elif kind == "sub":
            shift = -int(size * 0.16)
        for seg, fp, ix in _segments(text, st):
            f = font(fp, fsz, ix)
            sw = 1 if (st["b"] and fp != MENLO) else 0
            d.text((x, pad + asc - shift), seg, font=f, fill=color + (255,),
                   anchor="ls", stroke_width=sw, stroke_fill=color + (255,))
            x += f.getlength(seg)
    _cache[key] = img
    return img, width - 8


def _with_alpha(spr, a):
    key = ("a", id(spr), a)
    v = _cache.get(key)
    if v is None:
        r, g, b, al = spr.split()
        al = al.point(lambda p: (p * a) // 255)
        v = Image.merge("RGBA", (r, g, b, al))
        if len(_cache) > 6000:
            _cache.clear()
        _cache[key] = v
    return v


def _glow_sprite(color, r):
    r = max(12, min(400, r))
    key = ("g", color, r)
    spr = _cache.get(key)
    if spr is not None:
        return spr
    n = r * 2
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    d = np.sqrt((x - r + 0.5) ** 2 + (y - r + 0.5) ** 2) / r
    f = np.clip(1 - d, 0, 1) ** 2.6
    a = (f * 255).astype(np.uint8)
    arr = np.zeros((n, n, 4), np.uint8)
    arr[..., 0] = color[0]
    arr[..., 1] = color[1]
    arr[..., 2] = color[2]
    arr[..., 3] = a
    spr = Image.fromarray(arr, "RGBA")
    if len(_cache) > 6000:
        _cache.clear()
    _cache[key] = spr
    return spr


# ----------------------------------------------------------------------------
# background
# ----------------------------------------------------------------------------
def _background():
    key = "bg"
    if key in _cache:
        return _cache[key]
    w, h = 480, 270
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    base = np.zeros((h, w, 3), np.float32)
    for i in range(3):
        base[..., i] = BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * (yy ** 0.9)
    xx = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    # vignette
    dx = (xx - 0.5) * 1.9
    dy = (yy - 0.5) * 1.55
    v = np.clip(1.12 - 0.55 * (dx ** 2 + dy ** 2), 0.35, 1.0)
    base *= v[..., None]
    # a whisper of blue light from above
    gl = np.exp(-(((xx - 0.52) * 2.1) ** 2 + ((yy + 0.12) * 1.5) ** 2)) * 10
    base[..., 2] += gl
    base[..., 1] += gl * 0.45
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).resize((DW, DH), Image.BICUBIC)
    _cache[key] = im.convert("RGBA")
    return _cache[key]
