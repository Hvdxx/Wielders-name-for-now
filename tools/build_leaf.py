"""What Linden rides, and what he hangs under: one enormous leaf. assets/sprites/leaf.png: a row for the plain one and a row for the one in bloom, six pictures of
144 x 64 to a row, as it beats. It points right; his feet are at (66, 34). Usage: python tools/build_leaf.py"""
import os
import numpy as np
from PIL import Image
from pixels import ramp
from fine import Fine as Canvas, more
from build_calls import bend
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/sprites'); W, H = 144, 64; sin, cos, pi = np.sin, np.cos, np.pi
def board(c, i, G, U, R, lit, petals=False):
    t = i / 6 * 2 * pi; f = 4.5 * sin(t); spine = lambda u: np.array([14 + 116 * u, 36 + 3.0 * sin(u * 3.1) - 25 * max(0, u - .66) ** 1.5 * 2.1 + f * .35 * cos(u * pi)]); wide = lambda u: 14.5 * sin(pi * min(1, u * .94 + .05)) ** .72 * (1 - .22 * u)
    N = 13; us = np.linspace(.03, 1, N); far = [spine(u) + (-2, -wide(u) * (.62 + .06 * sin(t))) for u in us]; near = [spine(u) + (1.5, wide(u) * (.86 - .16 * sin(t))) for u in us]
    def edge(P, s): # cut like a saw, every tooth pointing to where it is going
        out = []
        for a, b in zip(P[:-1], P[1:]): out += [a, a * .35 + b * .65 + (0, s * 2.6), b * .9 + a * .1]
        return out + [P[-1]]
    c.tex = 'leaf'; c.poly([spine(u) for u in us] + edge(near, 1)[::-1], U, base=.42, axis=(spine(0), spine(1))); c.poly([spine(u) for u in us] + edge(far, -1)[::-1], G, base=.62, axis=(spine(0), spine(1))); c.poly([spine(u) for u in us] + [p * .5 + spine(u) * .5 for p, u in zip(near, us)][::-1], G, base=.54, axis=(spine(0), spine(1)))
    c.tex = None
    for u in np.linspace(.12, .86, 7): a = spine(u); c.tube([a, a + (9, -wide(u) * .5)], [.7, .3], G[-2:], base=.6); c.tube([a, a + (9, wide(u) * .66)], [.7, .3], U[-2:], base=.5)
    c.tube([spine(u) for u in np.linspace(0, 1, 17)], np.linspace(2.2, .7, 17), R, base=.62); c.tube(bend([spine(0), spine(0) + (-7, -1), spine(0) + (-12, -9 - f * .5), spine(0) + (-7, -14 - f * .5)], 6), np.linspace(2.0, .6, 19), R, base=.6); c.tube([spine(u) + (0, -.8) for u in np.linspace(.1, .9, 11)], [.35] * 11, lit, True)
    if petals:
        for z in range(7): p = far[1 + z * 2 if 1 + z * 2 < N else N - 1] + (0, 1); [c.ball(p + (3 * cos(g + z), 2.4 * sin(g + z)), 2.1, 1.8, more(ramp('#a85070', '#dc88a4', '#f8c0cc', '#fff0f0')), base=.58) for g in np.arange(5) * 1.2566]; c.ball(p, 1.2, 1.1, ramp('#ffb84a', '#ffe08a'))
if __name__ == '__main__':
    A = Image.new('RGBA', (W * 6, H * 2)); G = more(ramp('#24381c', '#3e5a26', '#647c34', '#94a04a', '#c4c474')); U = more(ramp('#1a2816', '#2c401e', '#465a28', '#6a7a38')); R = more(ramp('#5a3a20', '#9c6c34', '#d0a050', '#f0d488'))
    P = more(ramp('#7c4058', '#b8647e', '#e498ac', '#f8c8d0', '#fff0f0')); Q = more(ramp('#54283c', '#8a4860', '#bc7088', '#e09cac'))
    for j, a in enumerate(((G, U, R, ramp('#e0c868', '#fff0a8')), (P, Q, R, ramp('#ffe08a', '#fff6cc'), True))):
        for i in range(6): c = Canvas(W, H); board(c, i, *a); c.finish(); im = c.image(); im.alpha_composite(c.glow_image()); A.paste(im, (i * W, j * H))
    A.save(f'{OUT}/leaf.png', optimize=True); print(A.size)
