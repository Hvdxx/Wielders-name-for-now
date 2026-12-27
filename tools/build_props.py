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
from fine import Fine, more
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


# ---- things that stand about in each land. Every painter gets (canvas, x of its middle, y of the ground)
W_ = lambda *h: ramp(*h)
def P_(x, y, *q): return [(x + a, y - b) for a, b in q]
MOSS, WOOD, ROCK = W_('#1f2c1a', '#3a4c24', '#5d6e32', '#8c9450'), W_('#241a18', '#3e2c24', '#604636', '#8a6a4e'), W_('#232c30', '#3a474a', '#5a6a66', '#86968a', '#b0bca8')
SEA, REEF, KELP = W_('#12233c', '#1f3e5c', '#386280', '#6694a6', '#9cc4c4'), W_('#5a2444', '#94406a', '#cc6c8c', '#f0a8b4'), W_('#0e3a44', '#1c5c60', '#38887c', '#74c0a0')
CHAR, SAND, BONE = W_('#160e14', '#2a1a20', '#46302e', '#6c4a40'), W_('#4a2c26', '#7c4e3a', '#ac7a52', '#d8ae7c'), W_('#6a5242', '#a08466', '#d0b890', '#f0e2c0')
NIGHT, BRASS, CLOTH = W_('#181428', '#2c2442', '#483c60', '#706086', '#a094ac'), W_('#4a3018', '#8a6028', '#c89a40', '#f4d684'), W_('#3a1430', '#6a2444', '#a03c54', '#d06c68')
EMB, CYAN, LIME, WAX = W_('#e8702a', '#ffb84a', '#fff0b0'), W_('#4fc8e0', '#a0f4ff', '#f0ffff'), W_('#7cd8b0', '#c0ffd8', '#f4fff0'), W_('#ffb93e', '#fff0b0', '#ffffff')
def mush(c, x, y, h, r, cap, glow_=None): c.tube(P_(x, y, (0, 0), (1, h * .5), (0, h)), [r * .26, r * .2, r * .22], BONE); c.poly(P_(x, y, (-r, h - 1), (-r * .8, h + r * .5), (0, h + r * .86), (r * .8, h + r * .5), (r, h - 1), (0, h + 1)), cap, curve=True, base=.62); [c.ball(P_(x, y, (a * r, h + b * r))[0], max(.6, r * .13), max(.6, r * .1), BONE if glow_ is None else glow_, glow_ is not None) for a, b in ((-.5, .3), (.1, .56), (.55, .24))]
def blades(c, x, y, n, h, ram, seed=1):
    r = np.random.default_rng(seed)
    for i in range(n): a = r.uniform(-14, 14); L = h * r.uniform(.5, 1); c.tube(P_(x, y, (a, 0), (a * 1.2, L * .6), (a * 1.6 + r.uniform(-3, 3), L)), [.8, .7, .3], ram, base=r.uniform(.3, .8))
def d_shrooms(c, x, y): mush(c, x - 9, y, 26, 13, REEF, LIME); mush(c, x + 9, y, 16, 10, REEF, LIME); mush(c, x + 20, y, 8, 6, REEF, LIME); mush(c, x - 22, y, 9, 6, REEF, LIME); blades(c, x, y, 9, 9, MOSS)
def d_face(c, x, y): c.poly(P_(x, y, (-24, 0), (-26, 14), (-16, 30), (2, 34), (18, 26), (24, 10), (22, 0)), ROCK, curve=True, base=.6); c.poly(P_(x, y, (12, 20), (22, 16), (26, 8), (18, 6)), ROCK, curve=True, base=.76); c.tube(P_(x, y, (4, 21), (14, 21)), [1.6, 1.2], ROCK[:2]); c.tube(P_(x, y, (8, 6), (20, 5)), [.8, .8], ROCK[:2]); c.cloud([(x + a, y - b, q) for a, b, q in ((-18, 26, 6), (-9, 32, 7), (2, 34, 5), (-23, 17, 5))], MOSS, .6); blades(c, x + 10, y, 8, 10, MOSS)
def d_arch(c, x, y): [c.tube(P_(x, y, *q), r, WOOD) for q, r in ((((-42, 0), (-38, 30), (-14, 54), (14, 52), (36, 28), (44, 0)), [8, 6, 5, 5, 6, 9]), (((-34, 0), (-24, 34), (4, 60), (22, 44)), [4, 3, 2.4, 1]))]; c.cloud([(x + a, y - b, q) for a, b, q in ((-28, 47, 7), (-14, 58, 8), (4, 60, 8), (20, 53, 7), (34, 38, 5))], MOSS, .6); [c.tube(P_(x, y, (a, b), (a + 1, b - 9), (a - 1, b - h)), [.8, .7, .4], MOSS) for a, b, h in ((-20, 46, 17), (-6, 50, 24), (9, 50, 15), (22, 44, 20))]; blades(c, x - 40, y, 7, 10, MOSS); blades(c, x + 40, y, 7, 10, MOSS, 2)
def d_lantern(c, x, y): c.poly(P_(x, y, (-9, 0), (-7, 5), (7, 5), (9, 0)), ROCK); c.tube(P_(x, y, (0, 4), (0, 22)), [3.4, 2.8], ROCK); c.poly(P_(x, y, (-9, 22), (9, 22), (7, 26), (-7, 26)), ROCK, base=.7); c.poly(P_(x, y, (-6, 26), (6, 26), (6, 36), (-6, 36)), ROCK[:3]); c.poly(P_(x, y, (-3.4, 27.4), (3.4, 27.4), (3.4, 34.6), (-3.4, 34.6)), LIME, True); c.poly(P_(x, y, (-12, 36), (12, 36), (4, 44), (0, 47), (-4, 44)), ROCK, base=.66); c.cloud([(x - 7, y - 39, 3.4), (x + 1, y - 45, 3)], MOSS, .6); blades(c, x, y, 7, 8, MOSS)
def d_stump(c, x, y): c.poly(P_(x, y, (-22, 0), (-13, 6), (-12, 24), (-8, 30), (-3, 22), (3, 27), (10, 20), (12, 6), (22, 0)), WOOD, base=.55); [c.tube(P_(x, y, (a, 3), (a * .9, 20)), [.5, .5], WOOD[:2]) for a in (-7, -1, 6)]; mush(c, x + 14, y - 8, 4, 5, SAND); mush(c, x - 13, y - 13, 4, 4.4, SAND); c.cloud([(x - 10, y - 4, 4), (x + 4, y - 3, 3.6)], MOSS, .6); blades(c, x, y, 9, 13, MOSS)
def d_coral(c, x, y):
    def br(p, a, L, r, n):
        q = p + np.array([math.sin(math.radians(a)), -math.cos(math.radians(a))]) * L; c.tube([p, q], [r, r * .8], REEF, base=.6)
        if n: br(q, a - 26, L * .78, r * .76, n - 1); br(q, a + 24, L * .74, r * .76, n - 1)
        else: c.ball(q, r * 1.1, r * 1.1, REEF, base=.8)
    br(np.array([x - 6., y]), -8, 12, 3, 3); br(np.array([x + 14., y]), 16, 8, 2.2, 2); blades(c, x + 4, y, 8, 20, KELP)
def d_clam(c, x, y): c.poly(P_(x, y, (-22, 4), (-24, 20), (-12, 32), (6, 34), (20, 26), (22, 12)), SEA, curve=True, base=.44); [c.tube(P_(x, y, (0, 6), (a, 30 - abs(a + 2) * .3)), [.7, .9], SEA[:2]) for a in (-17, -8, 2, 12)]; c.ball(P_(x, y, (0, 12))[0], 6, 6, CYAN, True); c.poly(P_(x, y, (-24, 6), (-16, 10), (0, 7), (16, 10), (24, 6), (16, 0), (-16, 0)), SEA, curve=True, base=.66); blades(c, x - 20, y, 5, 16, KELP, 3)
def d_ship(c, x, y): c.poly(P_(x, y, (-52, 0), (-50, 8), (10, 10), (44, 26), (56, 44), (50, 20), (40, 0)), WOOD * np.array([.7, .9, 1.15]), base=.5); [c.tube(P_(x, y, (a, 4), (a - 5, h * .6), (a + 1, h)), [2.6, 2.0, 1.0], WOOD * np.array([.7, .9, 1.15]), base=.6) for a, h in ((-42, 26), (-28, 34), (-14, 40), (0, 42), (14, 38))]; c.tube(P_(x, y, (-54, 9), (10, 11), (46, 28), (60, 50)), [1.6, 1.6, 1.8, 1.2], WOOD * np.array([.8, 1.0, 1.25]), base=.72); [c.tube(P_(x, y, (a, b), (a + 1, b - 12), (a - 1, b - 22)), [1, .9, .4], KELP) for a, b in ((-28, 34), (0, 42), (57, 46))]; blades(c, x - 34, y, 8, 18, KELP); blades(c, x + 24, y, 8, 16, KELP, 5)
def d_column(c, x, y): c.tube(P_(x, y, (-34, 6), (6, 7)), [7, 7], SEA); [c.tube(P_(x, y, (a, .6), (a, 12.6)), [.5, .5], SEA[:2]) for a in (-28, -18, -8, 2)]; c.poly(P_(x, y, (14, 0), (14, 26), (18, 30), (24, 24), (30, 28), (30, 0)), SEA, base=.6); c.poly(P_(x, y, (11, 0), (12, 5), (32, 5), (33, 0)), SEA, base=.74); [c.tube(P_(x, y, (a, 5), (a, 24)), [.5, .5], SEA[:2]) for a in (18, 22, 26)]; blades(c, x + 20, y, 8, 22, KELP, 4); blades(c, x - 24, y, 5, 14, KELP, 6)
def d_lamps(c, x, y): [(c.tube(P_(x, y, (a * .4, 0), (a, h * .6), (a + 3, h)), [1.3, 1.1, .8], KELP), c.ball(P_(x, y, (a + 3, h + 3))[0], 4.4, 4.6, CYAN, True), c.tube(P_(x, y, (a - 1, h + 7), (a + 3, h + 8.4), (a + 7, h + 7)), [.7, 1, .7], KELP)) for a, h in ((-16, 22), (-2, 36), (12, 16))]; blades(c, x, y, 12, 18, KELP, 8)
def d_shards(c, x, y): [(c.poly(P_(x, y, (a - w, 0), (a - w * .4 + t, h * .7), (a + t * 1.4, h), (a, 0)), CHAR, base=.8), c.poly(P_(x, y, (a, 0), (a + t * 1.4, h), (a + w * .5 + t, h * .6), (a + w, 0)), CHAR, base=.4), c.tube(P_(x, y, (a + w * .3, 1), (a + t, h * .4)), [.7, .4], EMB, True)) for a, w, h, t in ((-18, 6, 24, -6), (12, 7, 32, 7), (-3, 8, 46, 1), (24, 5, 16, 6))]
def d_bones(c, x, y): c.tube(P_(x, y, (-58, 4), (-30, 9), (4, 13), (22, 15)), [1.6, 2.6, 3, 2.4], BONE); [c.tube(P_(x, y, (a, 11), (a - 6, h * .8), (a + 5, h), (a + 11, h * .55)), [2, 1.8, 1.4, .7], BONE, base=.6) for a, h in ((-38, 24), (-26, 32), (-13, 38), (0, 36), (12, 30))]; c.poly(P_(x, y, (20, 6), (22, 22), (34, 28), (48, 22), (64, 11), (64, 5), (46, 7), (40, 1), (26, 0)), BONE, curve=True, base=.66); c.poly(P_(x, y, (31, 20), (38, 20), (37, 14), (32, 14)), CHAR[:2]); c.ball(P_(x, y, (34.6, 17))[0], 1.7, 1.7, EMB, True); [c.tube(P_(x, y, (a, 6), (a + .6, 2)), [.9, .3], BONE) for a in (48, 53, 58)]; [c.tube(P_(x, y, *q), [2, 1.4, .4], BONE) for q in (((26, 26), (18, 36), (6, 40)), ((33, 28), (28, 40), (18, 46)))]
def d_vent(c, x, y): c.poly(P_(x, y, (-24, 0), (-15, 8), (-9, 17), (9, 18), (15, 9), (25, 0)), CHAR, base=.6); c.poly(P_(x, y, (-8, 16), (8, 17), (5, 13), (-5, 12)), EMB, True); [c.tube(P_(x, y, *q), [1.3, 1.1, .6], EMB, True) for q in (((-6, 13), (-9, 7), (-17, 2)), ((5, 14), (6, 7), (14, 2)), ((0, 12), (1, 6), (-3, 1)))]; [c.ball(P_(x, y, (a, 1.6))[0], 3, 2.2, CHAR, base=.6) for a in (-29, 30)]
def d_burnt(c, x, y): c.tube(P_(x, y, (0, 0), (-2, 18), (3, 34), (-1, 50)), [6, 4.6, 3.4, 1.2], CHAR); [c.tube(P_(x, y, *q), r, CHAR) for q, r in ((((0, 24), (14, 34), (18, 46), (28, 52)), [2.8, 2, 1.4, .4]), (((1, 34), (-13, 42), (-18, 54)), [2.4, 1.6, .4]), (((-1, 12), (-12, 18), (-20, 18)), [2, 1.4, .4]))]; [c.tube(P_(x, y, *q), [.8, .7, .4], EMB, True) for q in (((-1, 4), (1, 14), (0, 22)), ((3, 26), (9, 31), (14, 35)))]; [c.tube(P_(x, y, (0, 2), (a, 0)), [3, 1], CHAR) for a in (-14, 14)]
def d_blades(c, x, y): [(c.tube(P_(x, y, (a, 0), (a + t, h)), [1.7, 1.4], W_('#3a2c34', '#6c5a5e', '#a8948c', '#dccab4')), c.tube(P_(x, y, (a + t - 4, h), (a + t + 4, h + 1)), [1, 1], BRASS), c.tube(P_(x, y, (a + t, h), (a + t * 1.2, h + 7)), [.9, 1], WOOD)) for a, t, h in ((-14, -5, 22), (-2, 2, 28), (12, 6, 20))]; c.tube(P_(x, y, (24, 0), (26, 52)), [1.4, 1], WOOD); c.poly(P_(x, y, (26, 50), (6, 46), (9, 38), (4, 31), (11, 26), (25, 29)), CLOTH, base=.6); c.ball(P_(x, y, (-24, 3))[0], 5, 4, CHAR)
def d_candles(c, x, y): c.tube(P_(x, y, (0, 0), (0, 40)), [1.8, 1.2], BRASS); c.poly(P_(x, y, (-9, 0), (-3, 5), (3, 5), (9, 0)), BRASS); [c.tube(P_(x, y, (0, 26), (a * .8, 24), (a, 32)), [1.1, 1, 1], BRASS) for a in (-13, 13)]; [(c.tube(P_(x, y, (a, h), (a, h + 7)), [1.6, 1.4], BONE), c.poly(P_(x, y, (a - 1.7, h + 8), (a, h + 14), (a + 1.7, h + 8), (a, h + 6.8)), WAX, True)) for a, h in ((-13, 32), (0, 40), (13, 32))]
def d_robed(c, x, y): c.poly(P_(x, y, (-14, 0), (-14, 8), (14, 8), (14, 0)), NIGHT, base=.66); c.poly(P_(x, y, (-10, 8), (-8, 34), (-4, 46), (4, 46), (9, 32), (11, 8)), NIGHT, curve=False, base=.6); c.poly(P_(x, y, (-6, 42), (-6, 54), (0, 60), (6, 53), (5, 42)), NIGHT, curve=True, base=.7); c.poly(P_(x, y, (-1, 45), (5, 45), (5, 53), (0, 54)), NIGHT[:2]); c.tube(P_(x, y, (-6, 34), (4, 28), (11, 32)), [2.6, 2.4, 1.8], NIGHT, base=.7); c.ball(P_(x, y, (13, 35))[0], 3.2, 3.2, WAX, True); [c.tube(P_(x, y, (a, 9), (a * .6, 30)), [.6, .5], NIGHT[:2]) for a in (-5, 1, 6)]
def d_bell(c, x, y): c.poly(P_(x, y, (-24, 2), (-22, 12), (-10, 26), (2, 32), (12, 28), (6, 14), (10, 0)), BRASS, curve=True, base=.5); c.tube(P_(x, y, (-25, 6), (8, -1)), [2.2, 2.2], BRASS, base=.7); c.tube(P_(x, y, (2, 31), (8, 36), (13, 30)), [1.8, 1.8, 1.6], BRASS); c.tube(P_(x, y, (-14, 22), (-9, 13), (-13, 5)), [.8, .8, .5], NIGHT[:2]); [c.poly(P_(x, y, (a - w, 0), (a - w * .6, h), (a + w * .8, h * .8), (a + w, 0)), NIGHT, base=.6) for a, w, h in ((20, 7, 9), (31, 4, 6))]
def d_banner(c, x, y): c.tube(P_(x, y, (0, 0), (0, 70)), [1.7, 1.2], WOOD); c.tube(P_(x, y, (-15, 66), (15, 66)), [1.2, 1.2], BRASS); c.ball(P_(x, y, (0, 72))[0], 2.4, 2.4, BRASS); c.poly(P_(x, y, (-13, 65), (13, 65), (12, 34), (8, 22), (4, 30), (-1, 18), (-6, 28), (-12, 24)), CLOTH, base=.6); [c.tube(P_(x, y, (q, 60), (q * .4, 50), (q, 40)), [1, 1, 1], BRASS) for q in (-6, 6)]; c.ball(P_(x, y, (0, 50))[0], 2.8, 2.8, BRASS); [c.ball(P_(x, y, (a, 1.4))[0], 4, 3, NIGHT, base=.6) for a in (-5, 5)]
def d_gate(c, x, y): [c.poly(P_(x, y, *q), NIGHT, base=b) for q, b in ((((-44, 0), (-43, 62), (-39, 72), (-30, 66), (-30, 0)), .6), (((30, 0), (30, 46), (35, 40), (43, 44), (44, 0)), .56), (((-34, 60), (-20, 74), (2, 78), (0, 70), (-16, 66), (-30, 54)), .7))]; [c.tube(P_(x, y, (a, h), (a + 9, h)), [.6, .6], NIGHT[:2]) for a, h in ((-42, 14), (-41, 30), (-42, 46), (32, 14), (32, 30))]; [c.poly(P_(x, y, (a - w, 0), (a - w * .5, h), (a + w * .7, h * .8), (a + w, 0)), NIGHT, base=.62) for a, w, h in ((-10, 8, 9), (6, 6, 6), (18, 7, 10))]; [c.tube(P_(x, y, (-37, 20 + i * 12), (-34, 24 + i * 12), (-37, 28 + i * 12)), [.8, .8, .8], WAX, True) for i in range(3)]
MARB, GILT, SKYG = W_('#4a4666', '#7c7490', '#b0a4b0', '#dccfc4', '#fbf0dc'), W_('#6a4420', '#a87430', '#e0ac48', '#fbe08c'), W_('#94803e', '#c0a044', '#e4c860', '#f8e898')
def d_colonnade(c, x, y): [(c.poly(P_(x, y, (a - 6, 0), (a - 5, h), (a + 5, h), (a + 6, 0)), MARB, base=.6), c.poly(P_(x, y, (a - 8, h), (a - 8, h + 5), (a + 8, h + 5), (a + 8, h)), MARB, base=.74), [c.tube(P_(x, y, (a + q, 3), (a + q, h - 3)), [.5, .5], MARB[:2]) for q in (-2, 2)]) for a, h in ((-34, 56), (-8, 56), (20, 30))]; c.poly(P_(x, y, (-44, 61), (-42, 69), (2, 69), (0, 61)), MARB, base=.68); c.poly(P_(x, y, (30, 0), (34, 10), (48, 8), (46, 0)), MARB, base=.6); blades(c, x + 20, y, 8, 12, SKYG)
def d_goldtree(c, x, y): c.tube(P_(x, y, (0, 0), (-3, 18), (4, 34), (0, 48)), [6, 4.4, 3.4, 1.6], MARB[:4]); [c.tube(P_(x, y, *q), [2.8, 2, .8], MARB[:4]) for q in (((1, 28), (14, 36), (22, 46)), ((0, 24), (-14, 32), (-20, 42)))]; c.cloud([(x + a, y - b, q) for a, b, q in ((-20, 46, 9), (-8, 58, 11), (8, 62, 11), (22, 50, 9), (2, 48, 9))], GILT, .6); [c.ball(P_(x, y, (a, b))[0], 1.3, 1.3, WAX, True) for a, b in ((-18, 50), (-4, 60), (12, 56), (22, 46))]; blades(c, x, y, 9, 9, SKYG)
def d_birdstone(c, x, y): c.poly(P_(x, y, (-14, 0), (-12, 14), (12, 14), (14, 0)), MARB, base=.6); c.poly(P_(x, y, (-10, 14), (-12, 34), (-4, 48), (6, 46), (10, 30), (8, 14)), MARB, curve=True, base=.64); c.poly(P_(x, y, (-6, 40), (-26, 56), (-34, 44), (-24, 26), (-8, 18)), MARB, base=.56); c.ball(P_(x, y, (6, 50))[0], 6, 6, MARB, base=.7); c.poly(P_(x, y, (10, 53), (20, 48), (10, 47)), GILT); c.tube(P_(x, y, (-7, 8), (7, 8)), [1.4, 1.4], WAX, True)
def d_chimes(c, x, y): [c.tube(P_(x, y, (a, 0), (a * .9, 52)), [1.8, 1.4], WOOD) for a in (-18, 18)]; c.tube(P_(x, y, (-24, 52), (0, 56), (24, 52)), [2, 2.4, 2], WOOD); [(c.tube(P_(x, y, (a, 52), (a, 52 - l * .4)), [.4, .4], BRASS), c.tube(P_(x, y, (a, 52 - l * .4), (a + 1, 52 - l)), [1.6, 1.6], GILT, base=.7)) for a, l in ((-11, 22), (-4, 30), (4, 26), (11, 19))]; blades(c, x, y, 8, 9, SKYG)
def d_kite(c, x, y): c.tube(P_(x, y, (-8, 0), (-6, 56)), [1.6, 1.1], WOOD); c.tube(bend_([(x - 6, y - 56), (x + 10, y - 60), (x + 26, y - 70)]), [.4] * 9, BRASS); c.poly(P_(x, y, (26, 58), (36, 72), (28, 84), (16, 72)), CLOTH, base=.6); [c.poly(P_(x, y, (a, b), (a + 5, b + 3), (a + 4, b - 4)), GILT) for a, b in ((22, 52), (17, 44), (20, 35))]; c.poly(P_(x, y, (-6, 54), (16, 48), (8, 42), (17, 35), (-6, 32)), SEA[1:], base=.62); blades(c, x - 6, y, 7, 9, SKYG)
def bend_(P): P = [np.array(p, float) for p in P]; return [(1 - t) ** 2 * P[0] + 2 * t * (1 - t) * P[1] + t * t * P[2] for t in np.linspace(0, 1, 9)]
def gate(c, x, y): # stones round a wind that only goes up
    for s in (-1, 1): c.poly(P_(x, y, (s * 38, 0), (s * 36, 62), (s * 30, 74), (s * 24, 60), (s * 24, 0)), MARB, base=.6); [c.tube(P_(x, y, (s * 30 - 3, 16 + i * 15), (s * 30 + 2, 22 + i * 15), (s * 30 - 3, 27 + i * 15)), [1, 1, 1], WAX, True) for i in range(3)]; c.poly(P_(x, y, (s * 46, 0), (s * 44, 7), (s * 20, 7), (s * 18, 0)), MARB, base=.72); blades(c, x + s * 34, y, 6, 9, MOSS)
    c.tube(P_(x, y, (-20, 2), (0, 4), (20, 2)), [2, 2.4, 2], MARB)
class Set(Fine):
    """The brush the great ones are painted with, which knows by its colours what a thing is made of."""
    MADE = {'bark': WOOD, 'stone': ROCK, 'scale': SEA, 'flesh': REEF, 'leaf': KELP, 'bone': BONE, 'iron': BRASS, 'cloth': CLOTH, 'moss': MOSS}; MADE_ = [(k, v[0] / v[0].sum()) for k, v in MADE.items()] + [('stone', v[0] / v[0].sum()) for v in (CHAR, NIGHT, MARB)]
    def _as(self, ram, glow): h = np.asarray(ram)[0]; self.tex = None if glow or len(ram) < 3 else min(self.MADE_, key=lambda q: np.abs(q[1] - h / max(1, h.sum())).sum())[0]; return ram if glow or len(ram) < 3 else more(ram)
    def tube(self, pts, radii, ram, glow=False, **q): ram = self._as(ram, glow); self.tex = self.tex if max(radii) > 1.6 else None; super().tube(pts, radii, ram, glow, **q)
    def ball(self, c, rx, ry, ram, glow=False, **q): super().ball(c, rx, ry, self._as(ram, glow), glow, **q)
    def poly(self, pts, ram, glow=False, **q): super().poly(pts, self._as(ram, glow), glow, **q)
    def cloud(self, balls, ram, base=.5): r = np.random.default_rng(7); ram = self._as(ram, False); self.tex = 'moss'; Fine.cloud(self, [(x + a * q, y + b * q, q * z) for x, y, q in balls for a, b, z in [(r.uniform(-.7, .7), r.uniform(-.6, .6), r.uniform(.42, .7)) for _ in range(7)]], ram, base)
DECOR = dict(gloam=(d_shrooms, d_face, d_arch, d_lantern, d_stump), hollow=(d_coral, d_clam, d_ship, d_column, d_lamps), cinder=(d_shards, d_bones, d_vent, d_burnt, d_blades), spire=(d_candles, d_robed, d_bell, d_banner, d_gate), sky=(d_colonnade, d_goldtree, d_birdstone, d_chimes, d_kite))


def decor():
    """decor.png: a row for each land, five things to a row in cells of 132 x 88, foot 4 px above the bottom; decor_glow.png holds what shines."""
    A = Image.new('RGBA', (132 * 5, 88 * len(DECOR))); B = A.copy()
    for j, land in enumerate(DECOR):
        for i, fn in enumerate(DECOR[land]): c = Set(132, 88); fn(c, 66, 84); c.finish(); A.paste(c.image(), (i * 132, j * 88)); B.paste(c.glow_image(), (i * 132, j * 88))
    return A, B


# ---- the signs of the elements
def sign(e, n, fine=True):
    if e == 'azure': q = np.asarray(sign('fire', n)).copy(); q[..., :3] = q[..., [2, 1, 0]]; return Image.fromarray(q)  # the same flame, hotter
    """One element's sign, n pixels wide and tall, everything in proportion."""
    c = Canvas(n, n); u = n / 16; P = lambda *q: [(x * u, y * u) for x, y in q]; F = lambda h: np.array([ramp(h)[0]] * 2); T = lambda q, w, r: c.tube(P(*q), [max(.42, v * u) for v in w], r)
    if e == 'fire':
        c.poly(P((8.6, .6), (11, 4.4), (13.6, 8), (13.8, 11.8), (11.4, 15), (8, 15.6), (4.4, 15), (2.2, 11.8), (2.6, 8), (4.6, 5.4), (5.4, 8), (7.4, 4.6)), F('#c63a1c')); c.poly(P((8.6, 5.4), (10.4, 8), (11.6, 10.6), (10.6, 13.8), (8, 15), (5.4, 13.8), (4.6, 11), (6, 9), (7, 10)), F('#f5862c'))
        if n > 8: c.poly(P((8.2, 9.6), (9.8, 11.8), (9.2, 14), (8, 14.6), (6.6, 14), (6.4, 12)), F('#ffe08a'))
    elif e == 'water':
        c.poly(P((8, .4), (10.6, 4.6), (13.4, 9), (12.8, 13), (10.2, 15.4), (8, 15.8), (5.8, 15.4), (3.2, 13), (2.6, 9), (5.4, 4.6)), ramp('#1f5688', '#2f7cae', '#4aa6cc'), curve=True, base=.5); c.poly(P((3, 10.4), (6, 9), (9, 10.8), (13, 9.4), (12.6, 13), (10, 15.2), (6, 15.2), (3.6, 13)), F('#236596'))
        if n > 8: T(((3.6, 10.2), (6, 9), (9, 10.8), (12.6, 9.4)), (.7, .8, .8, .6), F('#c8fbf2')); T(((6, 5.6), (5, 8)), (.8, .6), F('#e2fdff'))
    elif e == 'grass':
        c.poly(P((14.6, .8), (14.8, 6), (12.4, 11), (7.6, 13), (3.4, 11.6), (2.6, 7.6), (5.4, 3.6), (10, 1.6)), ramp('#4c6a2c', '#7c9a3c', '#a9be58'), curve=False, base=.55); c.poly(P((14.6, .8), (14.8, 6), (12.4, 11), (7.6, 13), (4.4, 12)), F('#5a7a32')); T(((1, 15.6), (4.6, 11.4), (9, 6.6), (12.6, 3)), (1.0, .8, .6, .4), F('#e4ec9c'))
        if n > 8: T(((7.4, 8.4), (6.4, 5.8)), (.45, .4), F('#e4ec9c')); T(((9.6, 6), (12.6, 6.2)), (.45, .4), F('#e4ec9c'))
    elif e == 'wind': [T(q, (1.1, 1.3, 1.2, .6), F(h)) for q, h in ((((1, 5.6), (8, 5.4), (12.6, 4), (10.6, 1.8)), '#fff4dc'), (((1.6, 8.8), (10, 8.8), (15, 7), (13.4, 4.6)), '#e8d8b8'), (((1, 12), (7, 12.2), (11.4, 13.6), (9, 15.2)), '#fff4dc'))]
    elif e == 'abyss':
        c.ball((8 * u, 8 * u), 7.6 * u, 7.6 * u, F('#0f2f52')); [c.tube(P(*[(8 + math.cos(a + k) * (7.2 - a * .95), 8 + math.sin(a + k) * (7.2 - a * .95)) for a in np.linspace(0, 6.4, 22)]), [max(.4, q * u) for q in np.linspace(1.3, .4, 22)], F(h)) for k, h in ((0, '#2f98b0'), (math.pi, '#54e0e4'))]; c.ball((8 * u, 8 * u), 1.7 * u, 1.7 * u, F('#e8ffff'))
    else:
        T(((8, 15.8), (8, 8)), (1.5, 1.2), F('#74563c')); T(((8, 11.4), (4.6, 8.4)), (.8, .6), F('#74563c')); T(((8, 10.6), (11.6, 7.6)), (.8, .6), F('#74563c')); [c.ball((x * u, y * u), q * u, q * u, F(h)) for x, y, q, h in ((4.2, 7.2, 3.2, '#4a5628'), (11.8, 7.0, 3.2, '#4a5628'), (8, 4.6, 4.2, '#6e7436'), (6.4, 4, 2.6, '#9a9448'), (10.6, 5.4, 1.9, '#9a9448'))]; [c.ball((x * u, y * u), max(.6, .95 * u), max(.6, .95 * u), F('#f4b4c4')) for x, y in ((4, 6.4), (8.6, 2.6), (12, 7.4))]
    c.finish(rim=0, under=0, fold=0); im = c.image(); o = Image.new('RGBA', (n + 2, n + 2)); a = np.pad(np.asarray(im)[..., 3] > 0, 1); g = a.copy()
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): g |= np.roll(a, (dy, dx), (0, 1))
    q = np.asarray(o).copy(); q[g] = (18, 12, 26, 255); o = Image.fromarray(q); o.alpha_composite(im, (1, 1)); return o


SIZES = (8, 15, 24)
def signs():
    """signs.png: a column for each element, a row for each size, and the same again in grey for what you do not have yet."""
    S = Image.new('RGBA', (7 * 28, 2 * 28 * 3))
    for i, e in enumerate(('fire', 'water', 'grass', 'azure', 'abyss', 'elder', 'wind')):
        for j, n in enumerate(SIZES): im = sign(e, n); S.paste(im, (i * 28, j * 28)); a = np.asarray(im).astype(float).copy(); l = a[..., :3].mean(-1, keepdims=True); a[..., :3] = l * .42 + np.array([20, 18, 28]); S.paste(Image.fromarray(a.clip(0, 255).astype('u1')), (i * 28, (j + 3) * 28))
    return S


# ---- the shrines out in the world, each with its element still at work in it
def altar(e):
    """120 x 100, its foot 4 px above the bottom, its middle at x = 60. Returns (lit, shining)."""
    c = Canvas(120, 100); y = 96; st = dict(fire=ramp('#241a20', '#40303a', '#664c50', '#94726a', '#c09c88'), water=ramp('#16263c', '#274460', '#40688a', '#6a96b0', '#a4c8d2'), grass=ramp('#222820', '#3c4636', '#5e6a50', '#8a9474', '#b8c09c'), storm=ramp('#1c1830', '#322a4c', '#50466e', '#7a6e98', '#aca2c4'))[e]; g = dict(fire=ramp('#ff9a2e', '#ffc650', '#fff0b0'), water=ramp('#4fc8e0', '#8df0ff', '#e2fdff'), grass=ramp('#a8d860', '#d8f088', '#f6ffd0'), storm=ramp('#9a86f0', '#c8b8ff', '#ffffff'))[e]
    for x, w, h, z in ((60, 52, 8, 0), (60, 40, 7, 8), (60, 28, 6, 15)): c.poly([(x - w, y - z), (x - w + 2, y - z - h), (x + w - 2, y - z - h), (x + w, y - z)], st, base=.5 + z * .012); c.tube([(x - w + 2.4, y - z - h + .6), (x + w - 2.4, y - z - h + .6)], [.7, .7], st, base=.86)
    for s in (-1, 1): # two standing stones, one of them broken
        x = 60 + s * 40; h = 58 if s < 0 else 40; c.poly([(x - 6, y - 8), (x - 5, y - 8 - h), (x - 1, y - 14 - h if s < 0 else y - 5 - h), (x + 5, y - 7 - h), (x + 6, y - 8)], st, base=.5); [c.tube([(x - 1.6, y - 20 - i * 13), (x + 1.8, y - 24 - i * 13), (x - 1.2, y - 27 - i * 13)], [.8, .8, .8], g, True) for i in range(4 if s < 0 else 2)]
    X, Y = 60, y - 21
    if e == 'fire': c.tube([(X, Y), (X, Y - 14)], [5, 3.4], st); c.poly([(X - 15, Y - 22), (X + 15, Y - 22), (X + 10, Y - 14), (X + 4, Y - 11), (X - 4, Y - 11), (X - 10, Y - 14)], st, base=.6); c.tube([(X - 15.6, Y - 22), (X + 15.6, Y - 22)], [1.6, 1.6], st, base=.84); [c.poly([(X + q - 1.6, Y - 19), (X + q + 1.6, Y - 19), (X + q, Y - 14)], g, True) for q in (-7, 0, 7)]; [c.ball((X + q, Y - 22.6), 3, 1.6, ramp('#5a2a20', '#a8402a', '#f0702a')) for q in (-8, -2, 4, 9)]
    elif e == 'water': c.poly([(X - 18, Y - 8), (X + 18, Y - 8), (X + 13, Y - 1), (X - 13, Y - 1)], st, base=.6); c.tube([(X - 18.4, Y - 8), (X + 18.4, Y - 8)], [1.6, 1.6], st, base=.84); c.tube([(X - 15, Y - 9.4), (X + 15, Y - 9.4)], [1, 1], g, True); c.tube([(X - 10, Y - 8), (X - 15, Y - 22), (X - 5, Y - 33), (X + 7, Y - 30), (X + 9, Y - 22)], [3.6, 3.6, 3.4, 3.2, 2.2], st); c.poly([(X + 4, Y - 27), (X + 15, Y - 22), (X + 11, Y - 18), (X + 5, Y - 20)], st, base=.7); [c.tube([(X - 16 + q * 3.4, Y - 22 - q * 6), (X - 20 + q * 3.4, Y - 26 - q * 7)], [1.3, .4], st) for q in range(3)]; c.ball((X + 13, Y - 18), 1.4, 1.4, g, True)
    elif e == 'grass': c.poly([(X - 12, Y), (X - 13, Y - 20), (X - 6, Y - 31), (X + 5, Y - 32), (X + 13, Y - 21), (X + 12, Y)], st, curve=True, base=.6); bark = ramp('#2b1f1a', '#4e382a', '#74563c', '#a08058'); [c.tube(P_, [2.4, 2.2, 1.8, .8], bark) for P_ in ([(X - 20, Y + 2), (X - 12, Y - 8), (X + 2, Y - 14), (X + 14, Y - 26)], [(X + 21, Y + 2), (X + 12, Y - 6), (X - 4, Y - 20), (X - 11, Y - 32)])]; c.ball((X, Y - 17), 4.6, 5.6, g, True); lf = ramp('#3c5628', '#5f7c34', '#8ca244', '#c0c868'); [c.poly([(X + a, Y + b), (X + a + d, Y + b - 7), (X + a + d * 2.2, Y + b - 6), (X + a + d * 1.4, Y + b - 1)], lf, curve=True, base=.7) for a, b, d in ((14, -26, 4), (-11, -32, -4), (-3, -32, 3), (13, -14, 4), (-13, -12, -4))]
    else: c.tube([(X, Y), (X, Y - 40)], [4.4, 1.2], st); [c.tube([(X - q, Y - 6 - i * 8), (X, Y - 4 - i * 8), (X + q, Y - 6 - i * 8)], [1.3, 1.5, 1.3], ramp('#5a3c1c', '#96682a', '#cf9c40', '#f4d684')) for i, q in enumerate((10, 8.6, 7, 5.4))]; c.ball((X, Y - 43), 4.4, 4.4, g, True)
    c.finish(); return c.image(), c.glow_image()


if __name__ == '__main__':
    c = Set(110, 88); gate(c, 55, 84); c.finish(); q = c.image(); q.alpha_composite(c.glow_image()); q.save(f'{O}/gate.png', optimize=True)
    a, b = decor(); a.save(f'{O}/decor.png', optimize=True); b.save(f'{O}/decor_glow.png', optimize=True); signs().save(f'{O}/signs.png', optimize=True)
    for e in ('fire', 'water', 'grass'): a, g_ = altar(e); a.save(f'{O}/altar_{e}.png', optimize=True); g_.save(f'{O}/altar_{e}_glow.png', optimize=True)
    c = camp(); a = c.image(); a.alpha_composite(c.glow_image()); a.save(f'{O}/camp.png', optimize=True); S = Image.new('RGBA', (40 * N, 56))
    for f in range(N): c = Canvas(40, 56); flame(c, 20, 55, f, N, .86); c.finish(); S.paste(c.glow_image(), (40 * f, 0))
    S.save(f'{O}/flame.png', optimize=True)
