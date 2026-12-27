"""
A closer brush than pixels.Canvas, for large things. Same pixels, same way of settling into them, but
every surface has a grain of its own that moves with it, light goes round a shape instead of
across it, edges are bevelled, and fire is hot in the middle. c.tex names the grain:
bark, bone, scale, stone, iron, feather, fur, moss, flesh, water, flame, leaf, cloth or None.
"""
import math
import numpy as np
from pixels import Canvas, FINE, ramp

R_ = np.random.default_rng(11); T_ = R_.random((128, 128))
def spot(a, b): return T_[np.floor(b).astype(int) % 128, np.floor(a).astype(int) % 128]  # one value a cell
def soft(a, b):
    i, j = np.floor(a), np.floor(b); u, v = a - i, b - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return (spot(i, j) * (1 - u) + spot(i + 1, j) * u) * (1 - v) + (spot(i, j + 1) * (1 - u) + spot(i + 1, j + 1) * u) * v
def more(ram, k=1): # the colours, pushed apart: few of them, and each one plainly not the next
    ram = np.asarray(ram, float); m = ram.mean(0); n = len(ram); u = np.linspace(-1, 1, n)[:, None]; cool = np.array([-9, -5, 12.]); warm = np.array([14, 7, -10.]); return np.clip(m + (ram - m) * 1.12 + np.where(u < 0, -u * cool, u * warm), 0, 255)


def grain(tex, s, v, r, k):
    """s: along it in pixels, v: across it, -1..1, r: how thick it is there, k: which shape this is. Returns lighter or darker."""
    q = v * r; o = k * 7.31
    if tex == 'bark': w = soft(s / 9 + o, q / 3 + o) * 2.4; g = np.sin(q * 1.5 + w * 2.2 + o); d = g * .13 + (soft(s / 3.2 + o, q * 1.1) - .5) * .3; return np.where((g < -.72) & (soft(s / 7, q / 2 + o) > .42), d - .26, d)
    if tex == 'bone': d = (soft(s / 6 + o, q / 4) - .5) * .22; c = np.abs(np.sin(s / 11 + soft(s / 5 + o, q / 3) * 5 + o)); return np.where(c < .07, d - .3, np.where(spot(s / 1.6 + o, q / 1.6) > .955, d - .24, d))
    if tex == 'scale': row = np.floor(q / 3.6); a = (s + (row % 2) * 3) % 6 - 3; b = q - row * 3.6; e = np.hypot(a, (b - .4) * .95); return np.where(e > 2.9, -.24, np.where(e < 1.5, .1, 0)) + (spot((s + (row % 2) * 3) / 6 + o, row) - .5) * .2
    if tex == 'stone': return (soft(s / 5 + o, q / 4 + o) - .5) * .34 + np.where(spot(s / 1.4 + o, q / 1.4) > .93, -.2, 0) + np.where(spot(s / 1.7, q / 1.7 + o) > .95, .16, 0)
    if tex == 'iron': return (spot(s / 5 + o, q / 1.3) - .5) * .16 + np.where(spot(s / 1.5 + o, q / 1.5) > .94, -.22, 0) + np.where(np.abs(v + .45) < .12, .2, 0)
    if tex == 'feather': return np.sin((s + np.abs(q) * 1.5) * 1.15) * .07 + np.where(np.abs(q) < .55, .2, 0) + np.where(np.abs(v) > .74, -.12, 0) + (spot(s / 2 + o, q / 1.2) - .5) * .1
    if tex == 'fur': c = np.floor(q / 1.7); return (spot((s + c * 2.6) / 6 + o, c + o) - .5) * .26 + np.where((s + c * 3.1) % 6.4 < 1, -.15, 0)
    if tex == 'moss': return (spot(s / 2 + o, q / 2) - .5) * .5 + (soft(s / 5, q / 5 + o) - .5) * .3
    if tex == 'flesh': return (soft(s / 4 + o, q / 3) - .5) * .3 + np.where(np.abs(np.sin(s / 3.4 + o)) < .16, -.16, 0)
    if tex == 'water': return np.sin(s / 6.5 - v * 2.6 + soft(s / 9 + o, q / 5) * 5) * .17 + np.where(spot(s / 3 + o, q / 1.3) > .93, .3, 0)
    if tex == 'leaf': return np.where(np.abs(q) < .6, .16, np.where((s + np.abs(q) * 1.2) % 4 < .95, -.13, 0)) + (spot(s / 2 + o, q / 2) - .5) * .12
    if tex == 'cloth': return np.sin(q * 1.2 + soft(s / 10 + o, q / 6) * 4) * .15
    return 0.


class Fine(Canvas):
    def __init__(self, w, h): super().__init__(w, h); self.tex = None; self.k = 0; self.sun = np.array([-.52, -.72, .46])
    def _shade(self, nx, ny): # light on something round
        nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)); l = nx * self.sun[0] + ny * self.sun[1] + nz * self.sun[2]; return .30 + .56 * l + .10 * np.clip(nx * .7 + ny * .7, 0, 1) ** 3
    HARD = 1.75    # how strongly the grain shows: enough to turn a colour into the next one
    def _fire(self, d, s, k): return np.clip(1.04 - .98 * np.abs(d) ** 1.3 + (soft(s / 4 + k, np.abs(d) * 3 + k) - .5) * .5, 0, .99) # white where it is deepest
    def tube(self, pts, radii, ram, glow=False, base=.52, light=None):
        self.k += 1; radii = [q * self.fat for q in radii]; P = np.array(pts, float); r = max(radii); x, y, x0, y0 = self._grid(P[:, 0].min() - r, P[:, 1].min() - r, P[:, 0].max() + r, P[:, 1].max() + r); best = np.full(x.shape, 9e9); ex = np.zeros(x.shape); ey = ex.copy(); R = np.ones(x.shape); S = ex.copy(); V = ex.copy(); cum = 0.
        for a, b, ra, rb in zip(P[:-1], P[1:], radii[:-1], radii[1:]):
            d = b - a; L = max(1e-6, d @ d); l = math.sqrt(L); t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / L, 0, 1); q = ra + (rb - ra) * (t * t * (3 - 2 * t)); u, v = x - a[0] - d[0] * t, y - a[1] - d[1] * t; k = np.hypot(u, v) - q; n = k < best; best = np.where(n, k, best); ex = np.where(n, u, ex); ey = np.where(n, v, ey); R = np.where(n, q, R); S = np.where(n, cum + t * l, S); V = np.where(n, (d[0] * v - d[1] * u) / l, V); cum += l
        R = np.maximum(R, .5); v = np.clip(V / R, -1, 1); m = best <= 0
        if glow: self.paint(m, self._fire(np.hypot(ex, ey) / R, S, self.k) if self.tex == 'flame' else np.full(x.shape, .5), ram, y0, x0, True); return
        self.paint(m, base - .5 + self._shade(ex / R, ey / R) + .06 + (self.HARD * grain(self.tex, S, v, R, self.k) * np.clip(R / 2.6, .3, 1) if self.tex else 0), ram, y0, x0)
    def ball(self, c, rx, ry, ram, glow=False, rot=0.0, base=.52):
        self.k += 1; rx, ry = rx * self.fat, ry * self.fat; r = max(rx, ry); x, y, x0, y0 = self._grid(c[0] - r, c[1] - r, c[0] + r, c[1] + r); ca, sa = np.cos(rot), np.sin(rot); u, v = x - c[0], y - c[1]; p, q = (u * ca + v * sa) / rx, (-u * sa + v * ca) / ry; e = np.hypot(p, q); m = e <= 1
        if glow: self.paint(m, self._fire(e, p * rx + 40, self.k) if self.tex == 'flame' else np.full(x.shape, .5), ram, y0, x0, True); return
        self.paint(m, base - .5 + self._shade(p * ca - q * sa, p * sa + q * ca) + .06 + (self.HARD * grain(self.tex, p * rx + 60, q, ry, self.k) if self.tex else 0), ram, y0, x0)
    def poly(self, pts, ram, glow=False, base=.55, tilt=(-.25, -.45), curve=False, axis=None, round_=0.):
        """axis: (from, to), the way its grain runs. round_: how far in from the edge it curves away, in pixels."""
        self.k += 1; P = np.array(pts, float); 
        if curve:
            for _ in range(3): Q = np.roll(P, -1, 0); P = np.stack([P * .75 + Q * .25, P * .25 + Q * .75], 1).reshape(-1, 2)
        x, y, x0, y0 = self._grid(*P.min(0), *P.max(0)); m = np.zeros(x.shape, bool); j = len(P) - 1; near = np.full(x.shape, 9e9); nx = np.zeros(x.shape); ny = nx.copy()
        for i in range(len(P)):
            (xi, yi), (xj, yj) = P[i], P[j]; m ^= ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi); d = P[i] - P[j]; L = max(1e-9, d @ d); t = np.clip(((x - xj) * d[0] + (y - yj) * d[1]) / L, 0, 1); ux, uy = xj + d[0] * t - x, yj + d[1] * t - y; h = np.hypot(ux, uy); n = h < near; near = np.where(n, h, near); nx = np.where(n, ux, nx); ny = np.where(n, uy, ny); j = i
        c = P.mean(0); s = np.maximum(P.max(0) - P.min(0), 1); size = min(s); b = round_ or max(1.6, min(7., size * .22)); w = np.clip(1 - near / b, 0, 1); l = np.maximum(near, 1e-6); A, B = (np.array(axis[0], float), np.array(axis[1], float)) if axis is not None else (c - (s[0] / 2, 0), c + (s[0] / 2, 0)); ax = (B - A) / (np.hypot(*(B - A)) or 1); u = (x - A[0]) * ax[0] + (y - A[1]) * ax[1]; v = -(x - A[0]) * ax[1] + (y - A[1]) * ax[0]
        if glow: self.paint(m, np.clip(.25 + .75 * np.clip(near / (size * .42), 0, 1) + (soft(x / 3 + self.k, y / 4) - .5) * .4, 0, .99) if self.tex == 'flame' else np.full(x.shape, .5), ram, y0, x0, True); return
        t = base + .02 + w * .34 * (nx / l * self.sun[0] + ny / l * self.sun[1]) + tilt[0] * (x - c[0]) / s[0] * .7 + tilt[1] * (y - c[1]) / s[1] * .7; hw = max(1., np.abs(v[m]).max() if m.any() else 1.)
        self.paint(m, t + (self.HARD * grain(self.tex, u + 50, v / hw, hw, self.k) if self.tex else 0), ram, y0, x0)
    def cloud(self, balls, ram, base=.5):
        self.k += 1; B = np.array(balls, float); r = B[:, 2].max(); x, y, x0, y0 = self._grid(B[:, 0].min() - r, B[:, 1].min() - r, B[:, 0].max() + r, B[:, 1].max() + r); best = np.full(x.shape, 9e9); n = np.zeros(x.shape); rag = (soft(x / 1.7, y / 1.7) - .5) * .5 if self.tex in ('moss', 'leaf') else 0
        for bx, by, br in B: d = np.hypot(x - bx, y - by) / br + rag * min(1, 5 / br); k = d < best; best = np.where(k, d, best); n = np.where(k, self._shade((x - bx) / br, (y - by) / br), n)
        t = (y - B[:, 1].min()) / max(1, np.ptp(B[:, 1])); self.paint(best <= 1, base - .44 + n - .12 * t + (self.HARD * grain(self.tex, x, y / 40, 40, 3) if self.tex else 0), ram, y0, x0)

    def finish(self, rim=.4, under=.34, fold=.62):
        """As the heroes are settled, but harder: a dark line wherever one part passes in front of another, a lit edge, and a dark one round the whole."""
        super().finish(rim, under, fold); a = self.A | self.G; g = np.zeros_like(a)
        for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)): g |= np.roll(a, d, ax)
        g[0] = g[-1] = False; g[:, 0] = g[:, -1] = False; o = g & ~a & ~(np.roll(self.G, 1, 0) | np.roll(self.G, -1, 0) | np.roll(self.G, 1, 1) | np.roll(self.G, -1, 1)); self.C[o] = (12, 9, 16); self.A = self.A | o
