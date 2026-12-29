"""
The great find of each element: assets/sprites/hearts.png, a row each for fire, water, grass and wind, five cells of 64 x 72:
whole, twice cracked, glinting, and the empty bed it leaves. One stone cut into many small faces, no two beside each other
the same, inside a dark edge. Usage: python tools/build_hearts.py
"""
import math, os
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sprites'); W, H = 64, 72
hexs = lambda *q: np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in q], float)
RAMP = [hexs('#3a0e14', '#6e1a18', '#a82c18', '#e0561c', '#ff8c2a', '#ffc04a', '#fff0b0'), hexs('#0e2450', '#1c4684', '#2c74b8', '#48a8dc', '#84d8f0', '#c8f6fc', '#ffffff'),
        hexs('#3c1428', '#6e2244', '#a43a5e', '#d8607e', '#f49aac', '#ffd0d4', '#fff4ec'), hexs('#1c3c44', '#3a6a74', '#64a0a4', '#98ccc8', '#c8ece4', '#ecfcf6', '#ffffff'),
        hexs('#3a2004', '#7c4a08', '#c88410', '#f8b81c', '#ffe04a', '#fff49c', '#ffffff'), hexs('#0c0618', '#241044', '#44207c', '#7040b4', '#a470e4', '#d8b4ff', '#fbf2ff')]
BED = [hexs('#120c10', '#2a1c1a', '#4a342a', '#6e5040'), hexs('#14203c', '#28406a', '#4c74a0', '#8cb4cc'), hexs('#161c12', '#2c3820', '#4c5a30', '#7a8644'), hexs('#1c2c30', '#34504c', '#5c807c', '#90b0a8'), hexs('#2a1c10', '#54381c', '#8a6430', '#c09850'), hexs('#0e0a18', '#1e162e', '#3a2c54', '#5c4a80')]
Y, X = np.mgrid[0:H, 0:W].astype(float); X = X + .5 - 32; Y = Y + .5 - 31

def inside(e): # their outlines
    if e == 0: # a flame that has set hard
        a = np.abs(X + 3 * np.sin(Y / 9)); return (a < 17 * np.clip((Y + 28) / 34, 0, 1) ** .75) & (Y > -28) & (Y < 6) | (np.hypot(X, (Y - 5) * 1.05) < 17) & (Y >= 4) | (np.abs(X - 11) < 5 * np.clip((Y + 18) / 16, 0, 1)) & (Y > -18) & (Y < 6) | (np.abs(X + 12) < 4.6 * np.clip((Y + 11) / 14, 0, 1)) & (Y > -11) & (Y < 6)
    if e == 1: # a cut drop
        return (np.abs(X) < 19 - np.maximum(0, -Y - 2) * .78) & (Y > -26) & (np.abs(X) < 19 - np.maximum(0, Y - 6) * 1.05) & (Y < 21)
    if e == 2: # a seed with two halves, like a heart
        t = Y / 20.; return ((np.hypot(X - 9.4, Y + 8) < 11.6) | (np.hypot(X + 9.4, Y + 8) < 11.6) | (np.abs(X) < 20.5 - np.maximum(0, Y + 4) * .84) & (Y > -8)) & (Y < 21) & ~((np.abs(X) < 1.6) & (Y < -14))
    if e == 4: # three splinters of one bolt
        return (np.abs(X + Y * .34 - 4) < 9.5 * np.clip((25 - np.abs(Y + 2)) / 14, 0, 1)) | (np.abs(X - 11 + Y * .1) < 5 * np.clip((15 - np.abs(Y - 8)) / 9, 0, 1)) | (np.abs(X + 12 + Y * .2) < 5 * np.clip((13 - np.abs(Y - 4)) / 9, 0, 1))
    if e == 5: # a ring with a bite out of it
        return (np.hypot(X, Y + 2) < 23) & (np.hypot(X - 9, Y + 9) > 12.5)
    u = (X * .50 - Y * .87) ; v = (X * .87 + Y * .50) + u * u * .010 - 2 # a great feather, leaning; u runs up it
    t = (u + 20) / 48.; w = 12.5 * np.sin(np.pi * np.clip(t, 0, 1) ** .72) ** .8; cut = (((u + np.abs(v) * .9) % 9.5) < 1.5) & (np.abs(v) > 4.5); return (np.abs(v) < w) & (t > 0) & (t < 1) & ~cut | (np.abs(v) < 1.7) & (u > -29) & (u <= -14)

def heart(e, state): # 0 whole, 1 and 2 cracked, 3 glinting
    r = np.random.default_rng(41 + e); m = inside(e); pts = r.uniform([-26, -30], [26, 26], (150, 2)); d = (X[..., None] - pts[:, 0]) ** 2 + ((Y[..., None] - pts[:, 1]) * 1.15) ** 2; cell = d.argmin(-1)
    tone = r.integers(0, 5, 150) * .9 + 1.0; light = (-(pts[:, 0] + 0) * .030 - pts[:, 1] * .034); v = np.clip(np.round(tone[cell] * .62 + light[cell] * 1.5 + 1.1), 0, 5).astype(int); core = np.hypot(X, Y - 2) < 6 + 2 * (state == 3); v = np.where(core & m & (cell % 3 > 0), np.minimum(6, v + 2), v)
    glint = r.integers(0, 150, 9); v = np.where(np.isin(cell, glint[:5] if state != 3 else glint), 6, v); img = np.zeros((H, W, 4)); img[..., :3] = RAMP[e][v]; img[..., 3] = m * 255.
    if state in (1, 2): # it gives, a line at a time
        for k in range(2 if state == 1 else 5):
            a = r.random() * 6.28; p = np.array([0., 0.]); 
            for _ in range(22): a += r.normal() * .5; p = p + np.array([math.cos(a), math.sin(a)]) * 1.4; q = (np.hypot(X - p[0], Y - p[1]) < 1.0) & m; img[q, :3] = RAMP[e][6]; q2 = (np.hypot(X - p[0] - 1, Y - p[1] - 1) < .8) & m & ~q; img[q2, :3] = RAMP[e][0]
    if e == 2: # something has already begun to come out of the top
        for d in (-1, 1): g = ((X - d * 7) * d * .5 - (Y + 25) * .87, (X - d * 7) * .87 + (Y + 25) * d * .5); q = (np.abs(g[1]) < 3.6 * np.cos(np.clip(g[0] / 7.4, -1, 1) * 1.57)) & (np.abs(g[0]) < 7.4); img[q] = [*((124, 138, 60) if d < 0 else (88, 104, 44)), 255]; img[q & (g[1] < -.6), :3] = (184, 190, 104); m = m | q
        q = (np.abs(X) < 1.2) & (Y > -24) & (Y < -14); img[q] = [88, 104, 44, 255]; m = m | q
    if e == 3: u = X * .50 - Y * .87; v = X * .87 + Y * .50 + u * u * .010 - 2; q = (np.abs(v) < 1.0) & m; img[q, :3] = np.where((u[q] < 10)[:, None], (230, 168, 62), (255, 226, 140))
    pad = np.pad(m, 2); near = np.zeros_like(m)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): near |= np.roll(np.roll(pad, dy, 0), dx, 1)[2:-2, 2:-2]
    edge = near & ~m; img[edge] = [14, 9, 16, 255]; return img

def bed(e): # what it stood in
    r = np.random.default_rng(7 + e); img = np.zeros((H, W, 4))
    for i in range(9):
        cx = -22 + i * 5.5 + r.normal() * 1.4; h = 9 + 7 * r.random() - 5 * (1 - abs(i - 4) / 4.); w = 3.6 + r.random() * 2; m = (np.abs(X - cx) < w * np.clip((Y - (38 - h)) / h + .25, 0, 1)) & (Y > 38 - h) & (Y < 40); t = np.clip(1.6 - (X - cx) / w * 1.1 + r.normal() * .3, 0, 3).astype(int); img[m, :3] = BED[e][t][m]; img[m, 3] = 255; ed = (np.abs(np.abs(X - cx) - w * np.clip((Y - (38 - h)) / h + .25, 0, 1)) < .6) & (Y > 38 - h) & (Y < 40); img[ed] = [14, 9, 16, 255]
    return img

if __name__ == '__main__':
    A = Image.new('RGBA', (W * 5, H * 6)); f = lambda a: Image.fromarray(a.clip(0, 255).astype('u1'), 'RGBA')
    for e in range(6):
        for k, s in enumerate((0, 1, 2, 3)): A.paste(f(heart(e, s)), (k * W, e * H))
        A.paste(f(bed(e)), (4 * W, e * H))
    A.save(OUT + '/hearts.png', optimize=True)
