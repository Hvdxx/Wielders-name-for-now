"""
Things the heroes call up that are alive: assets/sprites/calls.png (+ calls_glow.png), one row each.
jaw, fist: Linden's. bird, blue bird: Ashka's. manta, serpent: Maren's. sapling: Linden's.
scripts/calls.gd knows the rows by the same names and sizes. Usage: python tools/build_calls.py
"""
import math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from pixels import ramp, rgb
from fine import Fine as Canvas, more
from build_type import BARK, LEAF, PALE, RED, GOLD, HOT, SEA, FOAM, bend, leaf
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sprites'); W, H = 132, 92
PINK = ramp('#6a2038', '#a83a54', '#dc6c80', '#f8a8ac'); GUM = ramp('#e8d8b0', '#fff6dc', '#ffffff')


def jaw(c, i): # a trap with teeth: comes up open, thinks, shuts
    c.tex = 'leaf'
    x, y = 66, 88; up = (.35, .8, 1, 1, .98, .8)[i]; op = (34, 74, 82, 8, 4, 10)[i]; k = up; top = np.array([x + 6 * k, y - 40 * k]); c.tube(bend([(x - 10, y + 2), (x - 14, y - 18 * k), (x - 2, y - 34 * k), top], 5), np.linspace(5, 3.6, 16) * (.6 + .4 * k), LEAF[:4])
    [c.tube(bend([(x - 10, y), (x - 10 + s * 12, y - 4), (x - 10 + s * 24, y + 1)], 4), np.linspace(3, .6, 9), LEAF[:3]) for s in (-1, 1)]; [leaf(c, (x - 12, y - 14 * k), a, 17 * k, 4.4, LEAF) for a in (-80, 58)]
    for s, ram in ((1, LEAF[:4]), (-1, LEAF[1:])): # lower half, upper half, hinged at the back
        a = math.radians(12 * -1 + s * op * .5); R = lambda u, v: top + np.array([u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)]) * k
        c.poly([R(-6, 0), R(4, s * 11), R(20, s * 14), R(35, s * 9), R(41, 0), R(20, -s * 1.5)], ram, curve=True, base=.6); c.poly([R(-1, s * .6), R(20, s * 6), R(37, s * 1.5), R(20, -s * 1.2)], PINK, curve=True, base=.6)
        for u in range(6, 42, 6): c.tube([R(u, -s * .6), R(u + 1.6, -s * (8 if op > 20 else 5))], [1.5, .3], GUM)
        [c.ball(R(u, s * 7), 1.3, 1.1, PINK[2:]) for u in (10, 18, 27)]
def fist(c, i): # roots wound into a hand
    c.tex = 'bark'
    x, y = 66, 90; k = (.3, .75, 1, .97, .6)[min(i, 4)]; h = 62 * k; t = np.array([x + 4 * k, y - h])
    for q, r_ in ((-8, 5), (7, 5), (-2, 6.4), (3, 5.4)): c.tube(bend([(x + q * 1.6, y + 3), (x + q * .4, y - h * .3), (x + q * .9, y - h * .6), t + (q * .5, 12)], 5), np.linspace(r_ + 1.6, r_ - .6, 16), BARK if q in (-8, 7) else BARK[1:])
    [c.tube(bend([(x + s * 8, y), (x + s * 20, y - 5), (x + s * 32, y + 1)], 4), np.linspace(3.6, .6, 9), BARK) for s in (-1, 1)]; c.ball(t + (0, 4), 14 * k + 2, 12 * k + 2, BARK[1:], base=.56)
    for n in range(4): p = t + np.array([-11 + n * 7.2, -4 - (2 if n in (1, 2) else 0)]) * k; c.tube([p + (0, 9 * k), p, p + (2.4, 1)], [4.2 * k, 4.6 * k, 3.4 * k], BARK[1:] if n % 2 else BARK, base=.62)
    c.tube([t + (-13 * k, 10 * k), t + (-6 * k, 5 * k), t + (6 * k, 6 * k)], [3.6, 4, 3], BARK[1:], base=.7); [leaf(c, t + np.array(p) * k, a, 9, 2.8) for p, a in (((-14, 2), -60), ((13, 4), 70), ((2, -8), 14))]; c.cloud([(t[0] + a * k, t[1] + b * k, 2.6) for a, b in ((-9, -7), (-5, -9), (8, -6))], LEAF[:4], .6)
def bird(c, i, body=RED[1:], mid=GOLD, hot=HOT): # wings beat once in six
    c.tex = 'flame'
    a = math.sin(i / 6 * 2 * math.pi); X, Y = 66, 46 - a * 3; f = lambda *q: [(X + u, Y + v) for u, v in q]
    for s, d in ((-1, .75), (1, 1)): # far wing, near wing
        up = -30 * a * d - 4; ox = 5 if s < 0 else 0; c.poly(f((-4 + ox, -2), (-2 + ox, up * .6 - 4), (-14 + ox, up - 9), (-24 + ox, up - 5), (-19 + ox, up * .7 + 1), (-26 + ox, up * .6 + 6), (-16 + ox, up * .35 + 5), (-18 + ox, 7), (-6 + ox, 6)), body if s > 0 else body * .85, s > 0, base=.6); c.poly(f((-3 + ox, -1), (-3 + ox, up * .5), (-13 + ox, up * .8 - 2), (-12 + ox, up * .4 + 4), (-7 + ox, 4)), mid, True)
    for q, l, r_ in ((14, 34, 3.4), (3, 40, 3), (-8, 32, 2.6)): c.tube(bend([(X - 6, Y + 1), (X - l * .5, Y + q * .4 - a * 3), (X - l, Y + q + a * 4)], 5), np.linspace(r_, .5, 11), body, True); c.tube(bend([(X - 6, Y + 1), (X - l * .4, Y + q * .3 - a * 2)], 4), np.linspace(r_ * .5, .5, 5), mid, True)
    c.poly(f((-10, 3), (-4, -5), (6, -6), (13, -10), (20, -9), (22, -5), (16, -1), (8, 6), (-3, 8)), mid, True, curve=True); c.poly(f((-2, 2), (6, -3), (14, -7), (18, -6), (13, -2), (5, 4)), hot, True, curve=True); c.poly(f((21, -8), (28, -4.6), (21, -4)), body[:2], base=.5); [c.tube(f((14, -9), (9 - k_ * 3, -15 - k_ * 2)), [1.4, .4], body, True) for k_ in (0, 1)]
def blue(c, i): bird(c, i, ramp('#2c3cc8', '#3f6cff', '#7cb0ff'), ramp('#7cb0ff', '#a4d0ff', '#c8e4ff'), ramp('#e0f0ff', '#ffffff'))
def manta(c, i):
    c.tex = 'flesh'
    a = math.sin(i / 6 * 2 * math.pi); X, Y = 66, 46; f = lambda *q: [(X + u, Y + v) for u, v in q]; c.tube(bend(f((-14, 1), (-30, 2 - a * 4), (-46, -2 + a * 5)), 6), np.linspace(2, .4, 13), SEA)
    c.poly(f((-14, 0), (-10, -4), (4, -7 - a * 8), (-6, -16 - a * 15), (12, -8 - a * 6), (22, -4), (24, 1), (14, 4), (0, 5)), SEA[:4] * .85, curve=True, base=.55); c.poly(f((-16, 1), (0, -5), (20, -5), (25, 0), (16, 5), (4, 9 + a * 7), (-10, 19 + a * 14), (-4, 7)), SEA, curve=True, base=.62); c.poly(f((-6, 3), (10, 2), (22, 1), (14, 5), (2, 7)), FOAM, curve=True, base=.6); [c.tube(f((23, s), (29, s * 1.8 + 1)), [1.3, .6], SEA, base=.7) for s in (-3, 3)]; [c.ball((X + u, Y + v), 1.1, 1, ramp('#8df0ff', '#e2fdff'), True) for u, v in ((-6, 0), (0, -2), (6, -3), (12, -3))]
def sapling(c, i): # 0..3 it stands and sways, 4..5 it spits
    c.tex = 'bark'
    s = math.sin(i * math.pi / 2) if i < 4 else 0; X, Y = 66, 89; q = (0, -4)[i == 4] + (5 if i == 5 else 0); [c.tube([(X, Y - 5), (X + a, Y)], [2.4, .8], BARK) for a in (-9, -3, 4, 10)]; c.tube(bend([(X, Y - 3), (X - 2, Y - 14), (X + s + q * .5, Y - 26)], 6), np.linspace(5, 3.6, 13), BARK); [c.tube(bend([(X - 1, Y - 16), (X + a * 8, Y - 18 + s), (X + a * 14, Y - 25 - s * a * 2)], 4), np.linspace(2, .7, 9), BARK) for a in (-1, 1)]; [leaf(c, (X + a * 14, Y - 25 - s * a * 2), a * 40, 7, 2.4) for a in (-1, 1)]
    h = np.array([X + 1 + s + q, Y - 32]); c.ball(h, 8, 7.4, BARK[1:], base=.6); c.ball(h + (6 + (2 if i == 5 else 0), 1.4), 3.4 if i != 5 else 4.6, 3 if i != 5 else 4.4, BARK[:2] * .6); c.cloud([(h[0] + a, h[1] + b, r_) for a, b, r_ in ((-7, -6, 5), (-1, -10, 6), (6, -7, 4.6), (-10, -1, 3.4))], LEAF, .6); [leaf(c, h + (a, -13), g, 8, 2.6) for a, g in ((-3, -34), (1, 6), (4, 44))]; c.ball(h + (-5, -10), 1.7, 1.6, PINK[2:]); c.ball(h + (4, -10), 1.5, 1.4, PINK[2:])
    if i == 4: c.ball(h + (9, 1.4), 2.6, 2.6, ramp('#d8e08c', '#f8ffc8'), True)
def serpent(c, i): # a long neck of water with a head on it, jaws working
    c.tex = 'scale'
    X, Y = 66, 46; a = math.sin(i / 6 * 2 * math.pi); o = (3, 9, 12, 9, 4, 2)[i]; D = ramp('#0c2c50', '#14507c', '#1f7a98', '#3fb0bc', '#8ce8e4'); P = [(X - 58 + n * 5.9, Y + 6 * math.sin(n * .75 + i / 6 * 2 * math.pi) * (1 - n / 14)) for n in range(12)]; c.tube(P, np.interp(range(12), [0, 3, 6, 11], [.8, 4.4, 8, 11]), D[:4], base=.5); c.tube([(p[0], p[1] - 4 * min(1, k / 4)) for k, p in enumerate(P)], np.interp(range(12), [0, 4, 11], [.4, 1.6, 2.6]), FOAM, base=.6); [c.poly([(p[0] - 4, p[1] - 8), (p[0] - 11, p[1] - 17 - a * 2), (p[0] + 3, p[1] - 9)], D[1:], base=.7) for p in P[1::2]]
    c.poly([(X + 4, Y - 11), (X + 20, Y - 14), (X + 38, Y - 8 - o * .4), (X + 52, Y - 2 - o * .6), (X + 48, Y + 2 - o * .4), (X + 24, Y + 2), (X + 6, Y + 8)], D, curve=True, base=.62); c.poly([(X + 4, Y + 2), (X + 22, Y + 4), (X + 42, Y + 5 + o), (X + 38, Y + 10 + o), (X + 20, Y + 12 + o * .5), (X + 4, Y + 11)], D[:4], curve=True, base=.56)
    [c.tube([(X + u, Y + 1 - o * .3), (X + u + 1, Y + 6 - o * .2)], [1.6, .3], FOAM) for u in (28, 36, 44)]; [c.tube([(X + u, Y + 6 + o * .7), (X + u + 1, Y + 1 + o * .7)], [1.4, .3], FOAM) for u in (26, 34)]; c.tube([(X + 20, Y - 7), (X + 29, Y - 5)], [1.7, .9], ramp('#8df0ff', '#e2fdff', '#ffffff'), True); [c.tube(bend([(X + 10, Y - 11), (X - 2, Y - 20 - q), (X - 18, Y - 22 - q + a * 3)], 4), np.linspace(3, .4, 9), D[1:]) for q in (0, 7)]


sin, cos, pi = math.sin, math.cos, math.pi
FIRE = more(ramp('#6a0e12', '#b8261a', '#ec5a1e', '#ff9628', '#ffc84a', '#ffec98', '#fffdf0')); CHARR = more(ramp('#2a0608', '#5c100e', '#981e14')); WAVE_ = more(ramp('#0a1c3c', '#123c6c', '#1f689c', '#3c9cc0', '#7cd0dc', '#c8f4f0')); FOAM_ = more(ramp('#6cb4c8', '#b0e0e8', '#e8fcfc', '#ffffff')); GUM_ = more(ramp('#30081a', '#6a1c34', '#a83c50', '#e07c84')); THORN = more(ramp('#1c1410', '#3c2a20', '#684a34', '#9c7450', '#d0a878')); GREEN = more(ramp('#1c2618', '#34461f', '#566a2a', '#84903c', '#b8b860', '#e4e0a0')); TOOTH = more(ramp('#8c8468', '#d4cca4', '#fffbe8'))
def E_(h): return np.array([rgb(h)] * 2)
def lick(c, p, a, l, w, ph, ram=FIRE, bendy=.5): # one tongue of fire: a is the way it goes
    p = np.array(p, float); d = np.array([cos(a), sin(a)]); n = np.array([-d[1], d[0]]); c.tex = 'flame'; c.tube(bend([p, p + d * l * .45 + n * sin(ph) * l * .16 * bendy, p + d * l * .8 - n * sin(ph + .8) * l * .2 * bendy, p + d * l + n * sin(ph + 1.6) * l * .16 * bendy], 5), np.interp(np.linspace(0, 1, 16), [0, .3, .7, 1], [w * .8, w, w * .5, .3]), ram, True)
def ember(c, x, y, i, n, k=9): [c.ball((x + (z * 37 % k * 2 - k) * 1.6 - i * 2.2, y + (z * 53 % k * 2 - k) * 1.5 + sin(i + z) * 2), .5 + .5 * (z % 3 == 0), .5 + .5 * (z % 3 == 0), E_(('#ffc84a', '#ff8a28', '#ffec98')[z % 3]), True) for z in range(n)]
def drops(c, pts, i): [c.ball((x + sin(i + k) * 1.4, y - 3 * abs(sin(i * .8 + k))), r_, r_ * 1.15, FOAM_, base=.66) for k, (x, y, r_) in enumerate(pts)]


def phoenix(c, i, F=None, D=None): # wings first
    F, D = FIRE if F is None else F, CHARR if D is None else D; X, Y = 64, 48; w = (-.1, .7, 1.05, .5, -.35, -.6)[i]; t = i * 1.05
    for k in range(5): lick(c, (X - 12, Y + 2), pi + .16 * (k - 2) + .1 * sin(t + k), 34 + 9 * (2 - abs(k - 2)), 3.6, t + k, F[k % 2:5], .9) # its tail, long
    for far in (1, 0):
        c.dim = .72 if far else 1; root = (X - 2 + far * 4, Y - 3)
        for lay, (R_, n, l0, r_) in enumerate(((F[:4], 8, 46, 5), (F[1:5], 7, 35, 4), (F[3:], 5, 22, 3))):
            for z in range(n): u = z / (n - 1); lick(c, (root[0] - u * 6, root[1] - (3 if w > 0 else -2) * u), -pi / 2 * w - .9 - u * 1.0 if w > 0 else -pi / 2 * w - .1 + pi * .62 + u * .7, l0 * (1 - .36 * abs(u - .3)) * (.8 + .2 * abs(w)), r_, t + z + lay, R_, .4)
    c.dim = 1; c.tex = 'flame'; c.tube(bend([(X - 15, Y + 3), (X - 2, Y + 3), (X + 10, Y - 4), (X + 19, Y - 8)], 5), [3, 5.4, 7, 8, 8.4, 8, 7.4, 6.6, 6, 5.4, 5, 4.8, 4.6, 4.6, 4.8, 5], F[1:6], True); c.tube(bend([(X - 8, Y + 5), (X + 4, Y + 4), (X + 15, Y - 5)], 5), np.linspace(1.6, 3.2, 11), F[4:], True)
    c.ball((X + 21, Y - 9), 6, 5.2, F[2:6], True); c.tex = None; c.poly([(X + 25, Y - 12), (X + 37, Y - 7), (X + 26, Y - 5)], D[1:], True); c.tube([(X + 20, Y - 10), (X + 25, Y - 9)], [1.3, .7], D[:2], True); [lick(c, (X + 18, Y - 13), -pi * (.62 + .1 * k), 15 - 2 * k, 2.4, t + k, F[2:], .8) for k in range(3)]; [c.tube(bend([(X + a, Y - 1), (X + a + 3, Y + 2), (X + a, Y + 5)], 3), [.6, .7, .8, .8, .7, .6, .5], D[1:], True) for a in (-6, 0, 6)]; ember(c, X - 26, Y + 6, i, 9, 11)
def ray(c, i): # it flies as it swims
    X, Y = 66, 48; w = (.1, .8, 1.1, .5, -.5, -.8)[i]; t = i * 1.05; D = WAVE_
    c.tex = None; c.tube(bend([(X - 16, Y + 2), (X - 36, Y + 4 + 6 * sin(t)), (X - 56, Y - 2 + 8 * sin(t + 1))], 6), np.linspace(3, .5, 13), D[1:5]); c.tex = 'flesh'; c.dim = .7; c.poly([(X + 12, Y - 2), (X + 2, Y - 6 - 30 * w), (X - 13, Y - 10 - 34 * w), (X - 9, Y - 4 - 10 * w), (X - 18, Y + 1)], D[:5], base=.5); c.dim = 1
    c.tex = 'scale'; c.poly([(X + 27, Y), (X + 16, Y - 8), (X - 4, Y - 9), (X - 20, Y - 1), (X - 8, Y + 7), (X + 14, Y + 8)], D[:5], curve=True, base=.56); c.tex = 'flesh'; c.poly([(X + 18, Y + 2), (X + 6, Y + 5 + 30 * w * .8), (X - 12, Y + 8 + 40 * w * .8), (X - 9, Y + 5 + 14 * w), (X - 18, Y + 2), (X, Y - 3)], D[1:], base=.6)
    c.tube(bend([(X - 8, Y + 6), (X + 6, Y + 8), (X + 22, Y + 4)], 5), np.linspace(1.6, 3, 11), FOAM_, base=.5); c.tex = None; [c.tube([(X + 23, Y + s * 3), (X + 33, Y + s * 5 + 2), (X + 36, Y + s * 3 + 5)], [2, 1.6, .5], D[2:]) for s in (-1, 1)]; [c.ball((X + 12 - k * 7, Y - 4 + k % 2 * 3), 1.6, 1.4, FOAM_, base=.7) for k in range(5)]; [c.tube(bend([(X + 10 - k * 4, Y + 4), (X + 8 - k * 4, Y + 7), (X + 9 - k * 4, Y + 9)], 3), [.6] * 7, D[:2]) for k in range(3)]; c.ball((X + 21, Y - 3), 1.3, 1.1, ramp('#06101c', '#0a1828')); drops(c, [(X - 20 - z * 7, Y + 8 * sin(z * 2.2), .9 + z % 2 * .5) for z in range(6)], i)


def blow(c, i): # a fist made of fire, thrown
    X, Y = 78, 46; t = i / 6 * 2 * pi
    for n in range(11): y = -17 + n * 3.4; lick(c, (X - 3, Y + y * .86), pi + .1 * sin(t + n) - y * .008, 34 + 24 * abs(sin(n * 1.9 + .6)) + 5 * sin(t + n), 5.4, t + n, FIRE[:5])
    for n in range(7): y = -11 + n * 3.8; lick(c, (X + 1, Y + y), pi + .08 * sin(t + n * 1.4), 24 + 14 * abs(sin(n * 2.3)), 4, t + n * 1.3, FIRE[2:])
    c.tex = 'flame'; c.poly([(X - 9, Y - 16), (X + 6, Y - 20), (X + 20, Y - 17), (X + 27, Y - 8), (X + 27, Y + 9), (X + 20, Y + 17), (X + 2, Y + 19), (X - 9, Y + 14)], FIRE[1:5], True, curve=True)
    for n in range(4): # knuckles, plated like her own
        y = Y - 13 + n * 8.4; c.tex = None; c.ball((X + 17, y), 9, 4.9, CHARR[1:].repeat(1, 0), True); c.tex = 'flame'; c.ball((X + 17.6, y - .3), 8, 3.9, FIRE[2:6], True); c.ball((X + 23, y), 4.6, 3.9, FIRE[3:], True); c.tex = None; c.tube([(X + 13, y - 2.6), (X + 13, y + 2.6)], [.6, .6], CHARR[1:], True); c.tube([(X + 19.4, y - 3), (X + 20, y + 3)], [.6, .6], CHARR[1:], True)
    c.tex = None; c.tube([(X + 1, Y + 13), (X + 10, Y + 11), (X + 19, Y + 6)], [6, 5.6, 4.6], CHARR[1:], True); c.tex = 'flame'; c.tube([(X + 1, Y + 12.4), (X + 10, Y + 10.4), (X + 18, Y + 5.6)], [4.8, 4.6, 3.6], FIRE[2:], True); c.tex = None; c.tube([(X + 10, Y + 7), (X + 12, Y + 13.4)], [.6, .6], CHARR[1:], True)
    for x0, w in ((-8, .8), (-4, .6)): c.tube([(X + x0, Y - 14), (X + x0 + 1.4, Y), (X + x0, Y + 13)], [w, w, w], CHARR[:2], True)
    [c.tube([(X + a, Y + b), (X + a + 3, Y + b + 2.4), (X + a + 2, Y + b + 5)], [.7, .8, .4], E_('#fffdf0'), True) for a, b in ((1, -12), (4, -4), (0, 3))]; ember(c, X - 40, Y, i, 14, 11)


def lion(c, i): # its mane is most of it
    X, Y = 66, 48; op = (5, 12, 17, 10, 2, 3)[i]; k = (.66, .86, .93, .92, .88, .78)[i]; t = i / 6 * 2 * pi; J = lambda u, v: (X + u, Y + v)
    for lay, (n, l0, w, ram, r0) in enumerate(((22, 40, 5.6, FIRE[:4], 9), (20, 31, 4.6, FIRE[1:5], 10), (15, 21, 3.6, FIRE[3:], 10))): # three depths of mane
        for z in range(n): a = 1.05 + z / (n - 1) * 4.35 + lay * .09; lick(c, (X - 3 + cos(a) * r0, Y + sin(a) * r0 * .9), a + .22 * sin(t + z) + (.3 if sin(a) < 0 else -.12), l0 * k * (.74 + .32 * abs(sin(z * 2.3 + lay))), w, t + z, ram, .7)
    c.tex = None; c.poly([J(2, 1), J(29, 0 - op * .2), J(28, 5 + op), J(8, 8 + op * .5)], CHARR[:2], True); c.tex = 'flame'; c.tube([J(8, 6 + op * .4), J(18, 6 + op * .7), J(24, 5 + op * .66)], [2.6, 2.8, 1.8], FIRE[2:5], True)
    c.poly([J(-10, 5), J(8, 7 + op * .3), J(29, 5 + op), J(31, 9 + op), J(24, 14 + op), J(8, 17 + op * .7), J(-9, 14)], FIRE[1:5], True, curve=True); [lick(c, J(6 + z * 6, 13 + op * (.5 + z * .13)), 1.75 + .2 * sin(t + z), 10 - z, 2.6, t + z, FIRE[1:5]) for z in range(4)] # beard
    c.tex = None; c.poly([J(-15, -13), J(-4, -19), J(11, -16), J(26, -10 - op * .2), J(37, -7 - op * .3), J(39, -1 - op * .3), J(30, 3 - op * .25), J(14, 5), J(-12, 9)], CHARR[1:], True, curve=True); c.tex = 'flame'; c.poly([J(-13, -12), J(-4, -17), J(10, -14.4), J(25, -8.4 - op * .2), J(35, -5.6 - op * .3), J(36, -1.6 - op * .3), J(29, 1.6 - op * .25), J(13, 3.6), J(-11, 7)], FIRE[2:6], True, curve=True)
    c.poly([J(-6, -13), J(5, -15.4), J(18, -10.4), J(29, -7 - op * .25), J(18, -6), J(4, -8)], FIRE[4:], True, curve=True); c.poly([J(19, -5 - op * .1), J(34, -4.4 - op * .3), J(35, 0 - op * .3), J(24, 2 - op * .2)], FIRE[3:6], True, curve=True)
    c.tex = None; c.tube([J(-1, -7.6), J(6, -10), J(14, -7)], [1.4, 1.9, .7], CHARR[:2], True); c.tube([J(4, -6.4), J(12, -5.4)], [1.5, .7], E_('#fffdf0'), True); c.tube([J(14, -9), J(23, -5 - op * .15), J(20, 1)], [.6, .8, .5], CHARR[1:], True); c.poly([J(32, -8 - op * .3), J(39, -7 - op * .3), J(38, -3 - op * .3), J(34, -3.4 - op * .3)], CHARR[:2], True); [c.ball(J(x, y - op * .22), .7, .7, CHARR[:2], True) for x, y in ((25, -2), (28, -.6), (29, -3))]
    for x, l, v in ((13, 4, 0), (18, 4.6, 0), (23, 5, 0), (29, 10, 1)): c.tube([J(x, 1.6 - op * .22), J(x + (1 if v else .2), 1.6 - op * .22 + l)], [2 if v else 1.4, .3], TOOTH, True)
    for x, l, v in ((14, 3.6, 0), (19, 4, 0), (26, 9, 1)): c.tube([J(x, 7.6 + op * (.34 + x * .024)), J(x + (1 if v else 0), 7.6 + op * (.34 + x * .024) - l)], [1.9 if v else 1.3, .3], TOOTH, True)
    for u, v in ((-10, -15), (1, -18)): c.tube([J(u, v), J(u - 3, v - 9)], [4.4, .6], CHARR[1:], True); c.tube([J(u, v), J(u - 2.4, v - 7)], [2.6, .4], FIRE[3:6], True)
    [c.tube(bend([J(27, -1 - op * .28), J(16, 2 + z * 3), J(5, 1 + z * 5 + sin(t + z))], 4), np.linspace(.7, .4, 9), E_('#ffec98'), True) for z in range(3)]; ember(c, X - 22, Y - 16, i, 12, 12)


def wyrm(c, i): # a dragon that is only its own heat
    X, Y = 66, 48; o = (3, 9, 13, 10, 5, 2)[i]; t = i / 6 * 2 * pi; P = [(X - 58 + n * 4.3, Y + 8 * sin(n * .58 + t) * (1 - n / 19)) for n in range(16)]; W_ = np.interp(range(16), [0, 3, 7, 15], [.8, 4.4, 8.6, 13])
    for n in range(1, 16): lick(c, (P[n][0], P[n][1] - W_[n] * .6), -pi * .72 + .16 * sin(t + n), 17 + 9 * abs(sin(n * 1.7)), 4.4, t + n, FIRE[:5]); lick(c, (P[n][0], P[n][1] + W_[n] * .6), pi * .8 + .1 * sin(t + n), 9 + 4 * abs(sin(n * 2.1)), 2.6, t + n, FIRE[1:4])
    c.tex = None; c.tube(P, W_ + 1, CHARR[1:], True); c.tex = 'flame'; c.tube(P, W_, FIRE[1:5], True); c.tube([(p[0], p[1] + r_ * .5) for p, r_ in zip(P, W_)], W_ * .42, FIRE[4:], True); c.tex = None
    for n in range(15): # scales, and the plates of its belly
        x, y = P[n]; r_ = W_[n]; [c.tube(bend([(x + 1, y - r_ * q - 2.4), (x - 2.4, y - r_ * q), (x + 1, y - r_ * q + 2.4)], 3), [.55] * 7, CHARR[1:], True) for q in ((.62, .1, -.3) if n % 2 else (.36, -.1))]; c.tube([(x, y + r_ * .24), (x + 1.4, y + r_ * .9)], [.6, .6], E_('#ec5a1e'), True)
    J = lambda u, v: (X + u, Y + v); c.poly([J(4, 0), J(42, -2 - o * .3), J(42, 5 + o), J(12, 9 + o * .4)], CHARR[:2], True); c.tex = 'flame'; c.poly([J(16, 3), J(44, 0 - o * .2), J(40, 5 + o * .8), J(20, 7 + o * .4)], FIRE[3:], True, curve=True); [lick(c, J(40, 2 + o * .3), .1 + .5 * (z - 1) + .1 * sin(t + z), 13 + 8 * (z == 1), 3.4, t + z, FIRE[3:]) for z in range(3)] if o > 7 else None
    c.poly([J(0, 5), J(22, 6 + o * .1), J(44, 4 + o), J(46, 7 + o), J(38, 12 + o), J(18, 15 + o * .5), J(0, 14)], FIRE[1:5], True, curve=True); c.tex = None; c.poly([J(-2, -13), J(16, -18), J(35, -12 - o * .4), J(53, -8 - o * .6), J(55, -2 - o * .5), J(46, 2 - o * .4), J(20, 3), J(0, 9)], CHARR[1:], True, curve=True); c.tex = 'flame'; c.poly([J(0, -11.6), J(16, -16), J(34, -10.4 - o * .4), J(51, -6.6 - o * .6), J(52, -2.6 - o * .5), J(44, .4 - o * .4), J(20, 1.6), J(1, 7)], FIRE[2:6], True, curve=True); c.poly([J(10, -13), J(20, -13.4), J(38, -7.6 - o * .42), J(49, -5.6 - o * .58), J(36, -4.4 - o * .4), J(18, -7)], FIRE[4:], True, curve=True)
    c.tex = None; c.tube([J(12, -10), J(21, -12), J(30, -7.6 - o * .1)], [1.6, 2.2, .7], CHARR[:2], True); c.tube([J(18, -7.4), J(27, -6)], [1.7, .7], E_('#fffdf0'), True); c.ball(J(50, -6 - o * .58), 1.2, 1, CHARR[:2], True); [c.tube([J(a, 2 - o * .4 * a / 50), J(a - 1, -4 - o * .4 * a / 50)], [.6, .5], CHARR[1:], True) for a in (30, 35, 40)]
    for q, l in ((0, 27), (6, 21)): h = bend([J(8 - q, -14), J(-4 - q, -23 - q * .5), J(-6 - l * .6, -26 - q), J(-10 - l, -21 - q * 1.4)], 5); c.tube(h, np.linspace(4, .5, 16), CHARR[1:], True); c.tube(h, np.linspace(2.8, .3, 16), FIRE[4:], True); [c.tube([(h[z][0] - 1, h[z][1] - 2.4), (h[z][0] + 1, h[z][1] + 2.4)], [.5, .5], CHARR[1:], True) for z in (2, 4, 6, 8)]
    for a, l in ((22, 4), (28, 5), (34, 6), (40, 7), (47, 9)): c.tube([J(a, 1.6 - o * .4 * a / 48), J(a + .8, 1.6 - o * .4 * a / 48 + l)], [1.6, .3], TOOTH, True)
    for a, l in ((24, 4), (31, 5), (39, 8)): c.tube([J(a, 5.4 + o * a / 46), J(a + .6, 5.4 + o * a / 46 - l)], [1.5, .3], TOOTH, True)
    [c.tube(bend([J(46, 1 - o * .4), J(40 - z * 4, 13 + z * 4), J(24 - z * 6, 17 + z * 6 + 2 * sin(t + z))], 5), np.linspace(1.1, .3, 11), FIRE[3:6], True) for z in range(2)]; ember(c, X - 30, Y - 14, i, 14, 13)


def shark(c, i): # out of the ground, over, and shut
    x, y, a, op = ((44, 80, -58, 10), (54, 58, -44, 26), (68, 42, -18, 32), (78, 44, 8, 3), (86, 60, 34, 3), (92, 82, 58, 3))[i]; ca, sa = cos(math.radians(a)), sin(math.radians(a)); q = lambda u, v: np.array([x + u * ca + v * sa, y + u * sa - v * ca]); D = WAVE_[:5]
    c.tex = 'flesh'; c.poly([q(-42, 1), q(-52, 10), q(-62, 21), q(-55, 6), q(-53, 0), q(-60, -14), q(-50, -7)], D, base=.56); [c.tube([q(-46, z * .2), q(-46 - abs(z) * .8, z)], [1, .4], D[2:], base=.7) for z in (15, 9, -9)]; c.poly([q(-8, 11), q(-14, 22), q(-19, 35), q(-6, 28), q(11, 12)], D, base=.6); [c.tube([q(-6 + z * 4, 13), q(-14 + z * 2, 27 - z * 4)], [.8, .4], D[2:], base=.7) for z in range(3)]; c.poly([q(0, -8), q(-10, -18), q(-20, -29), q(-4, -21), q(12, -9)], D, base=.44); c.poly([q(-30, 5), q(-36, 12), q(-26, 7)], D)
    c.tex = 'scale'; c.tube(bend([q(-46, 0), q(-22, 1), q(6, 1), q(26, 2)], 7), np.interp(np.linspace(0, 1, 22), [0, .4, .8, 1], [3, 11, 15.6, 14]), D, base=.52); c.tex = 'flesh'; c.tube(bend([q(-32, -5), q(0, -10), q(24, -8)], 7), np.linspace(1.5, 6.6, 15), FOAM_, base=.5)
    c.tex = None; [c.poly([q(-34 + k * 9, 10 - abs(k - 2)), q(-30 + k * 9, 9 - abs(k - 2)), q(-33 + k * 9, 0), q(-36 + k * 9, 1)], D[:3], base=.4) for k in range(5)]; [c.tube([q(z, w), q(z + 7, w + 1)], [.8, .4], WAVE_[4:], base=.8) for z, w in ((-26, 7), (-8, 11), (4, 8), (-16, 4))]
    o = math.radians(op); up = lambda u, v: q(18 + u * cos(o * .5) - v * sin(o * .5), 2 + u * sin(o * .5) + v * cos(o * .5)); dn = lambda u, v: q(16 + u * cos(o) + v * sin(o), -2 - u * sin(o) + v * cos(o)); c.tex = 'flesh'; c.poly([q(10, 5), up(26, 2), dn(23, -1), q(10, -6)], GUM_, base=.4); c.tex = 'scale'; c.poly([up(-8, 13), up(4, 15), up(18, 12), up(34, 5), up(30, 0), up(4, 0), up(-8, 0)], D, curve=True, base=.6); c.tex = 'flesh'; c.poly([dn(-4, 0), dn(25, 0), dn(21, -7), dn(6, -11), dn(-3, -9)], FOAM_, curve=True, base=.46); c.tex = None; c.tube([up(3, .8), up(29, 1.4)], [1.4, 1], GUM_[1:], base=.6); c.tube([dn(2, -.4), dn(23, -.4)], [1.3, .9], GUM_[1:], base=.6)
    [c.tube([up(u, 1), up(u + 1 - k % 2, -4.4 - 2 * (k % 3 == 1))], [1.5, .25], TOOTH, base=.66) for k, u in enumerate((5, 9, 13, 17, 21, 25, 28))]; [c.tube([dn(u, -1), dn(u + 1, 3.6 + 2 * (k % 2))], [1.4, .25], TOOTH, base=.66) for k, u in enumerate((6, 10, 14, 18, 22))]; c.ball(up(10, 8.6), 2.7, 2.1, E_('#06101c')); c.ball(up(10.6, 8.6), 1.3, .9, ramp('#8df0ff', '#e2fdff'), True); c.tube([up(6, 11), up(14, 9.6)], [1.1, .6], D[:2]); [c.ball(up(26 + z, 5.4 - z * .4), .6, .6, D[:2]) for z in (0, 3)]
    for k in range(4): c.tube(bend([q(3 - k * 4.4, 6), q(1 - k * 4.4, 0), q(3 - k * 4.4, -6)], 3), [.6, .8, 1, 1.1, 1, .8, .6], D[:2])
    X0 = 47 if i < 3 else 85
    if i in (0, 1, 4, 5): c.tex = 'water'; [c.tube(bend([(X0 + b, 92), (X0 + b * 1.4, 74 + 5 * sin(i + b)), (X0 + b * 1.9, 78 + 3 * sin(b)), (X0 + b * 2.2, 90)], 5), np.interp(np.linspace(0, 1, 16), [0, .4, 1], [4.4, 3, .5]), FOAM_ if k % 2 else WAVE_[2:], base=.58) for k, b in enumerate((-17, -11, -6, 6, 11, 17))]; c.tex = None; [c.ball((X0 - 24 + z * 5.4, 90), 3.4 + sin(z * 2 + i), 2.6, FOAM_, base=.6) for z in range(10)]
    c.tex = None; drops(c, [((X0 if i in (0, 1, 4, 5) else x - 20) + (z * 29 % 60 - 30), 84 - z * 17 % 46, .8 + z % 3 * .5) for z in range(15)], i)


def tentacle(c, i): # it comes up, and round, and down
    X, Y = 60, 90; T = [((-4, 14), (-6, 24), (0, 32)), ((-12, 32), (-14, 58), (10, 74)), ((-14, 36), (-8, 70), (32, 78)), ((-8, 34), (14, 62), (48, 46)), ((-4, 28), (20, 44), (58, 14)), ((-2, 16), (12, 24), (34, 6))][i]; P = [np.array(p) for p in bend([(X, Y + 3)] + [(X + a, Y - b) for a, b in T], 9)]; n = len(P); R_ = np.linspace(13, 1.6, n); D = WAVE_[:5]; N = [(lambda d: np.array([-d[1], d[0]]) / (np.hypot(*d) or 1))(P[min(n - 1, k + 1)] - P[max(0, k - 1)]) for k in range(n)]
    c.tex = 'scale'; c.tube(P, R_, D, base=.5); c.tex = 'flesh'; c.tube([p + m * r_ * .52 for p, r_, m in zip(P[:-1], R_[:-1], N[:-1])], R_[:-1] * .5, more(ramp('#3c5c7c', '#6c98a8', '#a8d0cc', '#e4f8ec')), base=.54)
    for k in range(2, n - 2, 2): m = P[k] + N[k] * R_[k] * .62; r_ = max(.9, R_[k] * .34); c.tex = None; c.ball(m, r_ * 1.15, r_, FOAM_, base=.6); c.ball(m + (.2, .3), r_ * .55, r_ * .5, GUM_[:3], base=.5)
    for k in range(3, n - 4, 3): m = P[k] - N[k] * R_[k] * .92; d = -N[k]; c.tex = None; c.poly([m + (N[k][1] * 2.4, -N[k][0] * 2.4), m + d * R_[k] * .7, m - (N[k][1] * 2.4, -N[k][0] * 2.4)], WAVE_[2:], base=.66) # spines on its back
    [c.ball(P[k] - N[k] * R_[k] * .3, 1 + R_[k] * .06, .9 + R_[k] * .05, WAVE_[3:], base=.7) for k in range(1, n - 5, 2)]; c.tex = 'water'
    for b in (-22, -14, 13, 21): c.tube(bend([(X + b * .7, Y + 2), (X + b, Y - 13 - 4 * sin(i + b)), (X + b * 1.7, Y - 12), (X + b * 2, Y + 1)], 5), np.interp(np.linspace(0, 1, 16), [0, .4, 1], [4, 2.8, .5]), FOAM_ if b in (-14, 21) else WAVE_[2:], base=.58)
    c.tex = None; [c.ball((X - 32 + z * 7, Y), 3.8 + sin(z * 2 + i), 2.8, FOAM_, base=.6) for z in range(10)]; drops(c, [(X - 34 + z * 31 % 74, Y - 12 - z * 19 % 44, .8 + z % 3 * .45) for z in range(12)], i)


def breaker(c, i): # one great wave with its crest coming over
    X, Y = 66, 91; t = i / 6 * 2 * pi; w = sin(t) * 2; f = lambda u, v: (X + u * .93, Y - v * .94); c.tex = 'water'; body_ = [f(-65, 0), f(-52, 12), f(-32, 31 + w), (f(-9, 57 + w)), f(13, 71 + w), f(33, 71), f(47, 60), f(51, 48), f(42, 53), f(30, 52), f(23, 38), (f(28, 18)), f(42, 0)]; c.poly(body_, WAVE_[:5], curve=True, base=.46, axis=(f(-60, 0), f(30, 70)), round_=12)
    for z in range(8): # it draws itself up in long strands, each its own colour
        u = z / 7; q = bend([f(-56 + z * 13, 2), f(-40 + z * 11.4, 20 + z * 1.6 + w * .5), f(-16 + z * 6.8, 46 + z * 1.2 + w), f(12 + z * 2.6, 64 - z * 2.6)], 7); c.tube(q, np.interp(np.linspace(0, 1, 22), [0, .3, 1], [.8, 3.4 - u * .8, 1.1]), WAVE_[1 + z % 2:5 + z % 2], base=.5 + .16 * (z % 3 - 1))
    c.poly([f(24, 50), f(20, 36), f(25, 18), f(38, 2), f(48, 0), f(36, 20), f(33, 36), f(36, 50)], WAVE_[:3], curve=True, base=.4); [c.tube(bend([f(27 + z * 3, 4), f(24 + z * 2, 22), f(27 + z * 2.4, 44)], 5), np.linspace(.7, 1.3, 11), WAVE_[2:5], base=.62) for z in range(3)] # the hollow of it
    c.tex = 'moss'; cr = bend([f(-36, 27 + w), f(-12, 56 + w), f(12, 75 + w), f(34, 74), f(50, 58), f(52, 43), f(45, 36 - w)], 6); c.cloud([(*(np.array(p) + (sin(k * 2.1 + t) * 1.4, cos(k * 1.7 + t) * 1.2)), 2.4 + 4.6 * sin(min(1, k / 24) * pi * .72)) for k, p in enumerate(cr)], FOAM_, .66); c.tex = None
    for k in range(6, len(cr) - 1, 3): p = np.array(cr[k]); c.tube(bend([p, p + (5, 5 + k * .12), p + (4, 13 + k * .2 + 2 * sin(t + k))], 4), np.linspace(1.9, .4, 9), FOAM_, base=.66) # fingers of foam
    [c.tube(bend([f(-46 + z * 14, 8 + z * 4), f(-38 + z * 13, 15 + z * 6 + w), f(-30 + z * 12, 26 + z * 6 + w)], 4), np.linspace(.5, 1.2, 9), FOAM_, base=.7) for z in range(5)]
    c.cloud([(X - 55 + z * 7.9, Y - 1, 4.2 + 1.6 * sin(z * 2.3 + t)) for z in range(14)], FOAM_, .56); drops(c, [(X + a * .93, Y - b * .92, r_) for a, b, r_ in ((57, 40, 1.7), (52, 28, 1.3), (60, 52, 1.1), (48, 82, 1.5), (30, 86, 1.8), (10, 88, 1.2), (-6, 78, 1.4), (58, 24, 1), (-24, 60, 1.2), (61, 34, .8), (40, 88, .9), (56, 64, 1.2), (-42, 40, 1))], i)


def hedge(c, i): # thorns, all the way across
    X, Y = 66, 91; k = (.35, .75, 1, 1, 1, 1)[i]; sw = sin(i / 6 * 2 * pi) if i > 1 else 0; V = [(-20, 12, 58, 0), (18, -14, 66, 1), (-9, -15, 78, 0), (8, 14, 74, 1), (-26, 7, 40, 1), (26, -6, 46, 0), (0, 9, 66, 0), (-14, 16, 70, 1), (13, -9, 54, 0)]
    for n, (a, b, h, g) in enumerate(V):
        c.dim = .7 if n < 3 else 1; q = bend([(X + a, Y + 2), (X + a + b, Y - h * .3 * k), (X + a - b * .8 + sw, Y - h * .66 * k), (X + a + b * .5 + sw * 2, Y - h * k)], 7); c.tex = 'bark'; c.tube(q, np.linspace(5.4, 1.1, 22), GREEN[:4] if g else THORN[:4], base=.54); c.tex = None
        for z in range(2, 21, 3): p = np.array(q[z]); s_ = 1 if (z // 2 + n) % 2 else -1; l = (12.5 - z * .22) * k; c.tube([p, p + (s_ * l * .7, -l * .1), p + (s_ * l, -l * .62)], [1.9, 1.2, .25], TOOTH if (z + n) % 4 == 0 else THORN[2:], base=.62)
        c.tex = 'leaf'; [leaf(c, q[z], (62 if (z + n) % 2 else -62) + sw * 5, 11 * k, 3.4, GREEN[1:]) for z in ((8 + n * 3 % 9),)]; c.dim = 1
    for a, v, r_ in ((-16, 47, 4.4), (13, 57, 4), (3, 28, 3.6), (-4, 70, 3.4), (22, 38, 3)): # and roses, of course
        p = np.array([X + a + sw, Y - v * k]); c.tex = None; [c.ball(p + np.array([cos(z), sin(z)]) * r_ * .62 * k, r_ * .62 * k, r_ * .56 * k, more(PINK), base=.5 + .1 * cos(z)) for z in np.arange(5) * 1.2566]; c.ball(p, r_ * .56 * k, r_ * .5 * k, more(PINK)[1:], base=.72); c.tube([p + (-r_ * .3 * k, 0), p + (0, r_ * .3 * k), p + (r_ * .3 * k, -.2)], [.5, .6, .5], PINK[:2])
    c.tex = 'moss'; c.cloud([(X - 32 + z * 7, Y - 1, 3.6 + sin(z * 2)) for z in range(10)], GREEN[1:], .5); c.tex = None


if __name__ == '__main__':
    R = (jaw, fist, phoenix, lambda c, i: phoenix(c, i, FIRE[:, ::-1], CHARR[:, ::-1]), ray, sapling, serpent, blow, lion, wyrm, shark, tentacle, breaker, hedge, lambda c, i: phoenix(c, i, more(ramp('#4c4064', '#786c8c', '#a89cac', '#d8c8c0', '#f0e2d0', '#fff6e4', '#ffffff')), more(ramp('#2c2440', '#4a3e60', '#706488')))); A = Image.new('RGBA', (W * 6, H * len(R))); B = A.copy()
    for j, fn in enumerate(R):
        for i in range(6): c = Canvas(W, H); fn(c, i); c.finish(); A.paste(c.image(), (i * W, j * H)); B.paste(c.glow_image(), (i * W, j * H))
    for im, n in ((A, 'calls_blue'), (B, 'calls_blue_glow')): q = np.asarray(im).copy(); q[..., :3] = q[..., [2, 1, 0]]; q[:H * 7] = 0; q[H * 10:] = 0; Image.fromarray(q).save(f'{OUT}/{n}.png', optimize=True)  # fire burning blue is the same fire
    A.save(f'{OUT}/calls.png', optimize=True); B.save(f'{OUT}/calls_glow.png', optimize=True); print(A.size)
