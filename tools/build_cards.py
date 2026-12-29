#!/usr/bin/env python3
"""What a choice is written on: for each element a thing of its own, not a sheet of paper. assets/type/cards.png, one row for each element, 200 x 240 each: the
card, and beside it what of it shines. The middle (from 24, 30, 152 x 186) is kept dark and plain, for the words. In the third column, small things for the screens:
drops and a splash for the rain, leaves, petals.  Usage: python tools/build_cards.py"""
import math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from pixels import ramp
from fine import Fine, more
from bolts import zig
from build_calls import bend
from build_icons import ELEM
from build_doors import STONE, METAL
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'type'); sin, cos, pi = math.sin, math.cos, math.pi; W, H = 200, 240
def ragged(r, x0, y0, x1, y1, amp, step=9): # a rectangle that has been through something
    P = [(x, y0 + r.uniform(-amp, amp)) for x in np.arange(x0, x1, step)] + [(x1 + r.uniform(-amp, amp), y) for y in np.arange(y0, y1, step)] + [(x, y1 + r.uniform(-amp, amp)) for x in np.arange(x1, x0, -step)] + [(x0 + r.uniform(-amp, amp), y) for y in np.arange(y1, y0, -step)]; return P
def flat(c, P, e, k=.34): c.poly(P, np.vstack([ELEM[e][0][0] * k * .8, ELEM[e][0][0] * k, ELEM[e][0][0] * (k + .16)]), base=.5, tilt=(-.1, -.5))
def fire(c, R, L, S, r): # iron, with the coals still in it
    c.poly(ragged(r, 14, 22, 186, 226, 2.2), S[:4], base=.52); c.poly(ragged(r, 20, 28, 180, 220, 2.6, 7), R[1:4], base=.56); c.poly(ragged(r, 22, 30, 178, 218, 2.4, 7), L, True); flat(c, ragged(r, 24.5, 32.5, 175.5, 215.5, 2.2, 7), 'fire')
    for x, y in ((14, 22), (186, 22), (14, 226), (186, 226)): sx, sy = (1 if x < 100 else -1), (1 if y < 100 else -1); c.poly([(x - 5 * sx, y - 5 * sy), (x + 26 * sx, y - 4 * sy), (x + 20 * sx, y + 6 * sy), (x + 7 * sx, y + 7 * sy), (x + 6 * sx, y + 20 * sy), (x - 4 * sx, y + 26 * sy)], METAL[:4], base=.55); c.ball((x + 2 * sx, y + 2 * sy), 2.6, 2.6, METAL[2:])
    for x, h, w in ((100, 26, 9), (78, 17, 6), (122, 17, 6), (62, 10, 4), (138, 10, 4)): c.poly([(x, 24 - h), (x + w * .5, 24 - h * .5), (x + w, 22), (x + w * .5, 28), (x - w * .5, 28), (x - w, 21), (x - w * .3, 24 - h * .45)], R[2:], base=.62); c.poly([(x, 24 - h * .6), (x + w * .45, 24 - h * .1), (x, 27), (x - w * .45, 24 - h * .1)], L, True)
    for i in range(7): x = r.choice([18, 182]); y = r.uniform(50, 200); c.tube([(x, y), (x + r.uniform(-3, 3), y + 6), (x + r.uniform(-2, 2), y + 12)], [.3, .9, .3], L, True)
def water(c, R, L, S, r): # a tide pool stood on its edge
    c.poly([(16, 40), (26, 28), (174, 28), (184, 40), (184, 212), (172, 226), (28, 226), (16, 212)], S[:4], base=.52); [c.ball((x, y), 8 + r.uniform(-1, 2), 6.5 + r.uniform(-1, 1), S, base=.56) for x in (17, 183) for y in range(44, 220, 13)]; [c.ball((x, 226), 9 + r.uniform(-1, 2), 6, S, base=.54) for x in range(26, 180, 15)]; flat(c, [(25, 38), (175, 38), (175, 208), (168, 217), (32, 217), (25, 208)], 'water', .42)
    P = [(x, 27 + 5 * sin(x * .105)) for x in range(10, 192, 6)]; c.poly(P + [(190, 38), (176, 36 + 3)] + [(x, 38 + 3 * sin(x * .105 + .6)) for x in range(174, 24, -6)] + [(10, 38)], R[2:], base=.6); c.tube([(x, y - 1) for x, y in P], [1.2] * len(P), L, True)
    for s, x in ((1, 24), (-1, 176)): c.poly([(x - 14 * s, 34), (x - 16 * s, 18), (x - 6 * s, 7), (x + 8 * s, 8), (x + 13 * s, 17), (x + 6 * s, 22), (x + 5 * s, 15), (x - 2 * s, 15), (x - 5 * s, 24), (x + 2 * s, 34)], R[1:], curve=True, base=.6); c.tube(bend([(x - 13 * s, 26), (x - 10 * s, 13), (x + 3 * s, 9), (x + 10 * s, 15)], 4), [.4, 1.2, .5], L, True)
    pink = more(ramp('#5c2448', '#94406c', '#cc6a8c', '#f0a4a8'))
    for s, x in ((1, 16), (-1, 184)): [c.tube(bend([(x + o * s, 228), (x + (o - 2) * s, 228 - h * .5), (x + (o + 2) * s, 228 - h)], 4), [2.2, 1.5, 1.9], pink if o % 2 else R[1:4]) for o, h in ((-3, 24), (4, 17), (9, 11))]
def grass(c, R, L, S, r): # one enormous leaf, still on its branch
    P = [(100, 6), (132, 16), (162, 24), (180, 44), (187, 90), (186, 140), (180, 186), (164, 214), (134, 226), (100, 236), (66, 226), (36, 214), (20, 186), (14, 140), (13, 90), (20, 44), (38, 24), (68, 16)]; c.poly(P, R[1:4], curve=True, base=.54)
    for s in (-1, 1): [c.tube(bend([(100 + s * 70, y + 14), (100 + s * 80, y + 4), (100 + s * 88, y - 8)], 3), [1.0, .5], R[3:]) for y in range(56, 210, 20)]
    c.poly([(100, 24), (150, 32), (172, 50), (177, 100), (176, 150), (170, 190), (150, 210), (100, 220), (50, 210), (30, 190), (24, 150), (23, 100), (28, 50), (50, 32)], R[3:], curve=True, base=.42); flat(c, [(100, 26.5), (149, 34), (169.5, 51), (174.5, 100), (173.5, 150), (167.5, 189), (149, 207.5), (100, 217.5), (51, 207.5), (32.5, 189), (26.5, 150), (25.5, 100), (30.5, 51), (51, 34)], 'grass', .44)
    c.tube(bend([(-2, 14), (40, 6), (84, 10), (130, 4), (202, 12)], 5), [4.6, 3.8, 3.6, 3.0, 2.2], S, base=.55); c.tube(bend([(96, 9), (99, 16), (100, 25)], 3), [2.8, 2.2, 1.6], S)
    for x, y, a in ((30, 8, -.6), (52, 7, .5), (150, 6, -.3), (170, 9, .7), (120, 5, .2)): u = np.array([sin(a), -cos(a)]); m = np.array([-u[1], u[0]]); q = np.array([x, y], float); c.poly([q, q + u * 5 + m * 3, q + u * 13, q + u * 5 - m * 3], R[2:], base=.56) if y > 12 else c.poly([q, q - u * 5 + m * 3, q - u * 13, q - u * 5 - m * 3], R[2:], base=.56)
    for x, y in ((24, 26), (178, 206)): [c.ball((x + 5.4 * cos(a), y + 5.4 * sin(a)), 4, 4, ramp('#b05c74', '#e898a4', '#ffd4d4')) for a in np.arange(5) * 2 * pi / 5]; c.ball((x, y), 2.6, 2.6, ramp('#e8a838', '#ffe08a'))
def wind(c, R, L, S, r): # a charm on a cord. It has not stopped moving since it was hung there
    c.poly([(24, 26), (176, 26), (184, 36), (184, 220), (172, 230), (28, 230), (16, 220), (16, 36)], ramp('#7c9c9a', '#b4d0c8', '#e0f0e8', '#ffffff'), base=.62); c.poly([(28, 31), (172, 31), (179, 39), (179, 217), (169, 225), (31, 225), (21, 217), (21, 39)], R[1:4], base=.52); flat(c, [(30, 33.5), (170, 33.5), (176.5, 40.5), (176.5, 215.5), (168, 222.5), (32, 222.5), (23.5, 215.5), (23.5, 40.5)], 'wind', .46)
    c.tube([(10, 22), (190, 22)], [4.2, 4.2], S, base=.56); [c.ball((x, 22), 5.4, 5.4, METAL[1:], base=.58) for x in (10, 190)]; hemp = more(ramp('#5c4a30', '#94784c', '#ccb07c', '#f0dcb0')); [c.tube([(x, 20), (100, 2)], [1.1, 1.3], hemp) for x in (60, 140)]; c.ball((100, 5), 5, 5, R[2:]); c.ball((100, 5), 2, 2, L, True)
    for x in (30, 170): c.tube([(x, 24), (x, 32)], [1, 1], hemp); [c.poly([(x + o - 5, y), (x + o + 5, y + 2), (x + o + 6, y + 11), (x + o - 4, y + 9)], ramp('#a8bcb8', '#dceae4', '#ffffff'), base=.72) for o, y in ((0, 30), (3 if x < 100 else -3, 38), (0, 46))]
    for x in (52, 148): c.tube([(x, 228), (x, 232)], [1, 1], hemp); c.poly([(x - 5, 240), (x + 5, 240), (x + 3, 233), (x, 230), (x - 3, 233)], METAL[1:], base=.58)
def volt(c, R, L, S, r): # a plate out of some great machine, and not switched off
    c.poly([(30, 20), (170, 20), (188, 38), (188, 88), (182, 94), (182, 150), (188, 156), (188, 212), (170, 230), (30, 230), (12, 212), (12, 156), (18, 150), (18, 94), (12, 88), (12, 38)], S[:4], base=.54); flat(c, [(35, 29), (165, 29), (179, 43), (179, 85), (174, 91), (174, 153), (179, 159), (179, 207), (165, 221), (35, 221), (21, 207), (21, 159), (26, 153), (26, 91), (21, 85), (21, 43)], 'volt', .30)
    for x, y in ((24, 32), (176, 32), (24, 218), (176, 218)): c.ball((x, y), 4.6, 4.6, METAL[1:], base=.6); c.tube([(x - 2.4, y - 2), (x + 2.4, y + 2)], [.7, .7], METAL[:2])
    for x in (70, 130): c.poly([(x - 12, 22), (x + 12, 22), (x + 9, 12), (x - 9, 12)], S[1:], base=.58); [c.tube([(x - 9 + k, 12 - k * 2.4), (x + 9 - k, 12 - k * 2.4)], [1.5, 1.5], METAL[1:]) for k in range(3)]; c.ball((x, 4), 3.6, 3.6, METAL[2:])
    P = zig(np.array([70., 4.]), np.array([130., 4.]), 8, 4., r); c.tube([tuple(p) for p in P], [.9, .9], L, True)
    for s, x in ((1, 15), (-1, 185)): [c.tube([(x, y), (x + 5 * s, y), (x + 9 * s, y + 5), (x + 9 * s, y + 18)], [.9, .9], METAL[2:]) for y in (102, 126)]; [c.ball((x + 9 * s, y + 18), 1.9, 1.9, L, True) for y in (102, 126)]
    c.poly([(76, 226), (124, 226), (120, 236), (80, 236)], METAL[1:4]); [c.tube([(x, 228), (x, 234)], [.9, .9], METAL[:2]) for x in (86, 95, 104, 113)]
def dark(c, R, L, S, r): # it is being held out to you
    c.poly([(20, 60), (28, 36), (50, 20), (100, 10), (150, 20), (172, 36), (180, 60), (184, 214), (170, 222), (158, 214), (146, 228), (130, 216), (112, 234), (96, 218), (80, 230), (64, 216), (48, 227), (34, 214), (16, 222)], np.vstack([R[0] * .6, R[0], R[1], R[2]]), base=.5); flat(c, [(26, 62), (33, 40), (53, 26), (100, 16.5), (147, 26), (167, 40), (174, 62), (177, 206), (160, 206), (146, 214), (130, 208), (112, 216), (96, 210), (80, 216), (64, 208), (48, 213), (34, 206), (23, 206)], 'dark', .40); c.tube(bend([(26, 62), (33, 40), (53, 26), (100, 16.5), (147, 26), (167, 40), (174, 62)], 4), [.4, .9, .4], R[3:])
    for s, x in ((1, 6), (-1, 194)): # the hands that hold it
        for y0 in (92, 176): [c.tube(bend([(x + 6 * s, y0 - 8 + k * 6.8), (x + 13 * s, y0 - 12 + k * 7.2), (x + (24 + [0, 5, 4, -2][k]) * s, y0 - 7 + k * 6.6)], 4), [3.1, 2.6, .5], S[1:], base=.62) for k in range(4)]
    a = np.linspace(pi - .1, 2 * pi + .1, 18); c.poly([(100 + 15 * cos(t), 8 - 14 * sin(t) - 4) for t in a] + [(100 + 12 * cos(t), 1.5 - 9.5 * sin(t)) for t in a[::-1]], R[2:], base=.62); c.tube([(100 + 13 * cos(t), 3.5 - 12.2 * sin(t)) for t in np.linspace(pi + .3, 2 * pi - .3, 10)], [.3, 1., .3], L, True)

def bits(): # 96 x 48: rain (three sizes of drop), its splash (five pictures), leaves (six turns), petals (six turns)
    A = Image.new('RGBA', (96, 48)); T = ramp('#2a5a9c', '#5aa0dc', '#a8dcf8', '#f0fcff')
    for i, (w, h) in enumerate(((1, 9), (2, 14), (3, 20))):
        for y in range(h):
            u = y / (h - 1); ww = max(1, round(w * (.35 + .65 * u) if u < .9 else w * .7))
            for x in range(ww): c = T[3 if u > .62 and x == 0 else 2 if u > .4 else 1]; A.putpixel((i * 6 + 1 + (w - ww) // 2 + x, y), (*[int(v) for v in c], int(255 * min(1, .15 + u * 1.1))))
    for f in range(5): # a crown, thrown up and falling
        q = f / 4
        for k in range(7): a = (k - 3) / 3; r_ = 1.5 + 6.5 * q; x = 8 + a * r_; y = 10 - (1 - a * a * .7) * (9 * q - 8.5 * q * q) * 1.6; c = T[3 if f < 2 else 2]; X_, Y_ = int(24 + f * 14 + round(x) - 1), int(round(y)); [A.putpixel((min(95, X_), min(12, max(0, Y_ + d))), (*[int(v) for v in c], 255 if f < 3 else 170)) for d in range(2 if f < 3 else 1)]
        for x in range(-int(2 + 5 * q), int(3 + 5 * q)): A.putpixel((24 + f * 14 + 7 + x, 11), (*[int(v) for v in T[2]], int(230 * (1 - q * .7))))
    for row, ram in ((16, ELEM['grass'][0][1:]), (32, ramp('#b05c74', '#e898a4', '#ffd4d4', '#ffffff'))):
        for f in range(6):
            c = Fine(16, 16); g = f / 6 * pi; u = np.array([cos(g * 2), sin(g * 2)]); m = np.array([-u[1], u[0]]) * (abs(cos(g)) * .75 + .25); o = np.array([8., 8.]); L_ = 6.4 if row == 16 else 4.6; w = 3.0 if row == 16 else 3.6; c.poly([o - u * L_, o - u * L_ * .2 + m * w, o + u * L_, o - u * L_ * .2 - m * w], ram, base=.58); 
            if row == 16: c.tube([o - u * L_, o + u * L_ * .7], [.4, .4], ram[:2])
            c.finish(.3, .28, .5); A.paste(c.image(), (f * 16, row))
    return A
if __name__ == '__main__':
    A = Image.new('RGBA', (W * 2 + 96, H * len(ELEM)))
    for j, e in enumerate(ELEM):
        c = Fine(W, H); globals()[e](c, *ELEM[e], STONE[e], np.random.default_rng(j + 2)); c.finish(.3, .28, .5); A.paste(c.image(), (0, j * H)); A.paste(c.glow_image(), (W, j * H))
    A.paste(bits(), (W * 2, 0)); A.save(f'{OUT}/cards.png', optimize=True); print('cards')
