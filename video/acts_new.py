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
    a_h = ramp(t, 0.0, 0.9) * (1 - ramp(t, 6.0, 7.0))
    if a_h > 0.01:
        g.glow(960, 390, 220, BLUE, 0.22 * a_h)
        S.hashbox(g, 960, 390, 150, a_h, BLUE, "h", 0.08)
        g.text(960, 570, "hash-based signatures", 46, TEXT, ramp(t, 2.0, 3.0) * a_h, "center")
        g.text(960, 640, "a signature built from one function", 26, DIM,
               ramp(t, 3.2, 4.2) * a_h, "center")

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
    g.text(960, 740, "each step exists because the previous one failed", 26, DIM,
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
    a_s = ramp(t, L(1) - 0.2, L(1) + 0.6) * (1 - ramp(t, L(1) + 4.6, L(1) + 5.4))
    if a_s > 0.01:
        g.rect(250, 470, 210, 100, mix(BG, ORANGE, 0.15), a_s, 10)
        g.frame(250, 470, 210, 100, ORANGE, 2, a_s, 10)
        g.text(355, 542, "s", 40, ORANGE, a_s, "center")
        g.text(355, 442, "a secret", 22, ORANGE, a_s, "center")
        g.arrow(475, 520, 560, 520, ORANGE, 2, 12, a_s * 0.8,
                dash=(10, 7), phase=-t * 50)
    # the published hash
    a_h = ramp(t, L(1) + 1.4, L(1) + 2.2)
    if a_h > 0.01:
        g.rect(1080, 250, 520, 74, mix(BG, BLUE, 0.13), a_h, 9)
        g.frame(1080, 250, 520, 74, BLUE, 1.8, a_h, 9)
        g.text(1340, 300, "h(s) = 3c1a … 9e", 30, BLUE, a_h, "center")
        g.text(1340, 210, "published today", 22, DIM, a_h, "center")
    # open / verify
    a_o = ramp(t, L(1) + 3.6, L(1) + 4.4) * (1 - ramp(t, L(2) - 0.2, L(2) + 0.4))
    if a_o > 0.01:
        g.rect(720 - 110, 520 - 40, 220, 80, mix(BG, ORANGE, 0.2), a_o, 8)
        g.frame(720 - 110, 520 - 40, 220, 80, ORANGE, 2, a_o, 8)
        g.text(720, 546, "s", 34, ORANGE, a_o, "center")
        g.text(720, 630, "the hash matches", 24, GREEN, a_o, "center")
        S.check(g, 960, 470, 26, GREEN, a_o, 5)
    # lock
    a_l = ramp(t, L(2), L(2) + 0.6) * (1 - ramp(t, L(3), L(3) + 0.5))
    if a_l > 0.01:
        S.lock(g, 960, 560, 54, ORANGE, a_l)
        g.text(960, 660, "locked in, never exposed", 28, ORANGE, a_l, "center")
    # two demands
    a_d = ramp(t, L(3) + 0.4, L(3) + 1.1) * (1 - ramp(t, L(4) + 1.8, L(4) + 2.6))
    if a_d > 0.01:
        S.chip(g, 1080, 380, 540, 70, "only you could have signed", ORANGE, a_d, 25)
        S.chip(g, 1080, 470, 540, 70, "it opens to one message", PURPLE, a_d, 25)
        g.text(960, 760, "a signature is a commitment", 30, SOFT, a_d * 0.9, "center")
    # hand off
    a_e = ramp(t, L(4), L(4) + 0.8)
    if a_e > 0.01:
        g.text(960, 850, "the rest of this film: meet those two demands with hashes", 26,
               DIM, a_e * 0.9, "center")


# <<<ONEBIT>>>


# <<<LAMPORT>>>


# ============================================================================
# V — CHAINS
# ============================================================================
def act_chains(g, t, L):
    end = L.end()
    N = 16
    x0, cw, gap, y = 300, 78, 6, 420
    vals = hashchain(b"Lamport seed", N)

    def cx(i):
        return x0 + i * (cw + gap) + cw / 2

    # ---------------- A. the chain ---------------------------------------
    aA = 1 - ramp(t, L(9) - 1.0, L(9) - 0.2)
    if aA > 0.01:
        for i in range(N):
            st = ramp(t, L(1) + 0.1 + i * 0.03, L(1) + 0.45 + i * 0.03) * aA
            col = ORANGE if i == 0 else (BLUE if i == N - 1 else PURPLE)
            g.rect(cx(i) - cw / 2, y - cw / 2, cw, cw, mix(BG, col, 0.10), st, 8)
            g.frame(cx(i) - cw / 2, y - cw / 2, cw, cw, col, 1.5, st * 0.9, 8)
            g.text(cx(i), y + 7, value_label(vals[i]), 22, col, st, "center")
            g.text(cx(i), y + 68, str(i), 16, FAINT, st, "center")
        g.text(cx(0), y - 68, "secret", 21, ORANGE, ramp(t, L(3), L(3) + .6) * aA, "center")
        g.text(cx(N - 1), y - 68, "public key", 21, BLUE, ramp(t, L(3), L(3) + .6) * aA, "center")

        # steps forward
        a_step = ramp(t, L(2) - 0.1, L(2) + 0.5) * aA
        if a_step > 0:
            for i in range(3):
                g.arrow(cx(i) - cw / 2 - 2, y - 58, cx(i) + cw / 2 + 2, y - 58,
                        PURPLE, 1.6, 9, a_step * 0.8, dash=(7, 5), phase=-t * 50)
            g.text(cx(1), y - 96, "h", 22, PURPLE, a_step, "center")

        # sign digit 9, verifier walks to the end
        a9 = ramp(t, L(4) - 0.1, L(4) + 0.5) * aA
        if a9 > 0:
            g.rect(cx(9) - cw / 2 - 4, y - cw / 2 - 4, cw + 8, cw + 8,
                   mix(BG, YELLOW, 0.12), a9, 9)
            g.frame(cx(9) - cw / 2 - 4, y - cw / 2 - 4, cw + 8, cw + 8, YELLOW, 2, a9, 9)
            g.arrow(cx(9), y - cw / 2 - 20, cx(N - 1), y - cw / 2 - 20, GREEN, 1.8, 12,
                    a9 * 0.85, dash=(10, 6), phase=-t * 60)
            g.text((cx(9) + cx(N - 1)) / 2, y - cw / 2 - 34, "six more hashes", 20, GREEN, a9, "center")
            S.check(g, cx(N - 1), y - cw / 2 - 70, 18, GREEN, a9, 4)

        # leaking forward
        a_red = ramp(t, L(7) - 0.1, L(7) + 0.6) * aA
        if a_red > 0:
            for i in range(10, N):
                g.rect(cx(i) - cw / 2, y - cw / 2, cw, cw, mix(BG, RED, 0.18), a_red, 8)
                g.frame(cx(i) - cw / 2, y - cw / 2, cw, cw, RED, 1.5, a_red, 8)
            g.text((cx(10) + cx(15)) / 2, y + 96, "anyone can compute these", 20, RED, a_red, "center")
            for i in range(10, 13):
                g.arrow(cx(i), y - 6, cx(i + 1), y - 6, RED, 1.6, 8, a_red * 0.7)
            g.text(cx(12), y - 70, "forged at 12", 20, RED, ramp(t, L(8), L(8) + .5) * aA, "center")

        # the count
        a_c = ramp(t, L(5) + 0.2, L(5) + 1.0) * aA
        if a_c > 0:
            g.text(960, 760, "64 chains  ·  2 144 B signature  ·  35 values", 26, SOFT, a_c, "center")

    # ---------------- B. checksum ----------------------------------------
    aB = ramp(t, L(9) - 0.4, L(9) + 0.4) * (1 - ramp(t, end - 1.2, end - 0.3))
    if aB > 0.01:
        # 64 digit ticks
        for i in range(64):
            xx = 220 + i * 13
            col = YELLOW if i >= 61 else PURPLE
            g.rect(xx, 700, 8, 16 + 8 * (0.5 + 0.5 * math.sin(i)), mix(BG, col, .7), aB, 3)
        S.label(g, 220, 660, "64 message digits", DIM, 17, aB)
        S.label(g, 1010, 660, "3 checksum digits", YELLOW, 17, aB)
        # checksum digits
        for i in range(3):
            g.rect(1010 + i * 70, 686, 56, 60, mix(BG, YELLOW, 0.14), aB, 6)
            g.frame(1010 + i * 70, 686, 56, 60, YELLOW, 1.6, aB, 6)
            g.text(1038 + i * 70, 728, ["1", "3", "0"][i], 28, YELLOW, aB, "center")

        # the identity
        a_id = ramp(t, L(10) + 0.2, L(10) + 1.0) * aB
        if a_id > 0:
            g.text(960, 300, "Σ d  +  c  =  960", 44, SOFT, a_id, "center")
            g.text(960, 360, "64 digits × 15", 22, DIM, a_id, "center")
            g.text(960, 840, "the checksum is whatever makes the sum constant", 24, DIM, a_id, "center")

        # the borrow
        a_d = ramp(t, L(11) + 0.2, L(11) + 0.9) * aB
        if a_d > 0:
            g.text(300, 300, "digit 9 → 10", 30, GREEN, a_d)
            g.arrow(300, 320, 430, 320, GREEN, 2, 10, a_d)
            g.text(300, 380, "+1", 26, GREEN, a_d)
            g.text(300, 470, "checksum must lose 1", 26, RED, a_d)
        # 0x130 -> 0x12F
        a_x = ramp(t, L(12) - 0.2, L(12) + 0.6) * aB
        if a_x > 0:
            digits = ["1", "3", "0"] if t < L(12) + 2.6 else ["1", "2", "F"]
            for i in range(3):
                g.rect(1080 + i * 140, 420, 110, 120, mix(BG, TEXT, 0.05), a_x, 8)
                g.frame(1080 + i * 140, 420, 110, 120, FAINT, 1.4, a_x, 8)
                g.text(1135 + i * 140, 510, digits[i], 56, SOFT, a_x, "center")
            g.text(1280, 590, "0x130  →  0x12F", 26, DIM, a_x, "center")

        # allowed vs blocked
        a_v = ramp(t, L(13) + 0.2, L(13) + 1.0) * aB
        if a_v > 0:
            g.text(1360, 660, "0 → F", 28, GREEN, a_v, "center")
            g.text(1360, 700, "more hashing: allowed", 20, GREEN, a_v, "center")
            g.text(1210, 660, "3 → 2", 28, RED, a_v, "center")
            g.text(1160, 700, "backwards: a preimage", 20, RED, a_v, "center")
            S.cross(g, 1205, 745, 18, RED, a_v, 4)

    # ---------------- C. verdict -----------------------------------------
    aC = ramp(t, L(14) - 0.2, L(14) + 0.7)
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

    # ---------------- 0. too many keys ------------------------------------
    a0 = ramp(t, 0.0, 0.7) * (1 - ramp(t, L(1) - 0.2, L(1) + 0.5))
    if a0 > 0.01:
        for i in range(40):
            xx = 240 + (i % 20) * 72
            yy = 420 + (i // 20) * 90
            g.rect(xx, yy, 56, 40, mix(BG, ORANGE, 0.12), a0 * 0.8, 5)
        g.text(960, 700, "a billion public keys is not a public key", 30, TEXT, a0, "center")

    # ---------------- 1. leaves -------------------------------------------
    a1 = ramp(t, L(1) - 0.1, L(1) + 0.7)
    for i, x in enumerate(lx):
        st = ramp(t, L(1) + 0.2 + i * 0.08, L(1) + 0.6 + i * 0.08) * a1
        g.rect(x - 60, ly - 34, 120, 68, mix(BG, ORANGE, 0.13), st, 7)
        g.frame(x - 60, ly - 34, 120, 68, ORANGE, 1.4, st, 7)
        g.text(x, ly + 8, "L%d" % i, 22, ORANGE, st, "center")

    # ---------------- 2. tree grows ---------------------------------------
    a2 = ramp(t, L(2) - 0.2, L(2) + 0.7)
    for lvl, (ys, xs) in enumerate([(y1, l1), (y2, l2), (yr, [root])]):
        st = ramp(t, L(2) + 0.2 + lvl * 0.45, L(2) + 0.8 + lvl * 0.45) * a2
        if st <= 0.01:
            continue
        child_ys = [ly, y1, y2][lvl]
        child_xs = [lx, l1, l2][lvl]
        for i, x in enumerate(xs):
            a = child_xs[2 * i]
            b = child_xs[2 * i + 1]
            g.line((a + b) / 2 if lvl else a, child_ys - 36, x, ys + 4, BLUE, 1.4, st * 0.4)
            g.line(b, child_ys - 36, x, ys + 4, BLUE, 1.4, st * 0.4)
            g.circle(x, ys, 8 if lvl < 2 else 10, BLUE, st)
        if lvl == 2:
            g.glow(root, yr, 120, YELLOW, 0.18 * st)
            g.circle(root, yr, 12, YELLOW, st)
            g.text(root + 30, yr - 20, "root", 24, YELLOW, st)
    a_root = ramp(t, L(3) - 0.2, L(3) + 0.6)
    if a_root > 0.01:
        g.text(960, 200, "32 bytes. Forever.", 30, YELLOW, a_root, "center")
        g.rect(820, 150, 280, 46, mix(BG, YELLOW, 0.10), a_root, 8)
        g.frame(820, 150, 280, 46, YELLOW, 1.4, a_root, 8)
        g.text(960, 182, "public key", 20, YELLOW, a_root, "center")

    # ---------------- 4/5. the path ---------------------------------------
    a4 = ramp(t, L(4) - 0.2, L(4) + 0.7)
    if a4 > 0.01:
        # siblings of leaf 3
        sib = [(lx[2], ly), (l1[0], y1), (l2[1], y2)]
        for (x, yy) in sib:
            g.circle(x, yy, 13, PURPLE, a4)
            g.frame(x - 22, yy - 22, 44, 44, PURPLE, 1.4, a4 * 0.8, 5)
        g.text(200, 700, "leaf 3", 22, YELLOW, a4, "right")
        g.frame(lx[3] - 66, ly - 40, 132, 80, YELLOW, 2, a4, 8)
        a5 = ramp(t, L(5) - 0.2, L(5) + 0.7)
        if a5 > 0.01:
            for (x1, y1_, x2, y2_) in [(lx[3], ly, l1[1], y1), (l1[1], y1, l2[0], y2),
                                       (l2[0], y2, root, yr)]:
                g.arrow(x1, y1_ - 22, x2, y2_ + 22, GREEN, 2.2, 12, a5 * 0.9,
                        dash=(10, 6), phase=-t * 60)
            g.text(960, 860, "rebuild the leaf, then hash upward", 24, GREEN, a5, "center")
        a6 = ramp(t, L(6) - 0.2, L(6) + 0.6)
        if a6 > 0.01:
            S.check(g, root + 70, yr, 20, GREEN, a6, 4)
            g.text(root + 100, yr + 8, "≈ root", 22, GREEN, a6)

    # ---------------- 6/7. sizes -----------------------------------------
    a7 = ramp(t, L(7) - 0.2, L(7) + 0.7)
    if a7 > 0.01:
        g.text(960, 940, "+96 bytes, not a new key", 26, SOFT, a7, "center")
    a8 = ramp(t, L(8) - 0.2, L(8) + 0.7)
    if a8 > 0.01:
        g.text(1520, 420, "each level:", 22, DIM, a8, "right")
        g.text(1520, 460, "+32 B", 26, BLUE, a8, "right")
        g.text(1520, 500, "×2 signatures", 22, BLUE, a8, "right")
    a9 = ramp(t, L(9) - 0.2, L(9) + 0.7)
    if a9 > 0.01:
        g.text(960, 990, "height 10  ·  1 024 signatures  ·  2.5 KB", 24, DIM, a9, "center")


# ============================================================================
# VII — STATE
# ============================================================================
def act_state(g, t, L):
    end = L.end()
    a0 = ramp(t, 0.0, 0.8)
    # a signer
    def signer(x, y, label_, alpha, leaf=3):
        g.rect(x - 190, y - 110, 380, 220, mix(BG, TEXT, 0.03), alpha, 12)
        g.frame(x - 190, y - 110, 380, 220, FAINT, 1.4, alpha, 12)
        g.text(x, y - 78, label_, 22, DIM, alpha, "center")
        g.text(x, y + 10, "next = %d" % leaf, 44, YELLOW, alpha, "center")
        for i in range(8):
            xx = x - 160 + i * 45
            on = i == leaf
            g.rect(xx, y + 54, 32, 34, mix(BG, RED if on else DIM, 0.25 if on else 0.12),
                   alpha, 4)
            if on:
                g.frame(xx, y + 54, 32, 34, RED, 1.6, alpha, 4)
        g.text(x, y + 116, "leaf index", 17, DIM, alpha, "center")

    signer(680, 430, "signer", a0)
    a1 = ramp(t, L(1) - 0.2, L(1) + 0.6)
    if a1 > 0.01:
        g.text(680, 600, "the next unused leaf", 24, SOFT, a1, "center")
    a2 = ramp(t, L(2) - 0.2, L(2) + 0.6)
    if a2 > 0.01:
        g.text(680, 660, "a number, plus a memory", 26, ORANGE, a2, "center")
    a3 = ramp(t, L(3) - 0.2, L(3) + 0.6)
    if a3 > 0.01:
        g.text(680, 710, "the key is deterministic. the index is not.", 22, RED, a3, "center")

    # clone
    a4 = ramp(t, L(4) - 0.2, L(4) + 0.7)
    if a4 > 0.01:
        signer(1240, 430, "the clone", a4)
        g.arrow(860, 430, 1050, 430, DIM, 1.6, 12, a4 * 0.8, dash=(9, 7), phase=-t * 40)
        g.text(955, 392, "copy", 20, DIM, a4, "center")
    # both sign leaf 3
    a5 = ramp(t, L(5) - 0.2, L(5) + 0.6)
    if a5 > 0.01:
        for x in (680, 1240):
            g.frame(x - 170, 466, 340, 44, RED, 2, a5, 6)
        g.text(960, 300, "two signatures, one leaf", 30, RED, a5, "center")

    # the callback
    a6 = ramp(t, L(6) - 0.2, L(6) + 0.6)
    if a6 > 0.01:
        g.rect(300, 780, 1320, 170, mix(BG, RED, 0.06), a6, 14)
        g.frame(300, 780, 1320, 170, RED, 1.4, a6 * 0.7, 14)
        for i in range(8):
            xx = 400 + i * 150
            g.rect(xx, 820, 110, 80, mix(BG, RED, 0.22), a6, 8)
            g.frame(xx, 820, 110, 80, RED, 1.6, a6, 8)
        g.text(960, 936, "all eight secrets, again", 24, RED, a6, "center")

    # verdict
    a7 = ramp(t, L(7) - 0.2, L(7) + 0.7)
    if a7 > 0.01:
        S.chip(g, 300, 300, 380, 64, "firmware   ✓", GREEN, a7, 24)
        S.chip(g, 300, 380, 380, 64, "public account   ✗", RED, a7, 24)
        g.text(960, 1000, "nothing cryptographic failed. an index failed.", 26,
               mix(TEXT, DIM, 0.2), a7, "center")


# ============================================================================
# VIII — STATELESS
# ============================================================================
def act_stateless(g, t, L):
    end = L.end()

    # ---------------- A. derive -------------------------------------------
    aA = ramp(t, 0.0, 0.8) * (1 - ramp(t, L(6) - 0.8, L(6) + 0.2))
    if aA > 0.01:
        g.rect(200, 240, 260, 90, mix(BG, ORANGE, 0.14), aA, 10)
        g.frame(200, 240, 260, 90, ORANGE, 1.8, aA, 10)
        g.text(330, 300, "seed", 32, ORANGE, aA, "center")
        g.text(330, 210, "never leaves the signer", 19, DIM, aA, "center")

        g.rect(200, 370, 260, 90, mix(BG, BLUE, 0.12), aA, 10)
        g.frame(200, 370, 260, 90, BLUE, 1.8, aA, 10)
        g.text(330, 430, "address", 30, BLUE, aA, "center")
        g.text(330, 480, "tree index · leaf index", 18, DIM, aA, "center")

        S.hashbox(g, 640, 350, 110, aA, PURPLE, "PRF", 0.06)
        g.arrow(470, 285, 575, 330, ORANGE, 1.8, 11, aA, dash=(9, 6), phase=-t * 50)
        g.arrow(470, 415, 575, 380, BLUE, 1.8, 11, aA, dash=(9, 6), phase=-t * 50)
        g.arrow(700, 350, 790, 350, PURPLE, 2, 12, aA, dash=(9, 6), phase=-t * 50)
        g.rect(800, 300, 250, 100, mix(BG, ORANGE, 0.14), aA, 10)
        g.frame(800, 300, 250, 100, ORANGE, 1.8, aA, 10)
        g.text(925, 368, "secret", 28, ORANGE, aA, "center")

        # message -> address
        a3 = ramp(t, L(3) - 0.2, L(3) + 0.7) * aA
        if a3 > 0.01:
            g.rect(200, 640, 200, 80, mix(BG, YELLOW, 0.10), a3, 8)
            g.frame(200, 640, 200, 80, YELLOW, 1.6, a3, 8)
            g.text(300, 692, "message", 26, YELLOW, a3, "center")
            S.hashbox(g, 560, 680, 80, a3, BLUE, "h", 0.05)
            g.arrow(410, 680, 512, 680, BLUE, 1.8, 10, a3, dash=(8, 6), phase=-t * 50)
            g.text(830, 690, "tree / leaf address", 24, BLUE, a3)
            g.arrow(610, 680, 700, 680, BLUE, 1.8, 10, a3, dash=(8, 6), phase=-t * 50)
            g.text(830, 730, "the verifier computes it too", 19, DIM, a3)

        # huge tree hint
        a4 = ramp(t, L(4) - 0.2, L(4) + 0.8) * aA
        if a4 > 0.01:
            for i in range(6):
                for j in range(4):
                    xx = 1200 + i * 100
                    yy = 250 + j * 90
                    g.circle(xx, yy, 2.2, FAINT, a4 * 0.45)

    # ---------------- B. hypertree ---------------------------------------
    aB = ramp(t, L(6) - 0.2, L(6) + 0.7) * (1 - ramp(t, L(8) - 0.6, L(8) + 0.2))
    if aB > 0.01:
        for lay in range(3):
            yy = 700 - lay * 150
            for i in range(8):
                xx = 520 + i * 110
                g.circle(xx, yy, 3.2, BLUE, aB * 0.7)
            g.circle(960, yy - 55, 5, YELLOW if lay == 2 else BLUE, aB)
            g.line(520, yy - 55, 960, yy - 55, BLUE, 1.2, aB * 0.3)
        g.text(1520, 640, "7 layers", 24, DIM, aB, "right")
        g.text(960, 250, "roots signed by the layer above", 24, SOFT, aB, "center")

    # ---------------- C. FORS --------------------------------------------
    aC = ramp(t, L(8) - 0.2, L(8) + 0.7) * (1 - ramp(t, L(12) - 0.4, L(12) + 0.3))
    if aC > 0.01:
        for i in range(7):
            x = 300 + i * 210
            for k in range(4):
                g.circle(x, 600 + k * 46, 3.0, PURPLE, aC * 0.5)
            g.line(x - 60, 738, x, 600, PURPLE, 1.2, aC * 0.35)
            g.line(x + 60, 738, x, 600, PURPLE, 1.2, aC * 0.35)
            g.circle(x, 738, 4.5, YELLOW, aC)
            g.circle(x - 60, 738, 2.5, PURPLE, aC * 0.7)
            g.circle(x + 60, 738, 2.5, PURPLE, aC * 0.7)
        g.text(960, 810, "14 FORS trees  ·  one path opened in each", 22, PURPLE, aC, "center")
        g.text(960, 870, "roots → 16 bytes", 26, BLUE, ramp(t, L(10), L(10) + .6) * aC, "center")

    # ---------------- D. the bill ----------------------------------------
    aD = ramp(t, L(12) - 0.2, L(12) + 0.7)
    if aD > 0.01:
        y = 360
        segs = [("R", 16, YELLOW), ("FORS", 2912, PURPLE), ("hypertree", 4928, BLUE)]
        x = 300
        total = 7856
        for name, val, col in segs:
            w = 1300 * val / total
            g.rect(x, y, max(w, 6), 80, mix(BG, col, 0.25), aD, 6)
            g.frame(x, y, max(w, 6), 80, col, 1.4, aD, 6)
            g.text(x + max(w, 6) / 2, y + 52, "%d B" % val if w > 90 else "", 22, TEXT, aD, "center")
            x += max(w, 6)
        g.text(300, 320, "R", 20, YELLOW, aD)
        g.text(1030, 320, "FORS", 20, PURPLE, aD)
        g.text(1300, 320, "hypertree", 20, BLUE, aD)

        a_ar = ramp(t, L(13) - 0.2, L(13) + 0.7) * aD
        if a_ar > 0.01:
            g.text(960, 560, "16 × ( 1 + 14×13 + 7×44 )", 40, SOFT, a_ar, "center")
            g.text(960, 630, "= 16 × 491", 30, DIM, a_ar, "center")
        a_fin = ramp(t, L(14) - 0.2, L(14) + 0.8) * aD
        if a_fin > 0.01:
            g.glow(960, 740, 300, YELLOW, 0.12 * a_fin)
            g.text(960, 760, "7 856 B", 88, YELLOW, a_fin, "center")

    # ---------------- E. stateless ---------------------------------------
    aE = ramp(t, L(15) - 0.2, L(15) + 0.7)
    if aE > 0.01:
        g.text(960, 340, "SLH-DSA", 56, YELLOW, aE, "center")
        g.text(960, 400, "the standard's small variant", 24, DIM, aE, "center")
        g.text(960, 500, "no counter anywhere", 34, GREEN, aE, "center")
        # two machines, same message
        for x in (760, 1160):
            g.rect(x - 90, 600, 180, 100, mix(BG, BLUE, 0.10), aE, 8)
            g.frame(x - 90, 600, 180, 100, BLUE, 1.6, aE, 8)
            g.text(x, 660, "message", 20, BLUE, aE, "center")
        g.text(960, 760, "same message, two machines: nothing leaks", 22, SOFT, aE, "center")


# ============================================================================
# IX — THE BILL
# ============================================================================
def act_bill(g, t, L):
    end = L.end()
    a0 = ramp(t, 0.0, 0.8) * (1 - ramp(t, L(2) - 0.2, L(2) + 0.5))
    if a0 > 0.01:
        base = 780
        for (x, w, h, col, lab) in [(380, 260, 40, BLUE, "64 B"),
                                    (760, 260, 430, ORANGE, "7 856 B")]:
            g.rect(x, base - h, w, h, mix(BG, col, 0.22), a0, 8)
            g.frame(x, base - h, w, h, col, 1.6, a0, 8)
            g.text(x + w / 2, base + 50, lab, 34, col, a0, "center")
        g.text(960, 900, "122× the size", 28, DIM, a0, "center")

    a1 = ramp(t, L(1) - 0.2, L(1) + 0.6) * (1 - ramp(t, L(2) - 0.2, L(2) + 0.4))
    if a1 > 0.01:
        g.text(1350, 380, "sign: 10$^5$ hashes", 24, SOFT, a1)
        g.text(1350, 430, "verify: 10$^3$", 24, SOFT, a1)

    a2 = ramp(t, L(2) - 0.2, L(2) + 0.7) * (1 - ramp(t, L(4) - 0.2, L(4) + 0.4))
    if a2 > 0.01:
        rows = [("RSA", "factoring"), ("ECDSA", "discrete log"), ("lattices", "short vectors"),
                ("hash-based", "preimage + collision")]
        for i, (a_, b_) in enumerate(rows):
            yy = 300 + i * 110
            keep = i == 3
            g.rect(500, yy, 620, 84, mix(BG, GREEN if keep else DIM, 0.10 if keep else 0.04), a2, 8)
            g.frame(500, yy, 620, 84, GREEN if keep else FAINT, 1.6, a2, 8)
            g.text(540, yy + 54, a_, 28, GREEN if keep else DIM, a2)
            g.text(1100, yy + 54, b_, 22, GREEN if keep else FAINT, a2, "right")
        g.text(960, 800, "the assumption shrinks to one", 26, GREEN, ramp(t, L(3), L(3) + .6) * a2, "center")

    a3 = ramp(t, L(4) - 0.2, L(4) + 0.7)
    if a3 > 0.01:
        g.text(960, 420, "$2^{256}$", 70, BLUE, a3, "center")
        g.text(960, 480, "Grover halves it", 26, DIM, a3, "center")
        g.arrow(960, 510, 960, 570, RED, 2, 12, a3)
        g.text(960, 640, "$2^{128}$", 70, YELLOW, a3, "center")
        g.text(960, 700, "still out of reach", 24, DIM, a3, "center")

    a4 = ramp(t, L(5) - 0.2, L(5) + 0.7)
    if a4 > 0.01:
        g.text(960, 300, "hash-based signatures are not the fastest, or the smallest.", 30, TEXT, a4, "center")
        g.text(960, 380, "they are the ones you can still believe.", 34, YELLOW, a4, "center")


# ============================================================================
# X — CLOSE
# ============================================================================
def act_close(g, t, L):
    end = L.end()
    # rebus
    a0 = ramp(t, 0.0, 0.8)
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

    # the chain, with what each step cost
    a1 = ramp(t, L(1) - 0.2, L(1) + 0.8)
    if a1 > 0.01:
        names = ["Lamport", "WOTS$^+$", "Merkle", "SLH-DSA"]
        sizes = ["8 KB", "2 144 B", "2 500 B", "7 856 B"]
        for i, (nm, sz) in enumerate(zip(names, sizes)):
            x = 300 + i * 400
            g.text(x, 660, nm, 28, BLUE, a1, "center")
            g.text(x, 700, sz, 22, DIM, a1, "center")
            if i < 3:
                g.line(x + 120, 650, x + 280, 650, FAINT, 1.2, a1 * 0.4)
        g.text(960, 800, "a set of openings that walk from a message to a public root", 26,
               SOFT, a1, "center")

    a2 = ramp(t, L(2) - 0.2, L(2) + 0.7)
    if a2 > 0.01:
        g.glow(960, 470, 200, BLUE, 0.12 * a2)
        S.hashbox(g, 960, 470, 100, a2, BLUE, "h", 0.06)
        g.text(960, 590, "no new mathematics", 30, DIM, a2, "center")

    a3 = ramp(t, L(3) - 0.2, L(3) + 0.8)
    if a3 > 0.01:
        g.text(960, 360, "A Signature From Nothing", 64, TEXT, a3, "center")
        g.text(960, 440, "hash-based cryptography, from first principles", 26, DIM, a3, "center")
        g.line(760, 500, 1160, 500, YELLOW, 2, a3 * 0.8)
