#!/usr/bin/env python3
"""The way from one room to the next, and into a shrine: a gate of each element, and what moves inside it.
assets/scenery/door_<element>.png and _glow (the gate, 128 x 150, its foot at 64, 146), altar_<element>.png and _glow (the same, half as large again, 176 x 200, foot at 88, 196),
way_<element>.png (eight pictures of what fills it, 48 x 84 each, foot at 24, 84).  Usage: python tools/build_doors.py [element ...]"""
import math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from pixels import ramp
from fine import Fine, more
from bolts import zig, bolt
from build_calls import bend
from build_icons import ELEM
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'scenery'); sin, cos, pi = math.sin, math.cos, math.pi
STONE = {'fire': more(ramp('#1c1418', '#3a2a2c', '#5e4644', '#8a6a5e', '#b89480')), 'water': more(ramp('#14223a', '#28405e', '#446484', '#6e92aa', '#a8c8d0')), 'grass': more(ramp('#1e1a14', '#3a3024', '#5e4c36', '#86704e', '#b49c74')),
         'wind': more(ramp('#2a1a1c', '#54302c', '#86503e', '#b47c58', '#dcb088')), 'volt': more(ramp('#1a1a26', '#343448', '#585a70', '#8a8ea2', '#c8ccd6')), 'dark': more(ramp('#1a1524', '#3a3248', '#6a6078', '#a096a8', '#dcd2d8'))}
METAL = more(ramp('#3c1c10', '#7c4018', '#c07a2c', '#eab04c', '#ffe49c'))
def inside(y): return 23. * (1 - max(0., (y - 48) / 36.) ** 2.3 * .9) if y < 84 else 0. # half the width of the opening, y above the foot

class D:
    def __init__(d, e, z, W, H): d.e, d.z = e, z; d.c = Fine(W, H); d.o = (W / 2, H - 4); d.R, d.L = ELEM[e]; d.S = STONE[e]; d.r = np.random.default_rng(len(e) * 7 + 5)
    def p(d, x, y): return (d.o[0] + x * d.z, d.o[1] - y * d.z)
    def tube(d, P, w, R=None, g=False, base=.56): w = np.atleast_1d(np.array(w, float)); w = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(w)), w) * d.z; d.c.tube([d.p(*q) for q in P], np.maximum(w, .45), d.L if g else d.S if R is None else R, g, base)
    def poly(d, P, R=None, g=False, base=.56, **k): d.c.poly([d.p(*q) for q in P], d.L if g else d.S if R is None else R, g, **({} if g else dict(base=base)), **k)
    def ball(d, x, y, r, R=None, g=False, base=.58, ry=None): d.c.ball(d.p(x, y), r * d.z, (ry or r) * d.z, d.L if g else d.S if R is None else R, g, base=base)
    def both(d, fn): [fn(s) for s in (-1, 1)]
    def steps(d): d.poly([(-44, 0), (44, 0), (41, 4.5), (-41, 4.5)], base=.5); d.poly([(-37, 4.5), (37, 4.5), (34, 8), (-34, 8)], base=.62); [d.tube([(x, 1), (x + d.r.uniform(-1, 1), 4)], [.4, .4], d.S[:2]) for x in (-28, -9, 13, 31)]
    def block(d, a, b, w0, w1, k, R=None): # a stone between two heights of a side: a along, w out from the opening
        for s in (-1, 1): d.poly([(s * (inside(a) + w0), a + .5), (s * (inside(a) + w1), a + .5 - .16 * (w1 - w0)), (s * (inside(b) + w1), b - .5 - .16 * (w1 - w0) * (b > 60)), (s * (inside(b) + w0), b - .5)], R, base=.5 + .1 * ((k * 7 + (s > 0)) % 3 - 1))

def fire(d): # a forge: brick, iron, and it is lit
    for i in range(9): y = 8 + i * 8.6; d.block(y, min(85, y + 8.6), .5, 11 + (i % 2) * 1.5, i)
    d.poly([(-9, 80), (9, 80), (12, 96), (-12, 96)], base=.62); d.both(lambda s: d.block(26, 30, 0, 14, 3, METAL[1:4])); d.block(58, 62, 0, 14, 2, METAL[1:4])
    d.both(lambda s: (d.poly([(s * 10, 92), (s * 22, 98), (s * 33, 110), (s * 36, 126), (s * 27, 113), (s * 15, 105), (s * 8, 104)], METAL[1:], base=.56), d.poly([(s * 24, 72), (s * 40, 74), (s * 37, 82), (s * 27, 82)], METAL[:4])))
    for x, y, h, w in ((-33, 81, 20, 5.5), (33, 81, 20, 5.5), (0, 97, 26, 7)): d.poly([(x, y + h), (x + w * .5, y + h * .5), (x + w, y + h * .18), (x + w * .6, y - 1), (x - w * .6, y - 1), (x - w, y + h * .2), (x - w * .35, y + h * .45)], d.R[2:], base=.62); d.poly([(x, y + h * .6), (x + w * .5, y + h * .15), (x, y), (x - w * .5, y + h * .15)], g=True)
    for s in (-1, 1): [d.tube([(s * (28 + d.r.uniform(-2, 3)), y), (s * (30 + d.r.uniform(-3, 3)), y + 4), (s * 27, y + 8)], [.35, .7, .3], g=True) for y in (12, 38, 64)]
def water(d): # worn smooth, and grown over: two waves meet over it, with a pearl between them
    for i in range(8): y = 8 + i * 9.6; [d.ball(s * (inside(min(83, y + 5)) + 6.5), y + 4.6, 7.4 - .2 * i, base=.54, ry=5.6) for s in (-1, 1)]
    d.both(lambda s: (d.poly([(s * u, v) for u, v in ((40, 66), (38, 84), (28, 100), (14, 107), (4, 101), (3, 93), (9, 90), (14, 95), (21, 91), (26, 80), (28, 68))], d.R[1:], curve=True, base=.56), d.tube(bend([(s * 37, 72), (s * 32, 90), (s * 18, 101), (s * 8, 98)], 5), [.5, 1.3, 1.1, .5], g=True), d.tube(bend([(s * 32, 70), (s * 27, 86), (s * 16, 95)], 4), [.4, .8, .4], d.R[:3])))
    d.ball(0, 92, 6.2, ramp('#7c8cb0', '#b8c8dc', '#ecf4f8', '#ffffff')); d.ball(-1.6, 94, 1.7, g=True); pink = more(ramp('#5c2448', '#94406c', '#cc6a8c', '#f0a4a8'))
    for s in (-1, 1):
        for k, (x, h) in enumerate(((34, 20), (38, 13), (31, 11), (42, 16))): d.tube(bend([(s * x, 3), (s * (x + 2), 3 + h * .5), (s * (x + 1 - k), 3 + h)], 4), [1.7, 1.2, 1.5], pink if k % 2 == (s > 0) else d.R[1:4], base=.55); d.ball(s * (x + 1 - k), 3 + h, 1.5, pink[1:] if k % 2 == (s > 0) else d.R[2:])
        d.poly([(s * (31 + 7 * cos(a)), 46 + 7 * sin(a)) for a in np.linspace(-.5, pi + .5, 9)] + [(s * 31, 41)], ramp('#8c7468', '#c8a88c', '#f0dcbc', '#fff8e4'), base=.6); [d.tube([(s * 31, 42), (s * (31 + 6 * cos(a)), 46 + 6 * sin(a))], [.35, .3], ramp('#8c7468', '#a88c78')) for a in (.4, 1.2, 2.0, 2.8)]
def grass(d): # two trees that leaned together until nobody could say which was which
    for s in (-1, 1):
        for k, (o, w) in enumerate(((12, 6.5), (5, 4.6), (18, 3.6))):
            P = [(s * (inside(min(83, y)) + o + 3.4 * sin(y * .075 + k * 2.1)), y) for y in np.linspace(0, 82, 14)]; d.tube([(s * (inside(0) + o + 9), -1)] + P + [(-s * (4 + k * 6), 92 + k * 5), (-s * (16 + k * 5), 96 + k * 7)], [w * 1.3, w, w * .85, w * .7, w * .3], base=.5 + .05 * k)
        d.tube(bend([(s * 20, 94), (s * 30, 106), (s * 28, 118), (s * 36, 126)], 4), [2.6, 1.8, .6], base=.56); d.tube(bend([(s * 28, 108), (s * 39, 108), (s * 45, 114)], 4), [1.6, .5], base=.56)
        for x, y, a in ((36, 126, .3), (45, 114, 1.2), (30, 119, -.8), (40, 107, 1.9), (33, 84, 1.7), (31, 60, 1.5), (22, 101, .1), (35, 30, 1.3), (29, 98, 1.0)):
            for t in (-.55, .55): b = a + t; u = np.array([sin(b), cos(b)]); m = np.array([-u[1], u[0]]); q = np.array([x, y]); d.poly([(s * v[0], v[1]) for v in (q, q + u * 4 + m * 2.7, q + u * 10, q + u * 4 - m * 2.7)], d.R[1:4] if t < 0 else d.R[2:], base=.56)
        for x, h in ((9, 14), (16, 20), (4, 8)): d.tube(bend([(s * x, 86), (s * (x + 1.4), 86 - h * .5), (s * (x - .6), 86 - h)], 4), [.6, .4], d.R[:3]); d.ball(s * (x - .6), 86 - h, 1.3, g=True)
        for x, y in ((27, 91), (34, 46)): [d.ball(s * x + 2.5 * cos(a), y + 2.5 * sin(a), 1.9, ramp('#b05c74', '#e898a4', '#ffd4d4')) for a in np.arange(5) * 2 * pi / 5 + .3]; d.ball(s * x, y, 1.3, ramp('#e8a838', '#ffe08a'))
def wind(d): # posts, a beam that lifts at the ends, a rope, and paper that is never still
    d.both(lambda s: (d.tube([(s * 33, 0), (s * 29, 92)], [4.6, 3.7], base=.54), d.poly([(s * 26, 0), (s * 40, 0), (s * 38, 9), (s * 28, 9)], more(ramp('#2c3438', '#4c5a5e', '#7c8c8c', '#b0bebc'))), [d.tube([(s * (33 - y * .043) - 5, y), (s * (33 - y * .043) + 5, y)], [.9, .9], METAL[1:4]) for y in (22, 25, 66, 69)]))
    d.poly([(-37, 80), (37, 80), (37, 85.5), (-37, 85.5)], base=.52); d.poly([(-56, 107), (-46, 99), (-20, 94), (0, 93), (20, 94), (46, 99), (56, 107), (52, 113), (24, 104), (0, 102), (-24, 104), (-52, 113)], d.S[1:], base=.6); d.poly([(-59, 113), (-48, 105), (-20, 100.6), (0, 99.6), (20, 100.6), (48, 105), (59, 113), (55, 117), (24, 107.5), (0, 105.6), (-24, 107.5), (-55, 117)], d.R[1:4], base=.56)
    d.poly([(-5, 84), (5, 84), (6, 98), (-6, 98)], d.S[1:4], base=.5); d.ball(0, 91, 3.2, g=True); hemp = more(ramp('#5c4a30', '#94784c', '#ccb07c', '#f0dcb0')); rope = bend([(-28, 82), (-14, 73), (0, 71), (14, 73), (28, 82)], 6); d.tube(rope, [1.4, 2.5, 3.0, 2.5, 1.4], hemp); [d.tube([(x - 1, y - 2), (x + 1.4, y + 2)], [.4, .4], hemp[:2]) for x, y in rope[2:-2:2]]
    for x, y, s in ((-19, 74, 1), (-7, 70, -1), (7, 70, 1), (19, 74, -1)): [d.poly([(x + s * o - 2.6, y - i * 5), (x + s * o + 2.6, y - i * 5 + 1), (x + s * o + 2.6 + s, y - i * 5 - 5), (x + s * o - 2.6 + s, y - i * 5 - 6)], ramp('#a8bcb8', '#dceae4', '#ffffff'), base=.72) for i, o in enumerate((0, 2, .4))]
    for s in (-1, 1): d.tube([(s * 47, 100), (s * 47, 92)], [.5, .5], hemp); d.poly([(s * 47 - 3.4, 82), (s * 47 + 3.4, 82), (s * 47 + 2.2, 90), (s * 47, 92.5), (s * 47 - 2.2, 90)], METAL[1:], base=.58); d.tube([(s * 47, 82), (s * 48, 76)], [.5, .4], d.R[2:]); d.poly([(s * 48 - 1.8, 76), (s * 48 + 1.8, 76), (s * 49.5 + 1.8, 68), (s * 49.5 - 1.8, 68)], d.R[2:], base=.6)
def volt(d): # two coils that have been told to stay apart
    for s in (-1, 1):
        d.poly([(s * 24, 0), (s * 43, 0), (s * 41, 13), (s * 26, 13)], base=.5); d.poly([(s * 26, 13), (s * 41, 13), (s * 39, 17), (s * 28, 17)], METAL[1:4], base=.56); d.tube([(s * 33.5, 17), (s * 31, 84)], [4.2, 3.4], d.S[:4], base=.5)
        for i in range(15): y = 20 + i * 4.1; x = 33.5 - (y - 17) * .037; d.tube([(s * x - 6.6 + .1 * i, y - .8), (s * x + 6.6 - .1 * i, y + .8)], [1.35, 1.35], METAL[1:] if i % 5 else d.S[2:], base=.56)
        d.poly([(s * 25, 82), (s * 38, 82), (s * 36, 88), (s * 27, 88)], base=.6); d.tube([(s * 31, 88), (s * 27, 100), (s * 18, 109)], [2.4, 1.9, 1.5], d.S[1:], base=.6); d.ball(s * 17, 110, 5.0, METAL[1:], base=.6); d.ball(s * 16, 111.4, 1.8, g=True)
        d.tube([(s * 38, 86), (s * 47, 96), (s * 46, 112)], [1.3, 1.1, .5], METAL[1:4]); d.ball(s * 46, 113, 1.6, g=True); [d.ball(s * 34, y, 1.2, g=True) for y in (6,)]
    r = np.random.default_rng(4); P = zig(np.array([-12., 110.]), np.array([12., 110.]), 6, 5., r); d.tube([tuple(q) for q in P], [.9, .9], g=True); d.tube([(-23, 80), (-14, 85), (-8, 81), (0, 87), (7, 82), (15, 85), (23, 80)], [.6, .8, .6], g=True)
def dark(d): # it was alive, and very large; the moon has come down to look at it
    for s in (-1, 1):
        for i in range(6): y = 10 + i * 12.6; w = 1 - i * .07; d.tube(bend([(s * (inside(min(83, y)) + 5), y), (s * (inside(min(83, y)) + 17 * w), y + 5), (s * (inside(min(83, y + 12)) + 19 * w), y + 15), (s * (inside(min(83, y + 16)) + 12 * w), y + 24 * w)], 4), [2.7 * w, 2.3 * w, 1.6 * w, .4], base=.6)
        for i in range(10): y = 7 + i * 8; d.ball(s * (inside(min(83, y)) + 4), y + 3, 4.4, base=.5 + .06 * (i % 2), ry=3.7)
        d.tube(bend([(s * 13, 84), (s * 6, 90), (s * 1, 92)], 4), [3.6, 3.2, 3], base=.56); d.poly([(s * 27, 66), (s * 35, 62), (s * 40, 40), (s * 37, 22), (s * 41, 6), (s * 35, 12), (s * 33, 4), (s * 30, 16), (s * 27, 8), (s * 28, 30)], d.R[:3], base=.46); d.tube([(s * 31, 60), (s * 34, 40), (s * 33, 18)], [.4, .7, .3], d.R[2:4])
    a = np.linspace(pi - .1, 2 * pi + .1, 18); d.poly([(17 * cos(t), 119 + 17 * sin(t)) for t in a] + [(13.6 * cos(t), 121.5 + 12 * sin(t)) for t in a[::-1]], d.R[2:], base=.62); d.tube([(14.6 * cos(t), 118.6 + 15 * sin(t)) for t in np.linspace(pi + .3, 2 * pi - .3, 10)], [.3, 1.1, .3], g=True); d.tube([(0, 92), (0, 103)], [2.4, 1.6]); d.ball(0, 92, 4.4, d.S[1:]); d.ball(0, 92, 1.9, g=True)

TONES = {e: [tuple(int(v) for v in c) for c in (ELEM[e][0][0] * .42, ELEM[e][0][0], (ELEM[e][0][1] + ELEM[e][0][2]) / 2, ELEM[e][0][3], ELEM[e][1][1])] for e in ELEM}
def way(e, f, z=1.): # eight pictures that go round. Everything in it moves the way the element does
    W, H = (48, 84) if z == 1 else (64, 114); X, Y = np.meshgrid((np.arange(W) - W / 2 + .5) / z, (np.arange(H)[::-1] + .5) / z); t = f / 8 * 2 * pi; r = np.random.default_rng(3); v = np.zeros((H, W)); wrap = lambda y: (y - f / 8 * 28) # one period is 28 tall
    if e == 'fire': y = wrap(Y); v = .5 + .34 * np.sin(X * .34 + 1.6 * np.sin(y * 2 * pi / 28)) * np.sin(y * 2 * pi / 28 + X * .12) + .22 * np.sin(X * .8 + y * 2 * pi / 14) + .42 * (1 - Y / 60)
    elif e == 'water': y = -wrap(-Y) ; v = .52 + .26 * np.sin(X * .55 + .8 * np.sin(y * 2 * pi / 28)) + .24 * np.sin(y * 2 * pi / 14 + X * .25) * np.sin(X * .22 + 1) - .16 * (Y / 84) + .5 * (Y < 6 + 2 * np.sin(X * .5 + t))
    elif e == 'grass': R = np.hypot(X, (Y - 44) * .72); a = np.arctan2(Y - 44, X); v = .82 - R / 40 + .24 * np.sin(5 * a + R * .30 - t) + .10 * np.sin(R * .8 + 2 * t)
    elif e == 'wind': R = np.hypot(X, (Y - 44) * .62) + .1; a = np.arctan2((Y - 44) * .62, X); v = .46 + .42 * np.sin(2 * a + np.log(R) * 5.2 + t) + .10 * np.sin(3 * a - R * .3 + 2 * t)
    elif e == 'volt': v[:] = .16 + .12 * np.sin(X * .3 + t) * np.sin(Y * .14 - t); g = np.random.default_rng(f + 11)
    else: R = np.hypot(X, (Y - 42) * .66) + .1; a = np.arctan2((Y - 42) * .66, X); v = R / 27 * .74 + .20 * np.sin(3 * a - R * .34 - t) - .05
    if e == 'volt':
        for k in range(3):
            P = [np.array([g.uniform(-18, 18), 84.])]
            while P[-1][1] > 0: P.append(P[-1] + np.array([g.uniform(-9, 9), -g.uniform(7, 14)]))
            for p, q in zip(P, P[1:]): d_ = q - p; u = np.clip(((X - p[0]) * d_[0] + (Y - p[1]) * d_[1]) / (d_ @ d_), 0, 1); m = np.hypot(X - p[0] - d_[0] * u, Y - p[1] - d_[1] * u); v = np.maximum(v, 1.08 - m * (.30 if k else .22))
    half = np.array([inside(y) for y in Y[:, 0]])[:, None]; edge = np.minimum(half - np.abs(X), np.minimum(Y, 20)); v = np.where(edge < 3, v * .55, v); k = np.clip((v * 5).astype(int), 0, 4); T = np.array(TONES[e], np.uint8); im = np.zeros((H, W, 4), np.uint8); im[..., :3] = T[k]; im[..., 3] = np.where(np.abs(X) < half + .5, 255, 0); return Image.fromarray(im)

if __name__ == '__main__':
    for e in sys.argv[1:] or list(ELEM):
        for name, z, W, H in (('door', 1., 128, 150), ('altar', 1.34, 176, 200)):
            d = D(e, z, W, H); d.steps(); globals()[e](d); d.c.finish(.3, .28, .5); d.c.image().save(f'{OUT}/{name}_{e}.png', optimize=True); d.c.glow_image().save(f'{OUT}/{name}_{e}_glow.png', optimize=True)
        A = Image.new('RGBA', (48 * 8, 84)); [A.paste(way(e, f), (f * 48, 0)) for f in range(8)]; A.save(f'{OUT}/way_{e}.png', optimize=True); A = Image.new('RGBA', (64 * 8, 114)); [A.paste(way(e, f, 1.34), (f * 64, 0)) for f in range(8)]; A.save(f'{OUT}/way_{e}_big.png', optimize=True)
    print('doors')
