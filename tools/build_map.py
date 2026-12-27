"""
The map: assets/type/map.png, 600 x 300. A painted sheet with the shape of every land on it, the way
Linden would have drawn it. Needs tools/heights.json. scripts/hud.gd puts the living things on top.
Usage: python tools/build_map.py
"""
import json, math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from pixels import Canvas, fbm, ramp, rgb
from build_scenery import LANDS
from build_type import BARK, COAL, FOAM, GOLD, HOT, LAVA, LEAF, PALE, RED, SEA, STONE, INLAY, bend, edge, flat, leaf
H_ = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H_ + '/heights.json')); W, H = 600, 300
def main():
    n = fbm(W, H, 90, 60, 3, 4); g = fbm(W, H, 9, 7, 8, 2); yy, xx = np.mgrid[0:H, 0:W]; P = ramp('#8a6c4a', '#b0905f', '#cdb07c', '#dcc594', '#e8d6ac'); rim = np.minimum.reduce([xx, yy, W - 1 - xx, H - 1 - yy]) - 5 * fbm(W, H, 26, 26, 4, 3); t = np.clip(.62 + (n - .5) * .5 + (g - .5) * .14 - np.clip(1 - rim / 34, 0, 1) * .5, 0, .99); C = P[(t * 5).astype(int)]; A = (rim > 0) * 255
    base = Image.fromarray(np.dstack([C, A]).astype('u1'), 'RGBA'); x0, col, hs = D['x0'], D['col'], np.array(D['heights']); LOW = {k: v for k, v in zip(('hollow', 'gloam', 'cinder', 'spire', 'sky'), range(5))}
    # the lie of the land, drawn as a cut through it
    def cut(a, b, X0, X1, y, k):
        q = np.asarray(base).copy()
        for X in range(X0, X1):
            wx = a + (X - X0) / (X1 - X0) * (b - a); h = hs[int((wx - x0) / col)]; land = next(r[2] for r in D['regions'] if wx < r[1]); L = LANDS[land]; top = int(y + (h - 300) * k); st, mo = L['stone'], L['moss']; d = 17 + 5 * math.sin(X / 9.) + 3 * math.sin(X / 3.7)
            for Y in range(top, int(top + d)): u = (Y - top) / d; c = mo[-2] if Y - top < 2 else mo[-3] if Y - top < 3 else st[int(np.clip((.8 - u * .6 + .12 * math.sin(X * .9 + (Y // 5) * 2.1)) * len(st), 0, len(st) - 1))]; q[Y, X, :3] = c * (.94 if u < .8 else .7)
            q[top - 1, X, :3] = (58, 40, 30); q[int(top + d), X, :3] = (58, 40, 30)
        return Image.fromarray(q)
    base = cut(-5200, 6900, 34, 566, 214, .22); base = cut(7340, 10280, 236, 446, 96, .16); c = Canvas(W, H); G = lambda wx: 34 + (wx + 5200) / 12100 * 532; y = 212
    def tree(x, h, r): c.tube([(x, y), (x + 1, y - h)], [2, 1.2], BARK); c.cloud([(x + a, y - h - b, r * q) for a, b, q in ((-r * .7, 0, .8), (r * .7, 1, .8), (0, r * .6, 1))], LEAF[:4], .56)
    for i, (x, h) in enumerate(((-1100, 12), (-820, 20), (-420, 15), (190, 22), (760, 17), (1130, 24), (1840, 15))): tree(G(x), h, 6 + i % 3)
    for x, h in ((-4900, 30), (-4300, 18), (-3300, 34), (-2600, 22), (-1950, 28)): X = G(x); c.poly([(X - 4, y), (X - 3, y - h), (X + 3, y - h), (X + 4, y)], SEA[:4], base=.56); c.poly([(X - 5, y - h), (X - 5, y - h - 3), (X + 5, y - h - 3), (X + 5, y - h)], SEA, base=.66)
    [c.tube(bend([(G(x), y), (G(x) - 2, y - 7), (G(x) + 2, y - 13)], 4), np.linspace(1.4, .4, 9), ramp('#1c5c60', '#38887c', '#74c0a0')) for x in (-4700, -4000, -3700, -2900, -2300)]
    X = G(3700); c.poly([(X - 44, y), (X - 14, y - 40), (X - 7, y - 37), (X + 3, y - 39), (X + 10, y - 41), (X + 48, y)], COAL, base=.5); [c.tube(q, [1.6, 1.2, .5], LAVA, True) for q in ([(X - 4, y - 37), (X - 7, y - 22), (X - 16, y - 6)], [(X + 3, y - 38), (X + 9, y - 24), (X + 7, y - 10)])]; c.tube([(X - 1, y - 38), (X + 2, y - 48), (X - 1, y - 58)], [5, 3, .4], RED[1:], True)
    for x, h, w in ((5450, 26, 5), (5900, 40, 6), (6330, 58, 7), (6680, 34, 5)): X = G(x); c.poly([(X - w, y), (X - w * .8, y - h), (X + w * .8, y - h), (X + w, y)], STONE, base=.56); c.poly([(X - w * 1.3, y - h), (X, y - h - w * 2.2), (X + w * 1.3, y - h)], STONE, base=.68); c.tube([(X, y - h + 5), (X, y - h + 9)], [1.1, 1.1], INLAY, True)
    CL = ramp('#a8a0c0', '#c8bcd0', '#e4d8dc', '#f8ecdf', '#fffaf0'); [c.cloud([(236 + i * 9.6 + 3 * math.sin(i * 5), 122 - q * 5 + 5 * math.sin(i * 2.1 + q), 4.4 + (i * 7 % 5) * .8) for i in range(23)], CL[a:b], .56) for q, a, b in ((-1, 0, 3), (0, 0, 4), (1, 1, 5))]
    for x, h in ((262, 18), (282, 26), (330, 15), (372, 30), (392, 20)): c.poly([(x - 2.4, 95), (x - 2, 95 - h), (x + 2, 95 - h), (x + 2.4, 95)], ramp('#7c7490', '#b0a4b0', '#dccfc4', '#fbf0dc'), base=.6); c.tube([(x - 3.6, 94 - h), (x + 3.6, 94 - h)], [1.2, 1.2], ramp('#7c7490', '#dccfc4', '#fbf0dc'))
    gx = G(500); [c.tube([(gx + math.sin(i * .9) * (7 - i * .08), 206 - i * 3.4) for i in range(k * 9, k * 9 + 7)], np.linspace(1.4, .5, 7), FOAM) for k in range(3)] # the wind that joins them
    a = flat(c); base.alpha_composite(edge(a, (58, 40, 30))); f = Canvas(W, H) # a rose in the corner
    X, Y = 74, 62; [f.poly([(X, Y), (X + math.cos(q) * r_ - math.sin(q) * 4, Y + math.sin(q) * r_ * .3 + math.cos(q) * 4), (X + math.cos(q) * r_, Y + math.sin(q) * r_)], ramp('#5a3a28', '#7c5236', '#a07048'), base=.6) for k in range(8) for q, r_ in ((k * math.pi / 4, 26 if k % 2 == 0 else 15),)]; [f.poly([(X, Y), (X + math.cos(q) * r_ + math.sin(q) * 4, Y + math.sin(q) * r_ - math.cos(q) * 4), (X + math.cos(q) * r_, Y + math.sin(q) * r_)], ramp('#3a261c', '#5a3a28'), base=.4) for k in range(8) for q, r_ in ((k * math.pi / 4, 26 if k % 2 == 0 else 15),)]; f.ball((X, Y), 4, 4, INLAY, base=.7); base.alpha_composite(edge(flat(f), (58, 40, 30)))
    base.save(H_ + '/../assets/type/map.png', optimize=True); print(base.size)
main()
