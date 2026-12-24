"""A small pixel-art paint box on numpy: tone ramps, lit shapes, noise. Used by build_sprites.py and build_scenery.py."""
import numpy as np
from PIL import Image


def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def ramp(*hexes): return np.array([rgb(h) for h in hexes])  # dark to light


def auto(h, n=5):
    """A ramp from one colour: shadows lean to violet, lights to warm yellow, as painted sprites do."""
    c = rgb(h); d = np.array([38, 24, 58.]); l = np.array([255, 238, 190.])
    return np.array([c * .34 + d * .3, c * .62 + d * .16, c, c * .78 + l * .22, c * .55 + l * .45])


HASH = np.kron(np.random.default_rng(5).random((128, 64)), np.ones((2, 4)))  # small flecks: chips in stone, facets in ice
Y0 = lambda a, n, m: (np.arange(n) + a) % m


class Canvas:
    def __init__(self, w, h): self.w, self.h = w, h; self.c = np.zeros((h, w, 3)); self.a = np.zeros((h, w), bool); self.id = np.zeros((h, w), int); self.glow = np.zeros((h, w), bool); self.n = 0; self.grain = 0; self.thin = self.wide = self.reach = 1
    def paint(self, mask, tone, ram, y0, x0, glow=False):
        """tone: 0..1 light per pixel, stepped into the ramp's colours."""
        self.n += 1; h, w = mask.shape; ys, xs = np.nonzero(mask); Y = ys + y0; X = xs + x0
        ok = (Y >= 0) & (X >= 0) & (Y < self.h) & (X < self.w); ys, xs, Y, X = ys[ok], xs[ok], Y[ok], X[ok]
        if self.grain and not glow: tone = tone + (HASH[Y0(y0, h, 256)][:, Y0(x0, w, 256)] - .5) * self.grain
        i = np.clip((tone[ys, xs] * len(ram)).astype(int), 0, len(ram) - 1)
        self.c[Y, X] = ram[i]; self.a[Y, X] = True; self.id[Y, X] = self.n; self.glow[Y, X] = glow
    def _grid(self, x0, y0, x1, y1): x0, y0, x1, y1 = int(np.floor(x0)) - 1, int(np.floor(y0)) - 1, int(np.ceil(x1)) + 2, int(np.ceil(y1)) + 2; yy, xx = np.mgrid[y0:y1, x0:x1]; return xx + .5, yy + .5, x0, y0
    def limb(self, a, b, ra, rb, ram, glow=False, light=(-.55, -.8), base=.52):
        """A tapering rounded limb from a to b, lit from the upper left."""
        a, b = np.array(a, float), np.array(b, float); r = max(ra, rb); x, y, x0, y0 = self._grid(min(a[0], b[0]) - r, min(a[1], b[1]) - r, max(a[0], b[0]) + r, max(a[1], b[1]) + r)
        d = b - a; L = max(1e-6, d @ d); t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / L, 0, 1); R = ra + (rb - ra) * t
        ex, ey = x - a[0] - d[0] * t, y - a[1] - d[1] * t; q = np.hypot(ex, ey); m = q <= R
        self.paint(m, np.full_like(q, .5) if glow else base + .46 * (ex * light[0] + ey * light[1]) / np.maximum(R, .8), ram, y0, x0, glow)
    def ball(self, c, rx, ry, ram, glow=False, rot=0.0, base=.52):
        r = max(rx, ry); x, y, x0, y0 = self._grid(c[0] - r, c[1] - r, c[0] + r, c[1] + r); ca, sa = np.cos(rot), np.sin(rot)
        u, v = x - c[0], y - c[1]; p, q = (u * ca + v * sa) / rx, (-u * sa + v * ca) / ry; m = p * p + q * q <= 1
        self.paint(m, np.full_like(p, .5) if glow else base + .46 * (-.55 * u / rx - .8 * v / ry), ram, y0, x0, glow)
    def poly(self, pts, ram, glow=False, base=.55, tilt=(-.25, -.45)):
        P = np.array(pts, float); x, y, x0, y0 = self._grid(*P.min(0), *P.max(0)); m = np.zeros(x.shape, bool); j = len(P) - 1
        for i in range(len(P)):
            (xi, yi), (xj, yj) = P[i], P[j]
            m ^= ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi); j = i
        c = P.mean(0); s = np.maximum(P.max(0) - P.min(0), 1)
        self.paint(m, np.full(x.shape, .5) if glow else base + tilt[0] * (x - c[0]) / s[0] * 1.6 + tilt[1] * (y - c[1]) / s[1] * 1.6, ram, y0, x0, glow)
    def dot(self, x, y, col):
        x, y = int(np.floor(x)), int(np.floor(y))
        if 0 <= x < self.w and 0 <= y < self.h: self.c[y, x] = col; self.a[y, x] = True; self.id[y, x] = -1
    def outline(self, k=.34, tint=(24, 14, 34)):
        """Edges take a darker version of the colour beside them, never flat black."""
        A = np.pad(self.a, 1); C = np.pad(self.c, ((1, 1), (1, 1), (0, 0))); out = np.zeros((self.h, self.w, 3)); hit = np.zeros((self.h, self.w), bool)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            s = A[1 + dy:self.h + 1 + dy, 1 + dx:self.w + 1 + dx] & ~self.a & ~hit; out[s] = C[1 + dy:self.h + 1 + dy, 1 + dx:self.w + 1 + dx][s]; hit |= s
        self.c[hit] = out[hit] * k + np.array(tint) * .55; self.a |= hit
    def image(self): return Image.fromarray(np.dstack([np.clip(self.c, 0, 255), self.a * 255]).astype('u1'), 'RGBA')
    def glow_image(self): return Image.fromarray(np.dstack([np.clip(self.c, 0, 255), self.glow * 255]).astype('u1'), 'RGBA')


def fbm(w, h, sx, sy, seed, oct=3, wrap=True):
    """Smooth noise 0..1 that repeats across x, so scenery tiles without a seam."""
    r = np.random.default_rng(seed); o = np.zeros((h, w)); amp = 1; tot = 0
    for _ in range(oct):
        nx, ny = max(1, int(round(w / sx))), int(np.ceil(h / sy)) + 2; g = r.random((ny, nx)); x = np.arange(w) / w * nx; y = np.arange(h) / sy
        xi, yi = x.astype(int) % nx, y.astype(int); fx, fy = x % 1, (y % 1)[:, None]; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); xj = (xi + 1) % nx
        o += amp * ((g[yi][:, xi] * (1 - fx) + g[yi][:, xj] * fx) * (1 - fy) + (g[yi + 1][:, xi] * (1 - fx) + g[yi + 1][:, xj] * fx) * fy); tot += amp; amp *= .5; sx /= 2; sy /= 2
    return o / tot
