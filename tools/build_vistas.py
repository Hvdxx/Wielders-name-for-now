"""What stands behind the Hollow, the Aerie, the Heartspire and the Cinder Waste: assets/scenery/<land>_far, _mid and _near.png, painted with the
fine brush, stone by stone, wrapping left to right. build_scenery.py still makes their skies, mists and ledges; run this after it.
Usage: python tools/build_vistas.py [land_layer ...]"""
import math, os, sys
import numpy as np
from PIL import Image
from pixels import ramp, rgb
from fine import Fine as Canvas, more
from rough import rough
from build_calls import bend, leaf, GREEN, WAVE_, FOAM_, FIRE, lick, THORN
OUT = os.path.join(os.path.dirname(__file__), '../assets/scenery'); W, H, M = 960, 360, 150; sin, cos, pi = math.sin, math.cos, math.pi
def far_(ram, mist, k): return ram * (1 - k) + np.asarray(rgb(mist)) * k  # further off: closer to the colour of the air
class Pen: # everything stands at x (0..W), and may hang over either end
    def __init__(s, seed): s.c = Canvas(W + 2 * M, H); s.r = np.random.default_rng(seed)
    def done(s, rim=.24, under=.24, fold=.45, ink=None): # ink: the line round things, no darker than the air allows
        s.c.finish(rim, under, fold); a = np.asarray(s.c.image()).copy(); k = (a[..., :3] == (12, 9, 16)).all(-1) & (a[..., 3] > 0); a[k, :3] = rgb(ink) if ink else (12, 9, 16); g = np.asarray(s.c.glow_image()); a[g[..., 3] > 0] = g[g[..., 3] > 0]; o = a[:, M:M + W].copy()
        for part, x in ((a[:, :M], W - M), (a[:, M + W:], 0)): q = o[:, x:x + M]; m = (part[..., 3] > 0) & (q[..., 3] == 0); q[m] = part[m]
        return Image.fromarray(o)
def blocks(p, x0, x1, y0, y1, R, h=9, w=17, base=.48, bow=0.): # a wall of cut stone
    c, r = p.c, p.r; c.tex = 'stone'; y = y1; k = 0
    while y > y0:
        q = min(h, y - y0); x = x0 - (k % 2) * w * .5
        while x < x1: a, b = max(x, x0), min(x + w * r.uniform(.8, 1.2), x1); (c.poly([(M + a + .4, y - q + .4), (M + b - .4, y - q + .4), (M + b - .4, y - .4), (M + a + .4, y - .4)], R, base=base + r.uniform(-.09, .09) - .2 * ((a + b) / 2 - x0) / max(1, x1 - x0) + .1) if b - a > 1.5 else None); x += w
        y -= h; k += 1
def column(p, x, y, h, w, R, broken=False, cap=True):
    c = p.c; x += M; c.tex = 'stone'; n = max(2, int(h / 26))
    for i in range(n): a, b = y - h * i / n, y - h * (i + 1) / n; k = 1 - .1 * i / n; pts = [(x - w * k, a), (x - w * k, b + 1), (x + w * k, b + 1), (x + w * k, a)]; pts = pts if not (broken and i == n - 1) else [(x - w * k, a), (x - w * k, b + 9), (x - w * .3, b), (x + w * .2, b + 11), (x + w * k, b + 5), (x + w * k, a)]; c.poly(pts, R, base=.5, axis=((x, a), (x, b)), round_=w * .8)
    c.tex = None; [c.tube([(x + u * w, y - 4), (x + u * w * .9, y - h + 10)], [.8, .8], R[:2]) for u in (-.6, -.2, .2, .6)]; c.tex = 'stone'; c.poly([(x - w - 5, y), (x + w + 5, y), (x + w + 3, y - 6), (x - w - 3, y - 6)], R[1:], base=.56)
    if cap and not broken: c.poly([(x - w - 2, y - h + 5), (x + w + 2, y - h + 5), (x + w + 7, y - h - 3), (x - w - 7, y - h - 3)], R[1:], base=.56); c.poly([(x - w - 9, y - h - 3), (x + w + 9, y - h - 3), (x + w + 9, y - h - 9), (x - w - 9, y - h - 9)], R[1:], base=.6)
def arch(p, x, y, w, h, t, R, gone=()): # whole, stone by stone, standing on its own two piers
    c, r = p.c, p.r; rise = w * .92; c.tex = 'stone'; blocks(p, x - w - t, x - w, y - h, y, R, 11, t * .7); blocks(p, x + w, x + w + t, y - h, y, R, 11, t * .7, base=.42); n = max(9, int(w * pi / 15) | 1)
    for i in range(n):
        if i in gone: continue
        a0, a1 = pi * i / n + .015, pi * (i + 1) / n - .015; q = t * (1.25 if i == n // 2 else 1 + r.uniform(-.06, .08)); c.poly([(M + x - cos(a) * (w + d), y - h - sin(a) * (rise + d)) for a, d in ((a0, 0), (a1, 0), (a1, q), (a0, q))], R[1:], base=.52 + .09 * (i % 2) - .1 * cos((a0 + a1) / 2))
    [c.poly([(M + x + s * w - 4 - t * (s < 0), y - h + 5), (M + x + s * w + 4 + t * (s > 0), y - h + 5), (M + x + s * w + 6 + t * (s > 0), y - h - 2), (M + x + s * w - 6 - t * (s < 0), y - h - 2)], R[1:], base=.6) for s in (-1, 1)]
def coral(p, x, y, h, R, n=7): # a fan, branching
    c, r = p.c, p.r; c.tex = 'flesh'
    for i in range(n): a = -pi / 2 + (i / (n - 1) - .5) * 1.9; L = h * r.uniform(.6, 1); m = (M + x + cos(a) * L * .5, y + sin(a) * L * .5); e = (M + x + cos(a * 1.0) * L, y + sin(a) * L); c.tube([(M + x, y), m, e], [2.6, 1.8, 1], R, base=.5); [c.tube([m, (m[0] + cos(a + s) * L * .34, m[1] + sin(a + s) * L * .34)], [1.5, .7], R[1:], base=.56) for s in (-.6, .6)]; c.ball(e, 1.7, 1.7, R[1:], base=.66)
def brain(p, x, y, q, R): c = p.c; c.tex = 'scale'; c.ball((M + x, y - q * .5), q, q * .8, R, base=.5); c.tex = None; [c.tube(bend([(M + x - q * .8, y - q * (.3 + k * .26)), (M + x, y - q * (.42 + k * .28)), (M + x + q * .8, y - q * (.3 + k * .26))], 5), [.6] * 11, R[:2]) for k in range(3)]
def weed(p, x, y, h, R, w=2.2): c, r = p.c, p.r; s = r.choice((-1, 1)); q = bend([(M + x, y), (M + x + 9 * s, y - h * .36), (M + x - 7 * s, y - h * .7), (M + x + 4 * s, y - h)], 9); c.tex = 'leaf'; c.tube(q, np.linspace(w, .5, len(q)), R, base=.5); [leaf(c, q[i], (30 if (i // 3) % 2 else -210) + r.uniform(-20, 20), 8 + w * 2, 2 + w * .4, R[1:]) for i in range(3, len(q) - 1, 3)]
def crag(p, x, y, w, h, R, n=5): # a lump of rock, faceted
    c, r = p.c, p.r; c.tex = 'stone'
    for i in range(n): u = (i / max(1, n - 1) - .5) * 2; q = h * (1 - .7 * abs(u) ** 1.4) * r.uniform(.75, 1.1); b = w * .46; cx = M + x + u * w * .7; c.poly([(cx - b, y), (cx - b * .8, y - q * .5), (cx - b * .2, y - q), (cx + b * .4, y - q * .82), (cx + b, y - q * .3), (cx + b, y)], R, base=.46 - .05 * u, axis=((cx, y), (cx, y - q)))
def pile(p, x, y, w, h, R, z=11, n=60): # a cloud: hundreds of puffs, light on their tops
    c, r = p.c, p.r; c.tex = 'moss'
    for band in range(4): t = band / 3; c.cloud([(M + x + r.uniform(-1, 1) * w * (1 - .34 * t), y - h * (.12 + .8 * t * r.uniform(.7, 1.1)) * (1 - .6 * abs(u) ** 2) , z * r.uniform(.5, 1.05) * (1 - .22 * t)) for u in r.uniform(-1, 1, n // 4)], R[max(0, band - 1):max(0, band - 1) + 4], .4 + .08 * band)
def island(p, x, y, w, d, R, G): # rock that has come loose, with its grass still on it
    c, r = p.c, p.r; c.tex = 'stone'; n = max(5, int(w / 9))
    for i in range(n): u = (i + .5) / n * 2 - 1; q = d * (1 - abs(u) ** 1.7) * r.uniform(.6, 1.1) + 5; b = w / n * 1.25; cx = M + x + u * w; c.poly([(cx - b, y + 2), (cx + b, y + 2), (cx + b * .7, y + q * .5), (cx + b * .1, y + q), (cx - b * .6, y + q * .62)], R, base=.46 - .08 * u, axis=((cx, y), (cx, y + q)))
    c.tex = 'moss'; c.cloud([(M + x + (i / (n * 1.6) * 2 - 1) * w * 1.02, y + 1 + r.uniform(-1, 1), r.uniform(3, 4.6)) for i in range(int(n * 1.6) + 1)], G, .56); c.tex = None; [c.tube([(M + x + u * w, y - 1), (M + x + u * w + r.uniform(-3, 3), y - r.uniform(5, 10))], [.8, .3], G[1:]) for u in r.uniform(-1, 1, int(w / 3))]; [c.tube(bend([(M + x + u * w, y + 4), (M + x + u * w + 2, y + 12), (M + x + u * w - 1, y + r.uniform(14, 26))], 4), np.linspace(1, .4, 9), G[:3]) for u in r.uniform(-.9, .9, int(w / 14))]
def falls(p, x, y, h, w=4): c = p.c; c.tex = 'water'; [c.tube([(M + x + u * w, y), (M + x + u * w * 1.2, y + h * .5), (M + x + u * w * 1.6, y + h)], [w * .4, w * .36, w * .5], FOAM_ if k % 2 else WAVE_[3:], base=.6) for k, u in enumerate((-.7, 0, .7))]; c.tex = 'moss'; c.cloud([(M + x + z * w * .7, y + h, w * .8) for z in range(-3, 4)], FOAM_, .6)
def temple(p, x, y, w, h, R): # columns, a lintel and a gable
    n = max(3, int(w / 13)); [column(p, x - w + 2 * w * i / (n - 1), y, h, 4, R, cap=False) for i in range(n)]; blocks(p, x - w - 7, x + w + 7, y - h - 8, y - h, R[1:], 8, 15, .56); c = p.c; c.tex = 'stone'; c.poly([(M + x - w - 9, y - h - 8), (M + x, y - h - 8 - w * .42), (M + x + w + 9, y - h - 8)], R[1:], base=.52); c.poly([(M + x - w * .66, y - h - 11), (M + x, y - h - 8 - w * .32), (M + x + w * .66, y - h - 11)], R[:3], base=.42); c.tex = None; c.ball((M + x, y - h - 11 - w * .1), w * .09, w * .09, R[2:], base=.6)
def tree(p, x, y, h, B, L, F=None): c, r = p.c, p.r; c.tex = 'bark'; c.tube(bend([(M + x, y), (M + x + h * .1, y - h * .4), (M + x - h * .04, y - h * .7)], 5), np.linspace(h * .07, h * .03, 11), B); [c.tube(bend([(M + x, y - h * .5), (M + x + s * h * .2, y - h * .62), (M + x + s * h * .34, y - h * .8)], 4), np.linspace(h * .035, .8, 9), B) for s in (-1, 1)]; c.tex = 'moss'; [c.cloud([(M + x + a * h + r.uniform(-1, 1) * h * .11, y - b * h + r.uniform(-1, 1) * h * .07, h * r.uniform(.05, .1)) for _ in range(9)], L, .54) for a, b in ((-.32, .8), (.34, .82), (0, .95), (-.14, .84), (.16, .9))]
def statue(p, x, y, h, R): # someone in a long robe, with a staff, whom nobody remembers
    c = p.c; X = M + x; blocks(p, x - h * .2, x + h * .2, y - h * .16, y, R, 8, 12); f = lambda *q: [(X + a * h, y - b * h) for a, b in q]; c.tex = 'cloth'; c.poly(f((-.13, .16), (-.11, .6), (-.06, .76), (.06, .76), (.11, .6), (.14, .16)), R, base=.5, axis=(f((0, .16))[0], f((0, .8))[0])); c.tex = None; [c.tube(f((a, .18), (a * .8, .5), (a * .4, .72)), [1, 1, .6], R[:2]) for a in (-.08, -.03, .03, .09)]; c.tex = 'stone'; c.ball(f((0, .85))[0], h * .06, h * .075, R[1:], base=.56); c.poly(f((-.08, .8), (-.075, .93), (0, .99), (.075, .93), (.08, .8), (.03, .9), (-.03, .9)), R, base=.5); c.tube(f((.08, .68), (.17, .56), (.2, .66)), [h * .035, h * .03, h * .026], R[1:]); c.tube(f((.2, .17), (.2, 1.04)), [h * .012, h * .012], R[1:]); [c.tube(f((.2, 1.0), (.2 + s, 1.04), (.2 + s, 1.12)), [h * .012] * 3, R[1:]) for s in (-.05, .05)]; c.tube(f((.2, 1.0), (.2, 1.15)), [h * .012] * 2, R[1:])
def tower(p, x, y, w, h, R, roof, lit=True): # with ribs, windows, a parapet and a slate roof
    c, r = p.c, p.r; blocks(p, x - w, x + w, y - h, y, R, 8, 12, .46); c.tex = 'stone'; [c.poly([(M + x + s * w - 2.4, y), (M + x + s * w + 2.4, y), (M + x + s * w + 1.6, y - h * .84), (M + x + s * w - 1.6, y - h * .84)], R[1:], base=.5) for s in (-1, 1)]
    c.poly([(M + x - w - 4, y - h + 5), (M + x + w + 4, y - h + 5), (M + x + w + 6, y - h - 2), (M + x - w - 6, y - h - 2)], R[1:], base=.56); [c.poly([(M + x + a - 2, y - h - 2), (M + x + a + 2, y - h - 2), (M + x + a + 2, y - h - 7), (M + x + a - 2, y - h - 7)], R[1:], base=.56) for a in np.arange(-w - 2, w + 4, 7)]
    z = w * 2.6; c.poly([(M + x - w * .82, y - h - 5), (M + x - w * .3, y - h - z * .62), (M + x, y - h - z), (M + x + w * .3, y - h - z * .62), (M + x + w * .82, y - h - 5)], roof, base=.5); c.tex = None; [c.tube([(M + x - w * .8 * (1 - k), y - h - 5 - z * k * .93), (M + x + w * .8 * (1 - k), y - h - 5 - z * k * .93)], [.6, .6], roof[:2]) for k in (.12, .26, .4, .54, .68, .82)]; c.tube([(M + x, y - h - z), (M + x, y - h - z - 9)], [.9, .5], R[1:]); c.poly([(M + x, y - h - z - 9), (M + x + 7, y - h - z - 7), (M + x, y - h - z - 5)], more(ramp('#3a1430', '#8a3050')), base=.6)
    for i in range(int(h / 34)): wy = y - 22 - i * 32; on = lit and r.random() < .6; c.poly([(M + x - 3, wy), (M + x + 3, wy), (M + x + 3, wy - 8), (M + x, wy - 12), (M + x - 3, wy - 8)], ramp('#e8a43a', '#ffd880', '#fff0b8') if on else R[:2] * .6, on)

def hollow_far():
    p = Pen(11); m = '#1f4c70'; R = far_(more(ramp('#142c48', '#1e4260', '#2c5a78', '#40748c')), m, .3); C1 = far_(more(ramp('#1c3c5a', '#2c5872', '#447a88')), m, .3)
    for x, h, w in ((60, 150, 15), (150, 100, 20), (300, 176, 13), (520, 128, 22), (640, 190, 14), (790, 140, 17), (900, 110, 22)): tower(p, x, 330, w, h, R, R[:3], False)
    for x, w in ((225, 34), (420, 40), (715, 32)): p.c.tex = 'stone'; blocks(p, x - w, x + w, 256, 330, R, 9, 16); p.c.tex = 'scale'; p.c.ball((M + x, 256), w * .92, w * .8, R[1:], base=.52); p.c.tex = None; [p.c.tube(bend([(M + x + a * w * .9, 256), (M + x + a * w * .7, 256 - w * .5), (M + x, 256 - w * .8)], 5), [.7] * 11, R[:2]) for a in (-.7, -.3, .1, .5)]; p.c.tube([(M + x, 256 - w * .8), (M + x, 256 - w * 1.15)], [1.4, .6], R[1:])
    [crag(p, x, 345, w, h, C1) for x, w, h in ((30, 60, 50), (170, 70, 60), (350, 76, 52), (480, 60, 66), (590, 80, 50), (760, 72, 60), (880, 70, 50))]; return p.done(.1, .1, .3, ink='#1a4060')
def hollow_mid():
    p = Pen(12); R = more(ramp('#0e2238', '#173650', '#255070', '#3c7088', '#64989c')); K = more(ramp('#0c3040', '#165058', '#2c7468')); P_ = more(ramp('#4a1c40', '#843c62', '#c0647e', '#eca0a8')); O = more(ramp('#1c4a5c', '#2c7480', '#5caea0', '#a4dcc0')); c = p.c; r = p.r
    for x in range(20, 960, 34): L = r.uniform(26, 96); w = r.uniform(6, 13); c.tex = 'stone'; c.poly([(M + x - w, -4), (M + x + w, -4), (M + x + w * .5, L * .4), (M + x + 1, L), (M + x - w * .5, L * .5)], R[:4], base=.4 + r.uniform(-.06, .06), axis=((M + x, 0), (M + x, L)))
    for x, w, h, g in ((120, 46, 96, ()), (246, 46, 96, (2, 3)), (640, 52, 88, ()), (790, 40, 70, (4,))): arch(p, x, 336, w, h, 17, R, g)
    blocks(p, 40, 330, 158, 172, R[1:], 7, 16, .54); [c.poly([(M + x - 5, 158), (M + x + 5, 158), (M + x + 5, 148), (M + x - 5, 148)], R[1:], base=.56) for x in range(52, 330, 22) if x not in (184, 206)]
    statue(p, 440, 334, 172, R[1:]); column(p, 530, 336, 120, 12, R, True); column(p, 900, 336, 176, 14, R); column(p, 940, 336, 96, 12, R, True)
    [weed(p, x, y, h, K) for x, y, h in ((78, 172, -40), (150, 172, -52), (212, 172, -34), (296, 172, -58), (610, 200, -40), (700, 210, -46))]
    [crag(p, x, 346, w, h, R[:4]) for x, w, h in ((10, 40, 34), (200, 44, 26), (360, 50, 40), (500, 46, 30), (720, 50, 36), (850, 44, 30))]; [coral(p, x, 326, h, Q) for x, h, Q in ((184, 34, P_), (372, 40, O), (488, 30, P_), (560, 38, O), (706, 34, P_), (862, 40, O), (24, 36, P_))]; [brain(p, x, 334, q, Q) for x, q, Q in ((206, 13, O), (346, 15, P_), (576, 14, P_), (742, 16, O), (836, 12, P_))]; return p.done(ink='#0c2036')
def hollow_near():
    p = Pen(13); R = more(ramp('#070e1c', '#0c1a2e', '#142a42', '#20405a')); K = more(ramp('#08202a', '#0e3a40', '#1a5c54', '#3c8a70')); P_ = more(ramp('#34102c', '#642448', '#9c4460', '#cc7484')); r = p.r
    [weed(p, x + r.uniform(-8, 8), 334, r.uniform(60, 150), K, 3) for x in (30, 52, 74, 240, 262, 470, 492, 520, 700, 726, 910)]; [crag(p, x, 350, w, h, R) for x, w, h in ((60, 60, 48), (180, 44, 30), (300, 56, 40), (500, 70, 54), (640, 40, 28), (760, 60, 44), (900, 56, 50))]
    [coral(p, x, 330, h, P_) for x, h in ((120, 40), (330, 48), (560, 42), (800, 46))]; [brain(p, x, 338, q, P_ if i % 2 else K[1:]) for i, (x, q) in enumerate(((150, 16), (222, 13), (368, 18), (600, 16), (680, 13), (840, 17)))]; [weed(p, x, 336, r.uniform(20, 44), K, 1.8) for x in range(10, 960, 27)]; return p.done(.2, .2, .5, ink='#060c18')

ST = more(ramp('#6c6484', '#948aa4', '#beb2c0', '#e2d6d4', '#fbf2e4')); GD = more(ramp('#7a5a24', '#ac842c', '#d8b048', '#f4dc88')); CL_ = more(ramp('#a49cc4', '#c4b8d4', '#e2d4dc', '#f6e8de', '#fff8ec', '#ffffff')); RK = more(ramp('#564c70', '#7c7090', '#a89aac', '#cfc0c4')); BK_ = more(ramp('#5c4a50', '#8c7468', '#b89c84'))
def sky_far():
    p = Pen(21); m = '#b4c4dc'; C1 = far_(CL_, m, .34); S1 = far_(RK, m, .5); T1 = far_(ST, m, .4); G1 = far_(GD, m, .4)
    for x, y, w, h in ((90, 330, 130, 170), (300, 330, 120, 110), (470, 330, 130, 200), (680, 330, 130, 130), (860, 330, 120, 180)): pile(p, x, y, w, h, C1, 17, 130)
    for x, y, w, d in ((210, 110, 40, 34), (580, 84, 50, 42), (780, 140, 34, 28), (390, 160, 28, 22)): island(p, x, y, w, d, S1, G1); falls(p, x + w * .5, y + 4, 60, 2.4) if w > 38 else None
    temple(p, 580, 82, 24, 24, T1); temple(p, 210, 108, 17, 18, T1); tree(p, 610, 82, 26, far_(BK_, m, .4), G1); tree(p, 782, 138, 26, far_(BK_, m, .4), G1); return p.done(.1, .06, .2, ink='#98a4c4')
def sky_mid():
    p = Pen(22); m = '#b8c4dc'; S1 = far_(RK, m, .42); T1 = far_(ST, m, .36); G1 = far_(GD, m, .4); B1 = far_(BK_, m, .4)
    for x, y, w, d in ((130, 170, 96, 74), (420, 226, 84, 60), (690, 150, 104, 84), (900, 230, 62, 48), (300, 96, 34, 26)): island(p, x, y, w, d, S1, G1)
    temple(p, 690, 146, 56, 52, T1); temple(p, 96, 166, 36, 38, T1); [column(p, x, y, h, 6, T1, q) for x, y, h, q in ((170, 166, 60, False), (198, 166, 34, True), (376, 222, 70, False), (404, 222, 44, True), (470, 222, 60, False), (770, 146, 58, True), (884, 226, 50, False))]
    tree(p, 436, 222, 54, B1, G1); tree(p, 620, 146, 48, B1, G1); tree(p, 920, 226, 44, B1, G1); tree(p, 300, 92, 34, B1, G1); falls(p, 214, 174, 130, 4); falls(p, 604, 154, 150, 4.4); falls(p, 494, 230, 90, 3.4)
    for x, w, h in ((40, 90, 56), (250, 100, 66), (520, 110, 60), (800, 110, 72)): pile(p, x, 350, w, h, far_(CL_, m, .3), 13, 90)
    return p.done(.14, .1, .3, ink='#a09cbc')
def sky_near():
    p = Pen(23); c = p.c
    for x, w, h in ((60, 110, 60), (230, 100, 44), (400, 120, 64), (600, 110, 48), (770, 110, 66), (920, 90, 50)): pile(p, x, 356, w, h, far_(CL_, '#d4cce0', .22), 12, 120)
    for x, y, h, w, q in ((110, 326, 120, 13, False), (182, 330, 66, 12, True), (520, 326, 150, 14, False), (590, 330, 50, 13, True), (846, 328, 110, 13, True)): column(p, x, y, h, w, ST, q)
    blocks(p, 98, 140, 206 - 9, 206, ST[1:], 9, 18, .56) if False else None
    for x, y0 in ((110, 206), (520, 176)): c.tex = 'leaf'; [c.tube(bend([(M + x + a, y0), (M + x + a + 4, y0 + 20), (M + x + a - 3, y0 + h_)], 5), np.linspace(1.6, .5, 11), more(ramp('#5c6440', '#8c9054', '#c0b870'))) for a, h_ in ((-10, 50), (-2, 34), (7, 62))]
    c.tex = 'cloth'; q = bend([(M + 110, 200), (M + 310, 262), (M + 520, 172)], 16); c.tex = None; c.tube(q, [.8] * len(q), BK_[:2]); c.tex = 'cloth'; FL = [more(ramp(*h)) for h in (('#7c2c38', '#b8505c', '#e08c84'), ('#2c5878', '#4c8cac', '#94c4d0'), ('#8c6420', '#c89a38', '#f0d078'), ('#5c5030', '#8c8450', '#c4bc80'))]; [c.poly([q[i], q[i + 1], ((q[i][0] + q[i + 1][0]) / 2 + 3, q[i][1] + 15)], FL[i % 4], base=.56) for i in range(1, len(q) - 2, 2)]
    [crag(p, x, 352, w, h, RK) for x, w, h in ((180, 30, 22), (330, 40, 26), (590, 34, 24), (700, 40, 28), (850, 36, 24))]; tree(p, 690, 330, 92, BK_, GD); c.tex = None; [c.tube([(M + x, 334), (M + x + p.r.uniform(-5, 5), 334 - p.r.uniform(8, 22))], [1, .3], GD) for x in p.r.uniform(0, 960, 80)]; return p.done(.18, .16, .4, ink='#665c84')

NS = more(ramp('#17122c', '#2a2146', '#443866', '#665888', '#9486b0')); SL = more(ramp('#141026', '#241c44', '#3c3068', '#5c4c8c'))
def spire_far():
    p = Pen(31); m = '#4a3468'; R = far_(NS, m, .42); L_ = far_(SL, m, .36)
    for x, h, w in ((70, 190, 20), (130, 250, 15), (186, 170, 22), (420, 210, 18), (480, 290, 21), (545, 220, 17), (606, 160, 22), (820, 230, 18), (880, 180, 22)): tower(p, x, 336, w, h, R, L_)
    for x0, x1, y in ((86, 176, 236), (436, 532, 196), (836, 868, 216)): blocks(p, x0, x1, y, y + 12, R[1:], 6, 12, .52); [arch(p, x, y + 40, 9, 14, 4, R) for x in range(x0 + 14, x1 - 8, 26)]
    blocks(p, 30, 230, 268, 336, R, 9, 16); blocks(p, 390, 650, 260, 336, R, 9, 16); blocks(p, 790, 920, 270, 336, R, 9, 16); [p.c.poly([(M + x - 4, y), (M + x + 4, y), (M + x + 4, y - 7), (M + x - 4, y - 7)], R[1:], base=.56) for y, a, b in ((268, 34, 230), (260, 394, 650), (270, 794, 920)) for x in range(a, b, 15)]
    [crag(p, x, 350, w, h, R[:4]) for x, w, h in ((290, 90, 80), (720, 80, 90), (0, 60, 60), (350, 60, 50))]; return p.done(.1, .08, .3, ink='#32244c')
def spire_mid():
    p = Pen(32); c = p.c; r = p.r
    for x, w, h in ((110, 48, 130), (236, 48, 130), (600, 54, 118), (742, 54, 118)): # a cloister, pointed, with tracery
        t = 14; blocks(p, x - w - t, x - w, 336 - h, 336, NS, 11, 10); blocks(p, x + w, x + w + t, 336 - h, 336, NS, 11, 10, .42); c.tex = 'stone'
        for s in (-1, 1): L = [(x + s * w * (1 - (k / 9) ** 1.5), 336 - h - w * 1.5 * sin(k / 9 * pi / 2)) for k in range(10)]; [c.poly([(M + L[k][0], L[k][1]), (M + L[k + 1][0], L[k + 1][1]), (M + L[k + 1][0] + s * t * .7, L[k + 1][1] - t * .8), (M + L[k][0] + s * t, L[k][1] - t * .3)], NS[1:], base=.52 + .08 * (k % 2)) for k in range(9)]
        c.tex = None; top = 336 - h - w * .5; c.tube([(M + x + cos(a) * w * .34, top + sin(a) * w * .34) for a in np.linspace(0, 2 * pi, 21)], [2] * 21, NS[1:]); [c.tube([(M + x, top), (M + x + cos(a) * w * .32, top + sin(a) * w * .32)], [1.2, 1.2], NS[1:]) for a in np.arange(6) * pi / 3]; [c.tube([(M + x + a, 336 - h + 6), (M + x + a, 336)], [1.6, 1.6], NS[1:]) for a in (-w * .33, w * .33)]
    blocks(p, 40, 306, 106, 124, NS[1:], 9, 18, .52); blocks(p, 524, 818, 106, 124, NS[1:], 9, 18, .52); [c.poly([(M + x - 5, 106), (M + x + 5, 106), (M + x + 3, 92), (M + x, 80), (M + x - 3, 92)], NS[1:], base=.56) for x in list(range(48, 306, 32)) + list(range(532, 818, 32))]
    statue(p, 420, 336, 150, NS[1:]); [column(p, x, 336, h, 11, NS, q) for x, h, q in ((360, 130, True), (478, 90, True), (880, 170, False), (930, 110, True))]
    for x, n in ((174, 9), (672, 11), (292, 7)): c.tex = 'iron'; IR = more(ramp('#14141c', '#2c2c3a', '#4c4c5e', '#767688')); [c.tube([(M + x + 1.4 * sin(z), 124 + z * 8), (M + x + 1.4 * sin(z + 1), 130 + z * 8)], [2 if z % 2 else 1.2] * 2, IR) for z in range(n)]; y = 124 + n * 8; [c.tube(bend([(M + x, y), (M + x + a, y + 9), (M + x + a * .9, y + 30)], 4), [1] * 9, IR) for a in (-11, -5, 5, 11)]; [c.tube([(M + x - 11, y + b), (M + x + 11, y + b)], [1.3, 1.3], IR) for b in (12, 30)]
    [crag(p, x, 348, w, h, NS[:4]) for x, w, h in ((170, 44, 26), (340, 40, 30), (500, 50, 36), (670, 44, 26), (850, 40, 30), (950, 40, 34))]; return p.done(ink='#150f28')
def spire_near():
    p = Pen(33); c = p.c; r = p.r; D = more(ramp('#0a0816', '#15102a', '#261e42', '#40345e')); IR = more(ramp('#0a0a12', '#1a1a28', '#30304a', '#54546c'))
    for x0, x1 in ((40, 230), (400, 560), (700, 880)): # railings
        c.tex = 'iron'; [c.tube([(M + x, 338), (M + x, 282)], [1.5, 1.5], IR) for x in range(x0, x1, 13)]; [c.poly([(M + x - 3.4, 283), (M + x, 271), (M + x + 3.4, 283)], IR[1:], base=.6) for x in range(x0, x1, 13)]; [c.tube([(M + x0 - 3, y), (M + x1 - 8, y)], [1.6, 1.6], IR) for y in (290, 326)]
    for x, h, k in ((270, 40, 0), (312, 50, 1), (356, 34, 0), (604, 46, 1), (650, 36, 0), (920, 44, 1), (18, 38, 0)): # stones for people
        c.tex = 'stone'; a = r.uniform(-4, 4); (c.poly([(M + x - 13, 340), (M + x - 12 + a, 340 - h * .7), (M + x - 7 + a, 340 - h), (M + x + 7 + a, 340 - h), (M + x + 12 + a, 340 - h * .7), (M + x + 13, 340)], D[1:], base=.5) if not k else [c.poly(q, D[1:], base=.52) for q in ([(M + x - 4, 340), (M + x - 4 + a, 340 - h * 1.2), (M + x + 4 + a, 340 - h * 1.2), (M + x + 4, 340)], [(M + x - 15 + a, 340 - h * .8), (M + x - 15 + a, 340 - h * 1.0), (M + x + 15 + a, 340 - h * 1.0), (M + x + 15 + a, 340 - h * .8)])]); c.tex = None; [c.tube([(M + x - 6 + a, 340 - h * q), (M + x + 6 + a, 340 - h * q)], [.7, .7], D[:2]) for q in (.4, .55)]
    for x in (250, 585, 895): c.tex = 'bark'; B = D; c.tube(bend([(M + x, 340), (M + x - 8, 280), (M + x + 10, 220)], 6), np.linspace(8, 3, 13), B); [c.tube(bend([(M + x + a, y), (M + x + a + s * 26, y - 22), (M + x + a + s * L, y - 40 + g)], 6), np.linspace(3, .5, 13), B) for a, y, s, L, g in ((-4, 270, -1, 58, -8), (2, 250, 1, 52, 4), (8, 226, -1, 40, -20), (9, 224, 1, 46, -24), (-2, 290, 1, 40, 14))]
    [crag(p, x, 352, w, h, D) for x, w, h in ((100, 50, 24), (230, 40, 34), (380, 44, 26), (580, 50, 34), (680, 40, 24), (800, 50, 28), (900, 44, 36))]; c.tex = 'flame'; [lick(c, (M + x + z * 4, 342 - (z % 2) * 0), -pi / 2, 9 - abs(z) * 2, 1.8, z + x, ramp('#6a3ca0', '#a878e0', '#e8d8ff')) for x in (356, 650) for z in (-1, 0, 1)]; return p.done(.2, .2, .5, ink='#080612')

def cinder_far():
    p = Pen(41); c = p.c; r = p.r; m = '#b05c38'; R = far_(more(ramp('#3c1c20', '#5c2c28', '#844430', '#b06a40', '#d89a60')), m, .3); R2 = far_(more(ramp('#2c1418', '#48222a', '#6c342c', '#94503a')), m, .16)
    def mount(x, y, w, h, Q, seed): # strata, gullies and a lit side
        g = np.random.default_rng(seed); c.tex = 'stone'; n = 15; T = [(x + (i / n * 2 - 1) * w, y - h * (1 - abs(i / n * 2 - 1) ** 1.15) * (1 + g.uniform(-.07, .07))) for i in range(n + 1)]
        for i in range(n): (x0, y0), (x1, y1) = T[i], T[i + 1]; s = -1 if (x0 + x1) / 2 < x else 1; k = 5; [c.poly([(M + x0 + (s * -6) * j * .5, y0 + (y - y0) * j / k), (M + x1 + (s * -6) * j * .5, y1 + (y - y1) * j / k), (M + x1 + (s * -6) * (j + 1) * .5, y1 + (y - y1) * (j + 1) / k + 1), (M + x0 + (s * -6) * (j + 1) * .5, y0 + (y - y0) * (j + 1) / k + 1)], Q, base=(.62 if s < 0 else .38) + g.uniform(-.1, .1) - .02 * j, axis=((M + x, y), (M + x0, y0))) for j in range(k)]
    mount(170, 340, 190, 170, R, 1); mount(860, 340, 170, 150, R, 2); mount(520, 340, 230, 250, R2, 3)
    top = (520, 340 - 250); c.tex = 'flame'; c.poly([(M + top[0] - 26, top[1] + 22), (M + top[0] - 12, top[1] + 10), (M + top[0] + 14, top[1] + 9), (M + top[0] + 28, top[1] + 24), (M + top[0], top[1] + 30)], FIRE[2:6], True)
    for pts, w in ((((-6, 26), (-22, 70), (-14, 110), (-44, 170)), 4), (((8, 26), (22, 60), (16, 120), (40, 200)), 5), (((0, 28), (4, 80), (-4, 130), (6, 180)), 3.4)): q = bend([(M + top[0] + a, top[1] + b) for a, b in pts], 8); c.tex = None; c.tube(q, np.linspace(w + 1.4, 1.6, len(q)), FIRE[1:3], True); c.tube(q, np.linspace(w * .6, .6, len(q)), FIRE[3:6], True)
    for z in range(70): # crust, riding down on it
        k = z % 3; P0 = (((-6, 26), (-22, 70), (-14, 110), (-44, 170)), ((8, 26), (22, 60), (16, 120), (40, 200)), ((0, 28), (4, 80), (-4, 130), (6, 180)))[k]; q = bend([(M + top[0] + a, top[1] + b) for a, b in P0], 8); X_, Y_ = q[int(r.integers(1, len(q)))]; X_ += r.uniform(-4, 4); Y_ += r.uniform(-4, 4); e = r.uniform(1, 2.6); c.poly([(X_ - e, Y_), (X_, Y_ - e * 1.3), (X_ + e * 1.2, Y_ + .4), (X_, Y_ + e)], FIRE[0:2] if z % 4 else FIRE[4:6], True)
    [lick(c, (M + top[0] + a, top[1] + 16), -pi / 2 + a * .012, l, 7, a, FIRE[1:5], .6) for a, l in ((-14, 34), (0, 56), (13, 40))]; SM = far_(more(ramp('#241418', '#3c2024', '#5c3430', '#84503c')), m, .1); [pile(p, top[0] + a, top[1] - 20 - b, w, h_, SM, 11, 60) for a, b, w, h_ in ((6, 6, 28, 30), (26, 34, 44, 34), (60, 56, 62, 30))]
    mount(20, 346, 130, 90, R2, 4); mount(330, 346, 120, 84, R2, 5); mount(730, 346, 140, 96, R2, 6); return p.done(.1, .1, .3, ink='#6e3428')
def cinder_mid():
    p = Pen(42); c = p.c; r = p.r; D = more(ramp('#1c0e12', '#32181c', '#54282a', '#7c4234', '#ac6c48')); BN = more(ramp('#5a3c30', '#8c6448', '#c09870', '#e4c8a0'))
    for x0, n, hh in ((40, 7, 110), (420, 9, 150), (820, 6, 100)): # basalt, in organ pipes
        for k in sorted(range(n), key=lambda k: -abs(k - n / 2)): x = x0 + k * 15; h = hh * (1 - .13 * abs(k - n / 2)) * r.uniform(.8, 1.05); c.tex = 'stone'; X = M + x; c.poly([(X - 8, 340), (X - 8, 340 - h), (X - 1, 340 - h - 4), (X - 1, 340)], D, base=.6); c.poly([(X - 1, 340), (X - 1, 340 - h - 4), (X + 8, 340 - h), (X + 8, 340)], D, base=.4); c.poly([(X - 8, 340 - h), (X - 1, 340 - h - 4), (X + 8, 340 - h), (X + 1, 340 - h + 3)], D[2:], base=.6); c.tex = None; [c.tube([(X - 8, y), (X - 1, y - 2), (X + 8, y)], [.6] * 3, D[:2]) for y in np.arange(340 - h + 20, 336, 24)]
    c.tex = 'bone'; X = M + 640; c.tube(bend([(X - 120, 338), (X, 250), (X + 110, 322)], 10), np.interp(range(21), [0, 10, 20], [4, 8, 6]), BN); [c.tube(bend([(X - 90 + k * 24, 300 - 40 * sin((k + 1) / 8 * pi)), (X - 110 + k * 27, 262 - 50 * sin((k + 1) / 8 * pi)), (X - 74 + k * 24, 340)], 7), np.linspace(4.4, 1.2, 15), BN, base=.52) for k in range(7)] # something very large lay down here
    c.poly([(X + 100, 330), (X + 108, 296), (X + 134, 286), (X + 160, 300), (X + 178, 318), (X + 170, 330), (X + 140, 334)], BN, base=.56); c.ball((X + 134, 306), 7, 6, D[:2]); c.tex = None; [c.tube([(X + a, 330), (X + a + 1, 340)], [2, .5], BN[1:]) for a in range(142, 172, 6)]; [c.tube(bend([(X + 116, 290), (X + 100, 262), (X + 118, 244)], 5), np.linspace(4, .6, 11), BN) for _ in (0,)]
    for x, h, s in ((190, 150, 1), (300, 110, -1), (380, 90, 1), (930, 140, -1)): c.tex = 'bark'; c.tube(bend([(M + x, 342), (M + x - 8 * s, 342 - h * .5), (M + x + 12 * s, 342 - h)], 7), np.linspace(9, 2.6, 15), D); [c.tube(bend([(M + x + a * s, 342 - h * u), (M + x + (a + q * .5) * s, 342 - h * u - 24), (M + x + (a + q) * s, 342 - h * u - 40)], 6), np.linspace(4, .6, 13), D) for a, u, q in ((-6, .4, -44), (-4, .56, 46), (4, .74, -38), (9, .88, 34), (-6, .3, 38))]; c.tex = None; [c.tube([(M + x + a, 342 - h * u), (M + x + a + 2, 342 - h * u + 12)], [1, .6], FIRE[2:5], True) for a, u in ((-3, .3), (-4, .5))]
    [crag(p, x, 350, w, h, D[:4]) for x, w, h in ((140, 50, 34), (260, 50, 28), (370, 44, 34), (570, 40, 26), (780, 50, 30), (960, 44, 34))]; return p.done(ink='#1c0c10')

ALL = {f.__name__: f for f in (hollow_far, hollow_mid, hollow_near, sky_far, sky_mid, sky_near, spire_far, spire_mid, spire_near, cinder_far, cinder_mid)}
HOW = dict(far=.85, mid=1., near=.8)
def one(n): rough(ALL[n](), HOW[n.split('_')[1]], sum(map(ord, n))).quantize(110, method=Image.Quantize.FASTOCTREE).save(f'{OUT}/{n}.png', optimize=True); return n
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: print(*ex.map(one, sys.argv[1:] or ALL))
