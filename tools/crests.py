"""The signs of the elements, painted with the fine brush at any size: crest(canvas, element, x, y, half its height)."""
import math
import numpy as np
from pixels import ramp
from fine import more
from bolts import VOLT, ARC, SPARK, SPARK_X, DARK, VOID, GLOAM, GLOAM_X, SAGE
from build_calls import FIRE, CHARR, WAVE_, FOAM_, GREEN, THORN, PINK, bend, lick
sin, cos, pi = math.sin, math.cos, math.pi; AB = more(ramp('#04101e', '#0a2c44', '#125c74', '#249ca4', '#6ce4e0', '#c4fffa')); PK = more(PINK)

def saw(p, q, w, n, s): # one edge of a leaf from p to q, bulging w to the side s, cut like a saw
    p, q = np.array(p, float), np.array(q, float); d = q - p; m = np.array([-d[1], d[0]]) / (np.hypot(*d) or 1) * s; o = []
    for i in range(n): t = i / n; b = w * sin(pi * min(1, t * .9 + .08)) ** .8; o += [p + d * t + m * b * .8, p + d * (t + .5 / n) + m * b * 1.16]
    return o + [q]
def crest(c, e, x, y, r):
    f = lambda u, v: (x + u * r, y + v * r); T = lambda P, w, ram, **q: c.tube([f(*p) for p in P], [max(.45, v * r) for v in np.atleast_1d(w)] if len(np.atleast_1d(w)) > 1 else [max(.45, w * r)] * len(P), ram, **q)
    if e in ('fire', 'azure'):
        F, D = (FIRE, CHARR) if e == 'fire' else (FIRE[:, ::-1], CHARR[:, ::-1]); c.tex = 'flame'
        for lay, (R_, L, w, sp) in enumerate(((F[:4], 1, .27, .5), (F[1:5], .78, .22, .36), (F[3:], .5, .16, .2))):
            for u, l, a in ((-1, .82, -.24), (1, 1.0, .3), (-.55, 1.32, -.1), (.55, 1.22, .06), (0, 1.86, .1)): lick(c, f(u * sp, .84), -pi / 2 + a, l * L * r, w * r, u * 3 + 1.2 + lay * .7, R_, .9)
        c.tex = None; [c.poly([f(a - .07, b), f(a, b - .16), f(a + .07, b), f(a, b + .09)], F[3:5], True) for a, b in ((-.62, -.5), (.66, -.34), (.3, -.86))]
    elif e == 'water':
        D = WAVE_; B = [(0, -1), (.12, -.66), (.42, -.22), (.62, .2), (.58, .6), (.32, .9), (0, .98), (-.32, .9), (-.58, .6), (-.62, .2), (-.42, -.22), (-.14, -.62)]; c.tex = 'water'; c.poly([f(*p) for p in B], D[:5], curve=True, base=.5, axis=(f(0, -1), f(0, 1)), round_=r * .4)
        for k, (v, R_) in enumerate(((.12, D[1:5]), (.38, D[:4]), (.64, D[2:]))): c.tube(bend([f(-.56 + k * .06, v + .1), f(-.2, v - .16), f(.14, v + .16), f(.54 - k * .07, v - .02)], 6), np.linspace(.1, .16, 13) * r, R_, base=.56)
        c.tex = None; c.tube(bend([f(-.08, -.62), f(-.34, -.2), f(-.4, .12)], 5), [max(.5, .06 * r)] * 11, FOAM_[1:], base=.8); c.tube(bend([f(-.5, .16), f(-.2, .0), f(.14, .24), f(.5, .06)], 5), [max(.5, .05 * r)] * 16, FOAM_, base=.7); [c.ball(f(a, b), max(.7, q * r), max(.7, q * r * 1.2), FOAM_, base=.66) for a, b, q in ((.74, -.42, .1), (-.72, -.5, .08), (.24, .6, .07), (-.2, .74, .05))]
    elif e == 'grass': # earth: a crag of it, split down one side, green where the rain stays, and a root holding on underneath
        St = more(ramp('#221a16', '#40332a', '#665240', '#92785a', '#c4a880')); G = GREEN; K = lambda *P: [f(*p) for p in P]; c.tex = 'stone'
        c.poly(K((.16, .84), (.98, .84), (.78, .10), (.56, -.24), (.34, .02)), St[:4], base=.42); c.poly(K((-1.0, .84), (.62, .84), (.30, .02), (.12, -.56), (-.12, -1.0), (-.38, -.62), (-.62, -.02)), St, base=.62); c.tex = None; c.poly(K((.62, .84), (.30, .02), (.12, -.56), (-.12, -1.0), (-.06, -.30), (.16, .10), (.04, .46), (.22, .84)), St[:3], base=.5)
        c.poly(K((-.12, -1.04), (.14, -.56), (.26, -.10), (.08, -.30), (-.04, -.02), (-.18, -.34), (-.34, -.10), (-.44, -.50), (-.36, -.66)), G[1:], base=.62); c.poly(K((.56, -.28), (.80, .14), (.62, .06), (.46, .20), (.38, .00)), G[1:4], base=.58); T([(-.5, .34), (-.24, .28), (-.10, .42)], [.045, .05, .03], St[:2]); T([(-.72, .66), (-.40, .60)], [.04, .03], St[:2])
        T([(-.9, .92), (-.4, .98), (.2, .90), (.8, .98)], [.07, .09, .08, .04], THORN)
    elif e in ('volt', 'arc'): # one bolt, thick enough to hold
        V, L = (VOLT, SPARK) if e == 'volt' else (ARC, SPARK_X); c.tex = None; B = [(.30, -1), (-.62, .14), (-.10, .10), (-.42, 1.0), (.66, -.22), (.10, -.18), (.62, -1)]; c.poly([f(a * 1.16, b * 1.1) for a, b in B], V[:3], base=.45); c.poly([f(*p) for p in B], V[2:5], base=.62); c.poly([f(.36, -.84), f(-.34, .02), f(.06, -.04), f(-.16, .5), f(.36, -.12), f(-.02, -.08), f(.46, -.84)], L, True)
        for a, b, g in ((-.8, -.5, .5), (.82, .4, -.4), (-.74, .66, -.6)): T([(a, b), (a + .16, b + .14 * g), (a + .1, b + .3 * g), (a + .3, b + .42 * g)], [.07, .06, .05, .02], V[3:])
    elif e in ('dark', 'void'): # what is left of a sun with something in front of it
        D, L = (DARK, GLOAM) if e == 'dark' else (VOID, GLOAM_X); c.tex = None
        for z in range(11): a = z / 11 * 2 * pi + .2; l = 1.0 + .22 * sin(z * 2.6); m = np.array([-sin(a), cos(a)]) * .17; d = np.array([cos(a), sin(a)]); c.poly([f(*(d * .56 - m)), f(*(d * l + m * .8)), f(*(d * .56 + m))], D[2:5], base=.55)
        c.ball((x, y), .74 * r, .74 * r, D[3:], base=.6); c.ball((x - .05 * r, y - .05 * r), .64 * r, .64 * r, L, True); c.ball((x + .1 * r, y + .08 * r), .60 * r, .60 * r, D[:2], base=.42); c.tube([f(.1 + .34 * cos(a), .08 + .34 * sin(a)) for a in np.linspace(2.2, 4.4, 8)], [max(.4, .04 * r)] * 8, D[2:4])
    elif e == 'abyss':
        c.tex = 'water'; c.ball((x, y), r * .98, r * .98, AB[:3], base=.44)
        for k in range(4): q = [f(cos(a + k * pi / 2) * (.95 - a * .19), sin(a + k * pi / 2) * (.95 - a * .19)) for a in np.linspace(0, 4.2, 20)]; c.tube(q, np.linspace(.17, .05, 20) * r, AB[1 + k % 2:5 + k % 2], base=.54); c.tex = None; [c.ball(q[z], max(.5, .06 * r), max(.5, .06 * r), AB[4:]) for z in range(1, 14, 3)] if r > 9 else None; c.tex = 'water'
        c.tex = None; c.ball((x, y), .24 * r, .24 * r, AB[3:], base=.7); c.ball((x, y), max(.8, .11 * r), max(.8, .11 * r), ramp('#ffffff', '#ffffff'))
    elif e == 'elder':
        c.tex = 'leaf'; [c.poly([f(s * .1, .8), f(s * .5, .52), f(s * 1.0, .74), f(s * .5, .98)], GREEN[1:5], curve=True) for s in (-1, 1)]; c.tex = None
        for ring, (n, l, R_) in enumerate(((7, 1.62, PK[:4]), (6, 1.3, PK[1:]), (3, .92, PK[2:]))):
            for z in sorted(range(n), key=lambda z: -abs(z / (n - 1) - .5)): a = -pi / 2 + (z / (n - 1) - .5) * (2.6 - ring * .5); d = np.array([cos(a), sin(a)]); m = np.array([-d[1], d[0]]); p = np.array([0, .72]); w = .23 - ring * .02; c.poly([f(*q) for q in (p, p + d * l * .5 - m * w, p + d * l * .82 - m * w * .6, p + d * l, p + d * l * .82 + m * w * .6, p + d * l * .5 + m * w)], R_, base=.5 + .1 * ring, axis=(f(*p), f(*(p + d * l))))
        [c.ball(f(.17 * sin(z * 2.2), .3 - .1 * cos(z * 1.7)), max(.6, .07 * r), max(.6, .07 * r), ramp('#c88a3a', '#f0c060', '#fff0b0')) for z in range(5)]
    else:
        D = more(SAGE if e == 'gale' else ramp('#6c6080', '#a498ac', '#d8c8c4', '#fbeed2', '#ffffff')); c.tex = 'water'
        for P, w, R_ in (([(-1, -.3), (-.2, -.3), (.62, -.36), (.74, -.78), (.26, -.8), (.22, -.52)], .13, D), ([(-.8, .12), (0, .12), (.92, .08), (1, -.36)], .13, D[:4]), ([(-1, .5), (-.1, .48), (.5, .52), (.62, .92), (.2, .96), (.14, .7)], .12, D)): q = bend([f(*p) for p in P], 7); c.tube(q, np.interp(np.linspace(0, 1, len(q)), [0, .5, 1], [.03, w, .05]) * r, R_, base=.6)
        c.tex = 'feather'; c.poly([f(-.5, .02), f(-.1, -.14), f(.5, -.08), f(.1, .14)], ramp('#a07850', '#d8b890', '#f8ecd8'), base=.6); c.tex = None; T([(-.6, .04), (.4, -.04)], .03, ramp('#6a4a30', '#8a6440'))
