"""Reusable visual components shared by the acts."""

from __future__ import annotations

import math

from eng import (G, TEXT, SOFT, DIM, FAINT, BLUE, GREEN, RED, ORANGE, YELLOW,
                 PURPLE, TEAL, BG, WHITE, clamp, smooth, ramp, out_cubic,
                 out_back, mix, rgba)


# ----------------------------------------------------------------------------
# typography
# ----------------------------------------------------------------------------
def label(g, x, y, s, color=DIM, size=19, alpha=1.0, align="left"):
    g.text(x, y, s.upper(), size, color, alpha, align)


def caption(g, x, y, s, color=SOFT, size=32, alpha=1.0, align="left"):
    g.text(x, y, s, size, color, alpha, align)


def headline(g, x, y, s, color=TEXT, size=56, alpha=1.0, align="left"):
    g.text(x, y, s, size, color, alpha, align)


def center_text(g, cx, cy, s, size, color, alpha=1.0):
    # baseline-centred on cy
    g.text(cx, cy + size * 0.34, s, size, color, alpha, "center")


# ----------------------------------------------------------------------------
# small icons
# ----------------------------------------------------------------------------
def check(g, cx, cy, s, color=GREEN, alpha=1.0, w=8):
    g.poly([(cx - s * 0.45, cy), (cx - s * 0.12, cy + s * 0.34),
            (cx + s * 0.48, cy - s * 0.36)], color, alpha, w)


def cross(g, cx, cy, s, color=RED, alpha=1.0, w=8):
    g.line(cx - s * 0.4, cy - s * 0.4, cx + s * 0.4, cy + s * 0.4, color, w, alpha)
    g.line(cx - s * 0.4, cy + s * 0.4, cx + s * 0.4, cy - s * 0.4, color, w, alpha)


def hashbox(g, cx, cy, s, alpha=1.0, color=BLUE, label_="h", glow=0.0):
    if glow > 0:
        g.glow(cx, cy, s * 1.1, color, glow * alpha)
    g.rect(cx - s / 2, cy - s / 2, s, s, mix(BG, color, 0.16), alpha, s * 0.16)
    g.frame(cx - s / 2, cy - s / 2, s, s, color, 2.5, alpha, s * 0.16)
    g.text(cx, cy + s * 0.17, label_, s * 0.46, color, alpha, "center")


def chip(g, x, y, w, h, s, color=BLUE, alpha=1.0, size=26, fill=0.14, r=9):
    g.rect(x, y, w, h, mix(BG, color, fill), alpha, r)
    g.frame(x, y, w, h, color, 1.6, alpha * 0.75, r)
    g.text(x + w / 2, y + h / 2 + size * 0.33, s, size, color, alpha, "center")


def bracket(g, x0, x1, y, drop, color=DIM, alpha=1.0, w=2):
    g.line(x0, y, x0, y + drop, color, w, alpha)
    g.line(x1, y, x1, y + drop, color, w, alpha)
    g.line(x0, y, x1, y, color, w, alpha)


def lock(g, cx, cy, w, color=ORANGE, alpha=1.0, open_=False):
    body_w, body_h = w, w * 0.78
    y0 = cy - body_h * 0.15
    g.rect(cx - body_w / 2, y0, body_w, body_h, mix(BG, color, 0.22), alpha, w * 0.12)
    g.frame(cx - body_w / 2, y0, body_w, body_h, color, max(1.5, w * 0.07), alpha, w * 0.12)
    r = w * 0.28
    top = y0
    if open_:
        g.arc(cx + w * 0.10, top - r * 0.15, r, 200, 360, color, max(2, w * 0.09), alpha)
    else:
        g.arc(cx, top, r, 180, 360, color, max(2, w * 0.09), alpha)
    # keyhole
    g.circle(cx, y0 + body_h * 0.42, w * 0.07, color, alpha)
    g.line(cx, y0 + body_h * 0.42, cx, y0 + body_h * 0.68, color, max(1.5, w * 0.05), alpha)


def keyicon(g, cx, cy, w, color=ORANGE, alpha=1.0):
    r = w * 0.18
    g.ring(cx - w * 0.32, cy, r, color, max(2, w * 0.07), alpha)
    g.line(cx - w * 0.32 + r, cy, cx + w * 0.42, cy, color, max(2, w * 0.06), alpha)
    g.line(cx + w * 0.28, cy, cx + w * 0.28, cy + w * 0.14, color, max(2, w * 0.06), alpha)
    g.line(cx + w * 0.42, cy, cx + w * 0.42, cy + w * 0.18, color, max(2, w * 0.06), alpha)


def envelope(g, cx, cy, w, h, flap=0.0, color=BLUE, alpha=1.0, secret=None,
             secret_alpha=0.0):
    x0, y0 = cx - w / 2, cy - h / 2
    x1, y1 = cx + w / 2, cy + h / 2
    g.rect(x0, y0, w, h, mix(BG, color, 0.08), alpha, 14)
    g.frame(x0, y0, w, h, color, 2.0, alpha * 0.9, 14)
    closed_tip = y0 + h * 0.52
    tipy = closed_tip * (1 - flap) + (y0 - h * 0.34) * flap
    g.poly([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1), (cx, tipy)],
           mix(BG, color, 0.20), alpha, 2, close=True, fill=True)
    g.line(x0 + 1, y0 + 1, cx, tipy, color, 2.0, alpha * 0.85)
    g.line(x1 - 1, y0 + 1, cx, tipy, color, 2.0, alpha * 0.85)
    g.circle(cx, tipy, w * 0.072, mix(BG, color, 0.32), alpha)
    g.ring(cx, tipy, w * 0.072, color, 2, alpha)
    g.text(cx, tipy + w * 0.026, "h", w * 0.088, color, alpha, "center")
    if secret is not None and secret_alpha > 0.01:
        sw = w * 0.44
        g.rect(cx - sw / 2, y0 - h * 0.34, sw, h * 0.30,
               mix(BG, ORANGE, 0.18), secret_alpha, 8)
        g.frame(cx - sw / 2, y0 - h * 0.34, sw, h * 0.30, ORANGE, 2, secret_alpha, 8)
        g.text(cx, y0 - h * 0.13, secret, h * 0.17, ORANGE, secret_alpha, "center")


def doc(g, cx, cy, w, h, alpha=1.0, ink=TEXT):
    g.rect(cx - w / 2, cy - h / 2, w, h, mix(BG, TEXT, 0.05), alpha, 8)
    g.frame(cx - w / 2, cy - h / 2, w, h, mix(BG, DIM, 0.6), 2, alpha, 8)


def arrow_head(g, x, y, angle, size, color, alpha=1.0):
    a = math.radians(angle)
    p1 = (x, y)
    p2 = (x - size * math.cos(a - 0.5), y - size * math.sin(a - 0.5))
    p3 = (x - size * math.cos(a + 0.5), y - size * math.sin(a + 0.5))
    g.poly([p1, p2, p3], color, alpha, fill=True)


def bez(p0, p1, p2, p3, n=80):
    pts = []
    for i in range(n + 1):
        t = i / n
        m = 1 - t
        pts.append((m ** 3 * p0[0] + 3 * m ** 2 * t * p1[0] + 3 * m * t ** 2 * p2[0] + t ** 3 * p3[0],
                    m ** 3 * p0[1] + 3 * m ** 2 * t * p1[1] + 3 * m * t ** 2 * p2[1] + t ** 3 * p3[1]))
    return pts


def strike(g, x0, y0, x1, y1, progress, color=RED, w=4, alpha=1.0):
    if progress <= 0:
        return
    x1 = x0 + (x1 - x0) * clamp(progress)
    y1 = y0 + (y1 - y0) * clamp(progress)
    g.line(x0, y0, x1, y1, color, w, alpha)


def dots_field(g, x, y, w, h, cols, rows, color=FAINT, alpha=0.5, r=1.6):
    for i in range(cols):
        for j in range(rows):
            g.circle(x + i * w / (cols - 1), y + j * h / (rows - 1), r, color, alpha)


def hexblock(g, cx, cy, w, h, color, alpha=1.0, glyphs=8):
    """A small byte-string card."""
    g.rect(cx - w / 2, cy - h / 2, w, h, mix(BG, color, 0.12), alpha, 6)
    g.frame(cx - w / 2, cy - h / 2, w, h, color, 1.5, alpha * 0.7, 6)
    g.text(cx, cy + h * 0.28, "·" * glyphs, h * 0.55, color, alpha * 0.7, "center")
