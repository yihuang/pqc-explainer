"""The film, act by act.  Each function draws one frame of one act.

Times are local to the act; the L() helper returns the start of narration
line i (optionally a fraction into it), so motion is tied to the voice.
"""

from __future__ import annotations

import hashlib
import math
import random

from eng import (W, H, TEXT, SOFT, DIM, FAINT, BLUE, GREEN, RED, ORANGE, YELLOW,
                 PURPLE, TEAL, BG, WHITE, clamp, smooth, ramp, out_cubic,
                 out_back, mix, rgba, font, MATH, SERIF, SERIF_I, MENLO)
import stage as S


# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------
def ec_curve(cx=1050, cy=560, s=140):
    return [(-1.92 + 3.92 * i / 260, 0) for i in range(261)]


def _ec_y(x):
    return math.sqrt(max(0.0, x ** 3 - 3 * x + 3))


def mute(c, k=0.55):
    return tuple(int(v * k) for v in c)


def digest_hex(s: bytes):
    return hashlib.sha256(s).hexdigest()


def hashchain(start=b"seed", n=16):
    v = start
    out = []
    for _ in range(n):
        out.append(v)
        v = hashlib.sha256(v).digest()
    return out


def value_label(b: bytes):
    return b.hex()[:2]


# ============================================================================
# TITLE
# ============================================================================
def act_title(g, t, L):
    # faint field, so the card is not empty
    for i in range(28):
        for j in range(12):
            a = 0.05 * ramp(t, 0.0, 1.2)
            g.circle(180 + i * 58, 180 + j * 64, 1.4, DIM, a)
    a = 1 - ramp(t, 0.0, 0.9)
    if a > 0:
        g.glow(960, 470, 160, BLUE, 0.25 * a)
        S.hashbox(g, 960, 470, 84 - 18 * ramp(t, 0, .9), 1.0, BLUE, "h", 0)
    fi = ramp(t, 0.35, 1.5)
    g.text(960, 470, "A Signature From Nothing", 100, TEXT, fi, "center")
    g.line(770, 548, 1150, 548, YELLOW, 2.4, fi * 0.9)
    g.text(960, 618, "hash-based cryptography, from first principles", 36,
           mix(TEXT, DIM, 0.35), ramp(t, 0.9, 1.8), "center")


# ============================================================================
# I — THE CONSTRUCTION
# ============================================================================
def act_intro(g, t, L):
    end = L.end()
    a_h = ramp(t, 0.0, 0.9) * (1 - ramp(t, L(1) - 0.7, L(1) - 0.1))
    if a_h > 0.01:
        g.glow(960, 390, 220, BLUE, 0.22 * a_h)
        S.hashbox(g, 960, 390, 150, a_h, BLUE, "h", 0.08)
        g.text(960, 570, "hash-based signatures", 46, TEXT, ramp(t, 2.0, 3.0) * a_h, "center")
        g.text(960, 640, "a signature built from one function", 26, DIM,
               ramp(t, 3.2, 4.2) * a_h, "center")

    g.text(960, 330, "one construction, four stages", 28, DIM,
           ramp(t, L(1) + 0.2, L(1) + 1.0), "center")
    nodes = [("Lamport", "1979", 300), ("WOTS$^+$", "1979", 700),
             ("Merkle / XMSS", "1979", 1100), ("SLH-DSA", "2024", 1500)]
    fails = ["too big", "still one-time", "state"]
    for i, (nm, yr, x) in enumerate(nodes):
        st = ramp(t, L(1) + 0.3 + i * 0.75, L(1) + 0.9 + i * 0.75)
        if st <= 0.01:
            continue
        is_last = i == len(nodes) - 1
        col = YELLOW if is_last else BLUE
        g.glow(x, 540, 170, col, 0.10 * st if is_last else 0)
        g.rect(x - 140, 500, 280, 80, mix(BG, col, 0.10), st, 10)
        g.frame(x - 140, 500, 280, 80, col, 1.8, st, 10)
        g.text(x, 554, nm, 32, col, st, "center")
        g.text(x, 640, yr, 20, DIM, st, "center")
    # arrows + the reason each step exists
    for i in range(3):
        st = ramp(t, L(2) + 0.1 + i * 0.5, L(2) + 0.5 + i * 0.5)
        xa, xb = nodes[i][2] + 145, nodes[i + 1][2] - 145
        g.arrow(xa, 540, xb - 6, 540, RED, 2.2, 12, st * 0.9, dash=(9, 6), phase=-t * 40)
        g.text((xa + xb) / 2, 596, fails[i], 20, RED, st * 0.95, "center")
    g.text(960, 740, "each step adds a requirement, and a new shape of commitment", 26, DIM,
           ramp(t, L(2) + 1.4, L(2) + 2.2), "center")


# ============================================================================
# II — THE COMMITMENT
# ============================================================================
def act_commit(g, t, L):
    end = L.end()
    a = ramp(t, 0.0, 0.8)
    # envelope
    S.envelope(g, 720, 520, 470, 260, flap=0.0, color=BLUE, alpha=a)
    # secret
    a_s = ramp(t, L(0) + 0.2, L(0) + 1.0) * (1 - ramp(t, L(1) + 4.2, L(1) + 5.0))
    if a_s > 0.01:
        g.rect(250, 470, 210, 100, mix(BG, ORANGE, 0.15), a_s, 10)
        g.frame(250, 470, 210, 100, ORANGE, 2, a_s, 10)
        g.text(355, 542, "s", 40, ORANGE, a_s, "center")
        g.text(355, 442, "a secret", 22, ORANGE, a_s, "center")
        g.arrow(475, 520, 560, 520, ORANGE, 2, 12, a_s * 0.8,
                dash=(10, 7), phase=-t * 50)
    # the published hash
    a_h = ramp(t, L(0) + 1.6, L(0) + 2.4)
    if a_h > 0.01:
        g.rect(1080, 250, 520, 74, mix(BG, BLUE, 0.13), a_h, 9)
        g.frame(1080, 250, 520, 74, BLUE, 1.8, a_h, 9)
        g.text(1340, 300, "h(s) = 3c1a … 9e", 30, BLUE, a_h, "center")
        g.text(1340, 210, "published today", 22, DIM, a_h, "center")
    # open / verify
    a_o = ramp(t, L(1) + 0.3, L(1) + 1.1) * (1 - ramp(t, L(2) - 0.2, L(2) + 0.4))
    if a_o > 0.01:
        g.rect(720 - 110, 520 - 40, 220, 80, mix(BG, ORANGE, 0.2), a_o, 8)
        g.frame(720 - 110, 520 - 40, 220, 80, ORANGE, 2, a_o, 8)
        g.text(720, 546, "s", 34, ORANGE, a_o, "center")
        g.text(960, 720, "the hash matches", 24, GREEN, a_o, "center")
        S.check(g, 960, 470, 26, GREEN, a_o, 5)
    # lock
    a_l = ramp(t, L(2), L(2) + 0.6) * (1 - ramp(t, L(3), L(3) + 0.5))
    if a_l > 0.01:
        g.circle(720, 505, 46, mix(BG, BLUE, 0.18), a_l)
        S.lock(g, 720, 500, 44, ORANGE, a_l)
        g.text(960, 720, "bound to it, but it stays hidden", 28, ORANGE, a_l, "center")

    # a public key commits to every secret at once
    a_set = ramp(t, L(3) - 0.2, L(3) + 0.5) * (1 - ramp(t, L(4) - 0.4, L(4) + 0.2))
    if a_set > 0.01:
        for i in range(8):
            x = 1010 + i * 72
            g.rect(x, 600, 62, 46, mix(BG, DIM, 0.08), a_set, 5)
            g.frame(x, 600, 62, 46, FAINT, 1.0, a_set * 0.6, 5)
            g.text(x + 31, 630, "s$_%d$" % i, 13, DIM, a_set, "center")
        g.line(990, 570, 1600, 570, FAINT, 1.2, a_set * 0.5)
        g.text(1300, 545, "one public key", 20, BLUE, a_set, "center")
        g.text(960, 700, "a public key commits to every secret at once", 24, SOFT, a_set, "center")

    # a signature opens only a few
    a_sr = ramp(t, L(4) - 0.2, L(4) + 0.5) * (1 - ramp(t, L(5) - 0.4, L(5) + 0.2))
    if a_sr > 0.01:
        for i in range(4):
            x = 660 + i * 150
            on = i == 2
            g.rect(x, 720, 120, 56, mix(BG, YELLOW if on else DIM, 0.14 if on else 0.06), a_sr, 8)
            g.frame(x, 720, 120, 56, YELLOW if on else FAINT, 1.4, a_sr * (1 if on else 0.5), 8)
            g.text(x + 60, 756, "revealed" if on else "sealed", 17, YELLOW if on else DIM, a_sr, "center")
        g.text(960, 830, "commit to the set  ·  reveal a few", 24, SOFT, a_sr, "center")

    a_d1 = ramp(t, L(5) + 0.2, L(5) + 1.0) * (1 - ramp(t, L(7) + 1.0, L(7) + 1.8))
    if a_d1 > 0.01:
        S.chip(g, 1080, 380, 540, 70, "only you could have signed", ORANGE, a_d1, 25)
    a_d2 = ramp(t, L(6) + 0.2, L(6) + 1.0) * (1 - ramp(t, L(7) + 1.0, L(7) + 1.8))
    if a_d2 > 0.01:
        S.chip(g, 1080, 470, 540, 70, "it opens to one message", PURPLE, a_d2, 25)
        g.text(960, 800, "a signature is a commitment", 30, SOFT, a_d2 * 0.9, "center")

    # hand off
    a_e = ramp(t, L(7), L(7) + 0.8)
    if a_e > 0.01:
        g.text(960, 850, "the rest of this film: meet those two demands with hashes", 26,
               DIM, a_e * 0.9, "center")


def act_onebit(g, t, L):
    end = L.end()
    XL, XR = 700, 1220
    y_msg, y_sec, y_h, y_pub = 195, 440, 570, 690

    # ---------------- 0. the bit ------------------------------------------
    a0 = ramp(t, 0.0, 0.7)
    g.rect(880, y_msg - 60, 160, 118, mix(BG, YELLOW, 0.10), a0, 12)
    g.frame(880, y_msg - 60, 160, 118, YELLOW, 2, a0, 12)
    g.text(960, y_msg + 30, "?", 60, YELLOW, a0 * (1 - ramp(t, 4.0, 4.6)), "center")
    g.text(960, y_msg + 30, "1", 60, YELLOW, a0 * ramp(t, 4.0, 4.6), "center")
    S.label(g, 960, y_msg - 92, "the message", DIM, 18, a0, "center")

    # ---------------- 1. two secrets, two hashes ---------------------------
    for i, x in enumerate((XL, XR)):
        st = ramp(t, L(1) + i * 0.45, L(1) + 0.85 + i * 0.45)
        g.rect(x - 132, y_sec - 50, 264, 100, mix(BG, ORANGE, 0.15), st, 12)
        g.frame(x - 132, y_sec - 50, 264, 100, ORANGE, 2, st, 12)
        g.text(x, y_sec + 16, "$s_%d$" % i, 42, ORANGE, st, "center")
        g.text(x, y_sec - 88, "secret for bit %d" % i, 21, ORANGE, st, "center")

    a_hb = ramp(t, L(1) + 1.1, L(1) + 1.7)
    for x in (XL, XR):
        g.arrow(x, y_sec + 56, x, y_h - 56, BLUE, 2, 12, a_hb * 0.8,
                dash=(10, 7), phase=-t * 40)
        S.hashbox(g, x, y_h, 98, a_hb, BLUE, "h", 0.05 * a_hb)

    a2 = ramp(t, L(2) - 0.2, L(2) + 0.6)
    for i, x in enumerate((XL, XR)):
        st = ramp(t, L(2) + i * 0.35, L(2) + 0.75 + i * 0.35) * a2
        g.rect(x - 150, y_pub - 42, 300, 84, mix(BG, BLUE, 0.12), st, 8)
        g.frame(x - 150, y_pub - 42, 300, 84, BLUE, 1.8, st, 8)
        g.text(x, y_pub + 13, "$h(s_%d)$ = %s" % (i, ["4a7f…", "b31c…"][i]), 29,
               BLUE, st, "center")
        S.lock(g, x - 182, y_pub, 38, BLUE, st * 0.95)

    a_br = ramp(t, L(2) + 1.2, L(2) + 1.8)
    S.bracket(g, 520, 1400, y_pub + 76, 26, DIM, a_br, 2)
    g.text(960, y_pub + 150, "public key", 24, DIM, a_br, "center")
    g.text(960, y_sec - 128, "private key", 24, DIM, a_br * 0.85, "center")

    # ---------------- 3. sign a one ---------------------------------------
    a3 = ramp(t, L(3) - 0.1, L(3) + 0.5) * (1 - ramp(t, L(4) - 0.6, L(4) + 0.2))
    if a3 > 0.01:
        g.frame(XR - 172, y_sec - 62, 344, 252, YELLOW, 2.2, a3 * 0.85, 14)
        g.line(1040, y_msg + 62, XR - 140, y_sec - 62, YELLOW, 2.2, a3 * 0.9,
               dash=(9, 7), phase=-t * 50)
        S.cross(g, XL, y_sec, 24, RED, a3 * 0.5, 5)
        g.glow(XR, y_sec, 130, YELLOW, 0.10 * a3)

    # ---------------- 4. verify -------------------------------------------
    a4 = ramp(t, L(4) - 0.2, L(4) + 0.6)
    if a4 > 0.01:
        g.rect(470, 856, 980, 152, mix(BG, TEXT, 0.03), a4, 14)
        g.frame(470, 856, 980, 152, FAINT, 1.4, a4, 14)
        S.label(g, 500, 890, "verifier", DIM, 16, a4)
        g.rect(500, 920, 150, 60, mix(BG, ORANGE, 0.16), a4, 8)
        g.frame(500, 920, 150, 60, ORANGE, 2, a4, 8)
        g.text(575, 962, "$s_1$", 30, ORANGE, a4, "center")
        g.arrow(668, 950, 726, 950, BLUE, 2, 10, a4)
        S.hashbox(g, 776, 950, 58, a4, BLUE, "h", 0.05)
        a_eq = ramp(t, L(4) + 1.5, L(4) + 2.3)
        g.text(830, 962, "= b31c…", 30, BLUE, a_eq)
        g.text(1030, 962, "= h($s_1$)", 28, SOFT, a_eq * 0.9)
        S.check(g, 1260, 950, 26, GREEN, a_eq, 6)
        g.text(1310, 962, "accept", 27, GREEN, a_eq)

    # ---------------- 5. forge the other bit -------------------------------
    a5 = ramp(t, L(5) + 0.2, L(5) + 1.0) * (1 - ramp(t, L(6) - 0.3, L(6) + 0.4))
    if a5 > 0.01:
        g.arrow(560, y_pub - 40, 560, y_sec + 66, RED, 2.6, 14, a5 * 0.9,
                dash=(9, 8), phase=t * 40)
        S.cross(g, 560, 560, 26, RED, a5, 6)
        g.text(524, 548, "preimage", 24, RED, a5, "right")
        g.text(524, 580, "impossible", 22, mix(RED, TEXT, 0.4), a5 * 0.8, "right")

    # ---------------- 6. the lock metaphor --------------------------------
    a6 = ramp(t, L(6) - 0.3, L(6) + 0.4)
    if a6 > 0.01:
        g.text(960, 800, "the bit chose the lock", 30, SOFT, a6 * 0.9, "center")


# ============================================================================
# IV — LAMPORT
# ============================================================================





def _lam_col(g, cx, cy, w, h, a, revs=(), danger=0.0, show_labels=True):
    """One Lamport column: two secrets stacked, one per bit value."""
    fill = mix(BG, ORANGE, 0.10 + 0.10 * danger)
    g.rect(cx - w / 2, cy - h / 2, w, h, fill, a, 9)
    g.frame(cx - w / 2, cy - h / 2, w, h, mix(ORANGE, RED, danger), 1.6, a * 0.9, 9)
    g.line(cx - w / 2 + 10, cy, cx + w / 2 - 10, cy, mix(BG, ORANGE, 0.45), 1.1, a * 0.7)
    open_bits = {b for b, al in revs if al > 0.5}
    if len(open_bits) == 1:
        bit = next(iter(open_bits))
        yy = cy if bit == 0 else cy - h / 2
        g.rect(cx - w / 2 + 2, yy + 2, w - 4, h / 2 - 4, BG, a * 0.62, 6)
    for bit, al in revs:
        if al <= 0.003:
            continue
        yy = cy - h / 2 if bit == 0 else cy
        g.rect(cx - w / 2 + 3, yy + 3, w - 6, h / 2 - 6,
               mix(BG, YELLOW, 0.30), a * al, 7)
        g.frame(cx - w / 2 + 3, yy + 3, w - 6, h / 2 - 6, YELLOW, 2.2, a * al, 7)
    if show_labels:
        g.text(cx, cy - h * 0.20, "$s^0$", min(26, h * 0.20), ORANGE, a * 0.85, "center")
        g.text(cx, cy + h * 0.30, "$s^1$", min(26, h * 0.20), ORANGE, a * 0.85, "center")


def act_lamport(g, t, L):
    end = L.end()
    bits = [1, 0, 1, 1, 0, 0, 1, 0]
    xs = [280 + i * 190 for i in range(8)]
    y_sec, y_pub = 460, 660
    w, h = 132, 120

    # ---------------- overview: 0 .. L5 --------------------------------
    a_ov = 1 - ramp(t, L(4) - 0.8, L(4) + 0.1)
    if a_ov > 0.01:
        z = 1 + 1.7 * (1 - ramp(t, 0.0, 2.8))
        g.push()
        g.cam(280 + (960 - 280) * ramp(t, 0.0, 2.8), 460 + (560 - 460) * ramp(t, 0.0, 2.8), z)
        for i, x in enumerate(xs):
            st = ramp(t, 0.2 + i * 0.06, 0.5 + i * 0.06) * a_ov
            rv = ramp(t, L(1) + 0.3 + i * 0.10, L(1) + 0.7 + i * 0.10)
            _lam_col(g, x, y_sec, w, h, st, revs=[(bits[i], rv)])
            g.rect(x - w / 2, y_pub - 34, w, 68, mix(BG, BLUE, 0.12), st, 8)
            g.frame(x - w / 2, y_pub - 34, w, 68, BLUE, 1.4, st * 0.9, 8)
            g.text(x, y_pub + 8, "h$_0$ h$_1$", 22, BLUE, st, "center")
        g.pop()

        # message bits
        for i, x in enumerate(xs):
            st = ramp(t, 0.9 + i * 0.05, 1.3 + i * 0.05) * a_ov
            g.text(x, 300, str(bits[i]), 34, YELLOW, st, "center")
        g.text(1690, 300, "⋯", 34, YELLOW, a_ov * 0.9)
        g.text(1745, 340, "×32", 20, DIM, a_ov, "right")
        g.text(960, 232, "one message bit per column", 24, DIM, a_ov, "center")
        g.text(960, 812, "256 columns  ·  512 secrets  ·  16 KB public key", 25, DIM, a_ov, "center")

        # verification wave
        for i, x in enumerate(xs):
            cv = ramp(t, L(2) + 0.4 + i * 0.10, L(2) + 0.7 + i * 0.10) * a_ov
            if cv > 0:
                S.check(g, x, y_pub + 46, 20, GREEN, cv, 4)
        a_sig = ramp(t, L(1) + 1.6, L(1) + 2.2) * a_ov
        g.text(960, 892, "signature: 256 values  ·  8 KB", 25, BLUE, a_sig, "center")

        # name it
        a_name = ramp(t, L(3), L(3) + 0.9) * a_ov
        if a_name > 0:
            g.text(150, 930, "Lamport, 1979", 36, TEXT, a_name)
            g.text(150, 975, "one-time signature", 26, DIM, a_name)

        # the warning
        a_warn = ramp(t, L(4), L(4) + 0.5) * a_ov
        if a_warn > 0:
            g.rect(1310, 890, 460, 90, mix(BG, RED, 0.10), a_warn, 10)
            g.frame(1310, 890, 460, 90, RED, 1.8, a_warn, 10)
            g.text(1540, 948, "one-time", 34, RED, a_warn, "center")

    # ---------------- forge demo: L5 .. end ----------------------------
    a_toy = ramp(t, L(4) - 0.2, L(4) + 0.7) * (1 - ramp(t, end - 0.5, end + 0.2))
    if a_toy > 0.01:
        bx = [700, 900, 1100, 1300]
        bw, bh = 150, 160
        by = 470
        msgA = [1, 0, 1, 1]
        msgB = [0, 1, 0, 0]
        g.text(420, 250, "M$_1$ = 1 0 1 1", 30, YELLOW, a_toy * ramp(t, L(4) + 0.6, L(4) + 1.1), "right")
        g.text(420, 330, "M$_2$ = 0 1 0 0", 30, YELLOW, a_toy * ramp(t, L(4) + 2.0, L(4) + 2.5), "right")
        for i, x in enumerate(bx):
            g.text(x, 250, str(msgA[i]), 32, YELLOW, a_toy, "center")
            g.text(x, 330, str(msgB[i]), 32, YELLOW, a_toy * ramp(t, L(4) + 1.8, L(4) + 2.3), "center")
        # columns, with both signatures' openings accumulating
        danger = ramp(t, L(4) + 0.2, L(4) + 0.8)
        for i, x in enumerate(bx):
            r1 = ramp(t, L(4) + 0.9 + i * 0.15, L(4) + 1.3 + i * 0.15)
            r2 = ramp(t, L(4) + 2.6 + i * 0.15, L(4) + 3.0 + i * 0.15)
            _lam_col(g, x, by, bw, bh, a_toy,
                     revs=[(msgA[i], r1), (msgB[i], r2)], danger=danger)
        a_all = ramp(t, L(4) + 0.4, L(4) + 1.2)
        if a_all > 0:
            g.rect(560, 580, 880, 46, mix(BG, RED, 0.10), a_all, 8)
            g.text(1000, 612, "all eight secrets revealed", 26, RED, a_all, "center")
        # forged signature
        a_forge = ramp(t, L(4) + 0.4, L(4) + 1.2)
        if a_forge > 0:
            g.text(560, 740, "forge  M$_3$ = 1 1 1 1", 28, SOFT, a_forge, "right")
            g.rect(600, 706, 660, 68, mix(BG, GREEN, 0.08), a_forge, 8)
            g.frame(600, 706, 660, 68, GREEN, 1.6, a_forge * 0.8, 8)
            g.text(820, 750, "signature accepted", 26, GREEN, a_forge, "center")
            S.check(g, 1210, 740, 22, GREEN, a_forge, 5)
        # verdict
        a_v = ramp(t, L(4), L(4) + 0.8)
        if a_v > 0:
            g.text(960, 880, "one-time is the hypothesis", 40, RED, a_v, "center")
            g.text(960, 930, "not a suggestion", 24, mix(RED, TEXT, 0.45), a_v, "center")





# ============================================================================
# V — CHAINS
# ============================================================================

def _sum_digits():
    """64 illustrative digits summing to 656, with digit 17 = 9."""
    global _DIGITS
    if _DIGITS is not None:
        return _DIGITS
    rng = random.Random(11)
    d = [max(0, min(15, int(round(rng.gauss(10.2, 3.4))))) for _ in range(64)]
    d[17] = 9
    s = sum(d)
    k = 0
    while s != 656 and k < 20000:
        j = rng.randrange(64)
        step = 1 if s < 656 else -1
        if j != 17 and 0 <= d[j] + step <= 15:
            d[j] += step
            s += step
        k += 1
    _DIGITS = d
    return d


_DIGITS = None

def act_chains(g, t, L):
    end = L.end()
    N = 16
    x0, cw, gap, y = 250, 84, 6, 490
    vals = hashchain(b"Lamport seed", N)

    def cx(i):
        return x0 + i * (cw + gap) + cw / 2

    # ---------------- A. the chain ---------------------------------------
    aA = 1 - ramp(t, L(6) - 1.0, L(6) - 0.2)
    aBig = clamp((1 - ramp(t, L(4) - 0.45, L(4) + 0.25)) + ramp(t, L(5) - 0.9, L(5) - 0.15))
    aChain = aA * aBig
    if aChain > 0.01:
        # empty slots first: the chain is a row of positions, not yet values
        a_slots = ramp(t, L(1) - 0.1, L(1) + 0.4) * aChain
        for i in range(N):
            g.rect(cx(i) - cw / 2, y - cw / 2, cw, cw, mix(BG, DIM, 0.04), a_slots, 8)
            g.frame(cx(i) - cw / 2, y - cw / 2, cw, cw, FAINT, 1.0, a_slots * 0.6, 8)
            g.text(cx(i), y + 72, str(i), 16, FAINT, a_slots, "center")

        # the iteration: v_{i+1} = h(v_i), fifteen times
        bp = clamp((t - (L(2) + 0.15)) / 4.0)
        built = 0 if bp <= 0 else min(N, 1 + int(bp * N))
        for i in range(built):
            col = ORANGE if i == 0 else (BLUE if i == N - 1 else PURPLE)
            hot = 1.0 if i == built - 1 and built < N and t < L(2) + 0.4 else 0.0
            g.rect(cx(i) - cw / 2, y - cw / 2, cw, cw,
                   mix(mix(BG, col, 0.10), YELLOW, 0.35 * hot), aChain, 8)
            g.frame(cx(i) - cw / 2, y - cw / 2, cw, cw,
                    mix(col, YELLOW, hot), 1.5 + hot, aChain, 8)
            g.text(cx(i), y + 8, value_label(vals[i]), 24,
                   mix(col, YELLOW, hot), aChain, "center")
        # the h that produced each step, kept as a trace along the top
        for i in range(1, built):
            hx = (cx(i - 1) + cx(i)) / 2
            active = 1.0 if i == built - 1 and t < L(2) + 0.4 else 0.0
            g.circle(hx, y - 66, 12, mix(BG, PURPLE, 0.25), aChain * (0.30 + 0.55 * active))
            g.ring(hx, y - 66, 12, mix(PURPLE, YELLOW, active), 1.4, aChain * (0.55 + 0.45 * active))
            g.text(hx, y - 62, "h", 15, mix(PURPLE, YELLOW, active), aChain * (0.8 + 0.2 * active), "center")
            g.line(hx, y - 52, hx, y - cw / 2 + 2, PURPLE, 1.0, aChain * 0.35)
        if 0 < bp < 1:
            g.text(960, y - 150, "same h, applied again", 22, PURPLE,
                   aChain * (0.7 + 0.3 * math.sin(t * 6)))
            g.text(960, y - 112, "15 applications  ·  16 values", 18, FAINT, aChain * 0.8)

        a_lab = ramp(t, L(2) + 1.6, L(2) + 2.2) * aChain
        g.text(cx(0), y - 108, "secret", 21, ORANGE, a_lab, "center")
        g.text(cx(N - 1), y - 108, "public key", 21, BLUE, a_lab, "center")
        if a_lab > 0:
            g.text(960, y - 150, "one value, hashed fifteen times", 22, DIM,
                   a_lab * (1 - ramp(t, L(3) - 0.2, L(3) + 0.3)), "center")

        # sign digit 9
        a9 = ramp(t, L(3) - 0.1, L(3) + 0.5) * aChain
        if a9 > 0:
            g.glow(cx(9), y, 70, YELLOW, 0.16 * a9)
            g.frame(cx(9) - cw / 2 - 4, y - cw / 2 - 4, cw + 8, cw + 8, YELLOW, 2.2, a9, 9)
            g.rect(cx(9) - 46, y - 250, 92, 44, mix(BG, YELLOW, 0.12), a9, 7)
            g.frame(cx(9) - 46, y - 250, 92, 44, YELLOW, 1.6, a9, 7)
            g.text(cx(9), y - 220, "d = 9", 22, YELLOW, a9, "center")
            # the verifier walks the remaining six steps
            walk = clamp((t - (L(3) + 0.3)) / 3.0)
            if walk > 0:
                step = 9 + walk * 6
                gx = cx(9) + (cx(N - 1) - cx(9)) * walk
                g.glow(gx, y - 66, 40, GREEN, 0.35)
                g.circle(gx, y - 66, 7, GREEN, a9)
            for i in range(9, N):
                passed = walk * 6 >= (i - 8.6)
                if passed:
                    hx = (cx(i - 1) + cx(i)) / 2 if i > 9 else cx(9)
                    S.check(g, hx, y - 100, 11, GREEN, a9 * 0.9, 3)
            g.text(960, y - 300, "six hashes to the end", 22, GREEN, a9 * 0.9, "center")

        # leaking forward
        a_red = ramp(t, L(5) - 0.1, L(5) + 0.6) * aChain
        if a_red > 0:
            for i in range(10, N):
                g.rect(cx(i) - cw / 2, y - cw / 2, cw, cw, mix(BG, RED, 0.18), a_red, 8)
                g.frame(cx(i) - cw / 2, y - cw / 2, cw, cw, RED, 1.5, a_red, 8)
            g.text((cx(10) + cx(15)) / 2, y + 112, "anyone can compute these", 20, RED, a_red, "center")
            for i in range(10, 13):
                g.arrow(cx(i) + 10, y - 10, cx(i + 1) - 10, y - 10, RED, 1.6, 8, a_red * 0.7)
            g.text(cx(12), y - 108, "forged at 12", 20, RED, ramp(t, L(5), L(5) + .5) * aChain, "center")



    # ---------------- A2. one chain becomes sixty-four ---------------------
    aGrid = ramp(t, L(4) - 0.2, L(4) + 0.5) * (1 - ramp(t, L(5) - 0.9, L(5) - 0.2)) * aA
    if aGrid > 0.01:
        gx0, gy0 = 360, 300
        for r in range(8):
            for c in range(8):
                idx = r * 8 + c
                st = ramp(t, L(4) + 0.10 + idx * 0.012, L(4) + 0.45 + idx * 0.012) * aGrid
                if st <= 0.01:
                    continue
                bx = gx0 + c * 82
                by = gy0 + r * 50
                for k in range(16):
                    g.circle(bx + k * 4.6, by, 1.7, PURPLE, 0.32 * st)
                d = (idx * 5 + 3) % 16
                g.circle(bx + d * 4.6, by, 3.4, YELLOW, st)
        g.text(gx0, 250, "one value per chain", 22, DIM, aGrid)

        a6 = ramp(t, L(4) + 1.8, L(4) + 2.5) * aGrid
        if a6 > 0.01:
            g.frame(gx0 - 12, gy0 - 16, 16 * 4.6 + 24, 32, YELLOW, 1.3, a6 * 0.8, 6)
            g.text(1120, 446, "16 stops  ·  0 ⋯ F", 19, YELLOW, a6)

        g.text(1120, 350, "× 64", 46, YELLOW, aGrid)
        g.text(1120, 480, "64 × 32 B", 24, SOFT, aGrid)
        g.text(1120, 522, "= 2 048 B", 27, BLUE, aGrid)
        g.text(1120, 584, "+ 3 checksum values", 18, FAINT, aGrid)
        g.text(1120, 618, "= 2 144 B", 22, DIM, aGrid)

    # ---------------- B. digest -> digits -> checksum -------------------
    aB = ramp(t, L(6) - 0.4, L(6) + 0.4) * (1 - ramp(t, L(11) - 1.4, L(11) - 0.5))
    if aB > 0.01:
        digits = _sum_digits()
        x0, cell, y0 = 256, 22, 240
        for i, dv in enumerate(digits):
            st = ramp(t, L(6) + 0.10 + i * 0.010, L(6) + 0.45 + i * 0.010) * aB
            g.rect(x0 + i * cell, y0, cell - 2, 48, mix(BG, PURPLE, 0.10), st, 3)
            shown = dv
            if i == 17 and t > L(8) + 0.6:
                shown = 10
            g.text(x0 + i * cell + (cell - 2) / 2, y0 + 32, "%X" % shown, 17, PURPLE, st, "center")
        g.text(960, 206, "the 256-bit digest, cut into 64 digits of 4 bits", 21, DIM, aB)
        a_nib = ramp(t, L(6) + 1.0, L(6) + 1.6) * aB
        if a_nib > 0:
            g.frame(x0 - 3, y0 - 3, cell + 2, 54, YELLOW, 1.6, a_nib * 0.9, 4)
            bits = format(digits[0], "04b")
            bx0 = x0 + (cell - 2) / 2 - 2 * 18
            for k, bit in enumerate(bits):
                g.rect(bx0 + k * 18, 312, 15, 24, mix(BG, PURPLE, 0.22), a_nib, 3)
                g.text(bx0 + k * 18 + 7, 329, bit, 15, PURPLE, a_nib, "center")
            g.arrow(x0 + (cell - 2) / 2, 308, x0 + (cell - 2) / 2, 292, YELLOW, 1.2, 7, a_nib)
            g.text(x0 + (cell - 2) / 2, 370, "4 bits = one digit", 18, YELLOW, a_nib, "center")

        # the sum bar: 960 units, split into message digits and checksum
        bx, bw, by = 300, 1200, 430
        chg = ramp(t, L(8) + 0.3, L(8) + 0.9)
        sd = 656 + chg
        frac = sd / 960.0
        a_bar = ramp(t, L(7) - 0.2, L(7) + 0.5) * aB
        if a_bar > 0:
            f1 = ramp(t, L(7) + 0.2, L(7) + 1.2)
            g.rect(bx, by, bw * frac * f1, 54, mix(BG, PURPLE, 0.25), a_bar, 5)
            g.frame(bx, by, bw * frac * f1 + 2, 54, PURPLE, 1.2, a_bar * 0.8, 5)
            g.text(bx + bw * frac * f1 / 2, by - 20, "Σd = %d" % (656 + int(chg) if chg > 0.5 else 656),
                   24, PURPLE, a_bar, "center")
            g.text(bx, by + 86, "message digits", 18, DIM, a_bar)

        a_c = ramp(t, L(7) + 1.2, L(7) + 1.9) * aB
        if a_c > 0:
            f2 = ramp(t, L(7) + 0.2, L(7) + 1.2)
            cw = bw * (1 - frac)
            g.rect(bx + bw * frac, by, cw * f2, 54, mix(BG, YELLOW, 0.18), a_c, 5)
            g.frame(bx + bw * frac - 2, by, cw * f2 + 2, 54, YELLOW, 1.2, a_c, 5)
            g.text(bx + bw * frac + cw / 2, by - 20,
                   ("c = 303 = 0x12F" if chg > 0.5 else "c = 304 = 0x130"),
                   22, YELLOW, a_c, "center")
            g.text(bx + bw * frac + cw / 2, by + 86, "checksum", 18, DIM, a_c)

        # live counters
        a_s = ramp(t, L(7) + 1.2, L(7) + 1.8) * aB
        if a_s > 0:
            g.text(960, 140, "Σd + c = 960", 40, SOFT, a_s, "center")
        a_flash = ramp(t, L(8) + 0.6, L(8) + 0.9) * (1 - ramp(t, L(10) - 1.0, L(10) - 0.3))
        if a_flash > 0.01:
            g.glow(bx + bw * frac, by + 27, 90, YELLOW, 0.20 * a_flash)
            g.text(bx + bw * frac + 40, by - 20, "−1", 26, RED, a_flash, "center")

        # the digit that grows
        a_d = ramp(t, L(8) - 0.2, L(8) + 0.4) * aB
        if a_d > 0:
            g.frame(x0 + 17 * cell - 3, y0 - 3, cell + 4, 54, YELLOW, 2, a_d, 4)
            g.text(x0 + 17 * cell + 14, 330, "9 → A   (+1)", 21, YELLOW, a_d)

        # checksum in hex, and the borrow
        a_x = ramp(t, L(8) + 0.1, L(8) + 0.7) * aB
        if a_x > 0:
            hs = ["1", "3", "0"] if chg < 0.5 else ["1", "2", "F"]
            for i in range(3):
                hx = 1140 + i * 115
                g.rect(hx, 560, 100, 112, mix(BG, TEXT, 0.05), a_x, 7)
                g.frame(hx, 560, 100, 112, FAINT, 1.3, a_x, 7)
                g.text(hx + 50, 640, hs[i], 52, SOFT, a_x, "center")

        a_v = ramp(t, L(9) + 0.2, L(9) + 1.0) * aB
        if a_v > 0:
            g.arrow(1305, 524, 1305, 548, RED, 2, 10, a_v)
            g.text(1305, 706, "3 → 2", 24, RED, a_v, "center")
            g.text(1305, 738, "needs a preimage", 16, RED, a_v, "center")
            g.arrow(1420, 548, 1420, 524, GREEN, 2, 10, a_v)
            g.text(1420, 706, "0 → F", 24, GREEN, a_v, "center")
            g.text(1420, 738, "more hashing", 16, GREEN, a_v, "center")

        a_id = ramp(t, L(7) + 1.4, L(7) + 2.0) * aB
        if a_id > 0:
            g.text(960, 950, "the checksum is whatever makes the sum constant", 22, DIM, a_id)

        a_ord = ramp(t, L(10) - 0.2, L(10) + 0.5) * (1 - ramp(t, L(11) - 0.3, L(11) + 0.2))
        if a_ord > 0.01:
            S.chip(g, 260, 800, 620, 54, "ordered chain  →  needs a checksum", YELLOW, a_ord, 19)
            S.chip(g, 260, 864, 620, 54, "unordered pair  →  no checksum", PURPLE, a_ord, 19)

    # ---------------- C. verdict -----------------------------------------
    aC = ramp(t, L(11) - 0.6, L(11) + 0.3)
    if aC > 0.01:
        g.glow(960, 470, 360, YELLOW, 0.10 * aC)
        g.text(960, 470, "WOTS", 96, YELLOW, aC, "center")
        g.text(960, 540, "Winternitz one-time signature", 26, DIM, aC, "center")
        g.text(960, 620, "forgery ⟹ preimage", 30, SOFT, aC * 0.9, "center")
        g.text(960, 700, "2 144 bytes  ·  still one-time", 24, DIM, aC * 0.9, "center")


# ============================================================================
# VI — TREES
# ============================================================================
def act_trees(g, t, L):
    end = L.end()
    lx = [380 + i * 165 for i in range(8)]
    ly, y1, y2, yr = 700, 560, 420, 285
    l1 = [(lx[i] + lx[i + 1]) / 2 for i in range(0, 8, 2)]
    l2 = [(l1[i] + l1[i + 1]) / 2 for i in range(0, 4, 2)]
    root = (l2[0] + l2[1]) / 2

    a0 = ramp(t, 0.0, 0.7) * (1 - ramp(t, L(1) - 0.2, L(1) + 0.5))
    if a0 > 0.01:
        for i in range(40):
            xx = 240 + (i % 20) * 72
            yy = 420 + (i // 20) * 90
            g.rect(xx, yy, 56, 40, mix(BG, ORANGE, 0.12), a0 * 0.8, 5)
        g.text(960, 700, "you cannot publish a billion keys", 30, TEXT, a0, "center")

    a1 = ramp(t, L(1) - 0.1, L(1) + 0.7)
    for i, x in enumerate(lx):
        st = ramp(t, L(1) + 0.2 + i * 0.08, L(1) + 0.6 + i * 0.08) * a1
        g.rect(x - 60, ly - 32, 120, 64, mix(BG, ORANGE, 0.13), st, 7)
        g.frame(x - 60, ly - 32, 120, 64, ORANGE, 1.4, st, 7)
        g.text(x, ly + 8, "L%d" % i, 22, ORANGE, st, "center")

    a2 = ramp(t, L(1) + 0.8, L(1) + 1.5)
    for lvl, (ys, xs) in enumerate([(y1, l1), (y2, l2), (yr, [root])]):
        st = ramp(t, L(1) + 1.0 + lvl * 0.5, L(1) + 1.6 + lvl * 0.5) * a2
        if st <= 0.01:
            continue
        child_ys = [ly - 32, y1, y2][lvl]
        child_xs = [lx, l1, l2][lvl]
        for i, x in enumerate(xs):
            for cxx in child_xs[2 * i:2 * i + 2]:
                g.line(cxx, child_ys, x, ys + 8, BLUE, 1.3, st * 0.35)
            g.circle(x, ys, 7 if lvl < 2 else 10, BLUE, st)
    a_root = ramp(t, L(2) + 0.2, L(2) + 0.9) * a2
    if a_root > 0.01:
        g.glow(root, yr, 110, YELLOW, 0.18 * a_root)
        g.circle(root, yr, 11, YELLOW, a_root)
        g.text(root + 26, yr - 14, "root", 22, YELLOW, a_root)
        g.rect(800, 130, 320, 62, mix(BG, YELLOW, 0.09), a_root, 8)
        g.frame(800, 130, 320, 62, YELLOW, 1.4, a_root, 8)
        g.text(960, 172, "public key  ·  32 B", 22, YELLOW, a_root, "center")

    a4 = ramp(t, L(3) - 0.2, L(3) + 0.7)
    if a4 > 0.01:
        sib = [(lx[2], ly), (l1[0], y1), (l2[1], y2)]
        for (x, yy) in sib:
            g.circle(x, yy, 12, PURPLE, a4)
            g.frame(x - 20, yy - 20, 40, 40, PURPLE, 1.3, a4 * 0.8, 5)
        g.text(200, 708, "leaf 3", 22, YELLOW, a4, "right")
        g.frame(lx[3] - 66, ly - 38, 132, 76, YELLOW, 2, a4, 8)
        g.text(960, 840, "three siblings, and nothing else", 22, DIM, a4, "center")

    a5 = ramp(t, L(4) - 0.2, L(4) + 0.7)
    if a5 > 0.01:
        for (x1, ya, x2, yb) in [(lx[3], ly, l1[1], y1), (l1[1], y1, l2[0], y2),
                                 (l2[0], y2, root, yr)]:
            g.arrow(x1, ya - 40, x2, yb + 26, GREEN, 2.2, 12, a5 * 0.9,
                    dash=(10, 6), phase=-t * 60)
        g.text(960, 900, "rebuild the leaf, then hash upward", 22, GREEN, a5, "center")
    a6 = ramp(t, L(4) + 4.0, L(4) + 4.8)
    if a6 > 0.01:
        S.check(g, root + 76, yr + 4, 18, GREEN, a6, 4)
        g.text(root + 96, yr + 12, "≈ root", 20, GREEN, a6)

    a7 = ramp(t, L(5) - 0.2, L(5) + 0.7)
    if a7 > 0.01:
        g.text(1540, 300, "signature +96 B", 24, SOFT, a7, "right")
        g.text(1540, 340, "not a new key", 20, DIM, a7, "right")
    a8 = ramp(t, L(6) - 0.2, L(6) + 0.7)
    if a8 > 0.01:
        g.text(1540, 430, "each level:", 20, DIM, a8, "right")
        g.text(1540, 476, "×2 signatures", 22, BLUE, a8, "right")
        g.text(1540, 512, "+32 B path", 22, BLUE, a8, "right")
    a9 = ramp(t, L(7) - 0.2, L(7) + 0.7)
    if a9 > 0.01:
        g.text(960, 990, "height 10  ·  1 024 signatures  ·  2.5 KB", 24, DIM, a9, "center")


# ============================================================================
# VII — STATE
# ============================================================================
def act_state(g, t, L):
    end = L.end()

    def signer(x, y, label_, alpha, leaf=3):
        g.rect(x - 190, y - 110, 380, 220, mix(BG, TEXT, 0.03), alpha, 12)
        g.frame(x - 190, y - 110, 380, 220, FAINT, 1.4, alpha, 12)
        g.text(x, y - 78, label_, 22, DIM, alpha, "center")
        g.text(x, y + 10, "next = %d" % leaf, 44, YELLOW, alpha, "center")
        for i in range(8):
            xx = x - 160 + i * 45
            on = i == leaf
            g.rect(xx, y + 54, 32, 34, mix(BG, RED if on else DIM, 0.25 if on else 0.10),
                   alpha, 4)
            if on:
                g.frame(xx, y + 54, 32, 34, RED, 1.6, alpha, 4)
        g.text(x, y + 116, "leaf index", 17, DIM, alpha, "center")

    a0 = ramp(t, 0.0, 0.8)
    signer(700, 500, "signer", a0)
    a1 = ramp(t, L(1) - 0.2, L(1) + 0.6) * (1 - ramp(t, L(2) - 0.2, L(2) + 0.3))
    if a1 > 0.01:
        g.text(700, 680, "the next unused leaf", 24, SOFT, a1, "center")
    a2 = ramp(t, L(0) + 1.5, L(0) + 2.4)
    if a2 > 0.01:
        g.text(700, 730, "data, plus a position", 26, ORANGE, a2, "center")
    a3 = 0.0
    if a3 > 0.01:
        g.text(700, 780, "the key is deterministic. the index is not.", 21, RED, a3, "center")

    a4 = ramp(t, L(2) - 0.2, L(2) + 0.7)
    if a4 > 0.01:
        signer(1380, 500, "the clone", a4)
        g.arrow(900, 500, 1180, 500, DIM, 1.6, 12, a4 * 0.8, dash=(9, 7), phase=-t * 40)
        g.text(1040, 470, "copy", 20, DIM, a4, "center")
    a5 = ramp(t, L(2) + 3.6, L(2) + 4.4)
    if a5 > 0.01:
        g.frame(510, 544, 380, 44, RED, 2, a5, 6)
        g.frame(1190, 544, 380, 44, RED, 2, a5, 6)
        g.text(960, 390, "two signatures, one leaf", 30, RED, a5, "center")

    a6 = ramp(t, L(3) - 0.2, L(3) + 0.6)
    if a6 > 0.01:
        g.rect(300, 820, 1320, 130, mix(BG, RED, 0.06), a6, 14)
        g.frame(300, 820, 1320, 130, RED, 1.4, a6 * 0.7, 14)
        for i in range(8):
            xx = 400 + i * 150
            g.rect(xx, 850, 110, 70, mix(BG, RED, 0.22), a6, 8)
            g.frame(xx, 850, 110, 70, RED, 1.6, a6, 8)
        g.text(960, 940, "all eight secrets, again", 22, RED, a6, "center")

    a7 = ramp(t, L(4) - 0.2, L(4) + 0.7)
    if a7 > 0.01:
        S.chip(g, 120, 240, 340, 62, "firmware", GREEN, a7, 24)
        S.chip(g, 120, 320, 340, 62, "public account", RED, a7, 24)
        S.check(g, 430, 270, 16, GREEN, a7, 4)
        S.cross(g, 430, 350, 16, RED, a7, 4)
        g.text(960, 1000, "nothing cryptographic failed. the bookkeeping failed.", 25,
               mix(TEXT, DIM, 0.2), a7, "center")


# ============================================================================
# VIII — STATELESS
# ============================================================================

def _draw_tree(g, cx, top, leaves_y, width, alpha, color=BLUE, lit=None, depth=3):
    """A binary tree sketch: leaves at the bottom, root at the top.
    Returns the lit path from leaf to root (list of points)."""
    levels = []
    for k in range(depth + 1):
        y = leaves_y - (leaves_y - top) * k / depth
        levels.append((y, 1 << (depth - k)))     # k = 0 is the leaf row
    # edges: parent at level k+1, children at level k
    for k in range(depth):
        yc, nc = levels[k]
        yp, np_ = levels[k + 1]
        for i in range(np_):
            xp = cx + (i + 0.5 - np_ / 2) * (width / np_)
            for c in (2 * i, 2 * i + 1):
                xc = cx + (c + 0.5 - nc / 2) * (width / nc)
                g.line(xp, yp, xc, yc, color, 1.0, alpha * 0.22)
    for k, (y, n) in enumerate(levels):
        for i in range(n):
            x = cx + (i + 0.5 - n / 2) * (width / n)
            g.circle(x, y, 2.3 if k > 0 else 3.0, color, alpha * 0.60)
    if lit is None:
        return []
    path = []
    idx = lit
    for k, (y, n) in enumerate(levels):
        x = cx + (idx + 0.5 - n / 2) * (width / n)
        path.append((x, y))
        idx //= 2
    for k in range(depth):
        g.line(path[k][0], path[k][1], path[k + 1][0], path[k + 1][1], YELLOW, 1.7, alpha)
    for (x, y) in path:
        g.circle(x, y, 3.6, YELLOW, alpha)
    return path


def act_hypertree(g, t, L):
    end = L.end()

    # ---------------- A. derive -------------------------------------------
    aA = ramp(t, 0.0, 0.8) * (1 - ramp(t, L(2) - 0.5, L(2) + 0.2))
    if aA > 0.01:
        g.rect(180, 230, 260, 88, mix(BG, ORANGE, 0.14), aA, 10)
        g.frame(180, 230, 260, 88, ORANGE, 1.8, aA, 10)
        g.text(310, 288, "seed", 30, ORANGE, aA, "center")
        g.text(310, 196, "never leaves the signer", 18, DIM, aA, "center")

        g.rect(180, 356, 260, 88, mix(BG, BLUE, 0.12), aA, 10)
        g.frame(180, 356, 260, 88, BLUE, 1.8, aA, 10)
        g.text(310, 414, "address", 28, BLUE, aA, "center")
        g.text(310, 474, "tree index · leaf index", 17, DIM, aA, "center")

        S.hashbox(g, 620, 336, 104, aA, PURPLE, "PRF", 0.06)
        g.arrow(446, 274, 562, 316, ORANGE, 1.8, 10, aA, dash=(9, 6), phase=-t * 50)
        g.arrow(446, 400, 562, 362, BLUE, 1.8, 10, aA, dash=(9, 6), phase=-t * 50)
        g.arrow(674, 336, 756, 336, PURPLE, 2, 11, aA, dash=(9, 6), phase=-t * 50)
        g.rect(766, 284, 250, 104, mix(BG, ORANGE, 0.14), aA, 10)
        g.frame(766, 284, 250, 104, ORANGE, 1.8, aA, 10)
        g.text(891, 352, "secret", 26, ORANGE, aA, "center")

        a3 = ramp(t, L(0) + 3.5, L(0) + 4.2) * aA
        if a3 > 0.01:
            g.rect(180, 620, 210, 76, mix(BG, YELLOW, 0.10), a3, 8)
            g.frame(180, 620, 210, 76, YELLOW, 1.6, a3, 8)
            g.text(285, 670, "message", 25, YELLOW, a3, "center")
            S.hashbox(g, 540, 658, 76, a3, BLUE, "h", 0.05)
            g.arrow(400, 658, 496, 658, BLUE, 1.8, 10, a3, dash=(8, 6), phase=-t * 50)
            g.text(670, 668, "tree / leaf address", 23, BLUE, a3)
            g.arrow(590, 658, 646, 658, BLUE, 1.8, 10, a3, dash=(8, 6), phase=-t * 50)
            g.text(670, 706, "the verifier computes it too", 18, DIM, a3)

        a4 = ramp(t, L(1) + 0.3, L(1) + 1.1) * aA
        if a4 > 0.01:
            path = _draw_tree(g, 1480, 210, 640, 600, a4 * 0.85, BLUE, lit=11, depth=4)
            g.glow(path[0][0], path[0][1], 46, YELLOW, 0.35 * a4)
            g.text(1480, 702, "2$^{63}$ leaves", 20, DIM, a4, "center")
            g.text(1480, 166, "one path built", 20, YELLOW, a4, "center")
            g.text(1480, 750, "you never build the rest", 17, FAINT, a4, "center")

    # ---------------- B. one tree is not enough --------------------------
    aB = ramp(t, L(2) - 0.2, L(2) + 0.7) * (1 - ramp(t, L(3) - 0.5, L(3) + 0.2))
    if aB > 0.01:
        _draw_tree(g, 960, 250, 860, 620, aB * 0.55, BLUE, depth=5)
        g.text(960, 930, "2$^{63}$ leaves", 26, SOFT, aB, "center")
        g.text(960, 190, "one root, 2$^{63}$ leaves", 24, DIM, aB, "center")
        a_imp = ramp(t, L(2) + 3.5, L(2) + 4.3) * aB
        if a_imp > 0.01:
            g.rect(640, 470, 640, 120, mix(BG, RED, 0.10), a_imp, 10)
            g.frame(640, 470, 640, 120, RED, 1.8, a_imp, 10)
            g.text(960, 520, "computing the root costs", 22, DIM, a_imp, "center")
            g.text(960, 566, "2$^{63}$ hashes", 36, RED, a_imp, "center")

    # ---------------- C. small trees -------------------------------------
    aC = ramp(t, L(3) - 0.2, L(3) + 0.7) * (1 - ramp(t, end - 1.2, end - 0.2))
    if aC > 0.01:
        # bottom tree, root R0
        _draw_tree(g, 700, 580, 820, 420, aC * 0.8, BLUE, depth=3)
        g.rect(615, 558, 170, 44, mix(BG, TEXT, 0.05), aC, 7)
        g.frame(615, 558, 170, 44, FAINT, 1.3, aC, 7)
        g.text(700, 588, "R0  ·  16 B", 19, SOFT, aC, "center")
        g.text(700, 866, "512 leaves  ·  built in ms", 19, DIM, aC, "center")

        # a one-time key can sign it
        a8 = ramp(t, L(3) + 3.5, L(3) + 4.2) * aC
        if a8 > 0.01:
            g.rect(1080, 540, 360, 84, mix(BG, PURPLE, 0.10), a8, 9)
            g.frame(1080, 540, 360, 84, PURPLE, 1.6, a8, 9)
            g.text(1260, 594, "one WOTS key signs it", 23, PURPLE, a8, "center")
            g.arrow(795, 580, 1060, 580, PURPLE, 1.8, 12, a8 * 0.9, dash=(9, 6), phase=-t * 50)

        # second tree above; one leaf signs R0
        a9 = ramp(t, L(4) + 0.2, L(4) + 0.9) * aC
        if a9 > 0.01:
            path = _draw_tree(g, 700, 230, 470, 420, a9 * 0.8, BLUE, lit=5, depth=3)
            g.rect(615, 208, 170, 44, mix(BG, YELLOW, 0.08), a9, 7)
            g.frame(615, 208, 170, 44, YELLOW, 1.4, a9, 7)
            g.text(700, 238, "R1", 19, YELLOW, a9, "center")
            g.arrow(path[0][0], path[0][1], 700, 558, YELLOW, 1.8, 10, a9 * 0.9)
            g.text(860, 500, "this leaf signs R0", 18, YELLOW, a9)

        # seven layers, top is the public key
        a10 = ramp(t, L(4) + 4.2, L(4) + 5.0) * aC
        if a10 > 0.01:
            g.line(420, 230, 420, 580, FAINT, 1.2, a10 * 0.6)
            g.text(404, 396, "× 7", 20, DIM, a10, "right")
            g.text(404, 428, "layers", 17, DIM, a10, "right")
            g.arrow(700, 208, 700, 180, FAINT, 1.2, 9, a10 * 0.5, dash=(7, 5))
            g.rect(560, 120, 280, 48, mix(BG, YELLOW, 0.10), a10, 8)
            g.frame(560, 120, 280, 48, YELLOW, 1.4, a10, 8)
            g.text(700, 152, "R6 = public key", 20, YELLOW, a10, "center")


def act_fors(g, t, L):
    end = L.end()
    dig = hashlib.sha256(b"message").hexdigest()
    chunk = dig[0:3]
    val = int(chunk, 16)

    # 0. bottom of the hypertree
    a0 = ramp(t, 0.0, 0.8) * (1 - ramp(t, L(1) - 0.4, L(1) + 0.2))
    if a0 > 0.01:
        for i in range(4):
            y = 270 + i * 74
            bottom = i == 3
            col = YELLOW if bottom else DIM
            g.rect(700, y, 520, 56, mix(BG, col, 0.10 if bottom else 0.035), a0, 8)
            g.frame(700, y, 520, 56, col, 1.4 if bottom else 1.0, a0 * (1 if bottom else 0.55), 8)
            g.text(960, y + 35, "layer %d" % (3 - i), 18, col, a0 * (1 if bottom else 0.6), "center")
        g.text(960, 215, "each layer signs the root of the one below", 20, DIM, a0, "center")
        g.arrow(960, 566, 960, 640, YELLOW, 1.8, 12, a0)
        g.text(960, 686, "the message", 24, SOFT, a0, "center")
        g.text(1240, 520, "16 B, once", 18, YELLOW, a0)

    # 1. one bottom leaf, two messages, two values
    a1 = ramp(t, L(1) - 0.3, L(1) + 0.5) * (1 - ramp(t, L(3) - 0.2, L(3) + 0.2))
    if a1 > 0.01:
        g.text(960, 250, "two messages, one bottom leaf", 24, SOFT, a1, "center")
        for nm, y in (("M$_1$", 340), ("M$_2$", 470)):
            g.rect(180, y, 220, 76, mix(BG, TEXT, 0.04), a1, 8)
            g.frame(180, y, 220, 76, FAINT, 1.2, a1, 8)
            g.text(290, y + 46, nm, 26, SOFT, a1, "center")
            g.arrow(410, y + 38, 610, 446, FAINT, 1.4, 9, a1 * 0.6, dash=(8, 6), phase=-t * 40)
        g.rect(630, 396, 230, 100, mix(BG, PURPLE, 0.13), a1, 10)
        g.frame(630, 396, 230, 100, PURPLE, 1.6, a1, 10)
        g.text(745, 436, "bottom leaf", 22, PURPLE, a1, "center")
        g.text(745, 470, "chosen by the message", 16, DIM, a1, "center")

    a2 = ramp(t, L(1) + 4.4, L(1) + 5.2) * (1 - ramp(t, L(2) - 0.2, L(2) + 0.2))
    if a2 > 0.01:
        g.arrow(860, 430, 960, 340, RED, 1.6, 10, a2, dash=(8, 6), phase=-t * 50)
        g.rect(970, 300, 330, 72, mix(BG, RED, 0.10), a2, 8)
        g.frame(970, 300, 330, 72, RED, 1.4, a2, 8)
        g.text(1135, 346, "sign H(M$_1$)", 22, RED, a2, "center")
        g.arrow(860, 470, 960, 580, RED, 1.6, 10, a2, dash=(8, 6), phase=-t * 50)
        g.rect(970, 560, 330, 72, mix(BG, RED, 0.10), a2, 8)
        g.frame(970, 560, 330, 72, RED, 1.4, a2, 8)
        g.text(1135, 606, "sign H(M$_2$)", 22, RED, a2, "center")
        g.text(960, 700, "two different values  →  WOTS breaks", 26, RED, a2, "center")
        g.text(960, 746, "the checksum cannot help across two signatures", 20, DIM, a2, "center")

    # 2. it signs F; FORS is Lamport scaled up
    a3 = ramp(t, L(2) - 0.2, L(2) + 0.5) * (1 - ramp(t, L(3) - 0.3, L(3) + 0.1))
    if a3 > 0.01:
        g.arrow(860, 450, 980, 450, GREEN, 1.8, 11, a3)
        g.rect(990, 408, 260, 84, mix(BG, GREEN, 0.12), a3, 9)
        g.frame(990, 408, 260, 84, GREEN, 1.6, a3, 9)
        g.text(1120, 460, "F  ·  16 B", 24, GREEN, a3, "center")
        g.text(1120, 520, "seed + address, not the message", 16, DIM, a3, "center")
        g.text(960, 700, "the same F every time  ·  no leak", 24, GREEN, a3, "center")

    a4 = ramp(t, L(2) + 4.4, L(2) + 5.2) * (1 - ramp(t, L(3) - 0.3, L(3) + 0.1))
    if a4 > 0.01:
        g.text(360, 340, "Lamport", 24, ORANGE, a4, "center")
        g.text(360, 380, "one pair per bit", 18, DIM, a4, "center")
        for i, nm in enumerate(("s$_0$", "s$_1$")):
            g.rect(270 + i * 100, 420, 80, 56, mix(BG, ORANGE, 0.10), a4, 7)
            g.frame(270 + i * 100, 420, 80, 56, ORANGE, 1.3, a4, 7)
            g.text(310 + i * 100, 456, nm, 20, ORANGE, a4, "center")
        g.arrow(470, 448, 940, 448, FAINT, 1.5, 10, a4 * 0.6, dash=(8, 6), phase=-t * 40)
        g.text(700, 420, "same idea, 4 096 choices", 18, DIM, a4, "center")
        _draw_tree(g, 1240, 300, 560, 640, a4 * 0.7, GREEN, lit=5, depth=3)
        g.text(1240, 660, "FORS", 24, GREEN, a4, "center")
        g.text(1240, 700, "one tree per chunk", 18, DIM, a4, "center")

    # 3. the digest: 168 bits to FORS, the rest to the leaf index
    a5 = ramp(t, L(3) - 0.2, L(3) + 0.6) * (1 - ramp(t, L(4) - 0.6, L(4) + 0.1))
    if a5 > 0.01:
        x0, cw, y0 = 300, 20, 470
        for i in range(64):
            st = ramp(t, L(3) + 0.2 + i * 0.012, L(3) + 0.5 + i * 0.012) * a5
            g.rect(x0 + i * cw, y0, cw - 2, 40, mix(BG, PURPLE, 0.10), st, 2)
            g.text(x0 + i * cw + (cw - 2) / 2, y0 + 26, dig[i], 11, PURPLE, st, "center")
        g.frame(x0 - 4, y0 - 6, 42 * cw, 54, YELLOW, 1.6, a5, 4)
        g.text(x0 + 21 * cw, y0 - 28, "168 bits  →  FORS", 18, YELLOW, a5, "center")
        g.text(x0 + 53 * cw, y0 + 72, "the rest  →  leaf index", 18, BLUE, a5, "center")

    # 4. 14 chunks, one tree each
    a6 = ramp(t, L(4) - 0.2, L(4) + 0.6) * (1 - ramp(t, L(5) - 0.8, L(5) + 0.1))
    if a6 > 0.01:
        bx0, bw = 196, 110
        for i in range(14):
            st = ramp(t, L(4) + 0.3 + i * 0.06, L(4) + 0.7 + i * 0.06) * a6
            g.rect(bx0 + i * bw, 640, 96, 52, mix(BG, PURPLE, 0.13), st, 5)
            g.frame(bx0 + i * bw, 640, 96, 52, PURPLE, 1.2, st * 0.8, 5)
            g.text(bx0 + i * bw + 48, 675, dig[i * 3:i * 3 + 3].upper(), 19, PURPLE, st, "center")
        g.text(960, 730, "14 chunks × 12 bits = 168 bits", 20, DIM, a6, "center")
        g.text(960, 790, "one tree per chunk  ·  4 096 leaves each", 20, PURPLE, a6, "center")

    # 5. twelve bits walk down a tree
    aD = ramp(t, L(5) - 0.2, L(5) + 0.6) * (1 - ramp(t, L(6) - 0.8, L(6) - 0.1))
    if aD > 0.01:
        bits = [int(b) for b in format(val, "012b")]
        g.text(200, 250, "chunk 0 = 0x%s = %d" % (chunk.upper(), val), 24, YELLOW, aD)
        g.text(200, 288, "twelve bits, twelve choices", 19, DIM, aD)
        cx, cy, w, step = 1120, 330, 620, 38
        x, half = cx, w
        path = [(x, cy)]
        sibs = []
        for k, b in enumerate(bits):
            y = cy + (k + 1) * step
            xc = x + (half / 4 if b else -half / 4)
            xs = x + (-half / 4 if b else half / 4)
            sibs.append((xs, y))
            g.line(x, y - step, xs, y, PURPLE, 1.0, aD * 0.25)
            g.circle(xs, y, 3.0, PURPLE, aD * 0.45)
            g.line(x, y - step, xc, y, YELLOW, 1.6, aD * 0.9)
            g.circle(xc, y, 4.4, YELLOW, aD)
            path.append((xc, y))
            x, half = xc, half / 2
        g.circle(cx, cy, 5, YELLOW, aD)
        g.text(cx + 16, cy + 6, "root", 18, YELLOW, aD)
        g.rect(path[-1][0] - 60, path[-1][1] + 10, 120, 40, mix(BG, YELLOW, 0.10), aD, 6)
        g.frame(path[-1][0] - 60, path[-1][1] + 10, 120, 40, YELLOW, 1.4, aD, 6)
        g.text(path[-1][0], path[-1][1] + 37, "leaf", 17, YELLOW, aD, "center")
        for k, b in enumerate(bits):
            y = cy + (k + 1) * step
            lit = ramp(t, L(5) + 0.5 + k * 0.18, L(5) + 0.7 + k * 0.18) * aD
            g.rect(340, y - 14, 120, 28, mix(BG, TEXT, 0.04), aD, 4)
            g.frame(340, y - 14, 120, 28, FAINT, 1.0, aD * 0.3, 4)
            g.text(364, y + 6, str(b), 16, YELLOW, lit, "center")
            g.text(408, y + 6, "right" if b else "left", 15, YELLOW if b else BLUE, lit)
        a5s = ramp(t, L(5) + 2.4, L(5) + 3.0) * aD
        if a5s > 0.01:
            for (xs, y) in sibs:
                g.ring(xs, y, 8, PURPLE, 1.6, a5s * 0.9)
                g.circle(xs, y, 3.2, PURPLE, a5s)
            g.text(660, 890, "open the leaf, plus the twelve siblings: 13 values", 21, PURPLE, a5s)

    # 6. fourteen roots -> F
    aF = ramp(t, L(6) - 0.2, L(6) + 0.7) * (1 - ramp(t, L(7) - 0.4, L(7) + 0.1))
    if aF > 0.01:
        for i in range(14):
            st = ramp(t, L(6) + 0.1 + i * 0.05, L(6) + 0.5 + i * 0.05) * aF
            _draw_tree(g, 230 + i * 105, 500, 610, 86, st * 0.8, PURPLE, lit=i % 4, depth=2)
        g.line(200, 660, 1600, 660, FAINT, 1.2, aF * 0.5)
        g.arrow(900, 674, 900, 716, BLUE, 1.8, 12, aF * 0.9)
        g.rect(800, 720, 200, 56, mix(BG, BLUE, 0.14), aF, 8)
        g.frame(800, 720, 200, 56, BLUE, 1.6, aF, 8)
        g.text(900, 758, "F  ·  16 B", 21, BLUE, aF, "center")
        g.text(960, 820, "fourteen roots, hashed together", 20, DIM, aF, "center")

    # 7. degradation: Lamport falls, FORS slopes
    aG = ramp(t, L(7) - 0.2, L(7) + 0.7)
    if aG > 0.01:
        x0, y0, w, h = 470, 800, 980, 520
        g.line(x0, y0, x0, y0 - h, FAINT, 1.2, aG * 0.6)
        g.line(x0, y0, x0 + w, y0, FAINT, 1.2, aG * 0.6)
        g.text(x0 + w / 2, y0 + 70, "q  ·  number of signatures", 20, DIM, aG, "center")
        g.text(x0 - 40, y0 - h - 10, "security bits", 18, DIM, aG, "right")

        def xp(q):
            return x0 + (q / 20.0) * w

        def yp(b):
            return y0 - (math.log2(max(b, 4)) - 2) * (h / 6.0)

        for b in (8, 16, 32, 64, 128, 256):
            g.line(x0 - 8, yp(b), x0 + 8, yp(b), FAINT, 1.0, aG * 0.4)
            g.text(x0 - 18, yp(b) + 6, str(b), 16, DIM, aG * 0.7, "right")
        for q in (1, 5, 10, 20):
            g.text(xp(q), y0 + 34, str(q), 16, DIM, aG * 0.7, "center")

        lam = [(1, 256), (2, 128), (3, 64), (4, 32), (5, 16)]
        for (q1, b1), (q2, b2) in zip(lam, lam[1:]):
            g.line(xp(q1), yp(b1), xp(q2), yp(b2), RED, 2.6, aG * 0.9)
        for q, b in lam:
            g.circle(xp(q), yp(b), 4.2, RED, aG)
        g.text(xp(2) + 18, yp(128) - 14, "Lamport", 20, RED, aG)

        fors = [(1, 168), (2, 154), (4, 140), (10, 122), (20, 112)]
        for (q1, b1), (q2, b2) in zip(fors, fors[1:]):
            g.line(xp(q1), yp(b1), xp(q2), yp(b2), GREEN, 2.6, aG * 0.9)
        for q, b in fors:
            g.circle(xp(q), yp(b), 4.2, GREEN, aG)
        g.text(xp(10) + 14, yp(122) - 16, "FORS  2$^{-122}$", 20, GREEN, aG)
        g.text(960, 690, "same opening, much slower decay", 22, SOFT, aG, "center")


def act_signature(g, t, L):
    end = L.end()

    aB = ramp(t, L(0) - 0.4, L(0) + 0.5) * (1 - ramp(t, L(5) - 0.2, L(5) + 0.4))
    F_Y = 850
    roots_y = [750 - i * 100 for i in range(7)]
    if aB > 0.01:
        g.rect(860, F_Y - 28, 200, 56, mix(BG, BLUE, 0.14), aB, 8)
        g.frame(860, F_Y - 28, 200, 56, BLUE, 1.6, aB, 8)
        g.text(960, F_Y + 10, "F", 24, BLUE, aB, "center")

        for i in range(7):
            st = ramp(t, L(0) + 0.3 + i * 0.55, L(0) + 0.8 + i * 0.55) * aB
            if st <= 0.01:
                continue
            ry = roots_y[i]
            top = i == 6
            g.rect(860, ry - 24, 200, 48, mix(BG, YELLOW if top else TEXT, 0.08), st, 7)
            g.frame(860, ry - 24, 200, 48, YELLOW if top else FAINT, 1.4, st, 7)
            g.text(960, ry + 7, "R%d" % i, 20, YELLOW if top else SOFT, st, "center")
            if top:
                g.text(1140, ry + 7, "= public key", 18, YELLOW, st)
            py = ((F_Y if i == 0 else roots_y[i - 1]) + ry) / 2
            g.rect(820, py - 18, 280, 36, mix(BG, PURPLE, 0.10), st, 5)
            g.frame(820, py - 18, 280, 36, PURPLE, 1.2, st * 0.85, 5)
            g.text(960, py + 5, "WOTS + 9 nodes  ·  704 B", 14, PURPLE, st, "center")

        a_leg = ramp(t, L(1) - 0.2, L(1) + 0.5) * aB
        if a_leg > 0.01:
            g.text(960, 930, "FORS signs the message  ·  WOTS+ signs every root", 22, DIM, a_leg)
        a5 = ramp(t, L(2) - 0.2, L(2) + 0.6) * aB
        if a5 > 0.01:
            t5 = clamp((t - L(2)) / 7.5)
            pos = F_Y - 100 * 6 * t5
            g.glow(960, pos, 60, GREEN, 0.30 * a5)
            for i in range(7):
                if pos <= roots_y[i] + 10:
                    S.check(g, 1130, roots_y[i], 13, GREEN, a5 * 0.8, 3)
            S.check(g, 1130, roots_y[6], 16, GREEN, a5, 4)

    a6 = ramp(t, L(3) - 0.2, L(3) + 0.7) * (1 - ramp(t, L(5) - 0.2, L(5) + 0.3))
    if a6 > 0.01:
        g.text(200, 300, "the demo: 32 B   ·   the standard: 16 B", 18, DIM, a6)
        g.text(200, 360, "R", 24, YELLOW, a6)
        g.text(200, 398, "16 B", 21, DIM, a6)
        g.text(200, 480, "FORS paths", 23, PURPLE, a6)
        g.text(200, 518, "14 × 13 × 16 = 2 912 B", 20, DIM, a6)
        g.text(200, 610, "hypertree", 23, BLUE, a6)
        g.text(200, 648, "7 × 44 × 16 = 4 928 B", 20, DIM, a6)
        g.text(200, 730, "each layer: 35 × 16 = 560 B  +  9 × 16 = 144 B", 18, DIM, a6)

    a7 = ramp(t, L(4) - 0.2, L(4) + 0.8)
    if a7 > 0.01:
        g.text(380, 420, "16 × ( 1 + 14×13 + 7×44 )", 34, SOFT, a7, "center")
        g.text(380, 474, "= 16 × 491", 24, DIM, a7, "center")
        g.glow(380, 590, 260, YELLOW, 0.12 * a7)
        g.text(380, 600, "7 856 B", 68, YELLOW, a7, "center")

    a8 = ramp(t, L(5) - 0.2, L(5) + 0.7)
    if a8 > 0.01:
        g.text(1450, 500, "SLH-DSA", 44, YELLOW, a8, "center")
        g.text(1450, 550, "no counter anywhere", 22, GREEN, a8, "center")

    a9 = ramp(t, L(5) + 3.2, L(5) + 4.0)
    if a9 > 0.01:
        for x in (1380, 1520):
            g.rect(x - 56, 620, 112, 66, mix(BG, BLUE, 0.10), a9, 7)
            g.frame(x - 56, 620, 112, 66, BLUE, 1.4, a9, 7)
            g.text(x, 660, "msg", 16, BLUE, a9, "center")
        g.text(1450, 720, "two machines, no leak", 17, DIM, a9, "center")


# ============================================================================
# IX — THE BILL
# ============================================================================
def act_bill(g, t, L):
    end = L.end()
    a0 = ramp(t, 0.0, 0.8) * (1 - ramp(t, L(1) - 0.2, L(1) + 0.5))
    if a0 > 0.01:
        base = 780
        g.rect(700, base - 430, 200, 430, mix(BG, ORANGE, 0.22), a0, 6)
        g.frame(700, base - 430, 200, 430, ORANGE, 1.6, a0, 6)
        g.rect(480, base - 5, 200, 5, mix(BG, BLUE, 0.5), a0, 2)
        g.frame(480, base - 9, 200, 14, BLUE, 1.0, a0 * 0.7, 2)
        g.text(580, base + 52, "64 B", 30, BLUE, a0, "center")
        g.text(800, base + 52, "7 856 B", 30, ORANGE, a0, "center")
        g.text(580, base - 46, "ECDSA", 20, BLUE, a0, "center")
        g.line(580, base - 30, 580, base - 8, BLUE, 1.0, a0 * 0.5)
        g.text(800, base - 476, "SLH-DSA", 20, ORANGE, a0, "center")
        g.text(1060, 500, "×122", 30, YELLOW, a0)
        g.line(960, 560, 1040, 500, YELLOW, 1.2, a0 * 0.5)

    a1 = ramp(t, 1.2, 2.0) * (1 - ramp(t, L(1) - 0.2, L(1) + 0.4))
    if a1 > 0.01:
        g.text(1260, 460, "sign", 22, DIM, a1)
        g.text(1440, 460, "~10$^{5}$ hashes", 24, SOFT, a1, "right")
        g.text(1260, 510, "verify", 22, DIM, a1)
        g.text(1440, 510, "~10$^{3}$", 24, SOFT, a1, "right")
        g.text(1260, 560, "size", 22, DIM, a1)
        g.text(1440, 560, "7 856 B", 24, SOFT, a1, "right")

    a2 = ramp(t, L(1) - 0.2, L(1) + 0.7) * (1 - ramp(t, L(2) - 0.2, L(2) + 0.4))
    if a2 > 0.01:
        rows = [("RSA", "factoring"), ("ECDSA", "discrete log"), ("lattices", "short vectors"),
                ("hash-based", "preimage + collision")]
        for i, (a_, b_) in enumerate(rows):
            yy = 290 + i * 110
            keep = i == 3
            g.rect(480, yy, 700, 84, mix(BG, GREEN if keep else DIM, 0.10 if keep else 0.04), a2, 8)
            g.frame(480, yy, 700, 84, GREEN if keep else FAINT, 1.6, a2, 8)
            g.text(520, yy + 54, a_, 28, GREEN if keep else DIM, a2)
            g.text(1140, yy + 54, b_, 22, GREEN if keep else FAINT, a2, "right")
        g.text(960, 790, "the assumption shrinks to one", 26, GREEN, ramp(t, L(1) + .4, L(1) + 1.0) * a2, "center")

    a3 = ramp(t, L(2) - 0.2, L(2) + 0.7) * (1 - ramp(t, L(3) - 0.3, L(3) + 0.2))
    if a3 > 0.01:
        g.text(960, 400, "$2^{256}$", 72, BLUE, a3, "center")
        g.text(960, 462, "Grover halves it", 24, DIM, a3, "center")
        g.arrow(960, 500, 960, 560, RED, 2, 12, a3)
        g.text(960, 640, "$2^{128}$", 72, YELLOW, a3, "center")
        g.text(960, 700, "still out of reach", 22, DIM, a3, "center")

    a_lat = ramp(t, L(3) - 0.2, L(3) + 0.7) * (1 - ramp(t, L(4) - 0.3, L(4) + 0.2))
    if a_lat > 0.01:
        g.text(640, 420, "格", 34, DIM, a_lat, "center")
        g.text(640, 480, "更小、更快", 26, SOFT, a_lat, "center")
        g.text(1280, 420, "基于哈希", 34, YELLOW, a_lat, "center")
        g.text(1280, 480, "更大、更慢", 26, SOFT, a_lat, "center")
        g.arrow(820, 450, 1080, 450, FAINT, 1.6, 10, a_lat * 0.6, dash=(8, 6), phase=-t * 40)
        g.text(960, 580, "但假设更老、更保守", 28, GREEN, a_lat, "center")

    a4 = ramp(t, L(4) - 0.2, L(4) + 0.7)
    if a4 > 0.01:
        g.text(960, 340, "not the fastest, or the smallest.", 30, TEXT, a4, "center")
        g.text(960, 420, "the ones you can still believe.", 36, YELLOW, a4, "center")


def act_close(g, t, L):
    end = L.end()
    a0 = ramp(t, 0.0, 0.8) * (1 - ramp(t, L(1) - 0.4, L(1) + 0.3))
    if a0 > 0.01:
        items = [("secret", 300, ORANGE), ("chain", 700, PURPLE), ("tree", 1100, BLUE), ("stack", 1500, GREEN)]
        for i, (nm, x, col) in enumerate(items):
            st = ramp(t, L(0) + 0.2 + i * 0.7, L(0) + 0.7 + i * 0.7) * a0
            if st <= 0.01:
                continue
            g.glow(x, 400, 120, col, 0.08 * st)
            g.rect(x - 100, 350, 200, 100, mix(BG, col, 0.10), st, 10)
            g.frame(x - 100, 350, 200, 100, col, 1.6, st, 10)
            g.text(x, 412, nm, 26, col, st, "center")
            if i < 3:
                g.arrow(x + 110, 400, x + 290, 400, FAINT, 1.4, 9, st * 0.5,
                        dash=(8, 6), phase=-t * 30)

    a1 = ramp(t, L(1) - 0.2, L(1) + 0.8) * (1 - ramp(t, L(2) - 0.4, L(2) + 0.3))
    if a1 > 0.01:
        g.text(960, 290, "commit  →  selective reveal", 30, SOFT, a1, "center")
        boxes = [
            ("Lamport", 140, 470, 220, 90, ORANGE, "2 choices"),
            ("WOTS$^+$", 520, 350, 240, 90, PURPLE, "ordered chain"),
            ("FORS", 520, 620, 240, 90, GREEN, "4 096 choices"),
            ("XMSS / LMS", 980, 350, 260, 90, BLUE, "stateful"),
            ("hypertree", 980, 620, 260, 90, BLUE, "stateless"),
        ]
        for nm, x, y, w, h, col, sub in boxes:
            st = ramp(t, L(1) + 0.2, L(1) + 0.9) * a1
            g.rect(x, y, w, h, mix(BG, col, 0.10), st, 10)
            g.frame(x, y, w, h, col, 1.6, st, 10)
            g.text(x + w / 2, y + 36, nm, 24, col, st, "center")
            g.text(x + w / 2, y + 68, sub, 17, DIM, st, "center")
        st = ramp(t, L(1) + 0.7, L(1) + 1.3) * a1
        g.arrow(360, 500, 518, 428, FAINT, 1.4, 9, st * 0.6, dash=(8, 6), phase=-t * 30)
        g.arrow(360, 540, 518, 665, FAINT, 1.4, 9, st * 0.6, dash=(8, 6), phase=-t * 30)
        g.arrow(762, 395, 978, 395, FAINT, 1.4, 9, st * 0.6, dash=(8, 6), phase=-t * 30)
        g.arrow(762, 665, 978, 665, FAINT, 1.4, 9, st * 0.6, dash=(8, 6), phase=-t * 30)
        g.text(960, 790, "a set of openings that walk from a message to a public root", 24,
               SOFT, a1, "center")

    a2 = ramp(t, L(2) - 0.3, L(2) + 0.6) * (1 - ramp(t, L(3) - 0.9, L(3) - 0.25))
    if a2 > 0.01:
        g.glow(960, 450, 200, BLUE, 0.12 * a2)
        S.hashbox(g, 960, 450, 100, a2, BLUE, "h", 0.06)
        g.text(960, 570, "no new mathematics", 30, DIM, a2, "center")

    a3 = ramp(t, L(3) + 0.05, L(3) + 0.8)
    if a3 > 0.01:
        g.text(960, 380, "A Signature From Nothing", 64, TEXT, a3, "center")
        g.text(960, 450, "hash-based cryptography, from first principles", 26, DIM, a3, "center")
        g.line(760, 505, 1160, 505, YELLOW, 2, a3 * 0.8)


