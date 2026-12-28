"""
Paints the scenery: assets/scenery/<land>_<layer>.png. Every layer repeats sideways.
sky, far, mid, near: behind the fight, each closer and darker. The floor is build_ground.py's. slab: a floating ledge. fore: dark leaves in front.
Usage: python tools/build_scenery.py [land ...]
"""
import math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from pixels import fbm, ramp, rgb, HASH
import rough

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'scenery'); W = 1280; H = 360


class Layer:
    """A picture that wraps left to right."""
    def __init__(self, w=W, h=H): self.w, self.h = w, h; self.c = np.zeros((h, w, 3)); self.a = np.zeros((h, w), bool)
    def put(self, xs, ys, cols):
        xs = np.asarray(xs).astype(int) % self.w; ys = np.asarray(ys).astype(int); k = (ys >= 0) & (ys < self.h); self.c[ys[k], xs[k]] = np.broadcast_to(cols, (len(xs), 3))[k]; self.a[ys[k], xs[k]] = True
    def limb(self, a, b, ra, rb, ram, seed=0, bark=.16):
        """A branch or root: lit along its upper left, streaked along its length."""
        a, b = np.array(a, float), np.array(b, float); r = max(ra, rb); x0, y0 = int(min(a[0], b[0]) - r - 1), int(min(a[1], b[1]) - r - 1); yy, xx = np.mgrid[y0:int(max(a[1], b[1]) + r + 2), x0:int(max(a[0], b[0]) + r + 2)]
        d = b - a; L = max(1e-6, d @ d); t = np.clip(((xx + .5 - a[0]) * d[0] + (yy + .5 - a[1]) * d[1]) / L, 0, 1); R = ra + (rb - ra) * t; ex, ey = xx + .5 - a[0] - d[0] * t, yy + .5 - a[1] - d[1] * t; m = np.hypot(ex, ey) <= np.maximum(R, .55)
        n = HASH[(yy * 2 + seed) % 256, (xx * 2) % 256]; tone = .45 - .42 * (ex * .5 + ey * .8) / np.maximum(R, 1) + (n - .5) * bark; self.put(xx[m], yy[m], ram[np.clip((tone[m] * len(ram)).astype(int), 0, len(ram) - 1)])
    def image(self): return Image.fromarray(np.dstack([np.clip(self.c, 0, 255), self.a * 255]).astype('u1'), 'RGBA')


def branch(L, r, p, ang, n, rad, ram, turn=22, fork=.24, lift=0, depth=0):
    """A crooked branch that keeps forking, thinner each time."""
    p = np.array(p, float)
    for i in range(n):
        ang += r.uniform(-turn, turn) + lift; g = math.radians(ang); q = p + np.array([math.sin(g), -math.cos(g)]) * r.uniform(5, 9); k = 1 - i / n; L.limb(p, q, max(.5, rad * k), max(.5, rad * (k - 1 / n)), ram, int(p[0]))
        if depth < 3 and r.random() < fork: branch(L, r, q, ang + r.choice([-1, 1]) * r.uniform(28, 62), int(n * r.uniform(.4, .75)), rad * k * .62, ram, turn, fork, lift, depth + 1)
        p = q


def trunk(L, r, x, wide, ram, top=-10, foot=H, twigs=6, flare=1.7, side=1):
    """An old trunk: ridged bark, light on one flank, roots that spread, crooked bare branches."""
    ph = r.uniform(0, 9); ys = np.arange(max(0, top), foot); sway = np.sin(ys / 47 + ph) * wide * .12 + np.sin(ys / 19 + ph) * wide * .04; w = wide * (1 + (flare - 1) * np.clip((ys - foot + 70) / 70, 0, 1) ** 2.2) / 2
    for _ in range(twigs): y = r.uniform(20, foot - 90); s = r.choice([-1, 1]); branch(L, r, (x + s * wide * .4, y), s * r.uniform(50, 84), int(r.integers(8, 17)), wide * .11 + 1.2, ram, lift=-s * 1.6)
    for y, sw, hw in zip(ys, sway, w):
        xs = np.arange(int(x + sw - hw), int(x + sw + hw) + 1); u = (xs - x - sw) / hw; ridge = np.sin(u * 7 + math.sin(y / 23 + ph) * 1.6 + ph) * .6
        n = HASH[(y // 3 * 2 + int(ph * 30)) % 256, (xs * 2 + (y // 7)) % 256]; tone = .40 - side * u * .34 - (np.abs(u) > .86) * .15 + ridge * .17 + (n - .5) * .2; L.put(xs, np.full(len(xs), y), ram[np.clip((tone * len(ram)).astype(int), 0, len(ram) - 1)])


def leaves(L, r, cx, cy, rx, ry, ram, n=None, size=4.4):
    """A mass of leaves: dark at the back and underneath, light dabs on top."""
    n = n or int(rx * ry * .16)
    for i in range(n):
        a = r.uniform(0, 2 * math.pi); q = math.sqrt(r.random()); x, y = cx + math.cos(a) * rx * q, cy + math.sin(a) * ry * q; lit = .52 - (y - cy) / ry * .34 - (x - cx) / rx * .12 + r.uniform(-.1, .08); lit *= .35 + .65 * min(1, i / n * 1.6)
        k = max(1, int(r.uniform(.6, 1.2) * size)); col = ram[int(np.clip(lit * len(ram), 0, len(ram) - 1))]; xs, ys = zip(*[(x + a, y + b) for a in range(k + 1) for b in range(k) if k < 3 or (a, b) not in ((0, 0), (k, 0), (0, k - 1), (k, k - 1))]); L.put(xs, ys, col)


def fern(L, r, x, y, h, ram, n=9, bend=1.0):
    """Arching blades from one root."""
    for i in range(n):
        s = (i / (n - 1) - .5) * 2 * bend + r.uniform(-.12, .12); L0 = h * r.uniform(.7, 1.1); lit = r.integers(1, len(ram)); px, py = x, y
        for j in range(int(L0)): t = j / L0; qx, qy = x + s * L0 * .8 * t, y - L0 * (t - .62 * abs(s) * t * t); L.put([qx], [qy], ram[max(0, lit - (1 if t < .4 else 0))]); L.put([qx + (1 if s > 0 else -1) * (j % 3 == 0)], [qy + 1], ram[max(0, lit - 1)]) if j % 3 == 0 else None


def mist(L, col, y0, y1, k): t = np.clip((np.arange(L.h) - y0) / (y1 - y0), 0, 1)[:, None, None] * k; L.c = L.c * (1 - t) + rgb(col) * t
def stones(w, h, seed, size=(25, 14)):
    """Rounded cobbles packed together: returns (shade 0..1, gap mask); wraps across."""
    r = np.random.default_rng(seed); nx, ny = w // size[0], h // size[1] + 2; gx = (np.arange(nx) + .5) * w / nx; P = np.array([((gx[i] + (j % 2) * size[0] / 2 + r.uniform(-3, 3)) % w, (j - .3) * size[1] + r.uniform(-2, 2)) for j in range(ny) for i in range(nx)])
    yy, xx = np.mgrid[0:h, 0:w]; d1 = np.full((h, w), 1e9); d2 = d1.copy(); dy = np.zeros((h, w)); dx = dy.copy()
    for px, py in P: ax = (xx - px + w / 2) % w - w / 2; ay = yy - py; d = np.hypot(ax / size[0], ay / size[1]); n = d < d1; d2 = np.where(n, d1, np.minimum(d2, d)); dy = np.where(n, ay, dy); dx = np.where(n, ax, dx); d1 = np.where(n, d, d1)
    return .56 - dy / size[1] * .62 - dx / size[0] * .22, (d2 - d1) < .13


def mistband(land):
    """A slow bank of mist, 640 wide, four clear steps from nothing to faint."""
    n = fbm(640, 120, 150, 34, land['seed'] + 31, 4); y = np.arange(120)[:, None]; a = np.clip((n - .34) * 1.9, 0, 1) * np.clip(y / 46, 0, 1) * np.clip((120 - y) / 40, 0, 1); a = np.floor(a * 5) / 5 * 92; c = np.broadcast_to(rgb(land['mist']) * .7 + 70, (120, 640, 3)); return Image.fromarray(np.dstack([np.clip(c, 0, 255), a]).astype('u1'), 'RGBA')


def slab(land):
    L = Layer(132, 60); r = np.random.default_rng(land['seed'] + 9); T = 16; st, moss, earth = land['stone'], land['moss'], land['earth']; s, gap = stones(132, 44, land['seed'] + 2, (26, 13))
    for x in range(3, 129): 
        d = int(15 + 13 * math.sin(math.pi * x / 132) ** .7 + r.uniform(-3, 3)); d = min(d, int(min(x - 1, 131 - x) * 2.2) + 3)
        for y in range(d): t = np.clip(s[y, x] - y / 60, 0, .99); L.put([x], [T + y], earth[0] if gap[y, x] or y >= d - 1 else st[int(t * len(st))])
        for y in range(int(r.uniform(2, 5) + 3 * math.sin(x / 5) ** 2)): L.put([x], [T + y - 1], moss[int(np.clip((.85 - y * .12) * len(moss), 0, len(moss) - 1))])
    for _ in range(12): fern(L, r, r.uniform(8, 124), T, r.uniform(4, 11), moss, 5, .8)
    for _ in range(9): x = r.uniform(14, 118); branch(L, r, (x, T + 20), 180, int(r.integers(2, 4)), 1, land['root'], 18, .2)
    return L


def sky(land):
    c = [rgb(h) for h in land['sky']]; y = np.linspace(0, len(c) - 1.001, H); n = fbm(W, H, 190, 46, land['seed'], 4); t = np.clip(y[:, None] + (n - .5) * land.get('cloud', 1.1), 0, len(c) - 1.001); q = np.floor(t * 4) / 4; i = q.astype(int).clip(0, len(c) - 2); f = np.clip(q - i, 0, 1)[..., None]; C = np.array(c); L = Layer(); L.c = C[i] * (1 - f) + C[i + 1] * f; L.a[:] = True; return L


def forest(land):
    r = np.random.default_rng(land['seed']); f, m, n = land['bark']; F, M, N = Layer(), Layer(), Layer()
    for i in range(15): trunk(F, r, i * W / 15 + r.uniform(-26, 26), r.uniform(26, 52), f, twigs=3, foot=330)
    mist(F, land['mist'], 60, 330, .85)
    for i in range(9): trunk(M, r, i * W / 9 + r.uniform(-34, 34), r.uniform(30, 50), m, twigs=7, foot=330)
    for _ in range(16): leaves(M, r, r.uniform(0, W), r.uniform(-14, 22), r.uniform(40, 80), r.uniform(16, 30), land['leaf'][0])
    mist(M, land['mist'], 180, 350, .55)
    for i in range(4): trunk(N, r, i * W / 4 + r.uniform(40, 200), r.uniform(44, 66), n, twigs=8, foot=330, flare=2.1)
    for _ in range(9): leaves(N, r, r.uniform(0, W), r.uniform(-20, 6), r.uniform(50, 96), r.uniform(16, 28), land['leaf'][1])
    for _ in range(90): fern(N, r, r.uniform(0, W), 318, r.uniform(12, 30), land['fern'][r.integers(0, len(land['fern']))], 9)
    return dict(far=F, mid=M, near=N)


def ridge(L, ram, y0, amp, seed, sx, jag=.5, lit=.5):
    """Mountains or cave rock: crags with a lit flank."""
    h = y0 - fbm(W, 1, sx, 1, seed, 5)[0] * amp; n = fbm(W, H, sx * .22, 26, seed + 1, 4); yy = np.arange(H)[:, None]; m = yy >= h; dn = np.roll(n, 3, 1) - n; tone = np.clip(lit + dn * 5 * jag - (yy - h) / 420 + (HASH[(yy // 2) % 256, (np.arange(W)[None] // 2) % 256] - .5) * .12, 0, .99); L.c[m] = ram[(tone * len(ram)).astype(int)][m]; L.a |= m


def cave(land):
    r = np.random.default_rng(land['seed']); f, m, n = land['bark']; F, M, N = Layer(), Layer(), Layer(); ridge(F, f, 300, 170, 3, 150)
    def spike(L, ram, x, y, L_, w, up):
        for i in range(int(L_)): t = i / L_; hw = w * (1 - t) ** 1.4 + .6; xs = np.arange(int(x - hw), int(x + hw) + 1); u = (xs - x) / hw; tone = .5 - u * .4 + (HASH[(i // 2 * 2) % 256, xs % 256] - .5) * .4 + math.sin(i / 5) * .08; L.put(xs, np.full(len(xs), y - i if up else y + i), ram[np.clip((tone * len(ram)).astype(int), 0, len(ram) - 1)])
    for _ in range(40): spike(F, f, r.uniform(0, W), -2, r.uniform(20, 110), r.uniform(6, 16), False)
    mist(F, land['mist'], 60, 330, .8)
    def pillar(L, ram, x, y, w, h):
        for j in range(h): xs = np.arange(int(x - w / 2), int(x + w / 2)); u = (xs - x) / w * 2; tone = .46 - u * .3 + np.sin(u * 13) * .16 + (HASH[(j // 3 * 2) % 256, xs * 2 % 256] - .5) * .34 - (j % 26 < 2) * .3; L.put(xs, np.full(len(xs), y - j), ram[np.clip((tone * len(ram)).astype(int), 0, len(ram) - 1)])
        for j in range(8): xs = np.arange(int(x - w * .72), int(x + w * .72)); L.put(xs, np.full(len(xs), y - h - j), ram[min(len(ram) - 1, 1 + j // 3)])
    for i in range(7): x = i * W / 7 + r.uniform(-40, 40); pillar(M, m, x, 330, r.uniform(20, 32), int(r.uniform(90, 230)))
    for i in range(3): # broken arches
        x = i * W / 3 + 130; 
        for a in np.linspace(math.pi, math.pi * r.uniform(1.6, 2), 60): p = (x + math.cos(a) * 62, 180 + math.sin(a) * 62); M.limb(p, (p[0] + 2, p[1]), 9, 9, m, int(a * 40), .15)
        pillar(M, m, x - 62, 330, 20, 150)
    for _ in range(24): spike(M, m, r.uniform(0, W), -2, r.uniform(30, 120), r.uniform(7, 18), False)
    for _ in range(14): spike(M, m, r.uniform(0, W), 332, r.uniform(16, 60), r.uniform(7, 15), True)
    mist(M, land['mist'], 170, 350, .5)
    for _ in range(12): spike(N, n, r.uniform(0, W), -2, r.uniform(40, 150), r.uniform(12, 26), False)
    for _ in range(9): spike(N, n, r.uniform(0, W), 332, r.uniform(24, 80), r.uniform(11, 20), True)
    for _ in range(70): x = r.uniform(0, W); h = r.uniform(20, 70); ram = land['fern'][r.integers(0, len(land['fern']))]; [N.limb((x + math.sin(j / 6 + x) * 3, 320 - j), (x + math.sin((j + 2) / 6 + x) * 3, 318 - j), 1.3, 1.2, ram, int(x)) for j in range(0, int(h), 2)]
    return dict(far=F, mid=M, near=N)


def waste(land):
    r = np.random.default_rng(land['seed']); f, m, n = land['bark']; F, M, N = Layer(), Layer(), Layer(); ridge(F, f, 300, 260, 11, 210, 1.1); mist(F, land['mist'], 130, 320, .75); ridge(M, m, 330, 130, 12, 110, 1); mist(M, land['mist'], 220, 350, .5)
    for i in range(7): x = i * W / 7 + r.uniform(-50, 50); branch(M, r, (x, 326), r.uniform(-14, 14), 14, 8, m, 13, .34)
    for i in range(6): x = i * W / 6 + r.uniform(-60, 60); branch(N, r, (x, 328), r.uniform(-18, 18), 17, 11, n, 14, .36)
    ridge(N, n, 330, 34, 14, 60, 1); 
    for _ in range(46): fern(N, r, r.uniform(0, W), 318, r.uniform(9, 24), land['fern'][r.integers(0, len(land['fern']))], 7)
    return dict(far=F, mid=M, near=N)


def ruins(land):
    d = cave(land); r = np.random.default_rng(40); F = Layer(); f, m, n = land['bark']; ridge(F, f, 310, 130, 21, 170, .8)
    for i in range(6): # towers of the old citadel
        x = i * W / 6 + r.uniform(-30, 60); w = r.uniform(26, 52); h = int(r.uniform(120, 250))
        for j in range(h): hw = w / 2 * (1 - .22 * j / h) + (3 if j % 44 < 4 else 0); xs = np.arange(int(x - hw), int(x + hw)); u = (xs - x) / hw; t = .5 - u * .36 + (HASH[(j // 4 * 2) % 256, (xs // 3 * 3) % 256] - .5) * .34; L_ = f[np.clip((t * len(f)).astype(int), 0, len(f) - 1)]; F.put(xs, np.full(len(xs), 320 - j), L_)
        for j in range(int(w)): hw = (w - j) * .5; xs = np.arange(int(x - hw), int(x + hw) + 1); F.put(xs, np.full(len(xs), 320 - h - j), f[2 if j % 5 else 1])
        for k in range(3): F.put([x + a for a in range(-2, 2)] * 9, [320 - h * .8 + k * 40 + b for b in range(9) for _ in range(4)], rgb(land['window']))
    mist(F, land['mist'], 120, 330, .7); d['far'] = F
    for L in (d['mid'], d['near']): L.a[:170][L.a[:170] & (np.arange(170)[:, None] < 150)] = False  # open to the sky: no cave roof
    return d


def puff(L, r, x, y, w, h, ram, n=None):
    """A bank of cloud: round on top, flat and shaded beneath, in a few clean tones."""
    n = n or int(w / 9); B = [(x + (i / (n - 1) - .5) * w + r.uniform(-4, 4), y - h * (.18 + .5 * math.sin(math.pi * i / (n - 1)) * r.uniform(.6, 1.1)), h * (.24 + .3 * math.sin(math.pi * i / (n - 1)) * r.uniform(.7, 1.1))) for i in range(n)]; x0, x1 = int(x - w * .62), int(x + w * .62); yy, xx = np.mgrid[int(y - h * 1.3):int(y + 1), x0:x1]; best = np.full(xx.shape, 9e9); lit = np.zeros(xx.shape)
    for bx, by, br in B: d = np.hypot(xx - bx, (yy - by) * 1.12) / br; k = d < best; best = np.where(k, d, best); lit = np.where(k, (-.45 * (xx - bx) - .85 * (yy - by)) / br, lit)
    m = (best <= 1) | ((yy > y - h * .2) & (np.abs(xx - x) < w * .46)); t = np.clip(.52 + .4 * np.where(best <= 1, lit, -.8) - (yy - (y - h * .6)) / h * .34, 0, .99); L.put(xx[m], yy[m], ram[(t[m] * len(ram)).astype(int)])


def heavens(land):
    """Islands that never came down, and the temple of whoever lived on them."""
    r = np.random.default_rng(land['seed']); f, m, n = land['bark']; F, M, N = Layer(), Layer(), Layer(); cl = land['cloud_']
    def isle(L, ram, x, y, w, h, gr):
        for q in range(int(-w / 2), int(w / 2)): u = q / (w / 2); d = h * (1 - abs(u) ** 1.6) * (.7 + .3 * math.sin(q * .31 + x)) + 3; ys = np.arange(int(y), int(y + d)); t = np.clip(.62 - u * .26 - (ys - y) / h * .4 + (HASH[(ys // 2 * 2) % 256, int(x + q) // 2 % 256] - .5) * .3, 0, .99); L.put(np.full(len(ys), x + q), ys, ram[(t * len(ram)).astype(int)]); g = int(3 + 3 * abs(math.sin(q * .7 + x))); L.put([x + q] * g, [y - 1 + k for k in range(g)], gr[2 if q % 3 else 3])
    def column(L, ram, x, y, w, h):
        for j in range(h): xs = np.arange(int(x - w / 2), int(x + w / 2)); u = (xs - x) / w * 2; t = np.clip(.62 - u * .3 + np.sin(u * 12) * .14 - (j % 30 < 2) * .2, 0, .99); L.put(xs, np.full(len(xs), y - j), ram[(t * len(ram)).astype(int)])
        for j in range(7): xs = np.arange(int(x - w * .72), int(x + w * .72)); L.put(xs, np.full(len(xs), y - h - j), ram[min(len(ram) - 1, 2 + j // 3)])
    for i in range(9): puff(F, r, i * W / 9 + r.uniform(-40, 40), 344, r.uniform(170, 260), r.uniform(90, 200), cl * .97)
    for i in range(7): isle(F, f, i * W / 7 + r.uniform(-50, 50), r.uniform(80, 210), r.uniform(60, 120), r.uniform(24, 50), land['moss'] * .8 + 40)
    mist(F, land['mist'], 60, 330, .45)
    for i in range(5):
        x, y, w = i * W / 5 + r.uniform(-40, 60), r.uniform(150, 235), r.uniform(120, 190); isle(M, m, x, y, w, r.uniform(50, 86), land['moss']); [column(M, m, x + (k - 1) * w * .26, y, r.uniform(11, 15), int(r.uniform(24, 84))) for k in range(3)]
    for i in range(11): puff(M, r, i * W / 11 + r.uniform(-30, 30), 336, r.uniform(150, 240), r.uniform(44, 80), cl)
    for i in range(3): x = i * W / 3 + r.uniform(60, 240); column(N, n, x, 330, 30, int(r.uniform(150, 230))); column(N, n, x + 74, 330, 26, int(r.uniform(50, 110)))
    for i in range(13): puff(N, r, i * W / 13 + r.uniform(-30, 30), 344, r.uniform(130, 220), r.uniform(26, 52), cl * .93)
    for _ in range(50): fern(N, r, r.uniform(0, W), 322, r.uniform(10, 24), land['fern'][r.integers(0, len(land['fern']))], 7)
    return dict(far=F, mid=M, near=N)


def fore(land):
    L = Layer(W, 90); r = np.random.default_rng(land['seed'] + 20)
    for _ in range(26): x = r.uniform(0, W); fern(L, r, x, 92, r.uniform(26, 62), land['fore'], 13, 1.1); leaves(L, r, x, 90, r.uniform(16, 40), r.uniform(8, 18), land['fore'], size=3)
    return L


LANDS = dict(
    gloam=dict(make=forest, seed=1, sky=['#223b3c', '#35565a', '#4c7274', '#4a6c6a', '#2c4646'], mist='#4d6c6c', bark=(ramp('#2a4145', '#324b4f', '#3a5659', '#456466'), ramp('#151b20', '#1f282c', '#2b3638', '#3b4745', '#50594f'), ramp('#0c0b10', '#17141a', '#251f23', '#372d2d', '#4c3f38')),
        leaf=(ramp('#121d1e', '#1a2a28', '#273a31', '#3a4d38'), ramp('#0b1213', '#131f1c', '#1f2f26', '#33432e', '#4d5836')), fern=(ramp('#151f1a', '#26351f', '#414e28', '#666a34'), ramp('#1c1614', '#3a2a1c', '#5e4326', '#865f30'), ramp('#10201f', '#1b3530', '#2f5043', '#4a6e58')),
        stone=ramp('#141a22', '#222d36', '#36464b', '#54685f', '#7f9484', '#aebda4'), moss=ramp('#17211a', '#2a3820', '#46522a', '#6b7038', '#949250'), earth=ramp('#0a090f', '#110f17', '#19161f', '#241e27'), root=ramp('#1d1820', '#332a30', '#4a3d3e'), fore=ramp('#05070a', '#090d10', '#0e1516', '#141f1d')),
    hollow=dict(make=cave, seed=2, sky=['#0b1530', '#142a50', '#1f4a72', '#2b6484', '#1a3c5c'], mist='#235a78', bark=(ramp('#173354', '#1c3d60', '#23496c', '#2d5a7a'), ramp('#0d1a34', '#132746', '#1c385a', '#294e70', '#3f6c86'), ramp('#070c1c', '#0d162c', '#152440', '#213a56', '#365a70')), leaf=None,
        fern=(ramp('#10283a', '#1a4452', '#2c6a6c', '#4f9a8c'), ramp('#2a1838', '#4a2650', '#7a3c68', '#a85e80'), ramp('#0e2a44', '#1a4a6a', '#2c7090', '#58a6b4')), stone=ramp('#0c1428', '#16243e', '#254058', '#3c6474', '#649094', '#9cc0b4'), moss=ramp('#0e2430', '#183c44', '#28605c', '#4a8a78', '#84b89a'), earth=ramp('#060814', '#0a0e1e', '#10162a', '#182238'), root=ramp('#142038', '#22365a', '#345078'), fore=ramp('#03050e', '#060a18', '#0a1122', '#0f1a30')),
    cinder=dict(make=waste, seed=3, sky=['#4a2030', '#8a3a30', '#c8683a', '#e8a050', '#a8583c'], cloud=1.6, mist='#c07848', bark=(ramp('#7a4038', '#91503f', '#a86448', '#c98456'), ramp('#3a1e26', '#50292b', '#6c3a32', '#8e5240', '#b47450'), ramp('#160d14', '#25141a', '#3a2022', '#56302a', '#7a4836')), leaf=None,
        fern=(ramp('#2a1618', '#4a2820', '#74462a', '#a87440'), ramp('#24141a', '#40202a', '#643230', '#8c4c3a')), stone=ramp('#1c1218', '#321e22', '#523230', '#7a4e40', '#a87858', '#d8ae7c'), moss=ramp('#2a181a', '#4a2a22', '#74442c', '#a4683a', '#d09a54'), earth=ramp('#0d080d', '#170e14', '#22141a', '#321e20'), root=ramp('#30181c', '#7a2c1c', '#d8622a'), fore=ramp('#08050a', '#0f080d', '#180d12', '#231418'), tuft=90),
    spire=dict(make=ruins, seed=4, sky=['#14102a', '#2a1e46', '#4a3060', '#744868', '#3c2a4c'], cloud=1.4, mist='#503a62', window='#e8b868', bark=(ramp('#2c2446', '#352b52', '#41345e', '#54426e'), ramp('#171228', '#231b38', '#33284a', '#4a3a5e', '#6a5474'), ramp('#0a0814', '#120e20', '#1d1730', '#2e2542', '#483a58')), leaf=None,
        fern=(ramp('#1a1428', '#2e2240', '#4c385a', '#755878'), ramp('#201820', '#3c2c30', '#5e4840', '#8a6e54')), stone=ramp('#120f1e', '#221c32', '#3a3048', '#5c4e64', '#8a7a86', '#c0b0a8'), moss=ramp('#1c1628', '#30263c', '#4c3e52', '#73606c', '#a48e88'), earth=ramp('#08060f', '#0e0b18', '#161122', '#211a30'), root=ramp('#201830', '#3a2c4c', '#5a4668'), fore=ramp('#04030a', '#080612', '#0e0a1a', '#151024'), cob=(34, 15), tuft=70),
    sky=dict(make=heavens, seed=6, sky=['#4c74a8', '#7ca4c8', '#b8c8d4', '#f0d8bc', '#f4c49c'], cloud=.9, mist='#e8d4c4', cloud_=ramp('#a8a0c0', '#c8bcd0', '#e4d8dc', '#f8ecdf', '#fffaf0'), bark=(ramp('#8c98b8', '#a0a8c0', '#b8b8c8', '#d0c8cc'), ramp('#6a6888', '#86809c', '#a8a0ac', '#ccc0bc', '#ecdcc8'), ramp('#54506e', '#726a84', '#968a98', '#bcaca8', '#e0ccb4')), leaf=None,
        fern=(ramp('#6a5a48', '#94804e', '#c4a858', '#ecd488'), ramp('#5c5878', '#8078a0', '#b0a0c4', '#dccce0')), stone=ramp('#4a4666', '#6c6684', '#948c9c', '#bcb0b0', '#dcd0c0', '#f8ecd8'), moss=ramp('#6e5c40', '#94803e', '#c0a044', '#e4c860', '#f8e898'), earth=ramp('#c8b8c8', '#d8cad2', '#e8dcdc', '#f4ece4'), root=ramp('#b0a0b8', '#c4b4c0', '#d8c8cc'), fore=ramp('#8c84a4', '#a49cb4', '#c0b4c4', '#d8ccd0'), cob=(28, 15), tuft=130))


def build(name):
    land = LANDS[name]; L = dict(sky=sky(land), **land['make'](land), slab=slab(land), fore=fore(land)); mistband(land).save(f'{OUT}/{name}_mist.png', optimize=True)
    for k, v in L.items(): im = v.image(); im = rough.sky([rgb(h) for h in land['sky']], W, H, land['seed'], land.get('cloud', 1.1) * .9) if k == 'sky' else rough.rough(im, .8, land['seed'] + len(k)) if k in ('far', 'mid', 'near') else im; im.quantize(96, method=Image.Quantize.FASTOCTREE).save(f'{OUT}/{name}_{k}.png', optimize=True) if k != 'sky' else im.convert('RGB').quantize(96).save(f'{OUT}/{name}_{k}.png', optimize=True)
    return name


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: print(*ex.map(build, sys.argv[1:] or LANDS), sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT)) // 1024, 'KB')
