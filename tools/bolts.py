"""Lightning and the dark, for every tool that paints an element: their colours, and the two lines they are made of.
zig: a line that breaks instead of bending. wisp: one that comes apart as it goes."""
import math
import numpy as np
from pixels import ramp
from fine import more
sin, cos, pi = math.sin, math.cos, math.pi
VOLT = more(ramp('#3a2206', '#8a5208', '#e09a10', '#ffd52a', '#fff48a', '#ffffff')); SPARK = ramp('#ffd52a', '#fff48a', '#ffffff')
ARC = more(ramp('#1c1c64', '#3c48d0', '#7c9cff', '#ffe040', '#fff9b0', '#ffffff')); SPARK_X = ramp('#9cb4ff', '#fff6a0', '#ffffff')
DARK = more(ramp('#0c0618', '#22103c', '#44207a', '#7a44c4', '#b884f4', '#ecd8ff')); GLOAM = ramp('#a064f0', '#d0a4ff', '#f8ecff')
VOID = more(ramp('#0a030a', '#2c0820', '#6c1240', '#c42c68', '#ff7ca4', '#ffe6ee')); GLOAM_X = ramp('#f0508c', '#ff9cbc', '#fff0f4')
SAGE = more(ramp('#1c343c', '#3e6a74', '#74a8a8', '#b4dcd4', '#ecfaf4', '#ffffff')); COPPER = more(ramp('#2c1610', '#6a3218', '#b0602c', '#e89c54', '#ffdca4'))
def zig(p, q, n, amp, r):
    p, q = np.array(p, float), np.array(q, float); d = q - p; m = np.array([-d[1], d[0]]) / (np.hypot(*d) or 1); return [p] + [p + d * ((i + r.uniform(-.25, .25)) / n) + m * amp * (1 if i % 2 else -1) * r.uniform(.45, 1) for i in range(1, n)] + [q]
def finer(P, k=.20): # every piece of it broken once more, or twice if it is long; always the same way for the same bolt
    Q = [np.array(P[0], float)]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.hypot(*d); m = np.array([-d[1], d[0]]); n = 0 if L < 5 else 1 if L < 14 else 3; h = lambda j: (math.sin(a[0] * 12.99 + a[1] * 78.23 + i * 3.7 + j * 9.1) * 43758.5453) % 1 - .5
        for j in range(n): u = (j + 1) / (n + 1) + .16 * h(j + 5) / (n + 1); Q.append(a + d * u + m * k * 2 * h(j) * (1 if n == 1 else .7))
        Q.append(b)
    return Q
def bolt(c, P, w, ram=VOLT, lit=SPARK, base=.6): # dark at the edge, white in the middle
    P = finer(P)
    if w > 1.0: # and pieces that leave it
        for i in range(2, len(P) - 1, 3):
            d = P[i] - P[i - 1]; g = math.atan2(d[1], d[0]) + (1 if i % 2 else -1) * .9; L = 3.2 + 2.6 * w * (1 - i / len(P)); e = P[i] + np.array([cos(g), sin(g)]) * L; T = [P[i], (P[i] + e) / 2 + np.array([-sin(g), cos(g)]) * L * .2, e]; c.tex = None; c.tube(T, [w * .5 + .6, w * .4 + .5, .4], ram[1:3], base=.4); c.tube(T, [w * .45, w * .3, .3], ram[2:5], base=base)
    n = len(P); W = np.linspace(w, w * .35, n); c.tex = None; c.tube(P, W + .9, ram[1:3], base=.4); c.tube(P, W, ram[2:5], base=base); c.tube(P, np.maximum(.35, W * .5), lit, True)
def fork(c, p, q, w, r, ram=VOLT, lit=SPARK, amp=6, n=7, twigs=3):
    P = zig(p, q, n, amp, r); d = np.array(q, float) - np.array(p, float)
    for k in range(twigs): a = P[1 + int(r.integers(n - 2))]; g = math.atan2(d[1], d[0]) + r.choice([-1, 1]) * r.uniform(.5, 1.0); L = np.hypot(*d) * r.uniform(.16, .3); bolt(c, zig(a, a + np.array([cos(g), sin(g)]) * L, 4, amp * .6, r), w * .5, ram, lit)
    bolt(c, P, w, ram, lit); return P
def wisp(c, p, a, L, w, t, ram=DARK, curl=1.0, base=.52): # smoke that knows where it is going
    P = [np.array(p, float)]; g = a
    for i in range(12): g = a + curl * sin(t + i * .55) * (.15 + i * .06); P.append(P[-1] + np.array([cos(g), sin(g)]) * L / 12)
    c.tube(P, [w * (1 - i / 13) ** .8 * (1 + .12 * sin(i * 1.7 + t)) + .2 for i in range(13)], ram, base=base); return P
def broken(p, q, r, amp=.15, least=4.5): # in half, and each half in half again
    P = [np.array(p, float), np.array(q, float)]; k = np.hypot(*(P[1] - P[0])) * amp
    while len(P) < 60 and np.hypot(*(P[1] - P[0])) > least:
        Q = [P[0]]
        for a, b in zip(P, P[1:]): d = b - a; m = np.array([-d[1], d[0]]) / (np.hypot(*d) or 1); Q += [a + d * r.uniform(.36, .64) + m * r.uniform(-1, 1) * k, b]
        P = Q; k *= .56
    return P
def strike(c, p, q, w, r, ram=VOLT, lit=SPARK, twigs=5, amp=.15): # a whole one: the way it went, all the ways it tried, and which of them was hottest
    P = broken(p, q, r, amp); d = np.array(q, float) - np.array(p, float); L = np.hypot(*d); g0 = math.atan2(d[1], d[0]); T = []; c.tex = None
    for _ in range(twigs):
        o = P[int(len(P) * r.uniform(.08, .85))]; g = g0 + r.choice([-1, 1]) * r.uniform(.4, 1.1); l = L * r.uniform(.14, .32); t = broken(o, o + np.array([cos(g), sin(g)]) * l, r, .18, 3.5); T.append((t, .42)); h = t[len(t) // 2]; g += r.choice([-1, 1]) * .8; T.append((broken(h, h + np.array([cos(g), sin(g)]) * l * .5, r, .2, 3.5), .26))
    way = lambda P, a, b: [max(.32, v) for v in np.linspace(a, b, len(P))]
    for t, k in T: c.tube(t, way(t, w * k + .7, .5), ram[1:3], base=.4)
    c.tube(P, way(P, w + 1, w * .3 + .6), ram[1:3], base=.4)
    for t, k in T: c.tube(t, way(t, w * k, .3), ram[2:5], base=.6)
    c.tube(P, way(P, w, w * .3), ram[3:], base=.66); c.tube(P, way(P, w * .55, w * .2), lit, True); return P
