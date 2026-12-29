"""Inside the shrines: assets/scenery/hall_<element>.png, one room of 640 x 360 each (floor at y 300, the way out on the left),
and assets/scenery/hall.png, what stands in them: cells of 72 x 72, foot 6 px above the bottom, in the order of CELLS (scripts/hall.gd counts on it)."""
import math, os, sys
import numpy as np
from PIL import Image
from pixels import ramp, rgb
from fine import Fine as Canvas, more
from crests import crest
from build_calls import FIRE, CHARR, WAVE_, FOAM_, GREEN, THORN, PINK, bend, leaf, lick
OUT = os.path.join(os.path.dirname(__file__), '../assets/scenery'); sin, cos, pi = math.sin, math.cos, math.pi; W, H, FLOOR = 640, 360, 300
BRASS = more(ramp('#3a2412', '#7a5224', '#b88838', '#e8c464', '#fff0b8')); IRON = more(ramp('#14141c', '#2c2c3a', '#4c4c5e', '#767688', '#a8a8b8'))
LOOK = {'fire': dict(stone=ramp('#140c12', '#24161a', '#382226', '#523434', '#744c44'), glow=FIRE, dark='#0c0608', far='#3a1412'),
        'water': dict(stone=ramp('#0a1220', '#122034', '#1c324a', '#2c4c64', '#487488'), glow=WAVE_[1:], dark='#050a14', far='#0f3450'),
        'grass': dict(stone=ramp('#10140f', '#1c241a', '#2c3828', '#445038', '#667050'), glow=GREEN[1:], dark='#070a07', far='#2c3c20'),
        'wind': dict(stone=ramp('#1c1a2c', '#302c46', '#4c4664', '#746c88', '#a89eac'), glow=more(ramp('#6c6080', '#a498ac', '#d8c8c4', '#fbeed2', '#ffffff')), dark='#0c0a16', far='#5c5078')}

def emblem(c, e, x, y, r, ram, glow): # the sign of the element, cut into the wall as tall as two people
    c.tex = None
    if e == 'fire': F = [(0, -1), (.1, -.5), (.34, -.2), (.46, -.52), (.62, -.05), (.6, .4), (.36, .72), (0, .8), (-.36, .72), (-.6, .4), (-.6, 0), (-.42, -.34), (-.3, -.02), (-.16, -.4)]; c.poly([(x + a * r, y + b * r) for a, b in F], ram, glow); c.poly([(x + a * r * .46, y + r * .3 + b * r * .46) for a, b in F], ram[:2] if len(ram) > 3 else np.array([ram[1], ram[2] * 1.25]), glow)
    elif e == 'water': c.poly([(x, y - r), (x + r * .34, y - r * .3), (x + r * .6, y + r * .24), (x + r * .34, y + r * .72), (x - r * .34, y + r * .72), (x - r * .6, y + r * .24), (x - r * .34, y - r * .3)], ram, glow, curve=True); c.tube(bend([(x - r * .3, y + r * .2), (x - r * .2, y + r * .5), (x + r * .16, y + r * .56)], 5), [1.4] * 11, ram[:2], glow)
    else: c.poly([(x - r * .5, y + r * .8), (x - r * .7, y), (x - r * .1, y - r * .7), (x + r * .8, y - r), (x + r * .66, y - r * .1), (x + r * .1, y + r * .6)], ram, glow, curve=True); c.tube([(x - r * .7, y + r), (x - r * .3, y + r * .4), (x + r * .5, y - r * .66)], [2, 1.6, .7], ram[:2], glow)

def room(e):
    L = LOOK[e]; S = more(L['stone']); r = np.random.default_rng({'fire': 5, 'water': 9, 'grass': 14, 'wind': 21}[e]); c = Canvas(W, H); c.a[:] = True; c.c[:] = rgb(L['dark'])
    c.tex = 'stone'; y = -6; row = 0 # the wall behind: dressed stone, no two alike
    while y < FLOOR:
        h = r.integers(24, 34); x = -r.integers(0, 40)
        while x < W: w = r.integers(38, 74); c.poly([(x + 1, y + 1), (x + w - 1, y + 1 + r.uniform(-.6, .6)), (x + w - 1, y + h - 1), (x + 1, y + h - 1)], S[:4], base=.36 + r.uniform(-.1, .12) + .05 * (y / 300), tilt=(-.1, -.2)); x += w
        y += h; row += 1
    c.tex = None; cx = 330 # a great niche, with the sign in it
    IN = [(86, FLOOR), (86, 124), (66, 72), (30, 38), (0, 28)]; wide = lambda y_: float(np.interp(y_, [q[1] for q in IN[::-1]], [q[0] for q in IN[::-1]])); FAR = np.array([rgb(L['dark']), rgb(L['dark']) * .55 + rgb(L['far']) * .4, rgb(L['far']) * .85, rgb(L['far']) * 1.2]); c.tex = None; c.poly([(cx - a, b) for a, b in IN] + [(cx + a, b) for a, b in IN[::-1]], np.array([rgb(L['dark']) * .8] * 2)); c.tex = 'stone'
    for q, y_ in enumerate(range(28, 300, 17)): # the back of it, in courses
        hw = min(wide(y_ + 8), 86); x = -hw - r.integers(0, 14)
        while x < hw: w = r.integers(22, 36); a, b = max(x, -hw) + 1, min(x + w, hw) - 1; (c.poly([(cx + a, y_ + 1), (cx + b, y_ + 1), (cx + b, y_ + 16), (cx + a, y_ + 16)], FAR, base=.4 + r.uniform(-.09, .1)) if b - a > 3 else None); x += w
    for s in (-1, 1): # its frame, stone by stone
        for (a0, b0), (a1, b1) in zip(IN[:-1], IN[1:]):
            l = math.hypot(a1 - a0, b1 - b0); n = max(1, round(l / 21)); nx, ny = -(b1 - b0) / l, (a1 - a0) / l; nx, ny = (nx, ny) if nx > 0 else (-nx, -ny)
            for k in range(n): u, v = k / n + .02, (k + 1) / n - .02; t = 14 + r.uniform(-1.4, 1.6); c.poly([(cx + s * (a0 + (a1 - a0) * u), b0 + (b1 - b0) * u), (cx + s * (a0 + (a1 - a0) * v), b0 + (b1 - b0) * v), (cx + s * (a0 + (a1 - a0) * v + nx * t), b0 + (b1 - b0) * v + ny * t), (cx + s * (a0 + (a1 - a0) * u + nx * t), b0 + (b1 - b0) * u + ny * t)], S[2:], base=.48 + .1 * (k % 2) - .07 * s)
    c.poly([(cx - 11, 10), (cx + 11, 10), (cx + 7, 34), (cx - 7, 34)], S[2:], base=.62)
    c.tex = 'stone'; [c.poly([(cx + cos(a) * R0, 124 + sin(a) * R0), (cx + cos(a + .24) * R0, 124 + sin(a + .24) * R0), (cx + cos(a + .24) * R1, 124 + sin(a + .24) * R1), (cx + cos(a) * R1, 124 + sin(a) * R1)], S[1:], base=.42 + .12 * (k % 2)) for R0, R1, n in ((60, 71, 24),) for k, a in enumerate(np.arange(n) * 2 * pi / n)]; c.tex = 'iron'; [c.tube([(cx + cos(a) * q, 124 + sin(a) * q) for a in np.linspace(0, 2 * pi, 50)], [1.5] * 50, BRASS[:4], base=.5) for q in (59, 72)]; [c.ball((cx + cos(a) * 65.5, 124 + sin(a) * 65.5), 2.4, 2.4, BRASS) for a in np.arange(8) * pi / 4]
    c.tex = 'stone'; r2 = np.random.default_rng(4) # a round of small tiles behind the sign
    for q in range(6):
        for k in range(6 + q * 6): a = k * 2 * pi / (6 + q * 6) + q * .3; w = 2 * pi / (6 + q * 6) - .05; R0, R1 = q * 9.6 + 1, q * 9.6 + 9.6; c.poly([(cx + cos(a) * R0, 124 + sin(a) * R0), (cx + cos(a + w) * R0, 124 + sin(a + w) * R0), (cx + cos(a + w) * R1, 124 + sin(a + w) * R1), (cx + cos(a) * R1, 124 + sin(a) * R1)], np.array([rgb(L['dark']), rgb(L['far']) * .5, rgb(L['far']) * .8, rgb(L['far']) * 1.15]), base=.44 + r2.uniform(-.16, .16))
    crest(c, e, cx, 124, 50)
    c.tex = 'stone'
    for x, w in ((112, 17), (548, 17), (196, 12), (464, 12)): # pillars, fluted, two deep
        c.dim = 1 if w > 14 else .74; c.tube([(x, 40), (x, FLOOR)], [w * .86, w], S[1:], base=.5); [c.tube([(x + u * w, 52), (x + u * w * 1.1, FLOOR - 14)], [.9, .9], S[:2]) for u in (-.62, -.22, .2, .6)]; [c.poly([(x - w - q, a), (x + w + q, a), (x + w + q - 3, b), (x - w - q + 3, b)], S[1:], base=.58) for a, b, q in ((28, 40, 9), (40, 48, 4), (FLOOR - 16, FLOOR - 7, 4), (FLOOR - 7, FLOOR + 1, 9))]; c.dim = 1
    c.poly([(-4, -4), (W + 4, -4), (W + 4, 14), (W - 60, 26), (cx + 40, 12), (cx - 40, 12), (60, 26), (-4, 14)], S[:4], base=.5)
    if e == 'fire':
        for x in (24, 616): c.tex = 'flame'; c.tube([(x, -4), (x + 2, 110), (x - 3, 210), (x, FLOOR + 12)], [8, 10, 9, 12], FIRE[1:6], True); c.tube([(x - 3, 0), (x + 1, 140), (x - 2, FLOOR)], [2.4, 3.4, 3], FIRE[4:], True); c.tex = 'stone'; [c.ball((x + s * 14 + 3 * sin(z * 3), z * 27), 7, 14, S[1:4]) for z in range(12) for s in (-1, 1)]
        c.tex = 'iron'
        for x, n in ((168, 9), (500, 7), (250, 4), (412, 5)): [c.tube([(x + 1.6 * sin(z), 14 + z * 9), (x + 1.6 * sin(z + 1), 21 + z * 9)], [2.1 if z % 2 else 1.3, 2.1 if z % 2 else 1.3], IRON) for z in range(n)]; c.poly([(x - 6, 14 + n * 9), (x + 6, 14 + n * 9), (x + 4, 24 + n * 9), (x - 4, 24 + n * 9)], IRON)
        c.tex = None; [c.tube(bend([(x, y0), (x + 14 * s, y0 + 16), (x + 6 * s, y0 + 34)], 4), np.linspace(.9, .3, 9), FIRE[2:5], True) for x, y0, s in ((140, 190, 1), (520, 130, -1), (486, 230, 1), (166, 90, -1))]
    if e == 'water':
        for x, w in ((22, 13), (618, 13), (cx - 74, 5), (cx + 74, 5)): c.tex = 'water'; [c.tube([(x + u * w, 10 if w > 9 else 92), (x + u * w + sin(u * 5) * 2, 160), (x + u * w * 1.2, FLOOR)], [w * .36] * 3, WAVE_[1 + n % 2:5 + n % 2], base=.44 + .1 * (n % 3)) for n, u in enumerate(np.linspace(-.8, .8, 5))]; c.tex = 'moss'; c.cloud([(x + z * w * .3, FLOOR - 2 - 3 * sin(z), 5) for z in range(-5, 6)], FOAM_, .5)
        c.tex = 'leaf'; [c.tube(bend([(x, FLOOR), (x + 8 * s, FLOOR - h * .5), (x - 4 * s, FLOOR - h)], 6), np.linspace(2.4, .4, 13), more(ramp('#0e3a44', '#1c5c60', '#38887c')), base=.5) for x, h, s in ((150, 60, 1), (158, 40, -1), (506, 70, -1), (516, 44, 1), (246, 34, 1), (408, 38, -1))]
        c.tex = None; [c.ball((x, y0), 3.6, 3, more(ramp('#94406a', '#cc6c8c', '#f0a8b4'))) for x, y0 in ((100, 286), (106, 290), (560, 284), (554, 290), (566, 291))]
    if e == 'grass':
        c.tex = 'bark'; [c.tube(bend([(x, -6), (x + 30 * s, 60), (x - 16 * s, 150), (x + 8 * s, h)], 9), np.linspace(w, 1, 28), THORN[:4], base=.5) for x, s, h, w in ((18, 1, 290, 11), (46, -1, 200, 7), (622, -1, 292, 11), (590, 1, 180, 7), (230, 1, 96, 5), (430, -1, 90, 5))]; c.tex = 'moss'
        [c.cloud([(x + z * 7, 20 + 5 * sin(z * 2 + x), 6 + 2 * sin(z)) for z in range(n)], GREEN[:5], .46) for x, n in ((70, 12), (250, 9), (420, 14))]; c.tex = 'leaf'; [c.tube(bend([(x, 22), (x + 5 * sin(x), 22 + h * .5), (x - 3, 22 + h)], 5), np.linspace(1.8, .5, 11), GREEN[1:5], base=.5) for x, h in ((84, 70), (96, 46), (132, 90), (262, 40), (300, 26), (438, 54), (470, 84), (510, 60), (530, 100))]
        [leaf(c, (x, 22 + h), 100, 9, 3, GREEN[1:]) for x, h in ((84, 60), (132, 84), (470, 76), (530, 92), (510, 52), (438, 44))]
    if e == 'wind': # open to the sky in places, hung with bells and flags
        BR = more(ramp('#4a2c14', '#8a5a24', '#c8943c', '#f0cc70', '#fff2c0')); FL = [more(ramp(*q)) for q in (('#3c2050', '#6c4088', '#a878bc', '#e0c0e4'), ('#5c5474', '#a498ac', '#e4d8d0', '#ffffff'), ('#6a3a18', '#b0702a', '#e6a83e', '#ffdc7e'))]
        for x, w in ((26, 15), (614, 15)): c.tex = None; c.poly([(x - w, FLOOR - 90), (x - w, 130), (x, 104), (x + w, 130), (x + w, FLOOR - 90)], ramp('#7a8cb0', '#a8b4c8', '#d8d4d0'), True); c.tex = 'moss'; c.cloud([(x + z * 6, FLOOR - 92 - 5 * abs(sin(z * 2)), 6) for z in range(-2, 3)], WAVE_[4:], .7)
        c.tex = 'iron'; c.tube(bend([(80, 34), (330, 60), (570, 34)], 12), [.9] * 25, BR[:3])
        for k, x in enumerate((104, 136, 164, 236, 268, 392, 424, 494, 526, 552)): y0 = 38 + 20 * (1 - abs(x - 325) / 245); c.tex = 'cloth'; c.poly([(x - 8, y0), (x + 8, y0), (x + 5 + 3 * sin(k), y0 + 26), (x + 1, y0 + 20), (x - 5 + 3 * sin(k), y0 + 27)], FL[k % 3], base=.54)
        c.tex = 'iron'; [(c.tube([(x, 26), (x, y0)], [.8, .8], BR[:2]), c.poly([(x - 3, y0), (x + 3, y0), (x + 8, y0 + 15), (x - 8, y0 + 15)], BR, base=.56), c.ball((x, y0 + 17), 2, 2, BR)) for x, y0 in ((150, 120), (180, 88), (478, 96), (512, 132))]
        c.tex = 'water'; [c.tube(bend([(x, y0), (x + 40, y0 - 8), (x + 84, y0 + 4), (x + 96, y0 - 10), (x + 82, y0 - 14)], 6), np.linspace(.5, 2, 25), L['glow'][1:], base=.6) for x, y0 in ((92, 226), (440, 246), (470, 190))]
    c.tex = 'stone' # the floor
    x = -10
    while x < W: w = r.integers(44, 84); c.poly([(x + 1, FLOOR), (x + w - 1, FLOOR), (x + w - 1, FLOOR + 13), (x + 1, FLOOR + 13)], S[1:], base=.66, tilt=(-.1, -.5)); x += w
    for j in range(3):
        x = -r.integers(0, 40)
        while x < W: w = r.integers(40, 70); c.poly([(x + 1, FLOOR + 14 + j * 17), (x + w - 1, FLOOR + 14 + j * 17), (x + w - 1, FLOOR + 30 + j * 17), (x + 1, FLOOR + 30 + j * 17)], S[:4], base=.36 - .09 * j); x += w
    c.poly([(26, FLOOR), (26, 226), (36, 208), (50, 202), (64, 208), (74, 226), (74, FLOOR)], S[2:], base=.6); c.tex = None; c.poly([(33, FLOOR), (33, 229), (41, 215), (50, 210), (59, 215), (67, 229), (67, FLOOR)], ramp('#a8c4c0', '#dcece0', '#ffffff'), True) # daylight, and the way out
    c.finish(.2, .2, .5); A = c.image(); A.alpha_composite(c.glow_image()); q = np.asarray(A.convert('RGB')).astype(float); yy, xx = np.mgrid[0:H, 0:W]; v = np.clip(1.16 - ((xx - cx) / 430) ** 2 - ((yy - 170) / 330) ** 2, .35, 1.1); v = np.floor(v * 9) / 9; Image.fromarray(np.clip(q * v[..., None], 0, 255).astype('u1')).save(f'{OUT}/hall_{e}.png', optimize=True)

STONE = more(ramp('#2a2428', '#4c4448', '#786c6c', '#a89c94', '#d8d0c0')); X, Y = 36, 66
def bowl(c, lit):
    c.tex = 'stone'; c.poly([(X - 13, Y), (X - 9, Y - 6), (X + 9, Y - 6), (X + 13, Y)], STONE); c.tube([(X, Y - 5), (X, Y - 24)], [5, 3.6], STONE); c.tex = 'iron'; c.tube([(X - 5, Y - 14), (X + 5, Y - 14)], [1.5, 1.5], BRASS); c.poly([(X - 17, Y - 36), (X + 17, Y - 36), (X + 11, Y - 25), (X + 4, Y - 21), (X - 4, Y - 21), (X - 11, Y - 25)], BRASS, base=.5); c.tube([(X - 18, Y - 36), (X + 18, Y - 36)], [1.8, 1.8], BRASS, base=.7); c.tex = None; [c.ball((X + u * 9, Y - 38), 5, 2.6, CHARR[:2] if not lit else FIRE[1:4], lit) for u in (-1, 0, 1)]
    if lit: [lick(c, (X + u * 8, Y - 38), -pi / 2 + u * .2, 25 - 10 * abs(u), 4.6, u * 3, FIRE[1:]) for u in (-1, 1, -.4, .5, 0)]
def pipe(c, kind, wet): # it runs up and down (straight), or from below to the right (a bend); turned by the game
    P = [(36, -4), (36, 76)] if kind == 0 else bend([(36, 76), (36, 36), (76, 36)], 8); c.tex = 'stone'; c.poly([(4, 4), (68, 4), (68, 68), (4, 68)], more(ramp('#1c2836', '#2c3e50', '#44586a', '#647c8a')), base=.34); c.tex = 'iron'; c.tube(P, [12] * len(P), BRASS, base=.5); c.tex = None; c.tube(P, [6.6] * len(P), ramp('#061018', '#0c1c28', '#142c3a')); c.tex = 'water'
    if wet: c.tube(P, [6] * len(P), WAVE_[1:], base=.56); c.tex = None; [c.ball(p, 1.6, 1.4, FOAM_, base=.7) for p in (P[1:-1:4] if kind else [(33, 16), (39, 34), (34, 52)])]
    c.tex = 'iron'; [c.tube([(36 + a * 30 + b * 14, 36 + b * 30 + a * 14), (36 + a * 30 - b * 14, 36 + b * 30 - a * 14)], [3.2, 3.2], BRASS, base=.56) for a, b in ([(0, 1), (0, -1)] if kind == 0 else [(0, 1), (1, 0)])]; [c.ball((8 + a * 56, 8 + b * 56), 2, 2, BRASS) for a in (0, 1) for b in (0, 1)]
def spring(c): c.tex = 'stone'; c.poly([(8, 12), (64, 8), (70, 36), (64, 64), (8, 60), (2, 36)], STONE, curve=True, base=.42); c.ball((40, 36), 17, 18, STONE[:3]); c.tex = None; c.ball((42, 36), 12, 13, ramp('#04080c', '#0a1420')); c.tex = 'water'; c.tube([(38, 36), (76, 36)], [6, 6], WAVE_[1:], base=.56); c.tex = None; [c.ball((44 + z * 7, 33 + z % 2 * 6), 1.8, 1.5, FOAM_) for z in range(4)]; [c.poly([(26 + s * 0, 36 + s * 20), (18, 36 + s * 30), (34, 36 + s * 26)], STONE[2:]) for s in (-1, 1)]
def basin(c, full):
    c.tex = 'stone'; c.poly([(4, 30), (68, 30), (60, 52), (46, 60), (26, 60), (12, 52)], STONE, base=.5); c.tube([(2, 30), (70, 30)], [3.4, 3.4], STONE, base=.62); c.tex = None; c.poly([(8, 27), (64, 27), (62, 32), (10, 32)], ramp('#0a1420', '#142838') if not full else WAVE_[2:], base=.6)
    if full: c.tex = 'water'; [c.tube(bend([(36, 28), (36 + s * 8, 4), (36 + s * 20, 26)], 6), np.linspace(3.4, 1, 13), FOAM_ if s % 2 else WAVE_[2:], base=.6) for s in (-1, 1, .4)]
    c.tex = None; emblem(c, 'water', 36, 45, 7, WAVE_[3:] if full else STONE[:2], full)
def wheel(c, a):
    c.tex = 'stone'; c.poly([(X - 11, Y), (X - 7, Y - 22), (X + 7, Y - 22), (X + 11, Y)], STONE); c.tex = 'iron'; m = (X, Y - 32); [c.tube([(m[0] + cos(a + z * pi / 3) * 17, m[1] + sin(a + z * pi / 3) * 17), (m[0] - cos(a + z * pi / 3) * 17, m[1] - sin(a + z * pi / 3) * 17)], [2, 2], BRASS) for z in range(3)]; c.tube([(m[0] + cos(t) * 14, m[1] + sin(t) * 14) for t in np.linspace(0, 2 * pi, 25)], [2.4] * 25, BRASS); c.ball(m, 4.4, 4.4, BRASS, base=.7); [c.ball((m[0] + cos(a + z * pi / 3) * 18, m[1] + sin(a + z * pi / 3) * 18), 2.2, 2.2, BRASS, base=.7) for z in range(6)]
def pod(c, hit):
    c.tex = 'bark'; [c.tube(bend([(X, Y), (X + s * 9, Y - 6), (X + s * 19, Y)], 4), np.linspace(3, .6, 9), THORN) for s in (-1, 1)]; c.tube(bend([(X, Y), (X + 4, Y - 10), (X, Y - 20)], 4), np.linspace(3.6, 2.6, 9), GREEN[:5]); c.tex = 'leaf'
    if not hit: c.poly([(X - 12, Y - 24), (X - 13, Y - 34), (X, Y - 52), (X + 13, Y - 34), (X + 12, Y - 24), (X, Y - 17)], more(PINK), curve=True, base=.5); [c.poly([(X + s * 2, Y - 17), (X + s * 14, Y - 24), (X + s * 12, Y - 38), (X + s * 4, Y - 28)], GREEN[1:], curve=True) for s in (-1, 1)]; c.tex = None; [c.ball((X + u, Y - v), 1.4, 1.4, ramp('#ffd88a', '#fff6d0'), True) for u, v in ((-4, 34), (4, 38), (0, 28))]
    else: [c.poly([(X, Y - 20), (X + u * 12 - 4, Y - 30 + abs(u) * 6), (X + u * 24, Y - 34 + abs(u) * 14), (X + u * 12 + 4, Y - 24 + abs(u) * 6)], more(PINK), curve=True) for u in (-1, -.5, 0, .5, 1)]; c.ball((X, Y - 23), 4, 3, ramp('#c88a3a', '#f0c060', '#fff0b0'))
def flower(c, open_): # what you climb for
    c.tex = 'bark'; c.tube(bend([(X, Y), (X - 7, Y - 14), (X, Y - 28)], 5), np.linspace(3, 2, 11), GREEN[:5]); c.tex = 'leaf'; [leaf(c, (X - 3, Y - 11), s * 60, 15, 4.4, GREEN[1:]) for s in (-1, 1)]; c.tex = None; G = more(ramp('#8a4a1c', '#d08a2c', '#ffc84a', '#ffec9c', '#fffdf0')); k = 1 if open_ else .5
    for n, l in ((9, 23), (7, 16)): [c.poly([(X, Y - 32), (X + cos(a) * l * .55 - sin(a) * 4 * k, Y - 32 + sin(a) * l * .55 + cos(a) * 4 * k), (X + cos(a) * l * k, Y - 32 + sin(a) * l * k), (X + cos(a) * l * .55 + sin(a) * 4 * k, Y - 32 + sin(a) * l * .55 - cos(a) * 4 * k)], G[(1 if l < 20 else 0):], open_) for a in np.arange(n) * 2 * pi / n + l]
    c.ball((X, Y - 32), 5, 5, ramp('#ffffff', '#fff6d0'), True)
def stand(c): # where what you have earned appears
    c.tex = 'stone'; [c.poly([(X - a, Y - b), (X + a, Y - b), (X + a, Y - b - 6), (X - a, Y - b - 6)], STONE, base=.6) for a, b in ((30, 0), (24, 6), (18, 12))]; c.tube([(X, Y - 18), (X, Y - 32)], [8, 7], STONE); c.poly([(X - 13, Y - 38), (X + 13, Y - 38), (X + 9, Y - 31), (X - 9, Y - 31)], STONE, base=.64); c.tex = None; c.tube([(X - 9, Y - 24), (X + 9, Y - 24)], [1, 1], BRASS)
CELLS = [lambda c: bowl(c, 0), lambda c: bowl(c, 1), lambda c: pipe(c, 0, 0), lambda c: pipe(c, 1, 0), lambda c: pipe(c, 0, 1), lambda c: pipe(c, 1, 1), spring, lambda c: basin(c, 0), lambda c: basin(c, 1), lambda c: wheel(c, 0), lambda c: wheel(c, .35), lambda c: wheel(c, .7), lambda c: pod(c, 0), lambda c: pod(c, 1), lambda c: flower(c, 0), lambda c: flower(c, 1), stand]
def slabs(): # stone to stand on (96 x 30), a leaf to stand on (96 x 30, stem and all), and the frame of a glass column (44 x 150)
    A = Image.new('RGBA', (96 * 2 + 48, 150)); c = Canvas(96, 30); c.tex = 'stone'; c.poly([(2, 4), (94, 4), (90, 12), (74, 17), (48, 20), (20, 17), (6, 12)], STONE, base=.5); [c.poly([(3 + z * 23, 2), (25 + z * 23, 2), (25 + z * 23, 9), (3 + z * 23, 9)], STONE[1:], base=.66) for z in range(4)]; c.finish(); A.paste(c.image(), (0, 0))
    c = Canvas(96, 30); c.tex = 'bark'; c.tube(bend([(48, 30), (44, 16), (48, 8)], 5), np.linspace(4, 3, 11), GREEN[:5]); c.tex = 'leaf'; c.poly([(2, 6), (24, 2), (48, 4), (72, 2), (94, 6), (76, 12), (48, 14), (20, 12)], GREEN[1:], base=.6, axis=((2, 6), (94, 6))); c.tex = None; c.tube([(5, 6), (48, 6.6), (91, 6)], [.5, 1, .5], GREEN[4:]); [c.tube([(48 + s * u, 6.4), (48 + s * (u + 9), 11)], [.6, .4], GREEN[:2]) for u in (4, 14, 24, 34) for s in (-1, 1)]; c.finish(); A.paste(c.image(), (96, 0))
    c = Canvas(48, 150); c.tex = 'iron'; [c.poly([(4, a), (44, a), (40, b), (8, b)], BRASS, base=.56) for a, b in ((4, 12), (146, 136))]; [c.tube([(x, 10), (x, 138)], [2, 2], BRASS) for x in (8, 40)]; [c.tube([(8, y), (14, y)], [1, 1], BRASS) for y in (42, 73, 104)]; c.finish(); A.paste(c.image(), (192, 0)); return A

if __name__ == '__main__':
    if sys.argv[1:] == ['new']: # two rooms with the same stones in them, in another light, and with another sign over the way
        from bolts import VOLT, DARK
        from crests import crest
        for e, of, dark_, mid, lit in (('volt', 'wind', (30, 20, 14), (150, 104, 52), (255, 226, 130)), ('dark', 'fire', (9, 5, 18), (72, 44, 112), (196, 150, 240))):
            q = np.asarray(Image.open(f'{OUT}/hall_{of}.png').convert('RGB')).astype(float); l = q.mean(-1) / 255; l = np.clip((l - l.min()) / (np.percentile(l, 99.5) - l.min()), 0, 1)[..., None]; a, b, c_ = (np.array(v, float) for v in (dark_, mid, lit)); im = Image.fromarray(np.where(l < .5, a + (b - a) * l * 2, b + (c_ - b) * (l * 2 - 1)).clip(0, 255).astype('u1')).convert('RGBA')
            z = Canvas(150, 150); z.tex = None; z.ball((75, 75), 58, 58, (VOLT if e == 'volt' else DARK)[:2], base=.4); crest(z, e, 75, 75, 46); z.finish(); im.alpha_composite(z.image(), (255, 40)); im.alpha_composite(z.glow_image(), (255, 40)); im.save(f'{OUT}/hall_{e}.png', optimize=True)
    elif len(sys.argv) > 1: [room(e) for e in sys.argv[1:]]
    else:
        A = Image.new('RGBA', (72 * len(CELLS), 72))
        for i, fn in enumerate(CELLS): c = Canvas(72, 72); fn(c); c.finish(); im = c.image(); im.alpha_composite(c.glow_image()); A.paste(im, (i * 72, 0))
        A.save(f'{OUT}/hall.png', optimize=True); slabs().save(f'{OUT}/hall_slabs.png', optimize=True); print(A.size)
