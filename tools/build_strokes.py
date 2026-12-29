"""
The mark a blow leaves in the air: assets/sprites/strokes_<element>.png, one row a kind of blow, six pictures each.
A stroke is there whole in the first picture, never growing; then its tail goes, then it comes apart into pieces of
what it is made of: tongues of flame, drops, leaves, ribbons of air. Flat colours, hard edges, a dark twin behind.
Usage: python tools/build_strokes.py
"""
import math, os, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sprites'); W, H, OX, OY, F = 240, 176, 104, 104, 3
KINDS = ['over', 'under', 'thrust', 'turn', 'rise', 'fall']
PAL = { # the dark twin, deep, middle, light, the core
    'fire': ('#5a1518', '#c23a1c', '#f0802a', '#ffd070', '#fff6d8'), 'water': ('#0a1c48', '#1448a0', '#2a86dc', '#8ce4f0', '#ffffff'),
    'grass': ('#28341e', '#56662e', '#8f9a44', '#d4d47c', '#fbf6cc'), 'wind': ('#6a5c84', '#a89cb4', '#dcd2c8', '#fbf0dc', '#ffffff'),
    'azure': ('#1c2280', '#3558f0', '#78a8ff', '#ff9a3c', '#ffe9b0'), 'abyss': ('#0a2050', '#146c98', '#2cc4d4', '#a0fcf4', '#ffffff'),
    'elder': ('#4a3428', '#86703c', '#d89098', '#f8ccd0', '#fff6f0'), 'gale': ('#2c4a54', '#5c949c', '#9cd0cc', '#dcf4ec', '#ffffff'),
    'volt': ('#4a2c08', '#c87c0c', '#ffc81e', '#fff07a', '#ffffff'), 'arc': ('#2a2c8c', '#5a78ff', '#ffd21e', '#fff6a0', '#ffffff'),
    'soul': ('#1a0e3c', '#4a2ca8', '#8a78f0', '#c0f0ec', '#ffffff'), 'soulx': ('#2c0420', '#a01c6c', '#ff6ca8', '#ffd0a0', '#ffffff'), 'reapx': ('#12040e', '#5c0e34', '#c42c68', '#ff86ac', '#ffeef4'),
    'reap': ('#120a22', '#3c1c70', '#7c44c8', '#c89af8', '#f8ecff'), 'dark': ('#120a22', '#3c1c70', '#7c44c8', '#c89af8', '#f8ecff'), 'void': ('#12040e', '#5c0e34', '#c42c68', '#ff86ac', '#ffeef4')}
R = np.random.default_rng(5); T = R.random((97, 97)); YY, XX = np.mgrid[0:H * F, 0:W * F].astype(np.float32); XX = (XX + .5) / F - OX; YY = (YY + .5) / F - OY
def soft(a, b):
    i, j = np.floor(a).astype(int), np.floor(b).astype(int); u, v = a - i, b - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); t = lambda p, q: T[q % 97, p % 97]
    return (t(i, j) * (1 - u) + t(i + 1, j) * u) * (1 - v) + (t(i, j + 1) * (1 - u) + t(i + 1, j + 1) * u) * v


class Path:
    """A line with a thickness: every pixel knows how far along it is (u), and how far across (v, + is the leading side)."""
    def __init__(self, fn, wide, head=.35, flip=1, tail=1.1, n=130):
        self.fn, self.wide, self.head, self.tail, self.flip = fn, wide, head, tail, flip; u = np.linspace(0, 1, n); P = np.array([fn(q) for q in u]); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; self.P, self.D = P, D
        best = np.full(XX.shape, 1e9, np.float32); self.u = np.zeros_like(XX); self.o = np.zeros_like(XX)
        for k in range(n):
            dx, dy = XX - P[k, 0], YY - P[k, 1]; d = dx * dx + dy * dy; m = d < best; best[m] = d[m]; self.u[m] = u[k]; self.o[m] = (dx * D[k, 1] - dy * D[k, 0])[m]
        self.w = self.thick(self.u); self.v = flip * self.o / np.maximum(self.w, .01); self.v[(self.u <= 0) | (self.u >= 1)] = 9
    def thick(self, u): m = self.tail / (self.tail + self.head); return self.wide * np.power(np.clip(u, 0, 1), self.tail) * np.power(np.clip(1 - u, 0, 1), self.head) / (m ** self.tail * (1 - m) ** self.head)
    def at(self, u): k = int(np.clip(u, 0, 1) * (len(self.P) - 1)); return self.P[k], self.D[k]


def arc(a0, a1, rx, ry, cx=0, cy=0, lean=0.):
    c, s = math.cos(lean), math.sin(lean)
    def f(u): a = math.radians(a0 + (a1 - a0) * u); x, y = math.cos(a) * rx, math.sin(a) * ry; return cx + x * c - y * s, cy + x * s + y * c
    return f
def line(a, b, bow=0): return lambda u: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + bow * math.sin(u * math.pi))
SHAPES = { # (path, how thick, blunt or sharp at the head)
    'over': [(arc(-168, 38, 82, 72, 6, 4), 18, .4)],
    'under': [(arc(150, -62, 80, 58, 8, -8), 17, .4, -1)],
    'thrust': [(line((-14, 4), (118, -3), -6), 11, .5), (line((10, 17), (84, 11), 4), 4.5, .8, -1), (line((26, -17), (96, -14), -3), 3.5, .8)],
    'turn': [(arc(186, 352, 92, 22, 0, -18, -.10), 8, .7), (arc(172, -8, 98, 27, 0, 4, -.10), 14, .5, -1)],
    'rise': [(arc(158, -40, 50 - i * 5, 17, 27 + i * 2, 24 - i * 30, -.42), 13 - i * 1.7, .5, -1) for i in range(4)],
    'fall': [(arc(-160, 42, 84, 66, 4, -10), 25, .3)]}


def body(fam, p, t, k):
    """The stuff of it, as tones 1..5. t: how much of it has gone."""
    u, v = p.u, p.v; o = np.zeros(XX.shape, np.uint8); n = soft(u * 13 + k * 7, v * 2.6 + 20 + k); live = (.62 * u + .38 * n > t * 1.02) if t > 0 else np.ones(XX.shape, bool)
    if fam == 'fire': # long tongues on the side it came from, hot where it is going
        saw = (u * 7.5 + v * .9 + .7 * soft(u * 5, v * 0 + k)) % 1; tooth = -.30 - 1.15 * np.power(saw, 1.3); m = (v < 1) & (v > tooth); q = v + (n - .5) * .5; o[m] = 2; o[m & (q > -.42)] = 3; o[m & (q > .1)] = 4; o[m & (q > .5) & (u > .3)] = 5
    elif fam == 'water': # three currents wound side by side with the dark showing between them, and claws of foam reaching off the edge that leads
        m = np.zeros(XX.shape, bool); wob = .16 * np.sin(u * 15 + k) * np.clip(u * 2, 0, 1)
        for c, h, a, z in ((-.70, .24, .10, 2), (-.16, .27, .03, 3), (.46, .36, .0, 3)): q = np.abs(v - c - wob * (1 if z == 2 else .6)); s_ = (q < h * np.clip((u - a) * 7, 0, 1) * np.clip((1 - u) * 9, .3, 1)); o[s_] = z; o[s_ & (q < h * .34) & (np.sin(u * 40 + v * 6 + k) > -.35)] = z + 1; m |= s_
        saw = (u * 8.5 - (v - .8) * .62 + .3 * soft(u * 6 + k, v * 0)) % 1; claw = .80 + .95 * np.power(saw, 1.7) * np.clip((u - .22) * 3.4, 0, 1) * np.clip((1.02 - u) * 7, 0, 1); f_ = (v > .60) & (v < claw); o[f_] = 5; o[f_ & (v < .72)] = 4; edge = (v >= claw) & (v < claw + .16) & (u > .2) & (u < .97); o[edge & (o == 0)] = 1; gap = (np.abs(v) < .74) & (o == 0) & (u > .12) & (u < .94); o[gap] = 1
    elif fam == 'wind': # threads of it, side by side, none as long as the next
        m = np.zeros(XX.shape, bool)
        for c, h, a, b, z in ((-.95, .11, .30, .80, 2), (-.52, .15, .12, .93, 3), (-.02, .13, .36, .97, 4), (.40, .12, .02, .90, 3), (.82, .25, .10, 1., 5)):
            e = (u > a) & (u < b); h = h * np.clip(np.minimum(u - a, b - u) * 9, 0, 1); s = e & (np.abs(v - c) < h); o[s] = z; m |= s
        s = (v > -.7) & (v < .82) & (u > .42) & (u < .96) & (n > .52); o[s & (o == 0)] = 1
    elif fam == 'volt': # three lines that break instead of bending, and what jumps between them
        saw = lambda q, z: 2 * np.abs(((q * z) % 1) * 2 - 1) - 1; m = np.zeros(XX.shape, bool)
        for c, z, a, h, ph in ((-.62, 6.2, .22, .16, .3), (.0, 7.4, .40, .20, .0), (.62, 5.3, .26, .24, .6)):
            mid = c + a * saw(u + ph * .1 + k * .13, z) + .12 * saw(u * 1.0 + k, z * 3.1); h = h * np.clip(np.minimum(u * 6, (1 - u) * 8), .15, 1); q = np.abs(v - mid); o[(q < h * 1.9) & (o < 2)] = 2; o[q < h * 1.25] = 3; o[(q < h * .8)] = 4; o[q < h * .42] = 5
        for x in range(5): c = .16 + .17 * x + .03 * math.sin(k * 3 + x); q = np.abs(u - c - .03 * saw(v * .5 + x, 2.4)); s_ = (q < .006) & (np.abs(v) < .9); o[s_ & (o < 4)] = 4
    elif fam == 'dark': # a piece cut out of the light: nothing in the middle of it, and an edge that hurts to look at
        rag = -.55 - .85 * n * np.clip(1.25 - u, 0, 1); m = (v < 1) & (v > rag); o[m] = 1; o[m & (soft(u * 22 + k, v * 3 + 5) > .63)] = 2; o[m & (v > .30 + .3 * (n - .5))] = 2; o[m & (v > .58)] = 3; o[m & (v > .78) & (u > .08)] = 4; o[m & (v > .90) & (u > .25)] = 5
        thread = (np.abs(v + .15 + .35 * np.sin(u * 9 + k)) < .07) & (u > .2) & (u < .9); o[thread & m] = 3
    o[~live] = 0; return o


def leaf(o, x, y, a, L, w, tone): # one leaf, sharp both ends, light on one side of the rib
    dx, dy = XX - x, YY - y; s = (dx * math.cos(a) + dy * math.sin(a)) / L + .5; q = (-dx * math.sin(a) + dy * math.cos(a)); inn = (s > 0) & (s < 1); h = w * np.sin(np.pi * np.power(np.clip(s, 0, 1), .75)); m = inn & (np.abs(q) < h); o[m] = np.where(q[m] < -h[m] * .1, tone + 1, tone); o[m & (np.abs(q) < .55) & (s < .85)] = min(5, tone + 2)
def leaves(o, p, t, k, go):
    n = max(5, int(np.linalg.norm(np.diff(p.P, axis=0), axis=1).sum() / 11)); r = np.random.default_rng(40 + k)
    for lay in (0, 1):
        for i in range(n):
            u = (i + .4 + lay * .45) / n; gone = r.random() * .5 + u * .62; j = r.random(3)
            if gone < t: continue
            (x, y), (dx, dy) = p.at(u); w = float(p.thick(np.array(u))); a = math.atan2(dy, dx) + (j[0] - .5) * .5 + (-.42 if lay == 0 else .30) + go * (j[1] - .5) * 2.4; side = (-.42 if lay == 0 else .3) * w
            x += dy * side + dx * go * 16 * j[2] + dy * go * 14 * (j[0] - .2); y += -dx * side + dy * go * 14 * j[2] + go * go * 14 * j[1]
            leaf(o, x, y, a, (16 + w * 1.3) * (1 - .42 * go), max(1.8, w * .36) * (1 - .3 * go), 2 if lay == 0 else 3)
def pieces(o, fam, p, go, k, n): # what is left flying when the shape has gone
    r = np.random.default_rng(90 + k)
    for i in range(n):
        u = .3 + .7 * r.random(); (x, y), (dx, dy) = p.at(u); w = float(p.thick(np.array(u))); s = (r.random() * 2 - 1) * w; j = r.random(4); d = 6 + 26 * go * (.4 + j[0]); x += dy * s + dx * d; y += -dx * s + dy * d; z = (1.2 - go) * (2.2 + 4.6 * j[1] ** 2)
        if z < .5: continue
        if fam == 'fire': y -= go * 22 * j[2]; leaf(o, x, y, math.atan2(dy - .6 * go, dx), z * 4.2, z * .62, 2 + (j[3] > .5))
        elif fam == 'water': y += go * go * 34 * j[2]; leaf(o, x, y, math.atan2(dy + .7 * go, dx), z * 3.4, z * .55, 3 + (j[3] > .45)) # spray, not bubbles
        elif fam == 'volt': g_ = math.atan2(dy, dx) + (j[3] - .5) * 2.2; [leaf(o, x + math.cos(g_ + q) * z * 1.6 * e, y + math.sin(g_ + q) * z * 1.6 * e, g_ + q, z * 3.0, z * .34, 4) for e, q in ((-1, .55), (1, -.55))]
        elif fam == 'dark': y -= go * 16 * j[2]; leaf(o, x, y, math.atan2(dy - .5 * go, dx) + (j[2] - .5), z * 4.0, z * .8, 1 + (j[3] > .4)); leaf(o, x, y, math.atan2(dy - .5 * go, dx), z * 2.2, z * .2, 4)
        elif fam == 'wind': leaf(o, x + dx * 8, y, math.atan2(dy, dx), z * 6.5, z * .26, 3)


BOLTS = { # from, to, and how far it wanders; the first is the thickest
    'over': [((-30, -66), (74, 18), 15), ((-6, -74), (92, -8), 11)], 'under': [((-26, 58), (76, -40), 15), ((2, 62), (92, -10), 11)], 'thrust': [((-20, 2), (122, -4), 13), ((-4, 12), (96, 22), 8), ((-4, -10), (96, -30), 8)],
    'turn': [((0, -8), (96 * math.cos(a), -8 + 34 * math.sin(a)), 8) for a in np.arange(7) * 2 * math.pi / 7 + .2], 'rise': [((14, 60), (30, -96), 15), ((-6, 58), (4, -40), 9), ((34, 58), (54, -50), 9)], 'fall': [((-14, -98), (52, 58), 17), ((52, 58), (112, 46), 7), ((52, 58), (-6, 50), 7)]}
def jag(a, b, amp, r, n): # broken in half, and each half in half again: large bends with small ones on them
    P = [np.array(a, float), np.array(b, float)]; k = amp * 1.15
    while len(P) < n * 3 and np.hypot(*(P[1] - P[0])) > 5:
        Q = [P[0]]
        for p, q in zip(P, P[1:]): d = q - p; m = np.array([-d[1], d[0]]) / (np.hypot(*d) or 1); Q += [p + d * r.uniform(.36, .64) + m * r.uniform(-1, 1) * k, q]
        P = Q; k *= .56
    return P
def seg(o, P, w0, w1, tone): # a broken line, thick to thin, lit from inside
    L = len(P) - 1
    for i in range(L):
        a, b = P[i], P[i + 1]; d = b - a; q = max(1e-6, d @ d); t = np.clip(((XX - a[0]) * d[0] + (YY - a[1]) * d[1]) / q, 0, 1); w = w0 + (w1 - w0) * (i + t) / L; k = np.hypot(XX - a[0] - d[0] * t, YY - a[1] - d[1] * t)
        for lim, z in ((w + 1.5, 1), (w + .5, 2), (w * .74, 3), (w * .5, 4), (w * .28, 5)): m = (k < lim) & (o < min(z, tone)); o[m] = min(z, tone)
def struck(kind, f):
    o = np.zeros(XX.shape, np.uint8); r = np.random.default_rng(KINDS.index(kind) * 31 + f * 7 + 3); go = (0, .12, .3, .5, .72, .9)[f]
    for k, (a, b, amp) in enumerate(BOLTS[kind]):
        w = (4.2 if k == 0 or kind == 'turn' else 2.6) * (1.25 - go); P = jag(a, b, amp * 1.5, r, 7 if kind != 'turn' else 5)
        if f >= 4: # it has gone; pieces of it have not noticed
            for i in range(len(P) - 1):
                if (i // 3 + k + f) % 2 and (i + f) % 4: seg(o, [P[i], P[i + 1]], w * (.9 - .5 * i / len(P)), .5, 5)
            continue
        seg(o, P, w, w * .35, 5)
        way_ = math.atan2(b[1] - a[1], b[0] - a[0])
        for i in range(1, len(P) - 1): # twigs, and twigs of twigs
            if r.random() < (.42 if k == 0 else .26):
                g = way_ + r.choice([-1, 1]) * r.uniform(.4, 1.1); L = r.uniform(14, 36) * (1.2 - go); T = jag(P[i], P[i] + np.array([math.cos(g), math.sin(g)]) * L, L * .2, r, 3); seg(o, T, w * .40, .3, 5)
                if L > 20: q = T[len(T) // 2]; g += r.choice([-1, 1]) * .8; seg(o, jag(q, q + np.array([math.cos(g), math.sin(g)]) * L * .45, 3, r, 2), w * .26, .3, 4)
        if f < 3: e = P[-1]; [seg(o, [e, e + np.array([math.cos(g), math.sin(g)]) * (9 if f else 14)], w * .6, .3, 5) for g in np.arange(6) * 1.047 + r.uniform(0, 1)] # where it lands
    if f == 0: o = np.where(o > 1, 5, o)
    return o
RAKES = {'over': (line((-14, -58), (96, 34), -16), 25), 'under': (line((-12, 46), (94, -44), 14), -25), 'thrust': (line((-8, 0), (112, -2), -5), 19), 'turn': (arc(186, -14, 90, 30, 0, -2, -.10), -8), 'rise': (line((22, 52), (44, -78), 0), 23), 'fall': (line((8, -80), (78, 52), -10), 27)}
RP = {}
def raked(kind, f): # four fingers, one after another, and what they leave open
    o = np.zeros(XX.shape, np.uint8); fn, gap = RAKES[kind]; r = np.random.default_rng(KINDS.index(kind) + 5); t0 = (0, 0, .22, .46, .70, .9)[f]
    for k in range(4):
        off = (k - 1.5) / 1.5 * gap; lag = .10 * abs(k - 1); key = (kind, k)
        if key not in RP:
            def way(u, off=off, lag=lag): x, y = fn(u); x2, y2 = fn(min(1, u + .01)); x1, y1 = fn(max(0, u - .01)); d = math.hypot(x2 - x1, y2 - y1) or 1; return x - (y2 - y1) / d * off, y + (x2 - x1) / d * off
            RP[key] = Path(way, 7.4 - 1.3 * abs(k - 1.5), .75, 1, .8, 70)
        p = RP[key]; u, v = p.u, np.abs(p.v); live = (u > t0 + lag * .5) & (u < 1 - lag); n = soft(u * 22 + k * 9, v * 0 + k)
        for lim, z in ((1.5, 1), (1.0, 2), (.72, 3), (.40, 4), (.18, 5)): m = live & (v < lim * (1 - .25 * n)) & (o < z); o[m] = z
        if f >= 2: q = np.zeros_like(o); pieces(q, 'dark', p, t0, k + 3, 5); o = np.where(q > 0, q, o)
    if f == 0: o = np.where(o > 1, 4, 0)
    return o
SWUNG = {'over': arc(-150, 34, 80, 64, 6, 6), 'under': arc(142, -52, 78, 56, 8, -6), 'thrust': line((-4, 6), (118, 0), 10), 'turn': arc(190, -14, 94, 26, 0, 6, -.10), 'rise': arc(118, -72, 46, 64, 20, 0), 'fall': arc(-146, 44, 82, 68, 4, -6)}
def souls(kind, f): # the way it swung, and everybody who fell out of it: small flames in a row, each going up on its own and getting less
    o = np.zeros(XX.shape, np.uint8); fn = SWUNG[kind]; N = 10 if kind == 'turn' else 8; r = np.random.default_rng(KINDS.index(kind) + 3)
    if f < 4: P = [np.array(fn(u), float) for u in np.linspace(.22 * f, 1, 22)]; seg(o, P, .8, 2.6 * (1 - .2 * f), 3)
    for i in range(N):
        u = (i + .6) / N; go = max(0, f - 1 - (1 - u) * -.4) * (1.15 - .5 * u); x, y = fn(u); s = (7.0 + 8.6 * u) * (1.22 if f == 0 else 1.) * max(0, 1 - .19 * go); y -= go * (5 + 3 * r.random()); x += (r.random() - .5) * 5 * go
        if s < 1.6: continue
        v = -(YY - y) / (s * 2.7); dx = XX - x - np.sin(v * 4.4 + i * 1.7 + f * 1.3) * s * .42 * np.clip(v, 0, 1); w = np.where(v < 0, np.sqrt(np.clip(1 - (v / .30) ** 2, 0, 1)), np.clip(1 - v, 0, 1) ** .78) * s * .86; k = np.where((v > -.3) & (v < 1), 1 - np.abs(dx) / np.maximum(w, 1e-3), -1)
        for z, a, top in ((1, 0, 1), (2, .14, .94), (3, .32, .74), (4, .56, .44), (5, .76, .18)): m = (k > a) & (v < top) & (o < z); o[m] = z
    if f == 0: o = np.where(o > 0, np.where(o >= 3, 5, 4), 0)
    return o
def picture(fam, kind, f):
    if fam in ('volt', 'dark', 'soul'): o = struck(kind, f) if fam == 'volt' else souls(kind, f) if fam == 'soul' else raked(kind, f); c = np.stack([(o == k).reshape(H, F, W, F).sum((1, 3)) for k in range(6)]); full = c[1:].sum(0); return np.where(full * 2 >= F * F, c[1:].argmax(0) + 1, 0).astype(np.uint8)
    fam = {'reap': 'dark'}.get(fam, fam) # what burns in the lantern is a fire too, only not a warm one
    o = np.zeros(XX.shape, np.uint8); P = PATHS[kind]; t = (0, 0, .26, .50, .73, 2)[f]; go = (0, 0, .10, .32, .58, .86)[f]
    if f in (1, 2, 3) and fam != 'wind': # the twin: a little behind, a little further out
        for k, p in enumerate(P):
            m = (np.abs(p.v) < 1.0) & (p.u < .93) & (.62 * p.u + .38 * soft(p.u * 13 + k * 7, p.v * 2.6 + 9) > .08 + t * 1.25); s = int(3.2 * F); d = np.zeros_like(o); d[m] = 1; o = np.maximum(o, np.roll(np.roll(d, -s, 1), s if kind != 'under' else -s, 0))
    for k, p in enumerate(P):
        if fam == 'grass': q = np.zeros_like(o); leaves(q, p, min(t, .98) if f < 5 else .8, k, go)
        else: q = body(fam, p, t, k + KINDS.index(kind) * 3) if f < 5 else np.zeros_like(o)
        if go and fam != 'grass': pieces(q, fam, p, go, k + KINDS.index(kind) * 9, int((7 if len(P) > 2 else 15) * (.5 + .7 * go)))
        o = np.where(q > 0, q, o)
    if f == 0: o = np.where(o > 0, np.where(o >= 4, 5, 4), 0)
    c = np.stack([(o == k).reshape(H, F, W, F).sum((1, 3)) for k in range(6)]); full = c[1:].sum(0); return np.where(full * 2 >= F * F, c[1:].argmax(0) + 1, 0).astype(np.uint8)


PATHS = {k: [Path(*q) for q in v] for k, v in SHAPES.items()} if __name__ == "__main__" else {}
def make(elems):
    A = np.zeros((H * len(KINDS), W * 6), np.uint8)
    for r, k in enumerate(KINDS):
        for f in range(6): A[r * H:r * H + H, f * W:f * W + W] = picture(elems[0], k, f)
    for e in elems: im = Image.fromarray(A, 'P'); im.putpalette([0, 0, 0] + [int(h[i:i + 2], 16) for h in PAL[e] for i in (1, 3, 5)]); im.save(f'{OUT}/strokes_{e}.png', transparency=0, optimize=True)
    return elems, os.path.getsize(f'{OUT}/strokes_{elems[0]}.png') // 1024, 'KB', 'touches an edge:', [(KINDS[r], f) for r in range(6) for f in range(6) if (lambda q: q[0].any() or q[-1].any() or q[:, 0].any() or q[:, -1].any())(A[r * H:r * H + H, f * W:f * W + W])]
if __name__ == '__main__':
    with Pool(4) as pool:
        for q in pool.imap(make, [q for q in (('fire', 'azure'), ('water', 'abyss'), ('grass', 'elder'), ('wind', 'gale'), ('volt', 'arc'), ('dark', 'void'), ('reap', 'reapx'), ('soul', 'soulx')) if len(sys.argv) < 2 or q[0] in sys.argv[1:]]): print(*q)
