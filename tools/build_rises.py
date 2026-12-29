"""What comes up out of the ground when an element is called hard: assets/sprites/rises.png, a row each for fire, water, grass, azure, abyss, elder and wind,
six frames of 72 x 128 (foot 4 px above the bottom). assets/sprites/bursts.png: the same rows, six frames of 72 x 64, for what breaks out of the ground low down. And assets/sprites/trees.png: four blossom trees of 144 x 136, for Linden's grove."""
import sys
import math, os
import numpy as np
from PIL import Image
from pixels import ramp
from fine import Fine as Canvas, more
from bolts import strike, VOLT, ARC, SPARK, SPARK_X, DARK, VOID, GLOAM, GLOAM_X, SAGE, zig, bolt, fork, wisp
from build_calls import FIRE, CHARR, WAVE_, FOAM_, GREEN, THORN, TOOTH, PINK, bend, leaf, lick
OUT = os.path.join(os.path.dirname(__file__), '../assets/sprites'); W, H = 72, 128; sin, cos, pi = math.sin, math.cos, math.pi
GROW = (.42, .86, 1, .97, .8, .5)

def fire(c, i, F=FIRE, D=CHARR): # a flame, wide at the foot, coming apart into tongues at the top
    X, Y = 36, 123; k = GROW[i]; t = i * 1.05
    for lay, (n, l, w, ram, sp) in enumerate(((9, 112, 8, F[:4], 19), (7, 92, 6.6, F[1:5], 14), (5, 70, 5.4, F[3:], 8))):
        for z in range(n): u = z / (n - 1) * 2 - 1; lick(c, (X + u * sp, Y + 1), -pi / 2 - u * .1 + .07 * sin(t * 2 + z), l * k * (1 - .52 * abs(u) ** 1.4) * (.86 + .16 * sin(z * 2.6 + t * 3 + lay)), w * (1 - .3 * abs(u)), t * 2 + z * 1.3 + lay, ram, .8)
    c.tex = None
    for z in range(9 if i > 0 else 3): u = (z * .618 + i * .23) % 1; x = X + 15 * sin(z * 2.4 + i); y = Y - (30 + 92 * u) * k; c.poly([(x - 2, y), (x, y - 5 + 2 * u), (x + 1.8, y), (x, y + 2)], F[2 + z % 3:5 + z % 3], True)

def water(c, i, D=WAVE_, F=FOAM_): # three currents wound round one another, up, and the head of it breaks into claws
    X, Y = 36, 123; k = GROW[i]; h = 100 * k; t = i * 1.15; at = lambda u, z: (X + 9.5 * (1 - .3 * u) * sin(u * 5.4 + z * 2.09 + t), Y - h * u); front = lambda u, z: cos(u * 5.4 + z * 2.09 + t)
    c.tex = 'water'; c.tube([(X, Y), (X, Y - h * .94)], [10, 5], D[:3], base=.36); U = np.linspace(0, 1, 41)
    for near in (False, True): # what goes round behind first, then what comes round in front, each of them in one piece
        for z in range(3):
            run = []
            for u in [*U, None]:
                if u is not None and (front(u, z) > -.12) == near: run.append(u); continue
                if len(run) > 3: c.tube([at(q, z) for q in run], np.interp(np.linspace(0, 1, len(run)), [0, .5, 1], [3.4, 7.4 - 3 * run[len(run) // 2], 3.2]), (D[2:] if z == 0 else D[1:5]) if near else D[:3], base=.54 if near else .4)
                run = []
    c.tex = None
    for z in range(7): a = (z - 3) * .34 + .08 * sin(t + z); L = (15 + 5 * sin(z * 2.3 + t)) * (.7 + .3 * k); x, y = X + (z - 3) * 1.7, Y - h * .93; c.tube(bend([(x, y + 7), (x + sin(a) * L * .7, y - cos(a) * L * .8), (x + sin(a) * L * 1.35, y - cos(a) * L * .72 + abs(z - 3) * 3.4)], 6), np.linspace(3.4, .4, 13), F if z % 2 else D[3:], base=.62)
    for z in range(7): s = 1 if z % 2 else -1; u = .84 - z * .115; x, y = X + s * (8 - z * .2), Y - h * u; c.tube([(x - s * 2, y + 3), (x + s * 3.4, y - 1.6), (x + s * 7.4, y - 5.4)], [2.2, 1.5, .3], F, base=.66)
    [c.tube([(X - 26 + z * 7.4, Y + 1), (X - 27 + z * 7.6 + 3 * sin(t + z), Y - (7 + 6 * abs(sin(z * 1.7 + t))) * k)], [3.6, .5], F if z % 2 else D[3:], base=.6) for z in range(8)]; [c.poly([(x - 1, y + 2), (x + .4, y - 3.4), (x + 1.4, y + 1.4)], F, base=.7) for x, y in ((X + 29 * sin(z * 2.4 + i * .3), Y - h * (.25 + (z * .37 + i * .12) % .9)) for z in range(11))]

def grass(c, i, G=GREEN, P=None): # roots, thorns first, wound round one another
    X, Y = 36, 124; k = GROW[i]; h = 104 * k
    for n, (a, ph, w, R_) in enumerate(((-7, 0, 6, THORN), (7, 2.4, 6, G[:5]), (0, 4.4, 7, THORN), (-2, 1.4, 4, G[1:]))):
        l = h * (1, .82, .92, .7)[n]; q = [(X + a * (1 - z / 16) + sin(ph + z * .62) * 9 * (1 - z / 17), Y + 1 - l * z / 15) for z in range(16)]; c.tex = 'bark'; c.tube(q, np.linspace(w, .5, 16), R_, base=.54); c.tex = None
        for z in range(2, 13, 2): p = np.array(q[z]); s = 1 if (z // 2 + n) % 2 else -1; c.tube([p, p + (s * 6 * k, -3), p + (s * 9 * k, -8 * k)], [1.9, 1.2, .2], TOOTH if n % 2 == 0 else R_[2:], base=.62)
        c.tex = 'leaf'; [leaf(c, q[z], (60 if (z + n) % 2 else -60) + 8 * sin(i), 13 * k, 4, G[1:]) for z in (4 + n, 9 + n % 2)]
    c.tex = 'moss'; c.cloud([(X - 20 + z * 6.6, Y, 4 + sin(z * 2)) for z in range(7)], G[1:], .5); c.tex = None
    if P is not None: [bloom(c, X + sin(z * 2.4) * 16, Y - h * (.2 + z * .14), 4.6 * k, P) for z in range(5)]

WD, GL = more(ramp('#6c6080', '#a498ac', '#d8c8c4', '#fbeed2', '#ffffff')), SAGE
def wind(c, i, D=WD): # the sky, standing on one foot
    X, Y = 36, 123; k = GROW[i]; h = 110 * k; t = i * 2.1; QU = ramp('#7a5434', '#c8a070', '#f8ecd8', '#ffffff'); at = lambda u, a: (X + math.cos(a) * (5 + 23 * u ** .8), Y - u * h + math.sin(a) * (2 + 5 * u)); c.tex = 'water'
    for back in (True, False):
        for n in range(8): # bands going round it, the far side first and dimmer
            u0 = n / 8 + .03; a0 = t + n * 1.9; q = [(at(u0 + .1 * z / 14, a0 + z * .3), sin(a0 + z * .3) < 0) for z in range(15)]; run = []
            for p, b in q + [(None, None)]:
                if b == back: run.append(p)
                elif len(run) > 1: c.dim = .66 if back else 1; c.tube(run, np.linspace(1.2, 1.4 + 2.6 * u0, len(run)), D[:4] if back else D[1:], base=.56); run = []
                else: run = []
    c.dim = 1; c.tex = 'feather'
    for z in range(5): a = t * 1.3 + z * 1.7; x, y = at(.2 + z * .18, a); d = np.array([cos(a + 1.4), .5 * sin(a + 1.4) - .2]) * 6; c.poly([(x - d[0], y - d[1]), (x - d[1] * .5, y + d[0] * .4), (x + d[0], y + d[1]), (x + d[1] * .5, y - d[0] * .4)], QU)

def volt(c, i, F=VOLT, L=SPARK): # it has already happened: a tree of it, standing on its head
    X, Y = 36, 123; k = GROW[i]; r = np.random.default_rng(11 + i * 5); h = 118 if i < 4 else 118 * k
    if i == 5: [bolt(c, zig((X + z * 9 - 14, Y - z * 26), (X + z * 9 - 8, Y - z * 26 - 16), 3, 3, r), 1.1, F, L) for z in range(4)]; return
    for s in (-1, 1): strike(c, (X + s * r.uniform(8, 17), Y - h * r.uniform(.5, .8)), (X + s * 3, Y), 1.3, r, F, L, 3, .2)
    strike(c, (X + r.uniform(-7, 7), Y - h), (X, Y + 1), 2.7 if i < 3 else 1.8, r, F, L, 7, .14); [strike(c, (X, Y), (X + s * r.uniform(18, 32), Y - r.uniform(1, 9)), 1.1, r, F, L, 2, .2) for s in (-1, 1) for _ in range(2)]; c.ball((X, Y - 3), 4 * k, 3 * k, L, True)
def dark(c, i, D=DARK, L=GLOAM): # it stands up out of the floor, and it has hands
    X, Y = 36, 123; k = GROW[i]; h = 100 * k; t = i * .9; c.tex = 'cloth'; c.tube([(X + 3 * sin(t + z * .8) * z / 5, Y + 1 - h * z / 9) for z in range(10)], np.interp(range(10), [0, 1, 6, 9], [17, 11, 8, 1]), D[:3], base=.5); c.tex = None
    for z in range(7): s = 1 if z % 2 else -1; wisp(c, (X + s * (3 + z), Y - h * (.02 + .1 * z)), -pi / 2 + s * .22, h * (.62 - .03 * z), 5.4 - .4 * z, t * 1.6 + z * 2, D[z % 3:3 + z % 3], .9)
    for s, u, L_ in ((-1, .66, 24), (1, .82, 22), (1, .42, 18)): # reaching
        a = np.array([X + s * 3, Y - h * u]); e = a + np.array([s * L_ * .7, -8 * k]); w = e + np.array([s * L_ * .4, -10 * k + 3 * sin(t + u)]); c.tube([a, e, w], [4, 2.8, 1.8], D[1:4], base=.56); [c.tube([w, w + np.array([s * (4 + abs(f)), -5 + f * 3.4]) * k, w + np.array([s * (9 - abs(f)), -7 + f * 5.4]) * k], [1.3, 1.0, .3], D[2:5], base=.62) for f in (-1, 0, 1, 2)]
    c.tube([(X - 9 + z * 3 + 2 * sin(t * 2 + z), Y - h * (.1 + .12 * z)) for z in range(7)], [.5, .9, 1.1, 1.1, .9, .7, .3], L, True); c.cloud([(X - 22 + z * 7, Y, 4 + 1.6 * sin(z * 2 + t)) for z in range(7)], D[:3], .45)
def bloom(c, x, y, r, P): p = np.array([x, y]); c.tex = None; [c.ball(p + np.array([cos(a), sin(a)]) * r * .62, r * .55, r * .5, P, base=.5 + .16 * cos(a + 2)) for a in np.arange(5) * 1.2566 + x]; c.ball(p, r * .32, r * .3, ramp('#c88a3a', '#ffe09a'))

# ---- low down: the ground itself breaking open
POP = (.4, 1, 1.08, .98, .8, .45)
def b_fire(c, i, F=FIRE, D=CHARR): # it cracks, and what is under it comes out
    X, Y = 36, 60; k = POP[i]; r = np.random.default_rng(3); c.tex = None
    for s in (-1, 1): c.poly([(X + s * 3, Y + 1), (X + s * 9, Y - 6 * k), (X + s * 17, Y - 9 * k), (X + s * 23, Y - 2), (X + s * 20, Y + 2)], more(ramp('#160e14', '#2e1e22', '#54383a', '#7c5648')), base=.6); c.tube([(X + s * 6, Y), (X + s * 13, Y - 5 * k), (X + s * 19, Y - 2)], [.9, .9, .5], F[2:5], True)
    [lick(c, (X + u * 8, Y), -pi / 2 + u * .52 + .1 * sin(i * 2 + u * 9), (42 - 17 * abs(u)) * k, 5.4 - 2 * abs(u), i * 1.4 + u * 5, F[:5], .6) for u in (-1, -.55, .6, 1, -.2, .25)]; [lick(c, (X + u * 5, Y), -pi / 2 + u * .3, (25 - 8 * abs(u)) * k, 3.4, i * 1.8 + u * 3, F[3:], .6) for u in (-.8, .8, 0)]; c.tex = None
    for z in range(6): u = r.uniform(-1, 1); t = min(1, (i + .6) / 5); x, y = X + u * 30 * t ** .7, Y - (52 * r.uniform(.6, 1) * 4 * t * (1 - t * .8)) * .62; q = 2.7 - .2 * i; c.ball((x, y), q, q * .9, D[1:]); c.ball((x - .3, y - .3), q * .56, q * .5, F[3:], True) # clots of it, thrown

def b_water(c, i, D=WAVE_, F=FOAM_): # a crown, the moment after something fell in
    X, Y = 36, 60; k = POP[i]; w = 13 + 2.4 * i; c.tex = 'water'
    for back in (1, 0):
        for z in range(9):
            a = z / 9 * 2 * pi + .3; y0 = sin(a) * 3.6
            if (y0 < 0) != bool(back): continue
            c.dim = .72 if back else 1; h = (27 + 8 * sin(z * 2.3)) * k; x = X + cos(a) * w * .62; q = bend([(x, Y - 1 + y0), (x + cos(a) * 3, Y - h * .6 + y0), (x + cos(a) * (6 + 1.3 * i), Y - h + y0)], 6); c.tube(q, np.linspace(5.2, 1.5, 13), D[z % 2:4 + z % 2], base=.52); c.tex = None; c.ball(q[-1], 2.5 * k, 2.5 * k, F, base=.68); c.tex = 'water'
        c.dim = 1
        if back: c.tube([(X, Y), (X, Y - 40 * k)], [5, 1.6], D[1:], base=.5); c.tex = None; c.ball((X, Y - 44 * k - i), 3 * k, 3.3 * k, F, base=.7); c.tex = 'water'
    c.tex = 'moss'; c.cloud([(X - w * 1.2 + z * w * .27, Y, 3.4 + sin(z * 2 + i)) for z in range(10)], F, .56); c.tex = None; [c.ball((X + 28 * sin(z * 2.4), Y - (14 + z * 37 % 34) * k), .8 + z % 3 * .5, .9 + z % 3 * .5, F, base=.7) for z in range(8)]

def b_grass(c, i, G=GREEN): # briars, whipping over, and leaves you could shave with
    X, Y = 36, 60; k = POP[i]
    for n, (s, h, o, R_) in enumerate(((-1, 37, 22, THORN), (1, 41, 20, THORN), (-1, 30, 26, G[:5]), (1, 34, 27, G[:5]))):
        q = bend([(X - s * 3, Y + 1), (X - s * 7, Y - h * k * .9), (X + s * o * .5, Y - h * k * 1.12), (X + s * o * k, Y - h * k * .46)], 7); c.tex = 'bark'; c.tube(q, np.linspace(4.4, .7, len(q)), R_, base=.54); c.tex = None
        for z in range(3, len(q) - 2, 3): p = np.array(q[z]); d = p - np.array(q[z - 1]); d = d / (np.hypot(*d) or 1); u = np.array([d[1], -d[0]]) * s; c.tube([p, p + u * 4 * k + d, p + u * 7.4 * k + d * 3], [1.8, 1.1, .2], TOOTH, base=.64)
    c.tex = 'leaf'
    for u, l in ((-.95, 26), (.95, 27), (-.5, 34), (.5, 33), (0, 40)): a = -pi / 2 + u; d = np.array([cos(a), sin(a)]); n = np.array([-d[1], d[0]]); p = np.array([X + u * 5, Y]); c.poly([p - n * 1.6, p + d * l * k * .45 - n * 4.4, p + d * l * k, p + d * l * k * .45], G[2:], base=.64); c.poly([p + n * 1.6, p + d * l * k * .45 + n * 4.4, p + d * l * k, p + d * l * k * .45], G[1:5], base=.44)
    c.tex = 'moss'; c.cloud([(X - 15 + z * 6, Y, 3.4 + sin(z * 2)) for z in range(6)], G[1:], .5)

def b_elder(c, i): # a lotus, opening all at once
    X, Y = 36, 60; o = (.15, .7, 1, 1, .9, .5)[i]; k = POP[i]; P = more(PINK); c.tex = 'leaf'; [c.poly([(X + s * 4, Y), (X + s * 17, Y - 8 * k), (X + s * 30 * k, Y - 5), (X + s * 16, Y + 1)], GREEN[1:5], curve=True, base=.55) for s in (-1, 1)]; c.tex = None
    for ring, (n, l, ram) in enumerate(((7, 33, P[:4]), (6, 29, P[1:]), (5, 22, P[2:]))):
        for z in sorted(range(n), key=lambda z: -abs(z / (n - 1) - .5)):
            a = -pi / 2 + (z / (n - 1) - .5) * 2.5 * o * (1 - ring * .16); d = np.array([cos(a), sin(a)]); m = np.array([-d[1], d[0]]); p = np.array([X, Y - 4.]); w = 6.4 - ring; c.poly([p, p + d * l * k * .5 - m * w, p + d * l * k * .84 - m * w * .6, p + d * l * k, p + d * l * k * .84 + m * w * .6, p + d * l * k * .5 + m * w], ram, curve=False, base=.52 + .1 * ring, axis=(p, p + d * l * k)); c.tube([p + d * 6, p + d * l * k * .86], [.4, .3], P[:2])
    if i: [c.ball((X + 5 * sin(z * 2.2), Y - 17 * k - 3 * cos(z * 1.7)), 1.5, 1.5, ramp('#c88a3a', '#f0c060', '#fff0b0')) for z in range(7)]

def b_wind(c, i, D=WD): # a small one, with a temper
    X, Y = 36, 60; k = POP[i]; h = 46 * k; t = i * 2.2; c.tex = 'water'
    for n in range(6): u = n / 6 + .06; R_ = 4 + 20 * u; a = t + n * 2.1; q = [(X + cos(a + z * .34) * R_, Y - u * h + sin(a + z * .34) * 3.4) for z in range(13)]; c.dim = .8 if n % 2 else 1; c.tube(q, np.interp(range(13), [0, 8, 12], [.5, 2.6 + u, .6]), D[n % 2:], base=.58)
    c.dim = 1; c.tex = None; [c.poly([(X + 26 * sin(z * 2 + t) - 4, Y - 8 - z * 9), (X + 26 * sin(z * 2 + t), Y - 11 - z * 9), (X + 26 * sin(z * 2 + t) + 5, Y - 9 - z * 9), (X + 26 * sin(z * 2 + t), Y - 7 - z * 9)], ramp('#a07850', '#f0dcc0', '#ffffff')) for z in range(4)]

def b_volt(c, i, F=VOLT, L=SPARK):
    X, Y = 36, 60; k = POP[i]; r = np.random.default_rng(21 + i * 3)
    for z in range(7): a = -pi / 2 + (z - 3) * .42 + r.uniform(-.1, .1); l = (52 - 8 * abs(z - 3)) * k * r.uniform(.75, 1); strike(c, (X, Y - 2), (X + cos(a) * l * .9, Y + sin(a) * l), 1.8 - .2 * abs(z - 3), r, F, L, 3, .17)
    c.ball((X, Y - 2), 3.4 * k, 2.8 * k, L, True)
def b_dark(c, i, D=DARK, L=GLOAM): # a mouth
    X, Y = 36, 60; k = POP[i]; c.tex = None; c.ball((X, Y), 27 * min(1, k), 5, D[:2]); c.ball((X, Y), 18 * min(1, k), 2.6, L, True)
    for z in range(9): u = z / 8 * 2 - 1; s = 1 if u > 0 else -1; b = (X + u * 27, Y + 1); h = (40 - 14 * abs(u)) * k; q = bend([b, (b[0] + s * 3, Y - h * .6), (X + u * 11, Y - h)], 6); c.tube(q, np.linspace(5 - 1.4 * abs(u), .4, len(q)), D[z % 2:3 + z % 2], base=.56); c.tube(q[4:], np.linspace(.9, .3, len(q) - 4), L, True) if z % 2 == 0 else None
    [wisp(c, (X + z * 11, Y - 6), -pi / 2 + z * .2, 40 * k, 3, i + z * 2, D[:3]) for z in (-2, 0, 2)]

def tree(c, n): # an old cherry, twisted, with its blossom in heavy clusters
    X, Y = 72, 133; r = np.random.default_rng(40 + n); B = more(ramp('#241614', '#46302a', '#6c4a38', '#94704e', '#c0a078')); P = more(ramp('#5c2c44', '#94506c', '#cc7c98', '#f0b0c0', '#fff0ee')); s = 1 if n % 2 else -1; L = GREEN[:5]
    J = lambda u, v: (X + s * u, Y - v); trunk = bend([J(-2, 0), J(10, 30), J(-9, 52), J(3, 82)], 8); arms = [bend([J(0, 40), J(-20, 58), J(-40, 74)], 6), bend([J(0, 52), J(20, 66), J(42, 80)], 6), bend([J(2, 74), J(-10, 92), J(-20, 108)], 5), bend([J(2, 74), J(18, 94), J(24, 106)], 5)]
    tufts = [(-44, 78, 17), (44, 82, 18), (-20, 105, 18), (24, 105, 18), (2, 94, 20), (-26, 88, 17), (26, 90, 17), (4, 111, 14)]
    c.tex = 'moss'; c.dim = .66; [c.cloud([(*J(a + r.uniform(-1, 1) * q * .7, b + 4 + r.uniform(-.6, .6) * q * .7), q * r.uniform(.4, .56)) for _ in range(6)], L, .4) for a, b, q in tufts]; c.dim = 1; c.tex = 'bark'
    for a in (-13, -7, 8, 15): c.tube(bend([J(a * .3, 9), J(a, 3), J(a * 1.7, -1)], 4), np.linspace(4.4, .8, 9), B)
    c.tube(trunk, np.interp(np.linspace(0, 1, len(trunk)), [0, .2, 1], [10, 6.8, 4]), B); [c.tube(q, np.linspace(4, 1.2, len(q)), B) for q in arms]; c.tex = None; c.ball(J(4, 34), 2.4, 3.2, B[:2])
    for a, b, q in sorted(tufts, key=lambda v: v[1]): # each cluster: shade under it, light on it, and single flowers you can count
        for ram, dx, dy, z, base in ((L[1:], 0, -3, .46, .42), (P[:4], 1, 1, .4, .5), (P[1:], -2, 5, .3, .66)): c.tex = 'leaf' if ram is not P else None; c.tex = 'moss'; c.cloud([(*J(a + s * dx + r.uniform(-1, 1) * q * (.95 - z), b + dy + r.uniform(-.7, .7) * q * (.95 - z)), q * z * r.uniform(.7, 1.1)) for _ in range(7)], ram, base)
        [bloom(c, *J(a + r.uniform(-1, 1) * q * .7, b + 2 + r.uniform(-.6, .7) * q * .7), 2.7, P[2:]) for _ in range(4)]
    [c.ball(J(r.uniform(-54, 54), r.uniform(56, 80)), 1.2, .8, P[2:]) for _ in range(9)]

if __name__ == '__main__':
    AB, FM = more(ramp('#04101e', '#0a2c44', '#125c74', '#249ca4', '#6ce4e0', '#c4fffa')), more(ramp('#58c8cc', '#a4f8f4', '#ffffff')); PK = more(PINK)
    R = (fire, water, grass, lambda c, i: fire(c, i, FIRE[:, ::-1], CHARR[:, ::-1]), lambda c, i: water(c, i, AB, FM), lambda c, i: grass(c, i, GREEN, PK), wind, lambda c, i: wind(c, i, GL), volt, lambda c, i: volt(c, i, ARC, SPARK_X), dark, lambda c, i: dark(c, i, VOID, GLOAM_X)); A = Image.new('RGBA', (W * 6, H * len(R))) if not sys.argv[1:] else Image.open(f'{OUT}/rises.png').convert('RGBA'); only = {'volt': (8, 9)}.get(sys.argv[1] if sys.argv[1:] else '')
    for j, fn in enumerate(R):
        if only and j not in only: continue
        for i in range(6): c = Canvas(W, H); fn(c, i); c.finish(); im = c.image(); im.alpha_composite(c.glow_image()); A.paste(im, (i * W, j * H))
    A.save(f'{OUT}/rises.png', optimize=True); T = Image.new('RGBA', (144 * 4, 136))
    for n in range(4): c = Canvas(144, 136); tree(c, n); c.finish(); T.paste(c.image(), (n * 144, 0))
    LOW = (b_fire, b_water, b_grass, lambda c, i: b_fire(c, i, FIRE[:, ::-1], CHARR[:, ::-1]), lambda c, i: b_water(c, i, AB, FM), b_elder, b_wind, lambda c, i: b_wind(c, i, GL), b_volt, lambda c, i: b_volt(c, i, ARC, SPARK_X), b_dark, lambda c, i: b_dark(c, i, VOID, GLOAM_X)); L = Image.new('RGBA', (72 * 6, 64 * len(LOW))) if not only else Image.open(f'{OUT}/bursts.png').convert('RGBA')
    for j, fn in enumerate(LOW):
        if only and j not in only: continue
        for i in range(6): c = Canvas(72, 64); fn(c, i); c.finish(); im = c.image(); im.alpha_composite(c.glow_image()); L.paste(im, (i * 72, j * 64))
    L.save(f'{OUT}/bursts.png', optimize=True)
    T.save(f'{OUT}/trees.png', optimize=True); print(A.size, T.size)
