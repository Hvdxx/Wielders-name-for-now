"""
Paints the campfire: assets/scenery/camp.png (stones, logs, a kettle, two seats; its foot is 4 px
above the bottom, its middle at x = 64) and flame.png (12 frames of fire side by side, 40 x 56,
foot at the bottom middle). Usage: python tools/build_props.py
"""
import math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from pixels import Canvas, auto, ramp
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'scenery'); N = 12
RED, ORANGE, GOLD, WHITE = (np.array([ramp(h)[0]] * 2) for h in ('#b8321c', '#f0702a', '#ffb93e', '#fff0b0'))


def flame(c, x, y, f, n=N, z=1.0):
    """Fire standing at (x, y), frame f of n. Every movement is a whole number of turns, so it loops."""
    t = 2 * math.pi * f / n
    for w, h, col, lag in ((11.5, 40, RED, 0), (8.8, 32, ORANGE, .5), (5.8, 22, GOLD, 1.0), (2.9, 11, WHITE, 1.4)):
        def edge(s): # one side, foot to tip: bulges low, sways more the higher it is
            return [(x + z * (s * w * (math.sin(math.pi * min(1, .28 + q * .72)) ** .9) * (1 + .16 * math.sin(2 * t - q * 7 + s + lag)) + q * q * 5.5 * math.sin(t - q * 3 + lag)), y - z * h * q * (1 + .10 * math.sin(2 * t + lag))) for q in np.linspace(0, 1, 9)]
        c.poly(edge(-1) + edge(1)[::-1], col, True)
        if h > 20: # a tongue that leans away on each side
            for s, k, p in ((-1, .62, 0), (1, .5, 2.2)): a = 1 + .25 * math.sin(t + p); c.poly([(x + s * w * .3 * z, y), (x + s * w * 1.02 * z, y - h * .14 * z), (x + z * s * (w * .95 + 1.6 * math.sin(2 * t + p)), y - h * k * a * z), (x + s * w * .5 * z, y - h * .3 * z)], col, True)
    for i in range(3): # pieces that tear off and rise
        q = (f / n + i / 3) % 1; r = 2.2 * (1 - q) * z
        if r > .7: c.ball((x + z * (5 * math.sin(i * 2.4 + q * 5)), y - z * (34 + q * 19)), r * .8, r * 1.4, (GOLD, ORANGE, RED)[min(2, int(q * 3))], True)


def camp():
    c = Canvas(128, 56); y = 52; stone, log, cut, iron, moss, wool = auto('#6a6a72', 4), ramp('#2a1a16', '#4a2e22', '#6e4830', '#94683f'), ramp('#7a5434', '#b98a56', '#dcb47c'), ramp('#16161e', '#2a2a36', '#444454', '#6a6a7c'), ramp('#2a3820', '#4a5a2c', '#6e7a3c'), ramp('#4a1c22', '#7a2c2c', '#a8483a', '#cc7450')
    for x in (13, 111): # two felled trunks to sit on, one with a blanket thrown over it
        c.tube([(x - 11, y - 5), (x + 11, y - 5)], [5.2, 5.0], log); e = x + (11 if x < 64 else -11); c.ball((e, y - 5), 2.6, 4.8, cut); c.ball((e, y - 5), 1.2, 2.4, cut[:2]); c.tube([(x - 8, y - 9.2), (x - 1, y - 9.8), (x + 3, y - 9)], [1.3, 1.6, .8], moss)
    c.poly([(105, y - 10.4), (115, y - 10.8), (116.4, y - 3), (113, y - 1.6), (109.6, y - 3), (104, y - 2)], wool, curve=True); c.tube([(104.6, y - 4), (115.8, y - 4.6)], [.5, .5], cut)
    for a, b in (((44, y), (63, y - 43)), ((84, y), (65, y - 43))): c.tube([a, b], [1.3, 1.0], log)
    c.tube([(64, y - 41), (64, y - 33)], [.5, .5], iron); c.tube([(58.6, y - 28), (60, y - 33.4), (68, y - 33.4), (69.4, y - 28)], [.5] * 4, iron); c.poly([(57.6, y - 28.6), (70.4, y - 28.6), (71, y - 23), (67.6, y - 19.6), (60.4, y - 19.6), (57, y - 23)], iron, curve=True); c.tube([(57.4, y - 28.4), (70.6, y - 28.4)], [1, 1], iron, base=.75)
    for x, r in ((51, 3.4), (57, 3), (64, 3.2), (71, 3), (77, 3.4)): c.ball((x, y - 3.4), r, r * .8, stone, base=.4)
    c.tube([(54, y - 1.6), (73, y - 7)], [2.1, 1.8], log); c.tube([(74, y - 1.6), (55, y - 7)], [2.1, 1.8], log); c.tube([(58, y - 3), (70, y - 3)], [1.4, 1.4], ORANGE, True); c.tube([(61, y - 5.6), (66, y - 5.4)], [.8, .8], GOLD, True)
    for x, r in ((47.6, 3.8), (54.4, 3.4), (61, 3.6), (67.6, 3.4), (74, 3.6), (80.6, 3.8)): c.ball((x, y - 1.6), r, r * .78, stone)
    c.finish(); return c


# ---- the signs of the elements
def sign(e, n, fine=True):
    """One element's sign, n pixels wide and tall, everything in proportion."""
    c = Canvas(n, n); u = n / 16; P = lambda *q: [(x * u, y * u) for x, y in q]; F = lambda h: np.array([ramp(h)[0]] * 2); T = lambda q, w, r: c.tube(P(*q), [max(.42, v * u) for v in w], r)
    if e == 'fire':
        c.poly(P((8.6, .6), (11, 4.4), (13.6, 8), (13.8, 11.8), (11.4, 15), (8, 15.6), (4.4, 15), (2.2, 11.8), (2.6, 8), (4.6, 5.4), (5.4, 8), (7.4, 4.6)), F('#c63a1c')); c.poly(P((8.6, 5.4), (10.4, 8), (11.6, 10.6), (10.6, 13.8), (8, 15), (5.4, 13.8), (4.6, 11), (6, 9), (7, 10)), F('#f5862c'))
        if n > 8: c.poly(P((8.2, 9.6), (9.8, 11.8), (9.2, 14), (8, 14.6), (6.6, 14), (6.4, 12)), F('#ffe08a'))
    elif e == 'water':
        c.poly(P((8, .4), (10.6, 4.6), (13.4, 9), (12.8, 13), (10.2, 15.4), (8, 15.8), (5.8, 15.4), (3.2, 13), (2.6, 9), (5.4, 4.6)), ramp('#1f5688', '#2f7cae', '#4aa6cc'), curve=True, base=.5); c.poly(P((3, 10.4), (6, 9), (9, 10.8), (13, 9.4), (12.6, 13), (10, 15.2), (6, 15.2), (3.6, 13)), F('#236596'))
        if n > 8: T(((3.6, 10.2), (6, 9), (9, 10.8), (12.6, 9.4)), (.7, .8, .8, .6), F('#c8fbf2')); T(((6, 5.6), (5, 8)), (.8, .6), F('#e2fdff'))
    elif e == 'grass':
        c.poly(P((14.6, .8), (14.8, 6), (12.4, 11), (7.6, 13), (3.4, 11.6), (2.6, 7.6), (5.4, 3.6), (10, 1.6)), ramp('#4c6a2c', '#7c9a3c', '#a9be58'), curve=False, base=.55); c.poly(P((14.6, .8), (14.8, 6), (12.4, 11), (7.6, 13), (4.4, 12)), F('#5a7a32')); T(((1, 15.6), (4.6, 11.4), (9, 6.6), (12.6, 3)), (1.0, .8, .6, .4), F('#e4ec9c'))
        if n > 8: T(((7.4, 8.4), (6.4, 5.8)), (.45, .4), F('#e4ec9c')); T(((9.6, 6), (12.6, 6.2)), (.45, .4), F('#e4ec9c'))
    elif e == 'cold':
        if n <= 8: [T(q, (1.3, 1.3), F('#9cd6ea')) for q in (((8, 0), (8, 16)), ((0, 8), (16, 8)), ((3, 3), (13, 13)), ((13, 3), (3, 13)))]
        for i in range(6 if n > 8 else 0): a = math.pi * i / 3 + math.pi / 6; d = np.array([math.cos(a), math.sin(a)]); m = np.array([8, 8.]); v = d[::-1] * (1, -1); T([tuple(m), tuple(m + d * 7.2)], (1.1, .8), F('#9cd6ea') if i % 2 else F('#d8f6ff')); (T([tuple(m + d * 6.4 + v * 2.2 + d * .8), tuple(m + d * 4), tuple(m + d * 6.4 - v * 2.2 + d * .8)], (.5, .6, .5), F('#5aa0d6')) if n > 8 else None)
        c.poly(P((8, 4.8), (11, 6.4), (11, 9.6), (8, 11.2), (5, 9.6), (5, 6.4)), F('#ffffff'))
    elif e == 'storm':
        c.poly(P((9.8, .4), (3, 8.8), (7, 9.2), (4.8, 15.6), (13.2, 6.6), (9, 6.2), (12.4, .4)), F('#8a78e0')); c.poly(P((9.8, .4), (3, 8.8), (7, 9.2), (6.4, 11), (10, 6.8), (7.4, 6.6), (11.4, .4)), F('#ece4ff'))
    else:
        c.poly(P((4, 1.8), (12, 1.8), (15.4, 6.2), (8, 15.6), (.6, 6.2)), F('#7cb4cc')); c.poly(P((4, 1.8), (5.4, 6.2), (.6, 6.2)), F('#d4f0fa')); c.poly(P((4, 1.8), (12, 1.8), (10.6, 6.2), (5.4, 6.2)), F('#ffffff')); c.poly(P((5.4, 6.2), (10.6, 6.2), (8, 15.6)), F('#a8dcea')); c.poly(P((10.6, 6.2), (15.4, 6.2), (8, 15.6)), F('#4a86a8'))
    c.finish(rim=0, under=0, fold=0); im = c.image(); o = Image.new('RGBA', (n + 2, n + 2)); a = np.pad(np.asarray(im)[..., 3] > 0, 1); g = a.copy()
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): g |= np.roll(a, (dy, dx), (0, 1))
    q = np.asarray(o).copy(); q[g] = (18, 12, 26, 255); o = Image.fromarray(q); o.alpha_composite(im, (1, 1)); return o


SIZES = (8, 15, 24)
def signs():
    """signs.png: a column for each element, a row for each size, and the same again in grey for what you do not have yet."""
    S = Image.new('RGBA', (6 * 28, 2 * 28 * 3))
    for i, e in enumerate(('fire', 'water', 'grass', 'cold', 'storm', 'diamond')):
        for j, n in enumerate(SIZES): im = sign(e, n); S.paste(im, (i * 28, j * 28)); a = np.asarray(im).astype(float).copy(); l = a[..., :3].mean(-1, keepdims=True); a[..., :3] = l * .42 + np.array([20, 18, 28]); S.paste(Image.fromarray(a.clip(0, 255).astype('u1')), (i * 28, (j + 3) * 28))
    return S


# ---- the shrines out in the world, each with its element still at work in it
def altar(e):
    """120 x 100, its foot 4 px above the bottom, its middle at x = 60. Returns (lit, shining)."""
    c = Canvas(120, 100); y = 96; st = dict(fire=ramp('#241a20', '#40303a', '#664c50', '#94726a', '#c09c88'), water=ramp('#16263c', '#274460', '#40688a', '#6a96b0', '#a4c8d2'), grass=ramp('#222820', '#3c4636', '#5e6a50', '#8a9474', '#b8c09c'), storm=ramp('#1c1830', '#322a4c', '#50466e', '#7a6e98', '#aca2c4'))[e]; g = dict(fire=ramp('#ff9a2e', '#ffc650', '#fff0b0'), water=ramp('#4fc8e0', '#8df0ff', '#e2fdff'), grass=ramp('#a8d860', '#d8f088', '#f6ffd0'), storm=ramp('#9a86f0', '#c8b8ff', '#ffffff'))[e]
    for x, w, h, z in ((60, 52, 8, 0), (60, 40, 7, 8), (60, 28, 6, 15)): c.poly([(x - w, y - z), (x - w + 2, y - z - h), (x + w - 2, y - z - h), (x + w, y - z)], st, base=.5 + z * .012); c.tube([(x - w + 2.4, y - z - h + .6), (x + w - 2.4, y - z - h + .6)], [.7, .7], st, base=.86)
    for s in (-1, 1): # two standing stones, one of them broken
        x = 60 + s * 40; h = 58 if s < 0 else 40; c.poly([(x - 6, y - 8), (x - 5, y - 8 - h), (x - 1, y - 14 - h if s < 0 else y - 5 - h), (x + 5, y - 7 - h), (x + 6, y - 8)], st, base=.5); [c.tube([(x - 1.6, y - 20 - i * 13), (x + 1.8, y - 24 - i * 13), (x - 1.2, y - 27 - i * 13)], [.8, .8, .8], g, True) for i in range(4 if s < 0 else 2)]
    X, Y = 60, y - 21
    if e == 'fire': c.tube([(X, Y), (X, Y - 14)], [5, 3.4], st); c.poly([(X - 15, Y - 22), (X + 15, Y - 22), (X + 10, Y - 14), (X + 4, Y - 11), (X - 4, Y - 11), (X - 10, Y - 14)], st, base=.6); c.tube([(X - 15.6, Y - 22), (X + 15.6, Y - 22)], [1.6, 1.6], st, base=.84); [c.poly([(X + q - 1.6, Y - 19), (X + q + 1.6, Y - 19), (X + q, Y - 14)], g, True) for q in (-7, 0, 7)]; [c.ball((X + q, Y - 22.6), 3, 1.6, ramp('#5a2a20', '#a8402a', '#f0702a')) for q in (-8, -2, 4, 9)]
    elif e == 'water': c.poly([(X - 18, Y - 8), (X + 18, Y - 8), (X + 13, Y - 1), (X - 13, Y - 1)], st, base=.6); c.tube([(X - 18.4, Y - 8), (X + 18.4, Y - 8)], [1.6, 1.6], st, base=.84); c.tube([(X - 15, Y - 9.4), (X + 15, Y - 9.4)], [1, 1], g, True); c.tube([(X - 10, Y - 8), (X - 15, Y - 22), (X - 5, Y - 33), (X + 7, Y - 30), (X + 9, Y - 22)], [3.6, 3.6, 3.4, 3.2, 2.2], st); c.poly([(X + 4, Y - 27), (X + 15, Y - 22), (X + 11, Y - 18), (X + 5, Y - 20)], st, base=.7); [c.tube([(X - 16 + q * 3.4, Y - 22 - q * 6), (X - 20 + q * 3.4, Y - 26 - q * 7)], [1.3, .4], st) for q in range(3)]; c.ball((X + 13, Y - 18), 1.4, 1.4, g, True)
    elif e == 'grass': c.poly([(X - 12, Y), (X - 13, Y - 20), (X - 6, Y - 31), (X + 5, Y - 32), (X + 13, Y - 21), (X + 12, Y)], st, curve=True, base=.6); bark = ramp('#2b1f1a', '#4e382a', '#74563c', '#a08058'); [c.tube(P_, [2.4, 2.2, 1.8, .8], bark) for P_ in ([(X - 20, Y + 2), (X - 12, Y - 8), (X + 2, Y - 14), (X + 14, Y - 26)], [(X + 21, Y + 2), (X + 12, Y - 6), (X - 4, Y - 20), (X - 11, Y - 32)])]; c.ball((X, Y - 17), 4.6, 5.6, g, True); lf = ramp('#3c5628', '#5f7c34', '#8ca244', '#c0c868'); [c.poly([(X + a, Y + b), (X + a + d, Y + b - 7), (X + a + d * 2.2, Y + b - 6), (X + a + d * 1.4, Y + b - 1)], lf, curve=True, base=.7) for a, b, d in ((14, -26, 4), (-11, -32, -4), (-3, -32, 3), (13, -14, 4), (-13, -12, -4))]
    else: c.tube([(X, Y), (X, Y - 40)], [4.4, 1.2], st); [c.tube([(X - q, Y - 6 - i * 8), (X, Y - 4 - i * 8), (X + q, Y - 6 - i * 8)], [1.3, 1.5, 1.3], ramp('#5a3c1c', '#96682a', '#cf9c40', '#f4d684')) for i, q in enumerate((10, 8.6, 7, 5.4))]; c.ball((X, Y - 43), 4.4, 4.4, g, True)
    c.finish(); return c.image(), c.glow_image()


if __name__ == '__main__':
    signs().save(f'{O}/signs.png', optimize=True)
    for e in ('fire', 'water', 'grass', 'storm'): a, g_ = altar(e); a.save(f'{O}/altar_{e}.png', optimize=True); g_.save(f'{O}/altar_{e}_glow.png', optimize=True)
    c = camp(); a = c.image(); a.alpha_composite(c.glow_image()); a.save(f'{O}/camp.png', optimize=True); S = Image.new('RGBA', (40 * N, 56))
    for f in range(N): c = Canvas(40, 56); flame(c, 20, 55, f, N, .86); c.finish(); S.paste(c.glow_image(), (40 * f, 0))
    S.save(f'{O}/flame.png', optimize=True)
