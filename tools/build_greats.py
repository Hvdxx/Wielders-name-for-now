"""The three great arts, one drawing at a time: assets/sprites/greats.png, six frames of 176 x 176 to a row.
Rows: the sphere of water (what is behind whoever is in it), the front of the same sphere, the leviathan, and one of the old hands (it reaches to the right).
Usage: python tools/build_greats.py"""
import os
import numpy as np
from PIL import Image
from pixels import ramp
from fine import Fine as Canvas, more
from build_calls import WAVE_, FOAM_, THORN, GREEN, PINK, bend, leaf
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/sprites'); W = H = 176; sin, cos, pi = np.sin, np.cos, np.pi
def pt(x, y): return np.array([x, y], float)

def sphere(c, i, front=False):
    X, Y, R = 88, 88, 74; t = i / 6 * 2 * pi; r = np.random.default_rng(4)
    if not front:
        c.tex = 'water'; E = lambda k, w: [(X + cos(a) * k * (1 + w * (.5 * sin(a * 3 + t) + .32 * sin(a * 7 - t * 2) + .22 * sin(a * 13 + t * 3))), Y + sin(a) * k * (1 + w * (.5 * sin(a * 4 - t) + .3 * sin(a * 9 + t * 2)))) for a in np.arange(72) * pi / 36] # water never holds still
        c.poly(E(R, .09), WAVE_[:4], base=.42); c.poly(E(R * .7, .16), WAVE_[1:5], base=.42)
        for n in range(9): a0 = t + n * 2.1; R_ = 18 + n * 6; q = [(X + cos(a0 + z * .2) * R_, Y + sin(a0 + z * .2) * R_ * .86) for z in range(13)]; c.tube(q, np.interp(range(13), [0, 9, 12], [.5, 3.6, 1]), WAVE_[2:] if n % 2 else WAVE_[1:5], base=.5)
        return
    for n in range(6): # currents going round the outside, broken, with foam on them
        a0 = -t + n * 1.05; k = 10 + n % 3 * 3; R_ = R - 2 - n % 3 * 5; q = [(X + cos(a0 + z * .085) * R_, Y + sin(a0 + z * .085) * R_) for z in range(k)]; c.tex = 'water'; c.tube(q, np.interp(range(k), [0, k * .7, k - 1], [.6, 4.4, .6]), WAVE_[2:], base=.56); c.tex = None; c.tube(q[2:-1], [1.1] * (k - 3), FOAM_[1:])
    c.tex = 'moss'
    for n in range(22): a = n * .2856 + .12 * sin(t + n); e = 2.2 + 2.6 * abs(sin(n * 2.3 + t)); c.ball((X + cos(a) * (R + 2), Y + sin(a) * (R + 2)), e, e, FOAM_, base=.6)
    c.tex = None; [c.ball((X + r.uniform(-52, 52), Y + 60 - ((r.uniform(0, 120) + i * 20) % 120)), *(2 * [r.uniform(1, 2.8)]), FOAM_, base=.7) for _ in range(16)]; c.tube(bend([(X - 50, Y - 14), (X - 42, Y - 38), (X - 20, Y - 52)], 6), np.linspace(1, 3.4, 13), FOAM_[2:], base=.8)

def leviathan(c, i): # straight up out of the ground, jaws first
    X, Y = 80, 176; h = (52, 104, 146, 150, 138, 80)[i]; o = (15, 17, 13, 5, 3, 3)[i]; t = i * 1.05; lean = (0, 2, 6, 14, 24, 28)[i]; D = WAVE_
    P = [pt(X + 13 * sin(z / 15 * 5.2 + t * .5) * (1 - z / 17) + lean * (z / 15) ** 2, Y + 8 - (h - 16) * z / 15) for z in range(16)]; R_ = np.interp(range(16), [0, 9, 15], [21, 17, 13])
    for z in range(2, 15): # the fin down its back
        p = P[z]; e = (20 + 7 * (z % 2)) * min(1, (16 - z) / 4 + .3); c.tex = 'flesh'; c.poly([p + (-R_[z] * .5, 6), p + (-R_[z] * .8 - e, -7), p + (-R_[z] * .5, -8)], D[2:], base=.56)
    c.tex = 'scale'; c.tube(P, R_, D[:4], base=.5); c.tex = 'bone'; [c.tube([p + (R_[z] * .28, 2), p + (R_[z] * .86, -1)], [3.2, 2], FOAM_[:3], base=.5) for z, p in enumerate(P[:15])] # plates down its front
    k = P[15] + (0, -3); a = -pi / 2 + lean * .016; d = pt(cos(a), sin(a)); n = pt(-d[1], d[0]); J = lambda u, v: k + d * u + n * v
    for s, l in ((-1, 40), (-1, 28), (1, 22)): c.tex = None; c.tube(bend([J(6, s * 11), J(-6, s * 24), J(-l, s * 25)], 6), np.linspace(4, .5, 13), FOAM_[:3], base=.56) # horns
    c.tex = 'flesh'; [c.poly([J(-4, s * 11), J(-16, s * 34), J(-1, s * 29), J(8, s * 33), J(9, s * 12)], D[2:], base=.56) for s in (-1, 1)]
    c.poly([J(4, -9), J(30, -7 - o * .5), J(30, 7 + o * .5), J(4, 9)], ramp('#2a0a1c', '#6a1c34', '#a83c50')); c.tex = 'scale'
    for s in (-1, 1): c.poly([J(-6, s * 2), J(-4, s * 13), J(12, s * 16), J(34, s * (11 + o)), J(47, s * (4 + o)), J(43, s * (1 + o)), J(24, s * (3 + o * .7)), J(6, s * 3)], D[1:5], curve=True, base=.58 - .1 * s)
    c.tex = None
    for s in (-1, 1): [c.poly([J(u - 2.4, s * (3 + o * (.45 + u / 90))), J(u + 2.4, s * (3 + o * (.45 + u / 90))), J(u + 1, s * (3 + o * (.45 + u / 90) - 7))], ramp('#d4cca4', '#fffbe8', '#ffffff'), base=.7) for u in range(16, 44, 6)]
    c.tube([J(9, 9), J(17, 10.5)], [2, 1], ramp('#8df0ff', '#e2fdff', '#ffffff'), True); [c.tube(bend([J(38, s * (8 + o)), J(30, s * (22 + o)), J(10 + 4 * sin(t), s * (28 + o))], 6), np.linspace(1.6, .4, 13), FOAM_[1:]) for s in (-1, 1)]
    c.tex = 'moss'; c.cloud([(X - 40 + z * 8, Y - 3 - 7 * abs(sin(z * 1.9 + t)), 7 + 3 * sin(z * 2.2 + t)) for z in range(11)], FOAM_, .56); c.tex = None; [c.ball((X + 62 * sin(z * 2.4), Y - 10 - (z * 37 + i * 23) % 120), 1 + z % 3 * .8, 1.4 + z % 3 * .9, FOAM_, base=.7) for z in range(18)]

def hand(c, i): # wood older than anyone, wound into an arm; it reaches to the right
    X, Y = 62, 176; up = (.32, .76, .92, .93, .93, .48)[i]; shut = (.1, 0, .05, .45, 1, .9)[i]; s0 = lambda u, v: pt(X + u, Y - v + (1 - up) * 150); B = THORN
    for z in range(6): # the arm: roots round one another
        q = [s0((z - 2.5) * 7 * (1 - .35 * k / 9) + 6 * sin(k * .8 + z * 1.7) + 10 * (k / 9) ** 2, -8 + k * 11) for k in range(10)]; c.tex = 'bark'; c.tube(q, np.linspace(9.6, 7, 10), B[:4] if z % 2 else B[1:], base=.44 + .05 * (z % 3))
    palm = s0(16, 104); c.poly([palm + (-23, 14), palm + (-25, -14), palm + (-12, -31), palm + (12, -30), palm + (22, -10), palm + (18, 14)], B, base=.5, curve=True)
    for n, (bx, by, L, a) in enumerate(((-15, -26, 46, 1.98), (-3, -31, 52, 1.72), (9, -29, 50, 1.46), (18, -20, 42, 1.2))): # four fingers, three joints each
        p = palm + (bx, by); an = a - shut * .5; q = [p]
        for j, l in enumerate((.4, .34, .3)): p = p + pt(cos(an), -sin(an)) * L * l; q.append(p); an -= .22 + shut * .62
        c.tex = 'bark'; c.tube(bend(q, 6), np.interp(range(19), [0, 6, 12, 18], [8, 6.6, 5.2, 1.6]), B[1:] if n % 2 else B[:4], base=.54); c.tex = None; [c.ball(k_, 6.4 - .7 * j, 5.6 - .7 * j, B[1:], base=.6) for j, k_ in enumerate(q[:3])]
    an = .5 - shut * .1; p = palm + (19, 4); q = [p, p + pt(cos(an), -sin(an)) * 19, p + pt(cos(an), -sin(an)) * 24 + pt(5 - 6 * shut, -14 - 5 * shut)]; c.tex = 'bark'; c.tube(bend(q, 6), np.linspace(8.4, 2.4, 13), B[1:], base=.54)
    r = np.random.default_rng(7); c.tex = 'moss'; c.cloud([(*s0(r.uniform(-26, 6), r.uniform(20, 128)), r.uniform(4, 8)) for _ in range(17)], GREEN[1:], .54); c.tex = 'leaf'
    for z in range(14): p = s0(r.uniform(-30, 34), r.uniform(12, 136)); leaf(c, p, r.uniform(-80, 80), r.uniform(11, 18), 4.6, GREEN[2:])
    for z in range(5): p = s0((-24, 20, -16, 26, 2)[z], (52, 40, 96, 78, 118)[z]); c.tex = None; [c.ball(p + pt(cos(g), sin(g)) * 4, 3.4, 3, more(PINK), base=.5 + .1 * cos(g)) for g in np.arange(5) * 1.2566]; c.ball(p, 2, 2, ramp('#c88a3a', '#ffe09a'))
    c.tex = 'stone'; [c.poly([(X - 46 + z * 13, Y + 1), (X - 50 + z * 13, Y - 8 - 7 * abs(sin(z * 2.2))), (X - 40 + z * 13, Y - 13 - 6 * abs(sin(z * 1.4))), (X - 32 + z * 13, Y - 6), (X - 32 + z * 13, Y + 1)], more(ramp('#1c1c22', '#3c3e44', '#64686a', '#949890')), base=.5) for z in range(9)]

WD = more(ramp('#6c6080', '#a498ac', '#d8c8c4', '#fbeed2', '#ffffff')); QL = more(ramp('#3a3050', '#6e6284', '#a898ac', '#e4d4cc', '#ffffff')); GD = more(ramp('#6a3a18', '#b0702a', '#e6a83e', '#ffdc7e'))
def twister(c, i): # as wide as a house at the top, and full of things
    X, Y = 88, 176; t = i / 6 * 2 * pi; w = lambda u: 13 + 66 * u ** 1.25; sway = lambda u: 7 * sin(t + u * 4) * u
    for back in (True, False):
        for n in range(15):
            u = n / 14; y = Y - 8 - 158 * u; a0 = t * (2 if n % 2 else 1) + n * 1.9; run = []
            for z in range(23):
                a = a0 + z * .25; b = sin(a) < 0; p = (X + sway(u) + cos(a) * w(u), y + sin(a) * (3 + 9 * u))
                if b == back: run.append(p)
                if (b != back or z == 22) and run:
                    if len(run) > 2: c.dim = .56 if back else 1; c.tex = 'water'; c.tube(run, np.interp(np.linspace(0, 1, len(run)), [0, .6, 1], [.8, 3.4 + 3.4 * u, .8]), WD[:4] if back or n % 3 == 0 else WD[1:], base=.5 if back else .56)
                    run = []
    c.dim = 1; r = np.random.default_rng(3)
    for z in range(14): u = r.uniform(.1, 1); a = t + z * 2.4; p = pt(X + sway(u) + cos(a) * w(u) * 1.04, Y - 8 - 158 * u + sin(a) * 9); q = r.uniform(3, 6.4); c.tex = 'stone' if z % 3 else 'bark'; c.poly([p + (-q, q * .4), p + (-q * .3, -q * .8), p + (q, -q * .3), p + (q * .5, q * .8)], more(ramp('#2a2836', '#4c4a58', '#7c7888', '#b0a8ac')) if z % 3 else THORN, base=.55)
    c.tex = 'moss'; c.cloud([(X - 48 + z * 9, Y - 3 - 6 * abs(sin(z * 1.7 + t)), 7 + 3 * sin(z * 2 + t)) for z in range(12)], WD[:4], .5)

def falcon(c, i): # it folds, and falls: beak down, the length of a tower
    X, Y = 88, 92; t = i * 1.05; f = (1, .62, .3, .22, .5, 1)[i]; P = lambda *q: [(X + a, Y + b) for a, b in q]
    for s in (-1, 1): # wings, thrown back as it goes
        for lay, (n, l, R_, bs) in enumerate(((10, 92, QL[:4], .46), (8, 66, QL[1:], .56), (6, 40, WD[1:], .64))):
            for z in range(n): u = z / (n - 1); a = -pi / 2 + s * (.16 + (.3 + 1.15 * f) * u); p = pt(X + s * (12 + 9 * u), Y + 6 - 16 * u); d = pt(cos(a), sin(a)); m = pt(-d[1], d[0]); L = l * (1 - .3 * u) + 3 * sin(t + z); w = 6.4 - lay; c.tex = 'feather'; c.poly([p - m * w * .4, p + d * L * .5 - m * w, p + d * L * .9 - m * w * .7, p + d * L, p + d * L * .84 + m * w * .8, p + d * L * .4 + m * w, p + m * w * .4], R_, base=bs, axis=(p, p + d * L))
    c.tex = 'feather'; [c.poly(P((u * 5, -20), (u * 11 - 5, -52), (u * 12, -64), (u * 11 + 5, -52)), QL[1:], base=.5) for u in (-1, 1, 0)]; c.tex = 'scale'; c.poly(P((-15, -22), (-17, 4), (-13, 28), (0, 40), (13, 28), (17, 4), (15, -22), (0, -30)), WD, curve=True, base=.56); c.tex = None
    for r_ in range(5): [c.tube(P((x - 3, -14 + r_ * 9), (x, -10 + r_ * 9), (x + 3, -14 + r_ * 9)), [.5, .9, .5], QL[:2]) for x in ((-8, 0, 8) if r_ % 2 else (-4, 4))]
    c.tex = 'feather'; c.poly(P((-13, 30), (-12, 44), (-6, 54), (6, 54), (12, 44), (13, 30), (0, 22)), QL[1:], curve=True, base=.6); c.tex = None; c.poly(P((-7, 50), (7, 50), (3.4, 62), (0, 76), (-3.4, 62)), GD, base=.6); c.tube(P((0, 52), (0, 70)), [.9, .4], GD[2:]); [c.poly(P((s * 4, 46), (s * 11, 40), (s * 9, 47)), ramp('#fff0c0', '#ffffff'), True) for s in (-1, 1)]; [c.tube(P((s * 7, 10), (s * 9, 24), (s * 6, 36)), [2.6, 2, .5], GD) for s in (-1, 1)]

if __name__ == '__main__':
    A = Image.new('RGBA', (W * 6, H * 6))
    for j, fn in enumerate((sphere, lambda c, i: sphere(c, i, True), leviathan, hand, twister, falcon)):
        for i in range(6): c = Canvas(W, H); fn(c, i); c.finish(); im = c.image(); im.alpha_composite(c.glow_image()); A.paste(im, (i * W, j * H))
    A.save(f'{OUT}/greats.png', optimize=True); print(A.size, os.path.getsize(f'{OUT}/greats.png') // 1024, 'KB')
