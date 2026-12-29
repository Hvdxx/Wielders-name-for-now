"""
What closes round a hero who stops holding back: assets/sprites/change_<element>.png, seventeen pictures in a row.
0-7 it comes in from all round, in ribbons that wind tighter; 8-11 it has shut, and what is inside is changing; 12 is one flash
of the whole of it; 13-16 it breaks. The first ones are used in the hero's own colours, the rest in those of the form.
Built out of the strokes (build_strokes.py). Usage: python tools/build_changes.py
"""
import math, os, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
import build_strokes as B
W, H, OX, OY = 240, 200, 120, 128; F = B.F
B.YY, B.XX = np.mgrid[0:H * F, 0:W * F].astype(np.float32); B.XX = (B.XX + .5) / F - OX; B.YY = (B.YY + .5) / F - OY
XX, YY = B.XX, B.YY

def lay(o, q): return np.where(q > 0, q, o)
def ribbon(o, fam, p, t, k, go=0):
    q = np.zeros_like(o)
    if fam == 'grass': B.leaves(q, p, min(t, .9), k, go)
    else: q = B.body(fam, p, t, k)
    return lay(o, q)

def shell(fam, y): # how wide it is, y 0 at the ground to 1 at the top
    return {'fire': 40 * math.sin(math.pi * min(1, (y * .94 + .06)) ** .62) ** .8 * (1 - .25 * y), 'water': 46 * math.sqrt(max(.02, 1 - (2 * y - 1) ** 2)), 'grass': 38 * math.sin(math.pi * (.10 + .86 * y)) ** .7, 'wind': 14 + 42 * y ** 1.1, 'volt': 30 + 14 * abs(((y * 3.0) % 1) * 2 - 1), 'dark': 44 * math.sin(math.pi * (.16 + .8 * y)) ** .6}[fam]

def picture(a):
    fam, f = a; o = np.zeros(XX.shape, np.uint8); TOP = -66.; FOOT = 38.
    if f < 8: # in, and round, and in
        u = f / 7.; far = 1 - u ** 1.3; r_ = np.random.default_rng(7)
        for i in range(7): # comets of it, each on its own way down
            j = r_.random(4); R0 = 40 + (32 + 12 * j[0]) * far; a0 = i * 51.4 + 60 * j[1] + f * (34 + 20 * j[2]); sq = .30 + .5 * j[3]; tilt = (j[1] - .5) * 1.1; ct, st = math.cos(tilt), math.sin(tilt); span = 46 + 26 * u
            def way(q, R0=R0, a0=a0, sq=sq, ct=ct, st=st, span=span, i=i): a_ = math.radians(a0 + span * q); R = R0 * (1.24 - .24 * q); x, y = R * math.cos(a_), R * sq * math.sin(a_); return x * ct - y * st, x * st + y * ct - 14 - (i - 3) * 5 * u
            o = ribbon(o, fam, B.Path(way, 5 + 7 * u + 3 * j[0], .5, -1, 1.1, 60), .12 if f % 2 else 0, i + f)
    elif f < 13 and fam == 'grass': # a bud: petals, shut
        for lay_, (n, w, s) in enumerate(((7, 15, 1.0), (5, 17, .96))):
            for i in range(n):
                x = (i - (n - 1) / 2) / ((n - 1) / 2); q = np.zeros_like(o); sw = math.sin(f * 1.7 + i) * 1.5; mid = (x * 34 * s, -8); L = 100 - 14 * abs(x); a_ = -math.pi / 2 + x * -.30; B.leaf(q, mid[0] * .72 + sw, -14 + 8 * abs(x), a_, L, w * (1 - .25 * abs(x)), 2 if (i + lay_) % 2 else 3); o = lay(o, q)
    elif f < 13: # round and round, all the way up
        n = 8 if fam != 'water' else 7
        for back in (1, 0):
            for i in range(n):
                y = i / (n - 1); r = shell(fam, y) + 2 * math.sin(f * 2 + i * 1.3); Y = FOOT + (TOP - FOOT) * y; ph = f * 40 + i * 30; a0, a1 = (190 + ph % 24, 352) if back else (176 - ph % 24, -6)
                p = B.Path(B.arc(a0, a1, r, r * .26 + 3, 0, Y, -.08 - .05 * (i % 2)), 9.5 if fam != 'wind' else 8, .5, 1 if back else -1, 1.1, 70); o = ribbon(o, fam, p, 0, i + f * 3)
        if fam == 'water': # the skin of it
            d = np.hypot(XX / 52, (YY + 14) / 58); o[(o == 0) & (d < 1)] = 2; o[(d > .95) & (d < 1.0)] = 5; o[np.hypot((XX + 24) / 9, (YY + 42) / 13) < 1] = 5
    else: # it cannot hold
        go = (f - 12) / 4.
        r_ = np.random.default_rng(3)
        for i in range(13): # splinters of it, no two as long as each other, and most of them upward
            j = r_.random(3); a_ = math.radians(i * 27.7 + 16 * j[0]); d = np.array([math.cos(a_), math.sin(a_) * .8]); far = (.55 + .6 * j[1]) * (1.25 if d[1] < 0 else .7); r0 = 22 + 78 * go ** .55 * far; L = (54 - 26 * go) * far; c0 = np.array([0, -14.]); q = np.zeros_like(o)
            p = B.Path(lambda q_, d=d, r0=r0, L=L, j=j: tuple(c0 + d * (r0 + L * q_) + np.array([-d[1], d[0]]) * math.sin(q_ * 2.6) * 7 * (j[2] - .5)), (17 - 8 * go) * (.6 + .6 * j[1]), .9, 1 if j[2] > .5 else -1, .7, 40)
            if go < .8: q = ribbon(q, fam, p, .08 + .72 * go, i, go)
            if fam != 'grass': B.pieces(q, fam, p, go * .8, i + 20, 4)
            o = lay(o, q)
    if f == 12: o = np.where(o > 0, np.where(o >= 3, 5, 4), 0)
    if f < 12: o[(o == 0) & (np.roll(o, 2 * F, 1) > 1)] = 1 # its shadow, close behind
    c = np.stack([(o == k).reshape(H, F, W, F).sum((1, 3)) for k in range(6)]); return np.where(c[1:].sum(0) * 2 >= F * F, c[1:].argmax(0) + 1, 0).astype(np.uint8)

if __name__ == '__main__':
    fams = [q for q in (('fire', 'azure'), ('water', 'abyss'), ('grass', 'elder'), ('wind', 'gale'), ('volt', 'arc'), ('dark', 'void')) if len(sys.argv) < 2 or q[0] in sys.argv[1:]]
    with Pool(4) as pool: P = pool.map(picture, [(e[0], f) for e in fams for f in range(17)], 3)
    for n, elems in enumerate(fams):
        A = np.hstack(P[n * 17:n * 17 + 17])
        for e in elems: im = Image.fromarray(A, 'P'); im.putpalette([0, 0, 0] + [int(h[i:i + 2], 16) for h in B.PAL[e] for i in (1, 3, 5)]); im.save(f'{B.OUT}/change_{e}.png', transparency=0, optimize=True)
        print(elems, A.shape, os.path.getsize(f'{B.OUT}/change_{elems[0]}.png') // 1024, 'KB')
