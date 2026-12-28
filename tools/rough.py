"""Takes the smoothness off a finished picture: chipped edges, cracks, grain in clumps, and hard dithering in place of soft change.
  rough(image, 1.0, seed) -> image          sky(colors, w, h, seed, cloud) -> image, wrapping left to right"""
import numpy as np
from PIL import Image
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
def tile(h, w): return np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
def value(w, h, sx, sy, r): # noise in clumps of about sx by sy pixels; wraps left to right
    nx, ny = max(2, round(w / sx)), int(h / sy) + 3; g = r.random((ny, nx)); x = np.arange(w) * nx / w; y = np.arange(h) / sy; i, j = x.astype(int), y.astype(int); a, b = x - i, (y - j)[:, None]; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); i2 = (i + 1) % nx; i = i % nx
    return (g[j][:, i] * (1 - a) + g[j][:, i2] * a) * (1 - b) + (g[j + 1][:, i] * (1 - a) + g[j + 1][:, i2] * a) * b
def near(m, n=1): # how many of the four sides are open
    return sum((~np.roll(m, d, ax)).astype(int) for d, ax in ((n, 0), (-n, 0), (n, 1), (-n, 1)))

def rough(im, k=1.0, seed=1):
    a = np.asarray(im.convert('RGBA')).astype(float).copy(); h, w = a.shape[:2]; r = np.random.default_rng(seed); m = a[..., 3] > 0; c = a[..., :3]
    core = m.copy()
    for _ in range(3): core &= near(core) == 0
    fat = core.copy()
    for _ in range(5): fat |= np.roll(fat, 1, 0) | np.roll(fat, -1, 0) | np.roll(fat, 1, 1) | np.roll(fat, -1, 1)
    clump, fine_, big = value(w, h, 3, 2, r), r.random((h, w)), value(w, h, 14, 9, r)
    crack = np.abs(value(w, h, 19, 13, r) + .45 * value(w, h, 7, 6, r) - .72); body = m & fat # thin things (twigs, chains) are left alone
    t = np.zeros((h, w)); t[clump > .7] = .13; t[clump < .3] = -.17; t[(fine_ > .93)] += .13; t[(fine_ < .08)] -= .17; t += (big > .62) * .06 - (big < .36) * .08
    line = (crack < .016) & (big > .3); t[line] = -.38; t[np.roll(line, 1, 0) & ~line] = .17 # a crack, and the light on its lower lip
    c = np.where(body[..., None], c * (1 + k * t[..., None]) + k * t[..., None] * 14, c * (1 + .4 * k * np.clip(t, -.17, .13)[..., None]))
    edge = body & (near(m) > 0); bite = edge & (value(w, h, 2.4, 2, r) < .42 * k); m2 = m & ~bite # bitten edges; what is behind the outline gets one of its own
    raw = m2 & fat & (near(m2) > 0) & (near(m) == 0); c[raw] *= .55
    lum = c.max(-1, keepdims=True).clip(1); step = 17.; q = (np.floor(lum / step + tile(h, w)[..., None] * .9 + .05) * step).clip(8, 250); c = c * (q / lum) # hard steps of light, dithered where they meet
    a[..., :3] = c.clip(0, 255); a[..., 3] = np.where(m2, a[..., 3], 0); return Image.fromarray(a.astype('u1'))

def sky(cols, w, h, seed, cloud=1.):
    r = np.random.default_rng(seed); C = np.array(cols, float); y = np.linspace(0, len(C) - 1.001, h)[:, None]
    n = sum(value(w, h, sx, sy, r) * k for sx, sy, k in ((210, 40, .42), (90, 17, .27), (36, 8, .17), (14, 4, .09), (5, 2, .05))); t = np.clip(y + (n - .5) * 1.5 * cloud, 0, len(C) - 1.001)
    L = 5; q = np.floor(t * L + tile(h, w) * .8 + (value(w, h, 4, 1.6, r) - .5) * .8) / L; q = q.clip(0, len(C) - 1); i = q.astype(int).clip(0, len(C) - 2); f = (q - i)[..., None]; o = C[i] * (1 - f) + C[i + 1] * f
    b = sum(value(w, h, sx, sy, r) * k for sx, sy, k in ((120, 13, .5), (40, 7, .28), (12, 3, .14), (4, 1.6, .08))); up = b - np.roll(b, 3, 0); on = b > .565 # torn banks of cloud, lit along the top
    lift = np.where(on, np.where(up > .035, .15, np.where(up < -.03, -.13, .045)), 0); edge = on & (near(on) > 0); lift = np.where(edge & (up > 0), .22, lift); lift[on & (tile(h, w) < .2)] -= .04
    o = o * (1 + lift[..., None] * cloud ** .5) + lift[..., None] * 26; return Image.fromarray(o.clip(0, 255).astype('u1'))
