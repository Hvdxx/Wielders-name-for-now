"""
What is thrown: assets/sprites/shots.png, a row for each element and four frames, flying to the right.
A thing should say what it is made of before it lands. Usage: python tools/build_shots.py
"""
import math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from pixels import ramp
from fine import Fine as Canvas, more
from build_calls import FIRE, WAVE_, FOAM_, GREEN, CHARR, lick, ember
from build_type import FOAM, GOLD, HOT, LEAF, RED, SEA, bend, edge, flat
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sprites'); W, H = 48, 28
def fire(c, i, F=FIRE, D=CHARR):
    X, Y = 34, 14; t = i / 4 * 2 * math.pi; [lick(c, (X - 1, Y + y), math.pi + .12 * math.sin(t + n) - y * .02, l + 3 * math.sin(t + n), r, t + n, F[:5]) for n, (y, l, r) in enumerate(((-6, 16, 2.8), (-3, 24, 3.4), (1, 31, 3.8), (4, 22, 3.2), (6.4, 14, 2.6)))]; [lick(c, (X, Y + y), math.pi + .1 * math.sin(t + n), l, 2.4, t + n * 2, F[3:]) for n, (y, l) in enumerate(((-2.4, 17), (2, 20)))]; c.tex = None; c.ball((X, Y), 9, 8, D[1:], True); c.tex = 'flame'; c.ball((X, Y), 8, 7, F[1:], True); c.ball((X + 1.6, Y - .4), 5.4, 4.6, F[3:], True); c.tex = None; [c.tube(q, [.6, .7, .4], D[1:], True) for q in ([(X - 5, Y - 4), (X - 1, Y - 5.6), (X + 3, Y - 4.6)], [(X - 5, Y + 3), (X - 1, Y + 5), (X + 4, Y + 4)])]; ember(c, X - 20, Y, i, 6, 6)
def water(c, i, D=WAVE_, F=FOAM_): # a spearhead with its own spray
    X, Y = 26, 14; t = i / 4 * 2 * math.pi; w = math.sin(t); c.tex = 'water'; [c.tube(bend([(X + 4, Y + s * 3), (X - 7, Y + s * (6 + w)), (X - 19, Y + s * (3 + 2 * math.sin(t + s)))], 5), np.linspace(3, .4, 11), D[1:5], base=.56) for s in (-1, 1)]; c.tube(bend([(X + 6, Y), (X - 8, Y + w), (X - 23, Y - w)], 5), np.linspace(4, .4, 11), D[2:], base=.6); c.tex = None; c.poly([(X + 19, Y), (X + 10, Y - 5), (X + 3, Y - 8.4), (X + 5, Y - 2), (X + 2, Y), (X + 5, Y + 2), (X + 3, Y + 8.4), (X + 10, Y + 5)], D[1:5], base=.6); c.tube([(X + 18, Y - .3), (X + 10, Y - 2.6), (X + 4, Y - 6.4)], [.8, 1.2, .5], F, base=.8); c.tube([(X + 16, Y + .6), (X + 6, Y + .8), (X - 4, Y + 1)], [.7, .9, .4], D[:2]); [c.ball((X - u - i * 1.6, Y + v), r_, r_, F, base=.7) for u, v, r_ in ((12, -7, 1.3), (18, 6, 1.1), (6, 8, 1), (20, -5, .8), (2, -9.4, .9))]
def grass(c, i, L=GREEN): # a leaf with an edge on it, turning as it goes
    X, Y = 25, 14; k = (1, .64, .3, .64)[i]; up = i != 3; E = [(X + 20, Y)]; m = 7
    for s in (-1, 1): # both edges cut like a saw
        q = [(X + 20 - z * 5.4, Y + s * k * (1.2 + 9 * math.sin(math.pi * (z + .3) / (m + .6)) ** .8)) for z in range(m)]; z_ = []
        for z, p in enumerate(q[:-1]): z_ += [(p[0] - .8, p[1] + s * 1.6 * k), (p[0] - 4, p[1] + s * -.4 * k)]
        E += z_ if s < 0 else []; F = z_
    E += [(X - 17, Y)] + F[::-1]; c.tex = None; c.poly(E, L[:4] if up else L[:3], base=.5); c.tex = 'leaf'; c.poly([(X + 19, Y), (X + 9, Y - 7 * k), (X - 3, Y - 7.6 * k), (X - 13, Y - 3 * k), (X - 17, Y)], L[2:] if up else L[:4], base=.62, axis=((X - 17, Y), (X + 19, Y))); c.poly([(X + 19, Y), (X + 9, Y + 6 * k), (X - 3, Y + 6.8 * k), (X - 13, Y + 3 * k), (X - 17, Y)], L[1:5] if up else L[:3], base=.46, axis=((X - 17, Y), (X + 19, Y))); c.tex = None; c.tube([(X - 23, Y + 1), (X - 14, Y), (X + 17, Y)], [1.1, 1, .4], L[-2:]); [c.tube([(X + u, Y), (X + u + 5, Y + s * 6 * k)], [.6, .4], L[:2] if s > 0 else L[-3:-1]) for u in (-10, -4, 2, 8) for s in (-1, 1)]
def wind(c, i): X, Y = 24, 13; F = ramp('#c8c0b0', '#f0e8d4', '#ffffff'); [c.tube(bend([(X + 16 - n * 3, Y + s * 1.5), (X + 2 - n * 3, Y + s * (8 - n * 2) + math.sin(i + n)), (X - 18 - n * 2, Y + s * (3 + n * 2))], 5), np.linspace(2.8, .4, 11), F, True) for n in (0, 1) for s in (-1, 1)]; c.poly([(X + 20, Y), (X + 9, Y - 3.4), (X + 4, Y), (X + 9, Y + 3.4)], F, True)
R = dict(fire=fire, water=water, grass=grass, azure=lambda c, i: fire(c, i, FIRE[:, ::-1], CHARR[:, ::-1]), abyss=lambda c, i: water(c, i, more(ramp('#04101e', '#0a2c44', '#125c74', '#249ca4', '#6ce4e0', '#c4fffa')), more(ramp('#58c8cc', '#a4f8f4', '#ffffff'))), elder=lambda c, i: grass(c, i, more(ramp('#4a1c30', '#883c58', '#c86c8c', '#f0a4b8', '#fcd4dc', '#fff6f4'))), wind=wind)
if __name__ == '__main__':
    A = Image.new('RGBA', (W * 4, H * len(R)))
    for j, fn in enumerate(R.values()):
        for i in range(4): c = Canvas(W, H); fn(c, i); A.paste(edge(flat(c), (10, 8, 16)), (i * W, j * H))
    A.save(f'{OUT}/shots.png', optimize=True); print(A.size)
