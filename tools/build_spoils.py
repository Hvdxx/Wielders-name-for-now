"""
What each element leaves lying about for its own: assets/sprites/spoils.png, a row each for fire, water, grass, wind.
Eight cells of 40 x 40: six pictures of the thing turning in its own light, then two of a small one. And
assets/sprites/holds.png: what it is found in, 72 x 60, full and then empty. Usage: python tools/build_spoils.py
"""
import math, os
import numpy as np
from PIL import Image
from pixels import ramp
from bolts import VOLT, SPARK, DARK, GLOAM, COPPER, zig, bolt, wisp
from fine import Fine as Canvas, more
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sprites'); sin, cos, pi = math.sin, math.cos, math.pi
COAL = more(ramp('#1c1014', '#3a1c1a', '#64281c', '#9c3c1e')); HOT = ramp('#f07020', '#ffb648', '#fff0b8'); FLAME = more(ramp('#8c1e14', '#d8401a', '#ff7c22', '#ffb648', '#ffe490'))
ICE = more(ramp('#1c4a7c', '#3488c0', '#74c4e8', '#c0eefc', '#ffffff')); COLD = ramp('#8cdcf8', '#dcf8ff', '#ffffff')
HUSK = more(ramp('#3a2416', '#64401f', '#96652e', '#c89244', '#eac878')); PINK = more(ramp('#7c2c48', '#b84c70', '#ec88a4', '#ffc0cc', '#fff0f0')); LIFE = ramp('#d8d868', '#f8f0a8', '#ffffe8'); LEAF = more(ramp('#28341e', '#4c5a2a', '#7c8a3c', '#b4b860'))
QUILL = more(ramp('#34565c', '#6c9c9c', '#b0d8d0', '#eefaf4', '#ffffff')); GOLD = more(ramp('#6a3a18', '#b0702a', '#e6a83e', '#ffdc7e')); BARK = more(ramp('#17100e', '#33231b', '#553b29', '#7c5a3c', '#a07c54')); STONE = more(ramp('#1c2030', '#343c50', '#586478', '#8c98a8', '#c4ccd4'))

def ember(c, x, y, s, f):
    a = f * pi / 3
    for k, (dx, h) in enumerate(((-5, 9), (0, 14), (5, 8))): w = sin(a + k * 2) * 2 * s; c.tube([(x + dx * s, y + 2 * s), (x + dx * s * .8 + w * .5, y - h * .55 * s), (x + dx * s * .4 + w, y - h * s)], [3.4 * s, 2.3 * s, .3], FLAME, base=.6)
    c.tex = 'stone'; c.poly([(x - 8 * s, y + 1 * s), (x - 5 * s, y - 5 * s), (x + 1 * s, y - 6.4 * s), (x + 7 * s, y - 3 * s), (x + 8 * s, y + 3 * s), (x + 3 * s, y + 7 * s), (x - 5 * s, y + 6 * s)], COAL, base=.55); c.tex = None
    for P in (((-6, 0), (-2, -1), (0, 3), (4, 4)), ((-2, -1), (1, -5)), ((0, 3), (-3, 5)), ((-2, -1), (5, -1))): c.tube([(x + p * s, y + q * s) for p, q in P], [(.7 + .3 * sin(a)) * s] * (len(P) - 1) + [.3], HOT, True)

def tear(c, x, y, s, f):
    w = (.62 + .38 * abs(cos(f * pi / 6))); P = lambda *q: [(x + p * s * w, y + r * s) for p, r in q]
    c.poly(P((0, -13), (6, -2), (7.4, 3), (4, 8.6), (0, 10), (-4, 8.6), (-7.4, 3), (-6, -2)), ICE, base=.5); c.poly(P((0, -13), (0, 1), (-7.4, 3), (-6, -2)), ICE[2:], base=.6); c.poly(P((0, 1), (7.4, 3), (4, 8.6), (0, 10)), ICE[:3], base=.4); c.poly(P((0, -13), (3, -3), (0, 1), (-2.6, -3)), ICE[3:], base=.7)
    c.tube(P((-4, -1), (-4.6, 3)), [1.0 * s, .5 * s], COLD, True); g = (f % 6) * 3.4 - 10; c.tube([(x + (g + 3) * s * .5 * w, y + (g - 2) * s * .8), (x + (g - 1) * s * .5 * w, y + (g + 3) * s * .8)], [.7 * s, .3], COLD, True)

def seed(c, x, y, s, f):
    b = 1 + .06 * sin(f * pi / 3 * 1.0); r = s * b; c.tube([(x, y - 6 * r), (x + 1 * r, y - 11 * r), (x + 4 * r, y - 13 * r)], [1.0 * s, .8 * s, .4], LEAF); c.tex = 'leaf'
    for d in (-1, 1): c.poly([(x + r, y - 9 * r), (x + d * 5 * r, y - 14 * r), (x + d * 10 * r, y - 12 * r), (x + d * 5 * r, y - 9 * r)], LEAF, curve=True, base=.62)
    c.tex = None; c.poly([(x, y + 10 * r), (x - 8 * r, y + 1 * r), (x - 8 * r, y - 5 * r), (x - 4 * r, y - 7.6 * r), (x, y - 5 * r), (x + 4 * r, y - 7.6 * r), (x + 8 * r, y - 5 * r), (x + 8 * r, y + 1 * r)], PINK, curve=True, base=.6)
    c.tube([(x, y - 3 * r), (x - .6 * r, y + 2 * r), (x, y + 6.6 * r)], [.8 * s, 1.2 * s * b, .3], LIFE, True); c.ball((x - 4 * r, y - 3 * r), 1.1 * s, 1.4 * s, LIFE, True)

def feather(c, x, y, s, f):
    a = -.62 + .22 * sin(f * pi / 3); u = np.array([sin(a) * -1, -cos(a)]); n = np.array([-u[1], u[0]]); o = np.array([x, y]) - u * 1.5 * s; S = lambda t, k: tuple(o + u * t * s + n * k * s + n * (t * t * .012) * s)
    for d, m in ((1, 4.6), (-1, 5.4)):
        for i in range(8): t = -6 + i * 2.3; w = m * sin(pi * min(1, (i + 1.4) / 9.2)) ** .8; c.poly([S(t, 0), S(t + 2.6, d * w * .7), S(t + 5.2, d * w), S(t + 3.2, 0)], QUILL if i % 2 else QUILL[1:], base=.5 + .16 * (d < 0))
    c.tube([S(-14, .4), S(-6, 0), S(4, 0), S(13, 0)], [.7 * s, .8 * s, .6 * s, .25], GOLD); c.tube([S(9, -1.5), S(14.5, 0)], [.9 * s, .3], ramp('#e4d8ff', '#ffffff', '#ffffff'), True)
def cell(c, x, y, s, f): # a stone that lightning went into and did not come out of
    r = np.random.default_rng(f % 6 + 2); B = [(-7, 3), (-4, -7), (1, -11), (6, -5), (7, 4), (2, 10), (-4, 9)]; P = [(x + a * s, y + b * s) for a, b in B]; c.tex = 'stone'; c.poly(P, COPPER[:4], base=.55); c.tex = None; c.poly([(x - 3 * s, y + 5 * s), (x - 2 * s, y - 5 * s), (x + 2 * s, y - 7 * s), (x + 4 * s, y + 2 * s), (x + 1 * s, y + 7 * s)], VOLT[2:5], base=.6); c.tube([(x + a * s, y + b * s) for a, b in ((1, -6), (-1, -1), (2, 0), (0, 6))], [.8 * s, 1.0 * s, 1.0 * s, .4], SPARK, True)
    for _ in range(2 if s > .8 else 1): g = r.uniform(0, 6.28); p = np.array([x + cos(g) * 7 * s, y + sin(g) * 8 * s]); bolt(c, zig(p, p + np.array([cos(g), sin(g)]) * 7 * s, 3, 2 * s, r), .7 * s, VOLT, SPARK)
def pearl(c, x, y, s, f): # black, and it is looking at you
    a = f * pi / 3; [wisp(c, (x + z * 5 * s, y - 2 * s), -pi / 2 + z * .3, 14 * s, 2.6 * s, a + z * 2, DARK[1:4]) for z in (-1, 0, 1)]; c.ball((x, y + 1 * s), 8.4 * s, 8.4 * s, DARK[3:], base=.6); c.ball((x + .7 * s, y + 1.6 * s), 7.3 * s, 7.3 * s, DARK[:3], base=.5); c.ball((x - 3 * s, y - 2.4 * s), 1.5 * s, 1.2 * s, GLOAM, True); c.tube([(x + (1 + 4.6 * cos(q)) * s, y + (2 + 4.6 * sin(q)) * s) for q in np.linspace(.2 + a * .5, 1.8 + a * .5, 7)], [.3, .6, .8, .8, .6, .4, .3], GLOAM, True)
KIND = (ember, tear, seed, feather, cell, pearl)

def hold(e, full):
    c = Canvas(72, 60); r = np.random.default_rng(3 + e); g = 57.
    if e == 0: # a burnt stump, still going inside
        c.tex = 'bark'; [c.tube([(36 + d * 8, g - 6), (36 + d * 17, g - 1), (36 + d * 24, g + 1)], [5, 3, .8], BARK) for d in (-1, 1)]; c.poly([(24, g), (22, g - 14), (25, g - 25), (29, g - 20), (33, g - 29), (38, g - 21), (44, g - 27), (47, g - 17), (50, g - 10), (49, g)], BARK, base=.5); c.tex = None
        if full: c.poly([(29, g - 3), (28, g - 14), (34, g - 18), (41, g - 15), (43, g - 4)], FLAME[:4], curve=True, base=.55); [c.tube([(27 + i * 5, g - 2), (26 + i * 5.4, g - 9), (28 + i * 5, g - 15)], [.8, .6, .3], HOT, True) for i in range(5)]
        else: c.poly([(29, g - 3), (28, g - 14), (34, g - 18), (41, g - 15), (43, g - 4)], BARK[:2], curve=True, base=.3)
    if e == 1: # ice that has grown round it
        for i, (dx, h, w, l) in enumerate(((-17, 15, 5, -5), (16, 18, 6, 6), (-9, 27 if full else 16, 7, -4), (9, 30 if full else 14, 7, 4), (0, 17, 9, 0))): x = 36 + dx; c.poly([(x - w, g + 1), (x - w * .8 + l * .5, g - h * .7), (x + l, g - h), (x + w * .8 + l * .5, g - h * .72), (x + w, g + 1)], ICE[:4] if i % 2 else ICE, base=.5); c.poly([(x - w, g + 1), (x - w * .8 + l * .5, g - h * .7), (x + l, g - h), (x + l * .3, g)], ICE[2:], base=.62)
    if e == 2: # brambles, closed over it, or pulled apart
        for i in range(7): d = -1 if i % 2 else 1; q = 6 + i * 3.2; o = .92 if full else 1.05; c.tex = 'bark'; P = [(36 + d * q * 1.0, g + 1), (36 + d * (q + 5) * o * .9, g - 12 - i), (36 + d * (q * .5) * o, g - 23 - (i % 3) * 3), (36 - d * (4 if full else -q * .8), g - (26 if full else 17) - i % 3)]; c.tube(P, [2.6, 2.2, 1.6, .5], LEAF if i % 3 else BARK); [c.poly([p, (p[0] + d * 4, p[1] - 3), (p[0] + 1.4, p[1] + 2)], HUSK[2:], base=.6) for p in P[1:3]]
        c.tex = None
    if e == 3: # nothing holds it but the air
        for i in range(4 if full else 0): A = np.linspace(.3 + i, 4.4 + i, 14); R = 8 + i * 4.5; c.tube([(36 + cos(a) * R, 40 - i * 7 + sin(a) * R * .28) for a in A], [.3 + 1.1 * sin(pi * k / 13) for k in range(14)], QUILL[2:], base=.6)
    c.finish(); return c

if __name__ == '__main__':
    A = Image.new('RGBA', (320, 240)); B = Image.new('RGBA', (144, 360))
    for e, fn in enumerate(KIND):
        for f in range(8): c = Canvas(40, 40); fn(c, 20, 22, 1.0 if f < 6 else .56, f if f < 6 else (f - 6) * 3); c.finish(); im = c.image(); im.alpha_composite(c.glow_image()); A.paste(im, (f * 40, e * 40))
        for k in (0, 1): c = hold(e, k == 0); im = c.image(); im.alpha_composite(c.glow_image()); B.paste(im, (k * 72, e * 60))
    A.save(OUT + '/spoils.png', optimize=True); B.save(OUT + '/holds.png', optimize=True)
