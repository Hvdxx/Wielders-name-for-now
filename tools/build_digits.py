"""The figures that fly off a blow: assets/type/digits.png. Thick, plain, no two alike, with a heavy dark edge, so that they read in the middle of anything.
Row 0: 11 x 14 a cell, row 1 (y 16): the same twice as large, 20 x 26, for a critical hit. In the order of CHARS (scripts/tally.gd counts on it)."""
import os
import numpy as np
from PIL import Image
CHARS = '0123456789+-!XP'
F = {'0': '.#####.|#######|##...##|##...##|##...##|##...##|##...##|##...##|#######|.#####.', '1': '..###..|.####..|#####..|..###..|..###..|..###..|..###..|..###..|#######|#######', '2': '.#####.|#######|##...##|.....##|....###|..####.|.####..|###....|#######|#######',
     '3': '#######|#######|....###|...###.|..####.|....###|.....##|##...##|#######|.#####.', '4': '....###|...####|..#####|.###.##|###..##|##...##|#######|#######|.....##|.....##', '5': '#######|#######|##.....|######.|#######|.....##|.....##|##...##|#######|.#####.',
     '6': '..####.|.#####.|###....|##.....|######.|#######|##...##|##...##|#######|.#####.', '7': '#######|#######|.....##|....###|....##.|...###.|...##..|..###..|..##...|..##...', '8': '.#####.|#######|##...##|##...##|.#####.|#######|##...##|##...##|#######|.#####.',
     '9': '.#####.|#######|##...##|##...##|#######|.######|.....##|....###|.#####.|.####..', '+': '.......|.......|..###..|..###..|#######|#######|..###..|..###..|.......|.......', '-': '.......|.......|.......|.......|#######|#######|.......|.......|.......|.......',
     '!': '..###..|..###..|..###..|..###..|..###..|...#...|...#...|.......|..###..|..###..', 'X': '##...##|##...##|###.###|.#####.|..###..|..###..|.#####.|###.###|##...##|##...##', 'P': '######.|#######|##...##|##...##|#######|######.|##.....|##.....|##.....|##.....'}
def twice(a): # twice as large, with the steps of its slopes filled in (scale2x)
    p = np.pad(a, 1); o = np.zeros((a.shape[0] * 2, a.shape[1] * 2), bool); E = p[1:-1, 1:-1]; B, D, F_, H = p[:-2, 1:-1], p[1:-1, :-2], p[1:-1, 2:], p[2:, 1:-1]; k = (B != H) & (D != F_)
    o[0::2, 0::2] = np.where(k & (D == B), D, E); o[0::2, 1::2] = np.where(k & (B == F_), F_, E); o[1::2, 0::2] = np.where(k & (D == H), D, E); o[1::2, 1::2] = np.where(k & (H == F_), F_, E); return o
def cell(a, w, h, edge): # white above, a shade below, a bright top edge, and dark all round
    m = np.zeros((h, w), bool); y, x = (h - a.shape[0]) // 2, (w - a.shape[1]) // 2; m[y:y + a.shape[0], x:x + a.shape[1]] = a; g = m.copy()
    for _ in range(edge): n = g.copy(); n[1:] |= g[:-1]; n[:-1] |= g[1:]; n[:, 1:] |= g[:, :-1]; n[:, :-1] |= g[:, 1:]; g = n
    q = np.zeros((h, w, 4), 'u1'); q[g] = (14, 8, 18, 255); v = np.where(np.arange(h)[:, None] < h * .56, 255, 205) * np.ones((h, w)); q[m] = np.stack([v[m]] * 3 + [np.full(m.sum(), 255)], -1).astype('u1'); return Image.fromarray(q)
if __name__ == '__main__':
    A = Image.new('RGBA', (20 * len(CHARS), 42))
    for i, k in enumerate(CHARS): a = np.array([[q == '#' for q in r] for r in F[k].split('|')]); A.paste(cell(a, 11, 14, 2), (i * 11, 0)); A.paste(cell(twice(a) if k != '+' else np.kron(a, np.ones((2, 2), bool)), 20, 26, 2), (i * 20, 16))
    A.save(os.path.join(os.path.dirname(__file__), '../assets/type/digits.png'), optimize=True); print(A.size)
