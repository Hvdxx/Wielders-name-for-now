"""A small pixel-art paint box on numpy: tone ramps, lit shapes, noise. Used by build_sprites.py and build_scenery.py."""
import numpy as np
from PIL import Image


def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def ramp(*hexes): return np.array([rgb(h) for h in hexes])  # dark to light


def auto(h, n=5):
    """A ramp from one colour: shadows lean to violet, lights to warm yellow, as painted sprites do."""
    c = rgb(h); d = np.array([38, 24, 58.]); l = np.array([255, 238, 190.])
    return np.array([c * .34 + d * .3, c * .62 + d * .16, c, c * .78 + l * .22, c * .55 + l * .45])


HASH = np.kron(np.random.default_rng(5).random((64, 64)), np.ones((4, 4))); HASH = sum(np.roll(HASH, (i, j), (0, 1)) for i in range(-2, 3) for j in range(-2, 3)) / 25; HASH = .5 + (HASH - .5) * .7  # soft mottling, never speckle
ART = 1       # painted pixels to one game pixel
FINE = 5      # worked out this fine first, then each pixel takes the one part that fills most of it: hard edges, no stray dots


def tones(tone, ram, soft=.0001):
    """Flat steps of colour that melt into the next one, as if laid down with a brush."""
    v = np.clip(tone, 0, .9999) * len(ram); i = v.astype(int); f = np.clip((v - i - (1 - soft)) / soft, 0, 1); f = (f * f * (3 - 2 * f))[..., None]; return ram[i] * (1 - f) + ram[np.minimum(i + 1, len(ram) - 1)] * f


class Canvas:
    """Everything is said in game pixels; it is painted FINE times finer."""
    def __init__(self, w, h): self.w, self.h = w, h; H, W = h * FINE, w * FINE; self.c = np.zeros((H, W, 3)); self.a = np.zeros((H, W), bool); self.id = np.zeros((H, W), int); self.glow = np.zeros((H, W), bool); self.n = 0; self.grain = 0; self.thin = self.wide = self.reach = 1; self.dim = self.fat = 1.0  # dim, fat: how far away the part being painted is
    def paint(self, mask, tone, ram, y0, x0, glow=False):
        """tone: 0..1 light per pixel, stepped into the ramp's colours."""
        self.n += 1; ys, xs = np.nonzero(mask); Y = ys + y0; X = xs + x0; ok = (Y >= 0) & (X >= 0) & (Y < self.a.shape[0]) & (X < self.a.shape[1]); ys, xs, Y, X = ys[ok], xs[ok], Y[ok], X[ok]
        self.c[Y, X] = tones(tone[ys, xs], ram) * (1 if glow else self.dim) + (0 if glow or self.dim >= 1 else (1 - self.dim) * np.array([26, 20, 44])); self.a[Y, X] = True; self.id[Y, X] = self.n; self.glow[Y, X] = glow
    def _grid(self, x0, y0, x1, y1): x0, y0, x1, y1 = (int(np.floor(v * FINE)) - 1 for v in (x0, y0, x1 + 1 / FINE * 3, y1 + 1 / FINE * 3)); yy, xx = np.mgrid[y0:y1, x0:x1]; return (xx + .5) / FINE, (yy + .5) / FINE, x0, y0
    def limb(self, a, b, ra, rb, ram, glow=False, light=(-.55, -.8), base=.52, bulge=0.0):
        """A tapering rounded limb from a to b, lit from the upper left. bulge: how much it swells on the way, like muscle."""
        a, b = np.array(a, float), np.array(b, float); r = max(ra, rb) * (1 + abs(bulge)); x, y, x0, y0 = self._grid(min(a[0], b[0]) - r, min(a[1], b[1]) - r, max(a[0], b[0]) + r, max(a[1], b[1]) + r)
        d = b - a; L = max(1e-6, d @ d); t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / L, 0, 1); R = (ra + (rb - ra) * t) * (1 + bulge * np.sin(np.pi * np.clip(t * 1.25, 0, 1)))
        ex, ey = x - a[0] - d[0] * t, y - a[1] - d[1] * t; q = np.hypot(ex, ey); m = q <= R
        self.paint(m, np.full_like(q, .5) if glow else base + .46 * (ex * light[0] + ey * light[1]) / np.maximum(R, .8), ram, y0, x0, glow)
    def tube(self, pts, radii, ram, glow=False, base=.52, light=(-.55, -.8)):
        """One unbroken shape along a line of points, as thick at each as you say: limbs, hair, cloth, roots."""
        radii = [q * self.fat for q in radii]; P = np.array(pts, float); r = max(radii); x, y, x0, y0 = self._grid(P[:, 0].min() - r, P[:, 1].min() - r, P[:, 0].max() + r, P[:, 1].max() + r); best = np.full(x.shape, 9e9); ex = np.zeros(x.shape); ey = ex.copy(); R = np.ones(x.shape)
        for (a, b, ra, rb) in zip(P[:-1], P[1:], radii[:-1], radii[1:]):
            d = b - a; L = max(1e-6, d @ d); t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / L, 0, 1); q = ra + (rb - ra) * (t * t * (3 - 2 * t)); u, v = x - a[0] - d[0] * t, y - a[1] - d[1] * t; k = np.hypot(u, v) - q; n = k < best
            best = np.where(n, k, best); ex = np.where(n, u, ex); ey = np.where(n, v, ey); R = np.where(n, q, R)
        self.paint(best <= 0, np.full(x.shape, .5) if glow else base + .46 * (ex * light[0] + ey * light[1]) / np.maximum(R, .8), ram, y0, x0, glow)
    def ball(self, c, rx, ry, ram, glow=False, rot=0.0, base=.52):
        rx, ry = rx * self.fat, ry * self.fat
        r = max(rx, ry); x, y, x0, y0 = self._grid(c[0] - r, c[1] - r, c[0] + r, c[1] + r); ca, sa = np.cos(rot), np.sin(rot)
        u, v = x - c[0], y - c[1]; p, q = (u * ca + v * sa) / rx, (-u * sa + v * ca) / ry; m = p * p + q * q <= 1
        self.paint(m, np.full_like(p, .5) if glow else base + .46 * (-.55 * u / rx - .8 * v / ry), ram, y0, x0, glow)
    def poly(self, pts, ram, glow=False, base=.55, tilt=(-.25, -.45), curve=False):
        """A flat shape. curve: its corners are rounded off, for cloth and bodies."""
        P = np.array(pts, float)
        if curve:
            for _ in range(3): Q = np.roll(P, -1, 0); P = np.stack([P * .75 + Q * .25, P * .25 + Q * .75], 1).reshape(-1, 2)
        x, y, x0, y0 = self._grid(*P.min(0), *P.max(0)); m = np.zeros(x.shape, bool); j = len(P) - 1
        for i in range(len(P)):
            (xi, yi), (xj, yj) = P[i], P[j]
            m ^= ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi); j = i
        c = P.mean(0); s = np.maximum(P.max(0) - P.min(0), 1)
        self.paint(m, np.full(x.shape, .5) if glow else base + tilt[0] * (x - c[0]) / s[0] * 1.6 + tilt[1] * (y - c[1]) / s[1] * 1.6, ram, y0, x0, glow)
    def dot(self, x, y, col, r=.55): self.ball((np.floor(x) + .5, np.floor(y) + .5), r, r, np.array([col] * 2))
    def loft(self, mids, half, ram, base=.54, round_=.34):
        """A body seen from wherever it is turned: a spine of points, and how wide it looks at each. Shaded as something round."""
        M = np.array(mids, float); H = np.array(half, float) * self.fat; r = H.max(); x, y, x0, y0 = self._grid(M[:, 0].min() - r, M[:, 1].min() - 1, M[:, 0].max() + r, M[:, 1].max() + 1); ax = M[-1] - M[0]; L = max(1e-6, np.hypot(*ax)); ax = ax / L; n = np.array([-ax[1], ax[0]]); n = n * (1 if n[0] >= 0 else -1)
        s = ((M - M[0]) @ ax); s = np.maximum.accumulate(s + np.arange(len(s)) * 1e-4); q = (x - M[0, 0]) * ax[0] + (y - M[0, 1]) * ax[1]; e = (x - M[0, 0]) * n[0] + (y - M[0, 1]) * n[1]; mid = np.interp(q, s, (M - M[0]) @ n); k = np.clip((np.interp(q, s, np.arange(len(s)))), 0, len(s) - 1); i = np.clip(k.astype(int), 0, len(s) - 2); f = k - i; f = f * f * (3 - 2 * f); w = H[i] * (1 - f) + H[i + 1] * f; u = (e - mid) / np.maximum(w, .1); m = (np.abs(u) <= 1) & (q >= s[0]) & (q <= s[-1])
        self.paint(m, base - round_ * u * .8 - .16 * (y - y.mean()) / max(4, np.ptp(M[:, 1])), ram, y0, x0)
    def cloud(self, balls, ram, base=.5):
        """Many round puffs as one mass: (x, y, r) each, lit together, so it reads as one cloud."""
        B = np.array(balls, float); r = B[:, 2].max(); x, y, x0, y0 = self._grid(B[:, 0].min() - r, B[:, 1].min() - r, B[:, 0].max() + r, B[:, 1].max() + r); best = np.full(x.shape, 9e9); n = np.zeros(x.shape)
        for bx, by, br in B: d = np.hypot(x - bx, y - by) / br; k = d < best; best = np.where(k, d, best); n = np.where(k, (-.5 * (x - bx) - .8 * (y - by)) / br, n)
        t = (y - B[:, 1].min()) / max(1, np.ptp(B[:, 1])); self.paint(best <= 1, base + .34 * n - .16 * t, ram, y0, x0)
    def finish(self, rim=.24, under=.2, fold=.42):
        """Settle into pixels, then: light along the upper left, dark along the lower right, and a dark seam wherever one part passes in front of another."""
        q = FINE; full = (self.h, self.w); ys, xs = np.nonzero(self.a.any(1))[0], np.nonzero(self.a.any(0))[0] # only the part with something in it
        if not len(ys): self.C, self.A, self.G = np.zeros((*full, 3)), np.zeros(full, bool), np.zeros(full, bool); return
        t_, l_ = max(0, ys[0] // q - 2), max(0, xs[0] // q - 2); b_, r_ = min(full[0], ys[-1] // q + 3), min(full[1], xs[-1] // q + 3); cut = lambda A: A[t_ * q:b_ * q, l_ * q:r_ * q]; a_, i_, c_, g_ = cut(self.a), cut(self.id), cut(self.c), cut(self.glow)
        H, W = b_ - t_, r_ - l_; cell = lambda A: A.reshape(H, q, W, q, *A.shape[2:]).swapaxes(1, 2).reshape(H, W, q * q, *A.shape[2:]); I = cell(np.where(a_, i_, 0)); top = np.zeros((H, W), int); most = np.zeros((H, W), int)
        for k in range(q * q): n = (I == I[..., k:k + 1]).sum(2); b = n > most; top = np.where(b, I[..., k], top); most = np.where(b, n, most)
        m = (I == top[..., None]) & (top[..., None] > 0); n = np.maximum(m.sum(2), 1); C = cell(c_); mean = (C * m[..., None]).sum(2) / n[..., None]; d = np.where(m, ((C - mean[:, :, None]) ** 2).sum(-1), 9e9).argmin(2); c = np.take_along_axis(C, d[..., None, None], 2)[:, :, 0]; g = (cell(g_) & m).sum(2) * 2 > n; a = top > 0
        P = np.pad(top, 1); up, lf, dn, rt = P[:-2, 1:-1], P[1:-1, :-2], P[2:, 1:-1], P[1:-1, 2:]; lit = a & ~g; seam = lit & ((up > top) | (lf > top)); c[seam] *= 1 - fold; e = lit & ~seam & ((up == 0) | (lf == 0)); c[e] += (np.array([255, 240, 214]) - c[e]) * rim; e = lit & ~seam & ((dn == 0) | (rt == 0)); c[e] *= 1 - under
        self.C, self.A, self.G = np.zeros((*full, 3)), np.zeros(full, bool), np.zeros(full, bool); self.C[t_:b_, l_:r_] = c; self.A[t_:b_, l_:r_] = a; self.G[t_:b_, l_:r_] = g
    def _im(self, m): return Image.fromarray(np.dstack([np.clip(self.C, 0, 255) * m[..., None], m * 255]).round().astype('u1'), 'RGBA')
    def image(self): return self._im(self.A)
    def glow_image(self): return self._im(self.G)


def fbm(w, h, sx, sy, seed, oct=3, wrap=True):
    """Smooth noise 0..1 that repeats across x, so scenery tiles without a seam."""
    r = np.random.default_rng(seed); o = np.zeros((h, w)); amp = 1; tot = 0
    for _ in range(oct):
        nx, ny = max(1, int(round(w / sx))), int(np.ceil(h / sy)) + 2; g = r.random((ny, nx)); x = np.arange(w) / w * nx; y = np.arange(h) / sy
        xi, yi = x.astype(int) % nx, y.astype(int); fx, fy = x % 1, (y % 1)[:, None]; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); xj = (xi + 1) % nx
        o += amp * ((g[yi][:, xi] * (1 - fx) + g[yi][:, xj] * fx) * (1 - fy) + (g[yi + 1][:, xi] * (1 - fx) + g[yi + 1][:, xj] * fx) * fy); tot += amp; amp *= .5; sx /= 2; sy /= 2
    return o / tot
