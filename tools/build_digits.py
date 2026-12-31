"""The figures that fly off a blow: assets/type/digits.png. Thick, plain, no two alike, with a heavy dark edge, so that they read in the middle of anything.
Row 0: 11 x 14 a cell, row 1 (y 16): the same twice as large, 20 x 26, for a critical hit. In the order of CHARS (scripts/tally.gd counts on it)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
CHARS = '0123456789+-!XP'
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'faces', 'Rakkas.ttf') # Rakkas by Zeynep Akay (SIL Open Font License, tools/faces/), cut into pixels
def glyph(ch, w, h): # as large as it can be in w x h, sitting on the same line as the others; the small ones a little heavier, or their thin parts go
    th = 74 if h < 14 else 120
    if ch in '+-': k = max(2, h // 5); m = h * 6 // 10 // 2 * 2 + k % 2; a = np.zeros((m, m), bool); c = (m - k) // 2; a[c:c + k] = True; a[:, c:c + k] |= ch == '+'; return a
    best = None
    for size in range(6, 60):
        f = ImageFont.truetype(FONT, size); l, t, r, b = f.getbbox('0', anchor='ls'); 
        if -t > h or f.getbbox(ch, anchor='ls')[2] - f.getbbox(ch, anchor='ls')[0] > w: break
        best = f
    im = Image.new('L', (w + 8, h + 12)); ImageDraw.Draw(im).text(((w + 8) / 2, h + 4), ch, font=best, fill=255, anchor='ms'); a = np.asarray(im) > th; ys, xs = np.nonzero(a); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
def cell(a, w, h, edge): # white above, a shade below, a bright top edge, and dark all round
    m = np.zeros((h, w), bool); y, x = (h - a.shape[0]) // 2, (w - a.shape[1]) // 2; m[y:y + a.shape[0], x:x + a.shape[1]] = a; g = m.copy()
    for _ in range(edge): n = g.copy(); n[1:] |= g[:-1]; n[:-1] |= g[1:]; n[:, 1:] |= g[:, :-1]; n[:, :-1] |= g[:, 1:]; g = n
    q = np.zeros((h, w, 4), 'u1'); q[g] = (14, 8, 18, 255); v = np.where(np.arange(h)[:, None] < h * .56, 255, 205) * np.ones((h, w)); q[m] = np.stack([v[m]] * 3 + [np.full(m.sum(), 255)], -1).astype('u1'); return Image.fromarray(q)
if __name__ == '__main__':
    A = Image.new('RGBA', (20 * len(CHARS), 42))
    for i, k in enumerate(CHARS): A.paste(cell(glyph(k, 9, 10), 11, 14, 1), (i * 11, 0)); A.paste(cell(glyph(k, 16, 22), 20, 26, 2), (i * 20, 16))
    A.save(os.path.join(os.path.dirname(__file__), '../assets/type/digits.png'), optimize=True); print(A.size)
