"""
Paints the campfire: assets/scenery/camp.png (stones, logs, a kettle, two seats; its foot is 4 px
above the bottom, its middle at x = 64) and flame.png (12 frames of fire side by side, 40 x 56,
foot at the bottom middle). Usage: python tools/build_props.py
"""
import math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from pixels import Canvas, auto, ramp
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'scenery'); N = 12
RED, ORANGE, GOLD, WHITE = (np.array([ramp(h)[0]] * 2) for h in ('#b8321c', '#f0702a', '#ffb93e', '#fff0b0'))


def flame(c, x, y, f, n=N, z=1.0):
    """Fire standing at (x, y), frame f of n. Every movement is a whole number of turns, so it loops."""
    t = 2 * math.pi * f / n
    for w, h, col, lag in ((11.5, 40, RED, 0), (8.8, 32, ORANGE, .5), (5.8, 22, GOLD, 1.0), (2.9, 11, WHITE, 1.4)):
        def edge(s): # one side, foot to tip: bulges low, sways more the higher it is
            return [(x + z * (s * w * (math.sin(math.pi * min(1, .28 + q * .72)) ** .9) * (1 + .16 * math.sin(2 * t - q * 7 + s + lag)) + q * q * 5.5 * math.sin(t - q * 3 + lag)), y - z * h * q * (1 + .10 * math.sin(2 * t + lag))) for q in np.linspace(0, 1, 9)]
        c.poly(edge(-1) + edge(1)[::-1], col, True)
        if h > 20: # a tongue that leans away on each side
            for s, k, p in ((-1, .62, 0), (1, .5, 2.2)): a = 1 + .25 * math.sin(t + p); c.poly([(x + s * w * .3 * z, y), (x + s * w * 1.02 * z, y - h * .14 * z), (x + z * s * (w * .95 + 1.6 * math.sin(2 * t + p)), y - h * k * a * z), (x + s * w * .5 * z, y - h * .3 * z)], col, True)
    for i in range(3): # pieces that tear off and rise
        q = (f / n + i / 3) % 1; r = 2.2 * (1 - q) * z
        if r > .7: c.ball((x + z * (5 * math.sin(i * 2.4 + q * 5)), y - z * (34 + q * 19)), r * .8, r * 1.4, (GOLD, ORANGE, RED)[min(2, int(q * 3))], True)


def camp():
    c = Canvas(128, 56); y = 52; stone, log, cut, iron, moss, wool = auto('#6a6a72', 4), ramp('#2a1a16', '#4a2e22', '#6e4830', '#94683f'), ramp('#7a5434', '#b98a56', '#dcb47c'), ramp('#16161e', '#2a2a36', '#444454', '#6a6a7c'), ramp('#2a3820', '#4a5a2c', '#6e7a3c'), ramp('#4a1c22', '#7a2c2c', '#a8483a', '#cc7450')
    for x in (13, 111): # two felled trunks to sit on, one with a blanket thrown over it
        c.tube([(x - 11, y - 5), (x + 11, y - 5)], [5.2, 5.0], log); e = x + (11 if x < 64 else -11); c.ball((e, y - 5), 2.6, 4.8, cut); c.ball((e, y - 5), 1.2, 2.4, cut[:2]); c.tube([(x - 8, y - 9.2), (x - 1, y - 9.8), (x + 3, y - 9)], [1.3, 1.6, .8], moss)
    c.poly([(105, y - 10.4), (115, y - 10.8), (116.4, y - 3), (113, y - 1.6), (109.6, y - 3), (104, y - 2)], wool, curve=True); c.tube([(104.6, y - 4), (115.8, y - 4.6)], [.5, .5], cut)
    for a, b in (((44, y), (63, y - 43)), ((84, y), (65, y - 43))): c.tube([a, b], [1.3, 1.0], log)
    c.tube([(64, y - 41), (64, y - 33)], [.5, .5], iron); c.tube([(58.6, y - 28), (60, y - 33.4), (68, y - 33.4), (69.4, y - 28)], [.5] * 4, iron); c.poly([(57.6, y - 28.6), (70.4, y - 28.6), (71, y - 23), (67.6, y - 19.6), (60.4, y - 19.6), (57, y - 23)], iron, curve=True); c.tube([(57.4, y - 28.4), (70.6, y - 28.4)], [1, 1], iron, base=.75)
    for x, r in ((51, 3.4), (57, 3), (64, 3.2), (71, 3), (77, 3.4)): c.ball((x, y - 3.4), r, r * .8, stone, base=.4)
    c.tube([(54, y - 1.6), (73, y - 7)], [2.1, 1.8], log); c.tube([(74, y - 1.6), (55, y - 7)], [2.1, 1.8], log); c.tube([(58, y - 3), (70, y - 3)], [1.4, 1.4], ORANGE, True); c.tube([(61, y - 5.6), (66, y - 5.4)], [.8, .8], GOLD, True)
    for x, r in ((47.6, 3.8), (54.4, 3.4), (61, 3.6), (67.6, 3.4), (74, 3.6), (80.6, 3.8)): c.ball((x, y - 1.6), r, r * .78, stone)
    c.finish(); return c


if __name__ == '__main__':
    c = camp(); a = c.image(); a.alpha_composite(c.glow_image()); a.save(f'{O}/camp.png', optimize=True); S = Image.new('RGBA', (40 * N, 56))
    for f in range(N): c = Canvas(40, 56); flame(c, 20, 55, f, N, .86); c.finish(); S.paste(c.glow_image(), (40 * f, 0))
    S.save(f'{O}/flame.png', optimize=True)
