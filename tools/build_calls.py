"""
Things the heroes call up that are alive: assets/sprites/calls.png (+ calls_glow.png), one row each.
jaw, fist: Linden's. bird, blue bird: Ashka's. manta, serpent: Maren's. sapling: Linden's.
scripts/calls.gd knows the rows by the same names and sizes. Usage: python tools/build_calls.py
"""
import math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from pixels import Canvas, ramp
from build_type import BARK, LEAF, PALE, RED, GOLD, HOT, SEA, FOAM, bend, leaf
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sprites'); W, H = 132, 92
PINK = ramp('#6a2038', '#a83a54', '#dc6c80', '#f8a8ac'); GUM = ramp('#e8d8b0', '#fff6dc', '#ffffff')


def jaw(c, i): # a trap with teeth: comes up open, thinks, shuts
    x, y = 66, 88; up = (.35, .8, 1, 1, .98, .8)[i]; op = (34, 74, 82, 8, 4, 10)[i]; k = up; top = np.array([x + 6 * k, y - 40 * k]); c.tube(bend([(x - 10, y + 2), (x - 14, y - 18 * k), (x - 2, y - 34 * k), top], 5), np.linspace(5, 3.6, 16) * (.6 + .4 * k), LEAF[:4])
    [c.tube(bend([(x - 10, y), (x - 10 + s * 12, y - 4), (x - 10 + s * 24, y + 1)], 4), np.linspace(3, .6, 9), LEAF[:3]) for s in (-1, 1)]; [leaf(c, (x - 12, y - 14 * k), a, 17 * k, 4.4, LEAF) for a in (-80, 58)]
    for s, ram in ((1, LEAF[:4]), (-1, LEAF[1:])): # lower half, upper half, hinged at the back
        a = math.radians(12 * -1 + s * op * .5); R = lambda u, v: top + np.array([u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)]) * k
        c.poly([R(-6, 0), R(4, s * 11), R(20, s * 14), R(35, s * 9), R(41, 0), R(20, -s * 1.5)], ram, curve=True, base=.6); c.poly([R(-1, s * .6), R(20, s * 6), R(37, s * 1.5), R(20, -s * 1.2)], PINK, curve=True, base=.6)
        for u in range(6, 42, 6): c.tube([R(u, -s * .6), R(u + 1.6, -s * (8 if op > 20 else 5))], [1.5, .3], GUM)
        [c.ball(R(u, s * 7), 1.3, 1.1, PINK[2:]) for u in (10, 18, 27)]
def fist(c, i): # roots wound into a hand
    x, y = 66, 90; k = (.3, .75, 1, .97, .6)[min(i, 4)]; h = 62 * k; t = np.array([x + 4 * k, y - h])
    for q, r_ in ((-8, 5), (7, 5), (-2, 6.4), (3, 5.4)): c.tube(bend([(x + q * 1.6, y + 3), (x + q * .4, y - h * .3), (x + q * .9, y - h * .6), t + (q * .5, 12)], 5), np.linspace(r_ + 1.6, r_ - .6, 16), BARK if q in (-8, 7) else BARK[1:])
    [c.tube(bend([(x + s * 8, y), (x + s * 20, y - 5), (x + s * 32, y + 1)], 4), np.linspace(3.6, .6, 9), BARK) for s in (-1, 1)]; c.ball(t + (0, 4), 14 * k + 2, 12 * k + 2, BARK[1:], base=.56)
    for n in range(4): p = t + np.array([-11 + n * 7.2, -4 - (2 if n in (1, 2) else 0)]) * k; c.tube([p + (0, 9 * k), p, p + (2.4, 1)], [4.2 * k, 4.6 * k, 3.4 * k], BARK[1:] if n % 2 else BARK, base=.62)
    c.tube([t + (-13 * k, 10 * k), t + (-6 * k, 5 * k), t + (6 * k, 6 * k)], [3.6, 4, 3], BARK[1:], base=.7); [leaf(c, t + np.array(p) * k, a, 9, 2.8) for p, a in (((-14, 2), -60), ((13, 4), 70), ((2, -8), 14))]; c.cloud([(t[0] + a * k, t[1] + b * k, 2.6) for a, b in ((-9, -7), (-5, -9), (8, -6))], LEAF[:4], .6)
def bird(c, i, body=RED[1:], mid=GOLD, hot=HOT): # wings beat once in six
    a = math.sin(i / 6 * 2 * math.pi); X, Y = 66, 46 - a * 3; f = lambda *q: [(X + u, Y + v) for u, v in q]
    for s, d in ((-1, .75), (1, 1)): # far wing, near wing
        up = -30 * a * d - 4; ox = 5 if s < 0 else 0; c.poly(f((-4 + ox, -2), (-2 + ox, up * .6 - 4), (-14 + ox, up - 9), (-24 + ox, up - 5), (-19 + ox, up * .7 + 1), (-26 + ox, up * .6 + 6), (-16 + ox, up * .35 + 5), (-18 + ox, 7), (-6 + ox, 6)), body if s > 0 else body * .85, s > 0, base=.6); c.poly(f((-3 + ox, -1), (-3 + ox, up * .5), (-13 + ox, up * .8 - 2), (-12 + ox, up * .4 + 4), (-7 + ox, 4)), mid, True)
    for q, l, r_ in ((14, 34, 3.4), (3, 40, 3), (-8, 32, 2.6)): c.tube(bend([(X - 6, Y + 1), (X - l * .5, Y + q * .4 - a * 3), (X - l, Y + q + a * 4)], 5), np.linspace(r_, .5, 11), body, True); c.tube(bend([(X - 6, Y + 1), (X - l * .4, Y + q * .3 - a * 2)], 4), np.linspace(r_ * .5, .5, 5), mid, True)
    c.poly(f((-10, 3), (-4, -5), (6, -6), (13, -10), (20, -9), (22, -5), (16, -1), (8, 6), (-3, 8)), mid, True, curve=True); c.poly(f((-2, 2), (6, -3), (14, -7), (18, -6), (13, -2), (5, 4)), hot, True, curve=True); c.poly(f((21, -8), (28, -4.6), (21, -4)), body[:2], base=.5); [c.tube(f((14, -9), (9 - k_ * 3, -15 - k_ * 2)), [1.4, .4], body, True) for k_ in (0, 1)]
def blue(c, i): bird(c, i, ramp('#2c3cc8', '#3f6cff', '#7cb0ff'), ramp('#7cb0ff', '#a4d0ff', '#c8e4ff'), ramp('#e0f0ff', '#ffffff'))
def manta(c, i):
    a = math.sin(i / 6 * 2 * math.pi); X, Y = 66, 46; f = lambda *q: [(X + u, Y + v) for u, v in q]; c.tube(bend(f((-14, 1), (-30, 2 - a * 4), (-46, -2 + a * 5)), 6), np.linspace(2, .4, 13), SEA)
    c.poly(f((-14, 0), (-10, -4), (4, -7 - a * 8), (-6, -16 - a * 15), (12, -8 - a * 6), (22, -4), (24, 1), (14, 4), (0, 5)), SEA[:4] * .85, curve=True, base=.55); c.poly(f((-16, 1), (0, -5), (20, -5), (25, 0), (16, 5), (4, 9 + a * 7), (-10, 19 + a * 14), (-4, 7)), SEA, curve=True, base=.62); c.poly(f((-6, 3), (10, 2), (22, 1), (14, 5), (2, 7)), FOAM, curve=True, base=.6); [c.tube(f((23, s), (29, s * 1.8 + 1)), [1.3, .6], SEA, base=.7) for s in (-3, 3)]; [c.ball((X + u, Y + v), 1.1, 1, ramp('#8df0ff', '#e2fdff'), True) for u, v in ((-6, 0), (0, -2), (6, -3), (12, -3))]
def sapling(c, i): # 0..3 it stands and sways, 4..5 it spits
    s = math.sin(i * math.pi / 2) if i < 4 else 0; X, Y = 66, 89; q = (0, -4)[i == 4] + (5 if i == 5 else 0); [c.tube([(X, Y - 5), (X + a, Y)], [2.4, .8], BARK) for a in (-9, -3, 4, 10)]; c.tube(bend([(X, Y - 3), (X - 2, Y - 14), (X + s + q * .5, Y - 26)], 6), np.linspace(5, 3.6, 13), BARK); [c.tube(bend([(X - 1, Y - 16), (X + a * 8, Y - 18 + s), (X + a * 14, Y - 25 - s * a * 2)], 4), np.linspace(2, .7, 9), BARK) for a in (-1, 1)]; [leaf(c, (X + a * 14, Y - 25 - s * a * 2), a * 40, 7, 2.4) for a in (-1, 1)]
    h = np.array([X + 1 + s + q, Y - 32]); c.ball(h, 8, 7.4, BARK[1:], base=.6); c.ball(h + (6 + (2 if i == 5 else 0), 1.4), 3.4 if i != 5 else 4.6, 3 if i != 5 else 4.4, BARK[:2] * .6); c.cloud([(h[0] + a, h[1] + b, r_) for a, b, r_ in ((-7, -6, 5), (-1, -10, 6), (6, -7, 4.6), (-10, -1, 3.4))], LEAF, .6); [leaf(c, h + (a, -13), g, 8, 2.6) for a, g in ((-3, -34), (1, 6), (4, 44))]; c.ball(h + (-5, -10), 1.7, 1.6, PINK[2:]); c.ball(h + (4, -10), 1.5, 1.4, PINK[2:])
    if i == 4: c.ball(h + (9, 1.4), 2.6, 2.6, ramp('#d8e08c', '#f8ffc8'), True)
def serpent(c, i): # a long neck of water with a head on it, jaws working
    X, Y = 66, 46; a = math.sin(i / 6 * 2 * math.pi); o = (3, 9, 12, 9, 4, 2)[i]; D = ramp('#0c2c50', '#14507c', '#1f7a98', '#3fb0bc', '#8ce8e4'); P = [(X - 66 + n * 6.6, Y + 6 * math.sin(n * .75 + i / 6 * 2 * math.pi) * (1 - n / 14)) for n in range(12)]; c.tube(P, np.linspace(7, 11, 12), D[:4], base=.5); c.tube([(p[0], p[1] - 4) for p in P], np.linspace(1.4, 2.6, 12), FOAM, base=.6); [c.poly([(p[0] - 4, p[1] - 8), (p[0] - 11, p[1] - 17 - a * 2), (p[0] + 3, p[1] - 9)], D[1:], base=.7) for p in P[1::2]]
    c.poly([(X + 4, Y - 11), (X + 20, Y - 14), (X + 38, Y - 8 - o * .4), (X + 52, Y - 2 - o * .6), (X + 48, Y + 2 - o * .4), (X + 24, Y + 2), (X + 6, Y + 8)], D, curve=True, base=.62); c.poly([(X + 4, Y + 2), (X + 22, Y + 4), (X + 42, Y + 5 + o), (X + 38, Y + 10 + o), (X + 20, Y + 12 + o * .5), (X + 4, Y + 11)], D[:4], curve=True, base=.56)
    [c.tube([(X + u, Y + 1 - o * .3), (X + u + 1, Y + 6 - o * .2)], [1.6, .3], FOAM) for u in (28, 36, 44)]; [c.tube([(X + u, Y + 6 + o * .7), (X + u + 1, Y + 1 + o * .7)], [1.4, .3], FOAM) for u in (26, 34)]; c.tube([(X + 20, Y - 7), (X + 29, Y - 5)], [1.7, .9], ramp('#8df0ff', '#e2fdff', '#ffffff'), True); [c.tube(bend([(X + 10, Y - 11), (X - 2, Y - 20 - q), (X - 18, Y - 22 - q + a * 3)], 4), np.linspace(3, .4, 9), D[1:]) for q in (0, 7)]


if __name__ == '__main__':
    R = (jaw, fist, bird, blue, manta, sapling, serpent); A = Image.new('RGBA', (W * 6, H * len(R))); B = A.copy()
    for j, fn in enumerate(R):
        for i in range(6): c = Canvas(W, H); fn(c, i); c.finish(); A.paste(c.image(), (i * W, j * H)); B.paste(c.glow_image(), (i * W, j * H))
    A.save(f'{OUT}/calls.png', optimize=True); B.save(f'{OUT}/calls_glow.png', optimize=True); print(A.size)
