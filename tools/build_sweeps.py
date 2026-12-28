"""The wide blows, each a thing of its own and none of them a circle: assets/sprites/sweeps.png, a row each, six frames of 192 x 120.
The hero's middle is at (96, 70), the ground 27 below it, and they face right. Rows as in Fx.SWEEPS."""
import math, os
import numpy as np
from PIL import Image
from pixels import ramp
from fine import Fine as Canvas, more
from build_calls import FIRE, CHARR, WAVE_, FOAM_, GREEN, THORN, TOOTH, PINK, bend, leaf, lick
from crests import AB
OUT = os.path.join(os.path.dirname(__file__), '../assets/sprites'); W, H, X, Y, G = 192, 120, 96, 70, 97; sin, cos, pi = math.sin, math.cos, math.pi
K = (.45, .9, 1, 1, .84, .56); BL = lambda r: r[:, ::-1]; ABF = more(ramp('#58c8cc', '#a4f8f4', '#ffffff')); PK = more(PINK)

def wings(c, i, F=FIRE, D=CHARR): # two wings of fire, thrown open
    k = K[i]; op = (.3, .8, 1.06, 1.12, 1.16, 1.2)[i]
    for s in (-1, 1):
        for lay, (R_, n, l0, w) in enumerate(((F[:4], 9, 84, 7), (F[1:5], 8, 72, 5.6), (F[3:], 6, 48, 4))):
            for z in range(n): u = z / (n - 1); a = .3 - u * 1.5 * op; l = l0 * k * (1 - .5 * abs(u - .34)); lick(c, (X + s * (7 + u * 5), Y + 9 - u * 11), a if s > 0 else pi - a, l, w * (1 - .3 * u), i * 1.3 + z * 1.1 + lay, R_, .55)
        c.tex = None; c.tube(bend([(X + s * 6, Y + 6), (X + s * 24 * k, Y - 26 * op), (X + s * 58 * k, Y - 44 * op)], 6), np.linspace(3.6, .8, 13), F[4:], True)

def claws(c, i, F=FIRE, D=CHARR): # something with three talons, straight down through it
    q0 = (0, 0, 0, .16, .42, .72)[i]; q1 = (.36, .82, 1, 1, 1, 1)[i]
    for n, (dx, l) in enumerate(((-17, .86), (0, 1), (17, .9))):
        P = np.array(bend([(X + 2 + dx * .7, Y - 52 + abs(dx) * .5), (X + 26 + dx, Y - 22), (X + 25 + dx * 1.35, Y + 27 * l)], 13)); m = len(P) - 1; a, b = int(q0 * m), max(int(q0 * m) + 2, int(q1 * m)); Q = P[a:b + 1]; w = np.sin(np.linspace(.12, pi - .1, len(Q))) ** .7
        c.tex = None; c.tube(Q, 7.6 * w + .4, D[1:], True); c.tex = 'flame'; c.tube(Q, 6 * w + .3, F[1:5], True); c.tube(Q, 3 * w + .3, F[4:], True)
        for z in range(1, len(Q) - 1, 2): lick(c, Q[z], -pi * .74 + .3 * sin(z + i), 13 + 7 * abs(sin(z * 2.1 + n)), 3.2, z + i * 1.4, F[1:5], .8)

def nova(c, i, F=FIRE): # it all goes off at once, further one way than another
    k = K[i]; r = np.random.default_rng(6); c.tex = 'flame'
    for lay, (R_, n, l0, w) in enumerate(((F[:4], 13, 72, 9), (F[1:5], 11, 62, 7), (F[3:], 9, 40, 5))):
        for z in range(n): a = pi + pi * (z + .5) / n + r.uniform(-.1, .1); l = l0 * k * r.uniform(.5, 1.12) * (1.1 if abs(cos(a)) > .5 else .8); lick(c, (X + cos(a) * 6, Y + 14 + sin(a) * 4), a, l, w * r.uniform(.7, 1.1), i * 1.5 + z, R_, .5)
    c.tex = None; [c.poly([(X + cos(a) * d - 3, Y + 10 + sin(a) * d), (X + cos(a) * d, Y + 6 + sin(a) * d), (X + cos(a) * d + 3, Y + 10 + sin(a) * d), (X + cos(a) * d, Y + 13 + sin(a) * d)], F[2:5], True) for a, d in ((-2.8, 50 + i * 6), (-2.1, 40 + i * 6), (-1.2, 44 + i * 5), (-.5, 48 + i * 6), (-.1, 60 + i * 4))]

def koi(c, i, D=WAVE_, F=FOAM_): # two great carp, out of nothing, one to each side
    t = (.12, .4, .62, .8, .93, 1.04)[i]
    for s in (-1, 1):
        at = lambda u: np.array([X + s * (4 + 58 * u), Y + 20 - 46 * sin(pi * min(1.05, u * .92 + .04))]); c.tex = 'water'
        tr = [at(u) for u in np.linspace(max(0, t - .62), max(.03, t - .16), 12)]; c.tube(tr, np.linspace(.8, 6, 12), D[1:5], base=.5); c.tex = None; c.tube([p + (0, -2.4) for p in tr], np.linspace(.4, 1.6, 12), F, base=.7); [c.ball(tr[z] + (3 * sin(z * 2.4), 6 + z % 3 * 3), 1.4, 1.5, F, base=.7) for z in range(0, 12, 2)]
        h = at(t); d = at(t + .04) - at(t - .04); d /= np.hypot(*d); n = np.array([-d[1], d[0]]); n = n if n[1] < 0 else -n; q = lambda u, v: h + d * u + n * v
        c.tex = 'feather'; [c.poly([q(-19, 0), q(-32, 11 * v), q(-39, 15 * v), q(-33, 4 * v)], F, base=.56) for v in (-1, 1)]; c.poly([q(-9, 7), q(-13, 17), q(-1, 15), q(4, 7)], D[2:], base=.6); c.poly([q(2, -6), q(-7, -17), q(-11, -15), q(-6, -5)], F, base=.5); c.tex = 'scale'; c.tube([q(-22, 0), q(-10, 1), q(3, 1), q(12, 0)], [2.6, 7.4, 8.6, 5.4], D[1:], base=.55); c.tex = 'flesh'; c.tube([q(-15, -4), q(0, -5), q(10, -3)], [1.6, 3.6, 2.4], F, base=.5); c.tex = None
        [c.ball(q(a, b), 2.6, 2.2, more(ramp('#a83a1c', '#ec6a2c', '#ffa858')), base=.56) for a, b in ((-10, 5), (-1, 6), (-16, 2))]; c.ball(q(10, 2.4), 1.5, 1.5, ramp('#06101c', '#0a1828')); [c.tube(bend([q(14, -1), q(19, -4), q(20, -9)], 4), [.8, .7, .6, .5, .4, .4, .3, .3, .3], F) for _ in (0,)]

def kraken(c, i): # what lives further down, reaching up both ways
    k = K[i]; t = i * .9
    for n, (s, a, b, w) in enumerate(((-1, 88, 58, 8), (1, 88, 52, 8), (-1, 60, 60, 6.4), (1, 64, 64, 6.4), (-1, 90, 14, 7), (1, 90, 18, 7))):
        P = [np.array(p) for p in bend([(X + s * 5, G + 3), (X + s * a * .34 * k, G - b * 1.1 * k), (X + s * a * .84 * k, G - b * 1.04 * k + 5 * sin(t + n)), (X + s * a * k, G - b * .4 * k + 7 * sin(t + n * 2))], 9)]; m = len(P); R_ = np.linspace(w * (.6 + .4 * k), .8, m); c.dim = .74 if n in (2, 3) else 1; c.tex = 'scale'; c.tube(P, R_, AB[:5], base=.52); N = [(lambda d: np.array([-d[1], d[0]]) / (np.hypot(*d) or 1) * -s)(P[min(m - 1, z + 1)] - P[max(0, z - 1)]) for z in range(m)]; c.tex = None
        [c.ball(P[z] - N[z] * R_[z] * .6, max(.7, R_[z] * .36), max(.6, R_[z] * .32), ABF, base=.6) for z in range(3, m - 2, 2)]; [c.poly([P[z] + N[z] * R_[z] * .8 + (-2, 0), P[z] + N[z] * (R_[z] + 5), P[z] + N[z] * R_[z] * .8 + (2, 0)], AB[3:], base=.7) for z in range(4, m - 4, 4)]; c.dim = 1
    c.tex = 'moss'; c.cloud([(X - 26 + z * 7.4, G, 4.6 + 1.6 * sin(z * 2 + t)) for z in range(8)], ABF, .56); c.tex = None; [c.ball((X + 70 * sin(z * 2.4) * k, G - 20 - z * 29 % 62), 1 + z % 3 * .5, 1.1 + z % 3 * .5, ABF, base=.7) for z in range(12)]

def frond(c, i, L=GREEN): # one enormous leaf, swung like an axe
    a = (-2.2, -1.5, -.82, -.2, .14, .24)[i]; k = (.7, .94, 1, 1, .92, .7)[i]; d = np.array([cos(a), sin(a)]); n = np.array([-d[1], d[0]]); O = np.array([X + 3., Y + 2.]); bow = lambda u: O + d * (56 * u * k) + n * (-16 * sin(u * 2.6) * k)
    for j in range(1, 4): # where it has just been
        if i < 1 or i > 4: break
        b = a - .24 * j; e = np.array([cos(b), sin(b)]); m = np.array([-e[1], e[0]]); c.tex = None; [c.tube([O + e * (u * 66), O + e * (u * 66 + 11) - m * 2], [1.6 - .35 * j, .3], L[1:3]) for u in (.42, .6, .78, .94)]
    c.tex = 'bark'; c.tube([bow(u) for u in np.linspace(0, .22, 6)], np.linspace(3.4, 2.8, 6), THORN[1:]); N = 9
    for z in range(N):
        u = .2 + z / N * .74; l = 24 * sin(pi * (.16 + .74 * z / N)) * k + 5
        for s in (-1, 1): p = bow(u); q = p + (d * .74 + n * s) * l * .78; m = (d * -.6 + n * s * .3) * 4.4; c.tex = 'leaf'; c.poly([p - d * 3, p + (q - p) * .5 + m * -1, q + d * 7 * k, p + (q - p) * .55 + m, p + d * 4], L[2:] if s < 0 else L[1:5], base=.62 if s < 0 else .46, axis=(p, q))
    c.poly([bow(.88) - n * 6, bow(1.02) + d * 10, bow(.88) + n * 6], L[2:], base=.6); c.tex = None; c.tube([bow(u) for u in np.linspace(.18, 1, 14)], np.linspace(2, .5, 14), L[-2:]); [c.ball(O + d * q + n * w_, 1.5, 1, L[2:]) for q, w_ in ((48, 26), (64, 18), (32, -26), (66, -14))]

def briars(c, i, P=None): # brambles, straight out both ways along the ground and over it
    k = K[i]; t = i * .7
    for n, (s, a, y0, y1, w, R_) in enumerate(((-1, 84, -34, -9, 5, THORN), (1, 84, -31, -7, 5, THORN), (-1, 78, -8, -41, 4.2, GREEN[:5]), (1, 80, -4, -45, 4.2, GREEN[:5]), (-1, 90, 14, 15, 4.4, GREEN[:5]), (1, 90, 15, 12, 4.4, THORN))):
        q = bend([(X + s * 4, Y + 10), (X + s * a * .32 * k, Y + y0 + 5 * sin(t + n)), (X + s * a * .7 * k, Y + (y0 + y1) / 2 - 12), (X + s * a * k, Y + y1 + 4 * sin(t + n * 2))], 9); c.tex = 'bark'; c.tube(q, np.linspace(w, .8, len(q)), R_, base=.54); c.tex = None
        for z in range(3, len(q) - 1, 3): p = np.array(q[z]); d = p - np.array(q[z - 1]); d = d / (np.hypot(*d) or 1); u = np.array([d[1], -d[0]]) * (1 if (z // 3 + n) % 2 else -1); c.tube([p, p + u * 5 * k + d, p + u * 9.6 * k + d * 3.6], [2, 1.2, .2], TOOTH, base=.64)
        c.tex = 'leaf'; [leaf(c, q[z], (40 if s > 0 else 140) + (90 if z % 2 else -110) * s, 14 * k, 4.4, GREEN[1:]) for z in (6 + n % 3, 14, 20 - n % 2)]
        if P is not None:
            for z in (10, 18, len(q) - 2): p = np.array(q[z]); c.tex = None; [c.ball(p + np.array([cos(b), sin(b)]) * 3 * k, 2.6 * k, 2.3 * k, P, base=.5 + .14 * cos(b)) for b in np.arange(5) * 1.2566]; c.ball(p, 1.7, 1.6, ramp('#f0c060', '#fff0b0'))

WD, GL = more(ramp('#6c6080', '#a498ac', '#d8c8c4', '#fbeed2', '#ffffff')), more(ramp('#1c1038', '#442c78', '#7a58b8', '#b498e4', '#e4d4fc', '#ffffff'))
def gust(c, i, D=WD): # one stroke of a fan: a sheet of air with an edge on it, and quills torn loose
    q0 = (0, 0, .06, .24, .46, .7)[i]; q1 = (.4, .84, 1, 1, 1, 1)[i]; k = K[i]; at = lambda u, r: np.array([X - 4 + cos(-2.0 + 2.9 * u) * r * 1.22, Y + 2 + sin(-2.0 + 2.9 * u) * r * .86])
    U = np.linspace(q0, q1, 18); wd = np.sin(np.linspace(.1, pi - .1, 18)) ** .7
    for lay, (r0, r1, R_, bs) in enumerate(((60, 26, D[:4], .46), (60, 16, D[1:], .58), (60, 7, D[2:], .7))): c.tex = 'feather'; c.poly([at(u, r0 + 2 * sin(u * 30 + lay)) for u in U] + [at(u, r0 - r1 * w) for u, w in zip(U[::-1], wd[::-1])], R_, base=bs)
    c.tex = None; c.tube([at(u, 61) for u in U], 1.5 * wd + .3, D[-2:], base=.8)
    for z in range(7): u = min(1, q0 + (q1 - q0) * z / 6); p = at(u, 60 + 7 * abs(sin(z * 2.3))); d = at(u + .05, 66) - p; d = d / (np.hypot(*d) or 1); n = np.array([-d[1], d[0]]); c.tex = 'feather'; l = 13 * k; c.poly([p, p + d * l * .5 - n * 2.6, p + d * l, p + d * l * .5 + n * 2.6], D[1 + z % 2:], base=.6)

def cyclone(c, i, D=WD): # it stands up round him and throws both ways
    k = K[i]; t = i * 1.4
    for back in (True, False):
        for n in range(8):
            u = n / 7; R0 = (14 + 58 * u) * k; y = G - 4 - 76 * u * k; a0 = t + n * 1.7; q = [((X + cos(a0 + z * .26) * R0, y + sin(a0 + z * .26) * (3 + 7 * u)), sin(a0 + z * .26) < 0) for z in range(17)]; run = []
            for p, b in q + [(None, None)]:
                if b == back and p is not None: run.append(p)
                else:
                    if len(run) > 2: c.dim = .62 if back else 1; c.tex = 'water'; c.tube(run, np.interp(np.linspace(0, 1, len(run)), [0, .6, 1], [.8, 3.2 + 2 * u, .8]), D[:4] if back else D[1:], base=.56)
                    run = []
    c.dim = 1; c.tex = 'feather'
    for z in range(9): a = t * 1.2 + z * 2.4; u = (z * .37) % 1; p = np.array([X + cos(a) * (18 + 60 * u) * k, G - 8 - 74 * u * k]); d = np.array([-sin(a), .3 * cos(a)]); d = d / (np.hypot(*d) or 1); n = np.array([-d[1], d[0]]); c.poly([p - d * 6, p - n * 2.4, p + d * 8, p + n * 2.4], ramp('#7a5434', '#c8a070', '#f8ecd8', '#ffffff') if z % 3 == 0 else D[2:], base=.6)
    c.tex = 'moss'; c.cloud([(X - 24 + z * 8, G, 4 + 1.6 * sin(z * 2 + t)) for z in range(7)], D[1:5], .5)

if __name__ == '__main__':
    R = (wings, claws, nova, koi, kraken, frond, briars, lambda c, i: wings(c, i, BL(FIRE), BL(CHARR)), lambda c, i: claws(c, i, BL(FIRE), BL(CHARR)), lambda c, i: nova(c, i, BL(FIRE)), lambda c, i: koi(c, i, AB, ABF), lambda c, i: briars(c, i, PK), gust, cyclone, lambda c, i: gust(c, i, GL), lambda c, i: cyclone(c, i, GL)); A = Image.new('RGBA', (W * 6, H * len(R)))
    for j, fn in enumerate(R):
        for i in range(6): c = Canvas(W, H); fn(c, i); c.finish(); im = c.image(); im.alpha_composite(c.glow_image()); A.paste(im, (i * W, j * H))
    A.save(f'{OUT}/sweeps.png', optimize=True); print(A.size)
