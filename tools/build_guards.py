"""What each element puts between you and a blow: assets/sprites/guards.png, a row each for fire, water, grass, wind, azure, abyss, elder, gale; five
pictures of 96 x 112 to a row: coming up, three that go round, and the instant something strikes it. The hero stands at (30, 104), looking right.
Usage: python tools/build_guards.py"""
import sys
import os
import numpy as np
from PIL import Image
from pixels import ramp
from fine import Fine as Canvas, more
from bolts import strike, VOLT, ARC, SPARK, SPARK_X, DARK, VOID, GLOAM, GLOAM_X, SAGE, zig, bolt, fork, wisp
from build_calls import FIRE, CHARR, WAVE_, FOAM_, THORN, GREEN, bend, leaf, lick
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/sprites'); W, H = 96, 112; sin, cos, pi = np.sin, np.cos, np.pi; UP = (.62, 1, 1, 1, 1.1)
def pt(x, y): return np.array([x, y], float)
def fire(c, i, F=FIRE, K=CHARR, lit=ramp('#ffc84a', '#ffec98', '#fffdf0')): # a wall of it, leaning out at whatever is coming, and torn along the top
    k = UP[i]; t = i * 1.9; c.tex = 'flame'
    for lay, (n, l, w, ram, x0, x1) in enumerate(((8, 88, 8.6, K, 40, 66), (8, 94, 8.0, F[:4], 42, 72), (7, 76, 6.6, F[1:5], 46, 72), (6, 54, 5.0, F[3:], 50, 72))):
        for z in range(n): u = z / (n - 1); lick(c, (x0 + (x1 - x0) * u, 106), -pi / 2 + .10 + .26 * u + .05 * sin(t + z * 1.4), l * k * (.62 + .38 * sin(.7 + u * 2.2)) * (.84 + .2 * sin(z * 2.6 + t * 2 + lay)), w, t * 1.6 + z * 1.3 + lay, ram, .7)
    c.tex = None; [c.poly([(x - 2, y), (x + 1, y - 6), (x + 2.4, y), (x, y + 2)], lit, True) for x, y in ((52 + z * 5 + 3 * sin(t + z * 2), 60 - 44 * ((z * .37 + i * .21) % 1)) for z in range(7))]
def water(c, i, D=WAVE_, FO=FOAM_, lit=ramp('#8df0ff', '#d4fcff', '#ffffff')): # a wave stood on end, and it is looking the other way
    k = UP[i]; t = i * 2.1; c.tex = 'water'; P = lambda o: bend([(38 + o * .5, 106), (48 + o, 82), (52 + o * 1.1, 104 - 62 * k), (64 + o * .8, 104 - 88 * k), (80 + o * .3, 104 - 84 * k), (84 - o * .2, 104 - 66 * k)], 5)
    for o, r, ram in ((-5, 9, D[:4]), (4, 9, D[1:5]), (11, 7, D[2:])): q = P(o + sin(t + o)); c.tube(q, r * np.interp(np.linspace(0, 1, len(q)), [0, .2, .7, 1], [1.2, 1, .8, .25]), ram, base=.5)
    c.tex = None; q = P(14)
    for z in range(9): p = q[int(3 + z * (len(q) - 5) / 9)]; d = q[min(len(q) - 1, int(5 + z * (len(q) - 5) / 9))] - p; a = np.arctan2(d[1], d[0]) + .8; L = 9 + 6 * abs(sin(z * 1.9 + t)); e = p + pt(cos(a), sin(a)) * L; c.tube(bend([p, p + pt(cos(a), sin(a)) * L * .6, e + pt(1, 4)], 4), np.linspace(3.2, .4, 9), FO[1:], base=.66)
    c.tube(P(2)[4:-3], [.8] * (len(P(2)) - 7), lit, True); [c.tube([(40 + z * 7, 106), (38 + z * 7 + 3 * sin(t + z), 100 - 5 * abs(sin(z + t)))], [3.6, 1], FO, base=.6) for z in range(7)]
def grass(c, i, B=THORN, G=GREEN, lit=ramp('#e0c868', '#fff0a8', '#ffffff')): # roots, plaited, with a shield of leaves grown over the middle
    k = UP[i]; t = i * 1.3; c.tex = 'bark'
    for z in range(3): q = [pt(58 + 13 * sin(u * 5.6 + z * 2.1) + 5 * u, 106 - 96 * k * u) for u in np.linspace(0, 1, 17)]; c.tube(q, np.interp(np.linspace(0, 1, 17), [0, .7, 1], [7.4, 5.4, 1.4]), B[:4] if z % 2 else B[1:], base=.46 + .05 * z)
    c.tex = None; [c.poly([pt(x, y), pt(x + s * 9, y - 7), pt(x + s * 1, y - 7)], B[2:], base=.62) for x, y, s in ((66, 34, 1), (48, 50, -1), (74, 62, 1), (47, 80, -1), (70, 88, 1))]; c.tex = 'leaf'
    for z in range(11): a = -76 + z * 15.2 + 3 * sin(t + z); r_ = 21 * k; g = np.radians(a); leaf(c, pt(60, 60 + 4 * (1 - k)) + pt(cos(g) * 7, sin(g) * r_ * .9), a + 90 + (18 if z > 5 else -18), 21 * k, 6.4, G[1:] if z % 2 else G[2:])
    leaf(c, pt(60, 82), 4, 46 * k, 11, G[2:]); c.tex = None; c.tube([(61, 80), (62, 62), (63, 80 - 40 * k)], [.7, 1.0, .3], lit, True)
def wind(c, i, Q=more(ramp('#4a3f66', '#7a6c98', '#b4a4b4', '#ecdccc', '#ffffff')), lit=ramp('#fbeed2', '#ffffff', '#ffffff')): # blades of it going round a point, so fast that they are a wall
    k = UP[i]; t = i * .42; c.tex = 'feather'; m = pt(60, 58)
    for lay, (n, L, r0, ram, sp) in enumerate(((11, 46, 8, Q[:4], 1), (9, 34, 6, Q[1:], -1))):
        for z in range(n):
            a = t * sp + z * 2 * pi / n; d = pt(cos(a) * .62, sin(a)); e = pt(-sin(a) * .62, cos(a)) * sp; b_ = m + d * r0 * k; c.poly([b_, m + d * L * .55 * k + e * 9, m + d * L * k + e * 15, m + d * L * .72 * k + e * 3, m + d * L * .4 * k - e * 2], ram, curve=True, base=.5 + .08 * lay)
    c.tex = None; [c.tube([m + pt(cos(a) * .62, sin(a)) * R * k for a in np.linspace(t * 3 + o, t * 3 + o + 1.3, 9)], np.interp(range(9), [0, 5, 8], [.2, 1.1, .2]), lit, True) for R, o in ((44, 0), (44, 3.1), (30, 1.5), (30, 4.6))]

def volt(c, i, F=VOLT, L=SPARK): # a net of it, strung between two points, and it is live
    k = UP[i]; r = np.random.default_rng(31 + i * 7); a, b = pt(56, 104 - 92 * k), pt(60, 104)
    for x in (-1, 0, 1): Q = [a + (b - a) * u + pt(17 * sin(u * pi) + x * 9, 0) for u in np.linspace(0, 1, 4)]; [strike(c, p, q, 1.8 if x == 0 else 1.1, r, F, L, 2, .16) for p, q in zip(Q, Q[1:])]
    for z in range(6): y = 104 - 92 * k * (.12 + .15 * z); m = 58 + 17 * sin(pi * (.12 + .15 * z)); strike(c, (m - 14, y + r.uniform(-4, 4)), (m + 14, y + r.uniform(-4, 4)), .9, r, F, L, 1, .2)
    [c.ball(q, 4, 4, L, True) for q in (a, b)]; [bolt(c, zig(q, q + pt(r.uniform(-14, 16), r.uniform(-8, 6)), 3, 3, r), .9, F, L) for q in (a, b) for _ in range(2)]
def dark(c, i, D=DARK, L=GLOAM): # a door, and it opens inward
    k = UP[i]; t = i * 1.1; c.tex = 'cloth'; q = lambda u, o: pt(60 + o + 5 * sin(u * 4 + t), 106 - 96 * k * u); c.poly([q(0, -16), q(.4, -15), q(.8, -10), q(1, 0), q(.8, 11), q(.4, 15), q(0, 16)], D[:3], curve=True, base=.42); c.tex = None
    for z in range(9): u = z / 8; s = 1 if z % 2 else -1; wisp(c, q(u * .85, s * 13 * (1 - u * .6)), -pi / 2 + s * .5, 30 * k, 4.4, t * 1.4 + z * 1.7, D[1:4], .8)
    c.poly([q(.1, -7), q(.5, -8), q(.9, 0), q(.5, 8), q(.1, 7)], ramp('#050208', '#0c0516', '#140a24'), curve=True, base=.4); P = [q(.1, -7), q(.5, -8), q(.9, 0), q(.5, 8), q(.1, 7)]; c.tube(P, [.6, 1.1, .8, 1.3, .6], L, True)
    [c.tube([q(.3 + .16 * z, 6), q(.34 + .16 * z, 15), q(.30 + .16 * z, 21)], [2, 1.3, .3], D[2:5], base=.62) for z in range(4)]

if __name__ == '__main__':
    AZ = ramp('#7ab0ff', '#e0f0ff', '#ffffff'); GL = SAGE; AB = more(ramp('#04142c', '#0a3c58', '#127890', '#34c4cc', '#a0fcf4')); PK = more(ramp('#6a3048', '#a85070', '#dc88a4', '#f8c0cc', '#fff0f0')); GB = more(ramp('#2a1a14', '#54341e', '#8c5c2c', '#d49c48', '#f0cc80'))
    R = (fire, water, grass, wind, lambda c, i: fire(c, i, FIRE[:, ::-1], CHARR[:, ::-1], AZ), lambda c, i: water(c, i, AB), lambda c, i: grass(c, i, GB, PK), lambda c, i: wind(c, i, GL, ramp('#dcf4ec', '#ffffff', '#ffffff')), volt, lambda c, i: volt(c, i, ARC, SPARK_X), dark, lambda c, i: dark(c, i, VOID, GLOAM_X)); A = Image.new('RGBA', (W * 5, H * len(R))) if not sys.argv[1:] else Image.open(f'{OUT}/guards.png').convert('RGBA')
    for j, fn in enumerate(R):
        if sys.argv[1:] == ['volt'] and j not in (8, 9): continue
        for i in range(5): c = Canvas(W, H); fn(c, i); c.finish(); im = c.image(); im.alpha_composite(c.glow_image()); A.paste(im, (i * W, j * H))
    A.save(f'{OUT}/guards.png', optimize=True); print(A.size, os.path.getsize(f'{OUT}/guards.png') // 1024, 'KB')
