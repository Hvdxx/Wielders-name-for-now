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
    'fire': ('#5a1518', '#c23a1c', '#f0802a', '#ffd070', '#fff6d8'), 'water': ('#0c2a44', '#1d5c86', '#3a90b6', '#9ad6de', '#f4fbf8'),
    'grass': ('#2e261c', '#5e5232', '#8f8a44', '#d0c078', '#fbf2cc'), 'wind': ('#6a5c84', '#a89cb4', '#dcd2c8', '#fbf0dc', '#ffffff'),
    'azure': ('#1c2280', '#3558f0', '#78a8ff', '#ff9a3c', '#ffe9b0'), 'abyss': ('#08304a', '#14748c', '#34b8c2', '#a8f4ec', '#ffffff'),
    'elder': ('#4a3428', '#86703c', '#d89098', '#f8ccd0', '#fff6f0'), 'gale': ('#2c4a54', '#5c949c', '#9cd0cc', '#dcf4ec', '#ffffff'),
    'volt': ('#4a2c08', '#c87c0c', '#ffc81e', '#fff07a', '#ffffff'), 'arc': ('#2a2c8c', '#5a78ff', '#ffd21e', '#fff6a0', '#ffffff'),
    'soul': ('#1a0e3c', '#4a2ca8', '#8a78f0', '#c0f0ec', '#ffffff'), 'soulx': ('#2c0420', '#a01c6c', '#ff6ca8', '#ffd0a0', '#ffffff'), 'reapx': ('#12040e', '#5c0e34', '#c42c68', '#ff86ac', '#ffeef4'),
    'lite': ('#5a3408', '#d8901a', '#ffd23c', '#fff6a8', '#ffffff'),
    'chain': ('#5a1518', '#b83420', '#f0802a', '#ffc860', '#fff6d8'), 'chainx': ('#1c2280', '#3558f0', '#78a8ff', '#ff9a3c', '#ffe9b0'), 'wing': ('#6a1a18', '#d04a1e', '#ff9a34', '#ffd880', '#fff6d8'), 'wingx': ('#1c2280', '#3f6cff', '#8cb8ff', '#ffb048', '#fff0c8'),
    'prong': ('#0c2a44', '#1d5c86', '#3a90b6', '#9ad6de', '#f4fbf8'), 'prongx': ('#08304a', '#14748c', '#34b8c2', '#a8f4ec', '#ffffff'), 'whirl': ('#0c2a44', '#1d5c86', '#3a90b6', '#9ad6de', '#f4fbf8'), 'whirlx': ('#08304a', '#14748c', '#34b8c2', '#a8f4ec', '#ffffff'),
    'bark': ('#241a14', '#5a4028', '#96703e', '#d0a868', '#f4e4b8'), 'barkx': ('#4a3428', '#86703c', '#d89098', '#f8ccd0', '#fff6f0'), 'rose': ('#4a1828', '#a83c58', '#e07c90', '#f8c0c4', '#fff4ec'), 'rosex': ('#5a2030', '#c85870', '#f098a8', '#ffd8dc', '#ffffff'),
    'fan': ('#2c4a54', '#4c8c8c', '#84c4bc', '#d0ece0', '#ffffff'), 'fanx': ('#2c4a54', '#5c949c', '#9cd0cc', '#dcf4ec', '#ffffff'), 'drill': ('#4a4660', '#8880a0', '#c4bccc', '#ece4e4', '#ffffff'), 'drillx': ('#2c4a54', '#5c949c', '#9cd0cc', '#dcf4ec', '#ffffff'),
    'sky': ('#4a2c08', '#c87c0c', '#ffc81e', '#fff07a', '#ffffff'), 'skyx': ('#2a2c8c', '#5a78ff', '#ffd21e', '#fff6a0', '#ffffff'), 'fletch': ('#5a3408', '#d8901a', '#ffd23c', '#fff6a8', '#ffffff'), 'fletchx': ('#2a2c8c', '#5a78ff', '#ffd21e', '#fff6a0', '#ffffff'),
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
def way(*Q): # a line through these points, bent, never broken
    Q = np.array(Q, float); n = len(Q) - 1; E = np.vstack([2 * Q[0] - Q[1], Q, 2 * Q[-1] - Q[-2]])
    def f(u):
        i = min(n - 1, int(u * n)); t = u * n - i; a, b, c, d = E[i:i + 4]; p = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3); return float(p[0]), float(p[1])
    return f
twist = lambda s, w0=9, w1=17: (lambda u: (24 + s * math.sin(u * math.pi * 2.5) * (w1 + (w0 - w1) * u), 62 - 156 * u))
# Nobody's blows have anybody else's shape. The four waves one above the other are Maren's alone (SHAPES below is hers); what is left out here is not swung
OWN = {
    'fire': { # short and fat: a fist with a fire on it. Up, it is one torch; down, it lands and goes out sideways
        'over': [(way((-30, -50), (22, -62), (66, -26), (74, 20)), 30, .34, 1, 1.5), (way((-6, -34), (30, -36), (52, -8)), 10, .6)], 'under': [(way((-30, 44), (24, 56), (68, 18), (72, -34)), 29, .34, -1, 1.5), (way((-4, 30), (28, 30), (50, 4)), 10, .6, -1)],
        'thrust': [(line((-16, 2), (112, -2), -3), 25, .34, 1, 1.7)], 'turn': [(way((-92, 12), (-40, 36), (30, 38), (94, 8)), 22, .4, -1, 1.2), (way((84, -16), (30, -34), (-34, -30)), 10, .7)],
        'rise': [(way((-14, 60), (22, 34), (18, -14), (46, -58), (40, -100)), 31, .9, -1, .62), (way((34, 54), (54, 18), (50, -22), (70, -50)), 13, .9, -1, .7)], 'fall': [(way((4, -100), (34, -62), (40, -8), (50, 50)), 30, .3, 1, 1.4), (way((46, 52), (80, 46), (116, 56)), 10, 1.0, -1, .5), (way((40, 52), (14, 46), (-22, 58)), 9, 1.0, 1, .5)]},
    'grass': { # a vine: it bends twice, and it is always longer than you thought. Up, two of them wind round each other
        'over': [(way((-74, -20), (-34, -66), (10, -40), (52, -62), (100, -14), (92, 30)), 13, .5, 1, .8)], 'under': [(way((-70, 28), (-30, 58), (14, 30), (56, 48), (98, 4), (88, -46)), 13, .5, -1, .8)], 'thrust': [(way((-18, 6), (24, -8), (68, 8), (126, -4)), 13, .7, 1, .6)],
        'turn': [(way((-96, 4), (-62, 32), (-22, 20), (22, 38), (66, 18), (100, -6)), 13, .6, -1, .8), (way((88, -20), (44, -36), (2, -22), (-44, -34)), 8, .7)], 'rise': [(twist(1), 12, .7, 1, .5), (twist(-1), 12, .7, -1, .5)], 'fall': [(way((-60, -36), (-22, -84), (32, -80), (62, -36), (52, 12), (76, 58)), 15, .5, 1, .8)]},
    'wind': { # drawn with one breath, and it curls in at the end
        'over': [(way((-88, -34), (-20, -70), (62, -52), (96, 2), (68, 40), (38, 18), (56, -4)), 13, .8, 1, .9), (way((-60, -12), (4, -38), (58, -16)), 5, .9)], 'under': [(way((-84, 34), (-14, 62), (66, 40), (96, -14), (66, -50), (38, -26), (58, -6)), 13, .8, -1, .9), (way((-54, 14), (6, 34), (56, 14)), 5, .9, -1)],
        'thrust': [(line((-30, 0), (126, -2), -2), 8, .9, 1, .8), (line((-6, 14), (104, 10), 3), 4, 1., -1, .8), (line((-6, -14), (104, -12), -3), 4, 1., 1, .8)], 'turn': [(way((-98, -4), (-50, 30), (34, 34), (98, 6), (74, -26), (10, -34), (-46, -22)), 11, .8, -1, .8)],
        'rise': [(way((-58, 46), (-4, 58), (46, 26), (56, -34), (34, -78), (4, -62), (14, -34), (32, -44)), 14, .8, -1, .9), (way((-20, 34), (18, 24), (30, -10)), 5, .9, -1)], 'fall': [(way((-54, -58), (4, -94), (62, -66), (80, -6), (52, 44), (18, 34), (30, 8)), 14, .8, 1, .9)]},
    'reap': {'rise': [(arc(124, -78, 54, 66, 16, 0), 19, .4, -1)]}, 'lite': {'rise': [(arc(124, -76, 48, 66, 18, 0), 12, .5, -1)]}}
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
        saw = (u * 7.5 + v * .9 + .7 * soft(u * 5, v * 0 + k)) % 1; tooth = -.30 - 1.15 * np.power(saw, 1.3); m = (v < 1) & (v > tooth); q = v + (n - .5) * .5; o[m] = 2; o[m & (q > -.42)] = 3; o[m & (q > .34)] = 4; o[m & (q > .74) & (u > .3)] = 5; lick = soft(u * 5.5 + k * 3 + v * .8, v * 6.5 + 40); o[(lick > .56 + .10 * (v > .5)) & (v < .82)] = 0; o[(lick > .47) & (o > 2) & (v < .7)] -= 1 # torn along the way it goes: you see through between the tongues
    elif fam == 'water': # a sheet of it: deep at the back, clear toward the edge that leads, light lying along it in long soft lines, and round foam where it breaks
        swell = .10 * np.sin(u * 9 + k) + .16 * (soft(u * 5 + k * 3, v * 0) - .5); q = v + swell; m = (np.abs(q) < .86) & (u < .985); o[m] = 2; o[m & (q > -.30)] = 3; line = np.sin(q * 7.5 + np.sin(u * 7 + k) * 1.1 + u * 2.0); o[m & (line > .86) & (soft(u * 8 + k, q * 1.5) > .34)] = 4; o[m & (q < -.62)] = 1
        saw = (u * 11 + 1.3 * soft(u * 4 + k, v * 0)) % 1; lump = np.sqrt(np.clip(1 - (2 * saw - 1) ** 2, 0, 1)) * (.20 + .34 * soft(np.floor(u * 11 + 1.3 * soft(u * 4 + k, v * 0)) * 1.7 + k, v * 0)); go_ = np.clip((u - .16) * 3, 0, 1) * np.clip((1.0 - u) * 9, 0, 1); f_ = (q > .60) & (q < .74 + lump * go_); o[f_] = 5; o[f_ & (q < .72)] = 4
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
def stones(o, p, t, k, go): # and what the root had hold of when it came up: broken stone, turning over
    r = np.random.default_rng(60 + k)
    for i in range(6):
        u = .25 + .7 * r.random(); (x, y), (dx, dy) = p.at(u); w = float(p.thick(np.array(u))); s_ = (r.random() * 2 - 1) * w * .9; x += dy * s_ + dx * go * 26; y += -dx * s_ + dy * go * 26 + go * go * 30 * r.random(); z = (4.2 + 4.2 * r.random()) * (1 - .55 * go); a = r.random() * 6 + go * 3
        if u * .8 + .1 < t: continue
        X, Y = XX - x, YY - y; c, q = math.cos(a), math.sin(a); A, B = X * c + Y * q, -X * q + Y * c; m = np.maximum(np.maximum(np.abs(A) / z, np.abs(B) / (z * .8)), (np.abs(A) + np.abs(B)) / (z * 1.4)) < 1; o[m] = 1; o[m & (A + B < z * .5)] = 2; o[m & (A + B < -z * .3)] = 4
def pieces(o, fam, p, go, k, n): # what is left flying when the shape has gone
    r = np.random.default_rng(90 + k)
    for i in range(n):
        u = .3 + .7 * r.random(); (x, y), (dx, dy) = p.at(u); w = float(p.thick(np.array(u))); s = (r.random() * 2 - 1) * w; j = r.random(4); d = 6 + 26 * go * (.4 + j[0]); x += dy * s + dx * d; y += -dx * s + dy * d; z = (1.2 - go) * (2.2 + 4.6 * j[1] ** 2)
        if z < .5: continue
        if fam == 'fire': y -= go * 22 * j[2]; leaf(o, x, y, math.atan2(dy - .6 * go, dx), z * 4.2, z * .62, 2 + (j[3] > .5))
        elif fam == 'water': y += go * go * 34 * j[2]; leaf(o, x, y, math.atan2(dy + .7 * go, dx), z * 1.9, z * .85, 3 + (j[3] > .45)) # drops, round, and falling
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
# ---- and what each of the other weapons leaves in the air. The way it went is SWUNG; what it is made of is the weapon's own
def along(kind, n, a=0., b=1.): # n points on the way, each with the way it is going there
    fn = SWUNG[kind]; out = []
    for u in np.linspace(a, b, n): p, q = np.array(fn(max(0, u - .01)), float), np.array(fn(min(1, u + .01)), float); d = (q - p) / (np.hypot(*(q - p)) or 1); out.append((u, np.array(fn(u), float), d, np.array([-d[1], d[0]])))
    return out
def ring(o, c, r, w, tone, flat=1.): k = np.abs(np.hypot(XX - c[0], (YY - c[1]) / flat) - r); m = k < w; o[m] = np.maximum(o[m], tone)
def blob(o, c, rx, ry, tone): m = ((XX - c[0]) / max(rx, .1)) ** 2 + ((YY - c[1]) / max(ry, .1)) ** 2 < 1; o[m] = tone
def held(look, kind, f):
    seg = lambda o, P, w0, w1, t: globals()['seg'](o, P, w0 * 1.7 + .3, w1 * 1.7 + .3, t)
    o = np.zeros(XX.shape, np.uint8); r = np.random.default_rng(KINDS.index(kind) * 13 + 7); go = (0, .06, .26, .48, .72, .9)[f]; L = 1 - go; tail = go * .9; C = np.array([10., 2.])
    if look == 'chain': # links, every one of them hot, and the hook at the end of it
        P = along(kind, 13, tail)
        for i, (u, p, d, n) in enumerate(P[:-1]): p = p + n * math.sin(i * 1.9 + f) * 3 * go; seg(o, [p - d * 4.0, p + d * 4.0], 1.0, 1.0, 3) if i % 2 else ring(o, p, 5.0, 1.7, 3 if u < .6 else 4)
        _, p, d, n = P[-1]; [seg(o, [p + d * a - n * b, p + d * c + n * e], w, .5, 5) for a, b, c, e, w in ((-6, 9, 15, 0, 3.0), (15, 0, 4, 19, 2.6))]
    elif look == 'wing': # feathers, laid side by side, all of them pulling the same way
        for i, (u, p, d, n) in enumerate(along(kind, 15, tail * .8)): z = (16 + 22 * math.sin(math.pi * min(1, u * .92))) * (.6 + .4 * L); s_ = -1 if kind in ('under', 'rise') else 1; a = math.atan2(d[1] * .55 - n[1] * .8 * s_, d[0] * .55 - n[0] * .8 * s_); leaf(o, *(p + d * go * 14 + n * go * 10 * (r.random() - .5)), a, z * 1.12, 5.2 * L + 1, 2 + i % 2)
    elif look == 'prong': # three points, never one
        for k in (-1, 0, 1):
            P = [p + n * k * 14 * (1 - .35 * u) for u, p, d, n in along(kind, 20, tail + .08 * abs(k), 1 - .12 * abs(k))]; seg(o, P, .5, 3.0 * L + .4, 4 if k else 5); d = P[-1] - P[-3]; d = d / (np.hypot(*d) or 1); n = np.array([-d[1], d[0]]); [seg(o, [P[-1] + d * 9, P[-1] - d * 2 + n * s * 6], 1.8 * L, .5, 5) for s in (-1, 1)]
    elif look == 'whirl': # a thing that is turning, and the line it came along
        P = along(kind, 16, tail); seg(o, [p for _, p, _, _ in P], .4, 1.6, 2); _, p, d, n = P[-1]; R_ = 30 * (.8 + .5 * go); c = p - d * 6
        for a in range(3): Q = [c + np.array([math.cos(a * 2.09 + q * 3.4 + f), math.sin(a * 2.09 + q * 3.4 + f)]) * R_ * q for q in np.linspace(.15 + .5 * go, 1, 14)]; seg(o, Q, .6, 2.6 * L + .3, 4 if a else 5)
        [blob(o, c + np.array([math.cos(g), math.sin(g)]) * R_ * 1.12, 2.6, 2.6, 5) for g in np.arange(7) * .9 + f]
    elif look == 'bark': # splinters as long as your hand, and the dust that was in them
        for i, (u, p, d, n) in enumerate(along(kind, 13, tail * .6)):
            z = (7 + 9 * u) * (.5 + .5 * L); q = p + n * (r.random() - .5) * 20 * (.4 + go) + d * go * 16; a = math.atan2(d[1], d[0]) + (r.random() - .5) * 1.0; seg(o, [q - np.array([math.cos(a), math.sin(a)]) * z, q + np.array([math.cos(a), math.sin(a)]) * z], 3.6 * L * (.5 + u * .6), 1.0, 3 if i % 3 else 4)
        _, p, d, n = along(kind, 3)[-1]; [seg(o, [p, p + np.array([math.cos(g), math.sin(g)]) * (13 + 12 * go)], 2.4 * L, .4, 4) for g in np.arange(8) * .785 + .2]
    elif look == 'rose': # one line, as thin as a thorn is, and the petals come down after it
        seg(o, [p for _, p, _, _ in along(kind, 24, tail)], .4, 2.0 * L, 5)
        for i, (u, p, d, n) in enumerate(along(kind, 9, .15)): q = p + n * (5 + 9 * r.random()) * (1 if i % 2 else -1) + np.array([0, go * go * 30 * (.5 + r.random())]); leaf(o, *q, r.random() * 6 + go * 3, 14, 4.6, 2 + i % 2)
    elif look == 'fan': # the ribs of it, opened
        P = along(kind, 11, tail * .5); c = C + (np.array([-6., 0]) if kind != 'thrust' else np.array([10., 0]))
        for u, p, d, n in P: v = p - c; seg(o, [c + v * (.50 + .4 * go), c + v * (1. + .1 * go)], .5, 1.5 * L + .3, 4)
        seg(o, [p for _, p, _, _ in P], 1.2 * L, 1.2 * L, 5); seg(o, [c + (p - c) * .74 for _, p, _, _ in P], .6, .6, 2)
    elif look == 'drill': # coils round the way it went, closing to a point
        P = along(kind, 60, tail); Q = [p + n * math.sin(i * .62 + f) * 19 * (1 - u) ** .7 + d * math.cos(i * .62 + f) * 4 * (1 - u) for i, (u, p, d, n) in enumerate(P)]; seg(o, Q, 1.0, 1.7 * L + .3, 4); seg(o, [P[-1][1], P[-1][1] + P[-1][2] * 11], 2.4 * L, .4, 5)
    elif look == 'sky': # a javelin of it: straight, broken twice, and an end you can see
        P = along(kind, 9, tail); Q = [p + n * (5.5 if i % 2 else -5.5) * (1 if 0 < i < len(P) - 1 else 0) for i, (u, p, d, n) in enumerate(P)]; seg(o, Q, .8, 2.7 * L + .3, 5); _, p, d, n = P[-1]; [seg(o, [p + d * 12, p - d * 3 + n * s * 7], 2.0 * L, .4, 5) for s in (-1, 1)]
    elif look == 'fletch': # two lines close together and the barbs between them
        P = along(kind, 14, tail); [seg(o, [p + n * s * 5 for _, p, _, n in P], .4, 1.0, 4) for s in (-1, 1)]; [seg(o, [p + d * 5, p - d * 2 + n * s * 11], 1.4 * L, .4, 5) for i, (u, p, d, n) in enumerate(P) if i % 3 == 1 for s in (-1, 1)]
    return np.where(o > 0, np.where(o >= 3, 5, 4), 0).astype(np.uint8) if f == 0 else o
HELD = ('chain', 'wing', 'prong', 'whirl', 'bark', 'rose', 'fan', 'drill', 'sky', 'fletch')
G2 = np.random.default_rng(21).random((256, 256))
def broken(a, f, thin=False, fire=False): # as rough as whoever made it, and thin enough to see them through: the inside is bitten into, only the edge that leads is whole
    h, w = a.shape; y, x = np.mgrid[0:h, 0:w]; o = a.copy(); s = np.pad(a > 0, 1); rim = (a > 0) & ~(s[:-2, 1:-1] & s[2:, 1:-1] & s[1:-1, :-2] & s[1:-1, 2:]); big = G2[(y // 2 + f * 17) % 256, (x // 2 + f * 5) % 256]; fine_ = G2[(y // 2 + 90) % 256, (x // 3 + f * 31) % 256]
    if fire: o[rim & (big > .66)] = 0; return o
    o[(a > 0) & (a <= 3) & (big < (.30 if not thin else .12))] = 0; o[(a == 4) & (big < (.14 if not thin else .06))] = 0; o[rim & (big > .72) & (a < 5)] = 0; o[rim & (big > .90)] = 0
    m = (o > 1) & (fine_ < .20); o[m] -= 1; m = (o > 0) & (o < 5) & (fine_ > .86); o[m] += 1; return o
ALPHA = bytes([0, 70, 105, 140, 190, 235])
def picture(fam, kind, f): return broken(whole_(fam, kind, f), f, fam in HELD, fam == 'fire')
def whole_(fam, kind, f):
    if fam in HELD: o = held(fam, kind, f); c = np.stack([(o == k).reshape(H, F, W, F).sum((1, 3)) for k in range(6)]); full = c[1:].sum(0); return np.where(full * 2 >= F * F, c[1:].argmax(0) + 1, 0).astype(np.uint8)
    if fam in ('volt', 'dark', 'soul'): o = struck(kind, f) if fam == 'volt' else souls(kind, f) if fam == 'soul' else raked(kind, f); c = np.stack([(o == k).reshape(H, F, W, F).sum((1, 3)) for k in range(6)]); full = c[1:].sum(0); return np.where(full * 2 >= F * F, c[1:].argmax(0) + 1, 0).astype(np.uint8)
    who = fam; fam = {'reap': 'dark', 'lite': 'wind'}.get(fam, fam) # what burns in the lantern is a fire too, only not a warm one
    o = np.zeros(XX.shape, np.uint8); P = MINE.get((who, kind)) or PATHS[kind]; t = (0, 0, .26, .50, .73, 2)[f]; go = (0, 0, .10, .32, .58, .86)[f]
    if f in (1, 2, 3) and fam != 'wind': # the twin: a little behind, a little further out
        for k, p in enumerate(P):
            m = (np.abs(p.v) < 1.0) & (p.u < .93) & (.62 * p.u + .38 * soft(p.u * 13 + k * 7, p.v * 2.6 + 9) > .08 + t * 1.25); s = int(3.2 * F); d = np.zeros_like(o); d[m] = 1; o = np.maximum(o, np.roll(np.roll(d, -s, 1), s if kind != 'under' else -s, 0))
    for k, p in enumerate(P):
        if fam == 'grass': q = np.zeros_like(o); leaves(q, p, min(t, .98) if f < 5 else .8, k, go); stones(q, p, t if f < 5 else 0, k + KINDS.index(kind) * 5, go)
        else: q = body(fam, p, t, k + KINDS.index(kind) * 3) if f < 5 else np.zeros_like(o)
        if go and fam != 'grass': pieces(q, fam, p, go, k + KINDS.index(kind) * 9, int((7 if len(P) > 2 else 15) * (.5 + .7 * go)))
        o = np.where(q > 0, q, o)
    if f == 0: o = np.where(o > 0, np.where(o >= 4, 5, 4), 0)
    c = np.stack([(o == k).reshape(H, F, W, F).sum((1, 3)) for k in range(6)]); full = c[1:].sum(0); return np.where(full * 2 >= F * F, c[1:].argmax(0) + 1, 0).astype(np.uint8)


PATHS = {k: [Path(*q) for q in v] for k, v in SHAPES.items()} if __name__ == "__main__" else {}
MINE = {(e, k): [Path(*q) for q in v] for e, d in OWN.items() for k, v in d.items() if len(sys.argv) < 2 or e in sys.argv[1:]} if __name__ == "__main__" else {}
def make(elems):
    A = np.zeros((H * len(KINDS), W * 6), np.uint8)
    for r, k in enumerate(KINDS):
        for f in range(6): A[r * H:r * H + H, f * W:f * W + W] = picture(elems[0], k, f)
    for e in elems: im = Image.fromarray(A, 'P'); im.putpalette([0, 0, 0] + [int(h[i:i + 2], 16) for h in PAL[e] for i in (1, 3, 5)]); im.save(f'{OUT}/strokes_{e}.png', transparency=ALPHA if elems[0] not in ('fire', 'chain', 'wing') else bytes([0, 50, 175, 205, 220, 235]), optimize=True)
    return elems, os.path.getsize(f'{OUT}/strokes_{elems[0]}.png') // 1024, 'KB', 'touches an edge:', [(KINDS[r], f) for r in range(6) for f in range(6) if (lambda q: q[0].any() or q[-1].any() or q[:, 0].any() or q[:, -1].any())(A[r * H:r * H + H, f * W:f * W + W])]
if __name__ == '__main__':
    with Pool(4) as pool:
        for q in pool.imap(make, [q for q in (('fire', 'azure'), ('water', 'abyss'), ('grass', 'elder'), ('wind', 'gale'), ('volt', 'arc'), ('dark', 'void'), ('reap', 'reapx'), ('lite', 'lite'), ('soul', 'soulx'), *((h, h + 'x') for h in HELD)) if len(sys.argv) < 2 or q[0] in sys.argv[1:]]): print(*q)
