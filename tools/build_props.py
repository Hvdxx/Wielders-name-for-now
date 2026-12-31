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
from crests import crest
from build_calls import FIRE, WAVE_, FOAM_, GREEN, bend, leaf, lick
sin, cos, pi = math.sin, math.cos, math.pi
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
    for x in (16, 111): # two felled trunks to sit on, one with a blanket thrown over it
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
def sign(e, n):
    if n > 8 or e in ('volt', 'arc', 'dark', 'void'): c = Fine(n + 2, n + 2); crest(c, e, n / 2 + 1, n / 2 + 1, n / 2 - .6); c.finish(.2, .2, .5); im = c.image(); im.alpha_composite(c.glow_image()); return edged(im)
    if e == 'azure': q = np.asarray(sign('fire', n)).copy(); q[..., :3] = q[..., [2, 1, 0]]; return Image.fromarray(q)  # the same flame, hotter
    """One element's sign, n pixels wide and tall, everything in proportion."""
    c = Canvas(n, n); u = n / 16; P = lambda *q: [(x * u, y * u) for x, y in q]; F = lambda h: np.array([ramp(h)[0]] * 2); T = lambda q, w, r: c.tube(P(*q), [max(.42, v * u) for v in w], r)
    if e == 'fire':
        c.poly(P((8.6, .6), (11, 4.4), (13.6, 8), (13.8, 11.8), (11.4, 15), (8, 15.6), (4.4, 15), (2.2, 11.8), (2.6, 8), (4.6, 5.4), (5.4, 8), (7.4, 4.6)), F('#c63a1c')); c.poly(P((8.6, 5.4), (10.4, 8), (11.6, 10.6), (10.6, 13.8), (8, 15), (5.4, 13.8), (4.6, 11), (6, 9), (7, 10)), F('#f5862c'))
        if n > 8: c.poly(P((8.2, 9.6), (9.8, 11.8), (9.2, 14), (8, 14.6), (6.6, 14), (6.4, 12)), F('#ffe08a'))
    elif e == 'water':
        c.poly(P((8, .4), (10.6, 4.6), (13.4, 9), (12.8, 13), (10.2, 15.4), (8, 15.8), (5.8, 15.4), (3.2, 13), (2.6, 9), (5.4, 4.6)), ramp('#1f5688', '#2f7cae', '#4aa6cc'), curve=True, base=.5); c.poly(P((3, 10.4), (6, 9), (9, 10.8), (13, 9.4), (12.6, 13), (10, 15.2), (6, 15.2), (3.6, 13)), F('#236596'))
        if n > 8: T(((3.6, 10.2), (6, 9), (9, 10.8), (12.6, 9.4)), (.7, .8, .8, .6), F('#c8fbf2')); T(((6, 5.6), (5, 8)), (.8, .6), F('#e2fdff'))
    elif e == 'grass': # earth: two peaks of it, and the moss that has got to the top first
        c.poly(P((9.8, 15.4), (15.8, 15.4), (13.2, 6.6), (11.4, 5.2)), F('#5a4a3c')); c.poly(P((.4, 15.4), (12.6, 15.4), (7.6, 1.6), (5.8, .8)), F('#8a7050')); c.poly(P((6.6, 15.4), (12.6, 15.4), (7.6, 1.6), (6.4, 6.4), (8.2, 9.6)), F('#6a543e')); c.poly(P((3.4, 7.0), (5.8, .8), (7.6, 1.6), (9.6, 7.0), (7.6, 5.6), (6.2, 8.4), (4.8, 6.2)), ramp('#6c7a34', '#94a048', '#c0c470'), base=.6)
        if n > 8: T(((2.6, 13.2), (5.4, 12.4)), (.5, .4), F('#b89a70')); T(((4.2, 10.4), (6, 10.0)), (.45, .35), F('#b89a70')); c.poly(P((11.4, 5.2), (13.2, 6.6), (14.0, 9.0), (12.4, 7.6)), F('#94a048'))
    elif e in ('wind', 'gale'): [T(q, (1.1, 1.3, 1.2, .6), F(h)) for q, h in ((((1, 5.6), (8, 5.4), (12.6, 4), (10.6, 1.8)), '#fff4dc' if e == 'wind' else '#d8c0f8'), (((1.6, 8.8), (10, 8.8), (15, 7), (13.4, 4.6)), '#e8d8b8'), (((1, 12), (7, 12.2), (11.4, 13.6), (9, 15.2)), '#fff4dc'))]
    elif e == 'abyss':
        c.ball((8 * u, 8 * u), 7.6 * u, 7.6 * u, F('#0f2f52')); [c.tube(P(*[(8 + math.cos(a + k) * (7.2 - a * .95), 8 + math.sin(a + k) * (7.2 - a * .95)) for a in np.linspace(0, 6.4, 22)]), [max(.4, q * u) for q in np.linspace(1.3, .4, 22)], F(h)) for k, h in ((0, '#2f98b0'), (math.pi, '#54e0e4'))]; c.ball((8 * u, 8 * u), 1.7 * u, 1.7 * u, F('#e8ffff'))
    else:
        T(((8, 15.8), (8, 8)), (1.5, 1.2), F('#74563c')); T(((8, 11.4), (4.6, 8.4)), (.8, .6), F('#74563c')); T(((8, 10.6), (11.6, 7.6)), (.8, .6), F('#74563c')); [c.ball((x * u, y * u), q * u, q * u, F(h)) for x, y, q, h in ((4.2, 7.2, 3.2, '#4a5628'), (11.8, 7.0, 3.2, '#4a5628'), (8, 4.6, 4.2, '#6e7436'), (6.4, 4, 2.6, '#9a9448'), (10.6, 5.4, 1.9, '#9a9448'))]; [c.ball((x * u, y * u), max(.6, .95 * u), max(.6, .95 * u), F('#f4b4c4')) for x, y in ((4, 6.4), (8.6, 2.6), (12, 7.4))]
    c.finish(rim=0, under=0, fold=0); im = c.image(); o = Image.new('RGBA', (n + 2, n + 2)); a = np.pad(np.asarray(im)[..., 3] > 0, 1); g = a.copy()
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): g |= np.roll(a, (dy, dx), (0, 1))
    q = np.asarray(o).copy(); q[g] = (18, 12, 26, 255); o = Image.fromarray(q); o.alpha_composite(im, (1, 1)); return o


SIZES = (8, 15, 24)
def edged(im): # a dark line round it, whatever it stands on
    a = np.asarray(im)[..., 3] > 0; g = a.copy()
    for d, x in ((1, 0), (-1, 0), (1, 1), (-1, 1)): g |= np.roll(a, d, x)
    q = np.zeros((*a.shape, 4), 'u1'); q[g] = (18, 12, 26, 255); o = Image.fromarray(q); o.alpha_composite(im); return o
def signs():
    """signs.png: a column for each element, a row for each size, and the same again in grey for what you do not have yet."""
    S = Image.new('RGBA', (12 * 28, 2 * 28 * 3))
    for i, e in enumerate(('fire', 'water', 'grass', 'azure', 'abyss', 'elder', 'wind', 'gale', 'volt', 'arc', 'dark', 'void')):
        for j, n in enumerate(SIZES): im = sign(e, n); S.paste(im, (i * 28, j * 28)); a = np.asarray(im).astype(float).copy(); l = a[..., :3].mean(-1, keepdims=True); a[..., :3] = l * .42 + np.array([20, 18, 28]); S.paste(Image.fromarray(a.clip(0, 255).astype('u1')), (i * 28, (j + 3) * 28))
    return S


# ---- the shrines out in the world, each with its element still at work in it
AL = dict(braid=(more(W_('#16122a', '#2c2444', '#4a3e68', '#786a94', '#b8aac8')), WAVE_), fire=(more(W_('#16101a', '#2c2028', '#4a3438', '#745048', '#a87a62')), FIRE), water=(more(W_('#0e1a30', '#1c3450', '#325878', '#5a88a0', '#a0c8cc')), WAVE_), grass=(more(W_('#181c18', '#2c342a', '#4a5540', '#76805e', '#aeb48a')), GREEN), wind=(more(W_('#3c3654', '#645c7c', '#948aa0', '#c4b8bc', '#f0e6dc')), more(ramp('#6c6080', '#a498ac', '#d8c8c4', '#fbeed2', '#ffffff'))))
def altar(e):
    """176 x 144, its foot 4 px above the bottom, its middle at x = 88: steps, a gate with a way in, and its element at work on it. Returns (lit, shining)."""
    c = Fine(176, 144); X, Y = 88, 140; st, g = AL[e]; r = np.random.default_rng(len(e) * 7); P = lambda *q: [(X + a, Y - b) for a, b in q]; hot = {'fire': FIRE[2:], 'water': W_('#4fc8e0', '#8df0ff', '#e2fdff'), 'grass': W_('#b8c860', '#e0e890', '#fbffd8'), 'braid': W_('#b8a0f0', '#dcd0ff', '#ffffff'), 'wind': W_('#f0d8a8', '#fff0d0', '#ffffff')}[e]
    c.tex = 'stone'
    for k, (w, h, z) in enumerate(((84, 9, 0), (72, 8, 9), (60, 7, 17))): # steps, each cut stone its own, some of them gone
        x = -w
        while x < w - 4:
            l = min(r.integers(14, 28), w - x); d = r.uniform(0, 2.6) if r.random() < .3 else 0; c.poly(P((x + .5, z), (x + .8, z + h - d), (x + l - 1, z + h - r.uniform(0, .8)), (x + l - .5, z)), st, base=.46 + .05 * k + r.uniform(-.07, .07)); x += l
    b = 24; c.tex = None; c.poly(P((-21, b), (-21, b + 44), (-13, b + 57), (0, b + 62), (13, b + 57), (21, b + 44), (21, b)), W_('#050408', '#0c0a12', '#14101c'), base=.4); c.tex = 'stone' # the way in
    for i in range(9): # the arch, stone by stone, and its keystone
        a0, a1 = pi * i / 9, pi * (i + 1) / 9; m = (a0 + a1) / 2; q = 34 if i == 4 else 31 + r.uniform(-.8, 1); c.poly([(X - cos(t) * R_, Y - b - 42 - sin(t) * R_) for t, R_ in ((a0 + .03, 20), (a1 - .03, 20), (a1 - .03, q), (a0 + .03, q))], st[1:], base=.5 + .1 * (i % 2) - .06 * cos(m))
    for s in (-1, 1): # what holds it up: blocks, and beyond them two standing stones with writing on them
        for i in range(4): c.poly(P((s * 20, b + i * 11), (s * 20, b + i * 11 + 10), (s * (32 + r.uniform(-1, 1.4)), b + i * 11 + 10), (s * (32 + r.uniform(-1, 1.4)), b + i * 11)), st, base=.44 + .07 * (i % 2))
        h = 72 if s < 0 else 50; x = s * 56; c.poly(P((x - 10, 17), (x - 9, 17 + h), (x - 3, 26 + h) if s < 0 else (x - 4, 12 + h), (x + 3, 23 + h) if s < 0 else (x + 1, 20 + h), (x + 8, 15 + h), (x + 10, 17)), st, base=.5); c.poly(P((x - 13, 17), (x - 12, 25), (x + 12, 25), (x + 13, 17)), st[1:], base=.58); [c.poly(P((x - 10, v), (x - 10, v + 3), (x + 10, v + 3), (x + 10, v)), st, base=.4) for v in (30, 14 + h)]
        c.tex = None; [c.tube(P((x + a, v), (x + a2, v + 1)), [.6, .5], st[:2]) for a, a2, v in ((-8, -3, 40), (3, 8, 52), (-7, -2, 58))]
        for i in range(5 if s < 0 else 3): v = 36 + i * 9; [c.tube(P(*q), [1, 1], hot, True) for q in ([(x - 3, v), (x + 3, v + 3.4), (x - 3, v + 6.4)], [(x + 4.6, v + .4), (x + 4.6, v + 2)])]
        c.tex = 'stone'
    [c.ball((X + a, Y - q * .6), q, q * .72, st, base=.5) for a, q in ((-80, 4), (-73, 2.6), (76, 5), (83, 3), (40, 3), (46, 2))]; c.tex = None
    if e == 'braid': # three cords, one of each, plaited over the gate into one knot
        CO = (more(W_('#4a0e10', '#9c2a1c', '#e0602a', '#ffb060')), more(W_('#0c2444', '#1c5484', '#3c98c0', '#a0e4e8')), more(W_('#1e2c18', '#46602a', '#84983c', '#d0d480'))); c.tex = 'bark'
        for s in (-1, 1):
            for lay in range(24): u = lay / 24; [c.tube([(X + s * (np.interp(q, [0, .5, .8, 1], [66, 40, 22, 6]) + 6 * sin(q * 19 + k * 2.094)), Y - np.interp(q, [0, .5, .8, 1], [2, 60, 94, 102])) for q in (u, u + 1 / 24 + .01)], [3.6, 3.6], CO[k], base=.54) for k in sorted(range(3), key=lambda k: cos(u * 19 + k * 2.094))]
        c.tex = 'stone'; c.ball((X, Y - 106), 13, 13, st, base=.6); c.tex = None; [c.tube([(X + cos(t) * 9, Y - 106 + sin(t) * 9) for t in np.linspace(k * 2.094, k * 2.094 + 2.6, 12)], np.linspace(2.4, .8, 12), CO[k], base=.6) for k in range(3)]; c.ball((X, Y - 106), 4, 4, hot, True)
        for k, (n, a, v) in enumerate((('fire', -34, 122), ('water', 0, 132), ('grass', 34, 122))): crest(c, n, X + a, Y - v if n != 'water' else Y - 130, 9)
        c.tex = None; [c.ball((X + 15 * sin(k * 2.4), Y - b - 6 - k * 6), 1, 1, hot, True) for k in range(8)]
    elif e == 'fire':
        [c.tube(P(*q), [w, w * .8, w * .4], FIRE[1:5], True) for q, w in ((((-70, 1), (-58, 8), (-62, 15)), 1.1), (((24, 26), (29, 38), (24, 52)), 1), (((-28, 24), (-24, 40), (-30, 56)), 1), (((58, 2), (50, 10), (60, 18)), 1), (((-60, 30), (-64, 44), (-60, 54)), .8), (((62, 34), (58, 46), (64, 58)), .8))]
        c.tex = 'flame'; [lick(c, (X + u * 15, Y - b), -pi / 2 + u * .1, 30 - 12 * abs(u), 5, u * 4, FIRE[:4]) for u in (-1, -.5, 0, .5, 1)]; [lick(c, (X + u * 10, Y - b), -pi / 2, 16 - 6 * abs(u), 3.4, u * 3 + 1, FIRE[3:]) for u in (-1, 0, 1)]
        c.tex = 'bone'; B_ = more(BONE); hx, hy = X, Y - b - 78; [c.tube(bend_([(hx + s * 7, hy + 2), (hx + s * 24, hy - 1), (hx + s * 27, hy - 21)]), np.linspace(4.4, .6, 10), more(W_('#2a1c1c', '#5a4034', '#947054', '#ccb088'))) for s in (-1, 1)]; c.poly([(hx - 10, hy - 6), (hx + 10, hy - 6), (hx + 11, hy + 3), (hx + 6, hy + 9), (hx + 5, hy + 19), (hx - 5, hy + 19), (hx - 6, hy + 9), (hx - 11, hy + 3)], B_, base=.6); c.tex = None; [c.poly([(hx + s * 3, hy + 2), (hx + s * 8, hy), (hx + s * 7, hy + 6), (hx + s * 4, hy + 6)], FIRE[1:5], True) for s in (-1, 1)]; c.tube([(hx, hy - 5), (hx - 1, hy + 4)], [.6, .4], B_[:2]); [c.tube([(hx + a, hy + 18), (hx + a, hy + 23)], [1.3, .5], B_[1:]) for a in (-3.6, -1.2, 1.2, 3.6)]
        c.tex = 'iron'; IR = more(W_('#14141c', '#2c2c3a', '#4c4c5e', '#767688', '#a8a8b8')); [(c.poly(P((x - 12, v + 9), (x + 12, v + 9), (x + 7, v), (x - 7, v)), IR), [lick(c, (X + x + u * 7, Y - v - 9), -pi / 2 + u * .2, 22 - 8 * abs(u), 4.2, u * 3 + v, FIRE[1:]) for u in (-1, 1, -.4, .5, 0)]) for x, v in ((-57, 98), (57, 68))]
    elif e == 'water':
        c.tex = 'water'; [c.tube([(X + u * 17, Y - b - 56 + abs(u) * 10), (X + u * 17 + 1.4 * sin(u * 9), Y - b - 26), (X + u * 18, Y - b)], [3.2] * 3, WAVE_[1 + k % 2:5 + k % 2], base=.46 + .1 * (k % 3)) for k, u in enumerate(np.linspace(-1, 1, 9))]; c.tex = 'moss'; c.cloud([(X - 22 + z * 5, Y - b + 1, 4 + sin(z * 2)) for z in range(10)], FOAM_, .56)
        S_ = more(W_('#0a2434', '#14465c', '#2a7484', '#5cb0ac', '#b0e8d4')); c.tex = 'scale'; q = bend_([(X + 40, Y - 26), (X + 48, Y - 74), (X + 14, Y - 96)]) + bend_([(X + 14, Y - 96), (X - 26, Y - 118), (X - 40, Y - 88)]); c.tube(q, np.interp(np.linspace(0, 1, len(q)), [0, .3, 1], [3, 7, 7.6]), S_, base=.54); c.tex = None
        for z in range(3, len(q) - 2, 2): p = np.array(q[z]); d = p - np.array(q[z - 1]); d = d / (np.hypot(*d) or 1); m = np.array([-d[1], d[0]]) * -1; m = m if m[1] < .4 else -m; c.poly([p + m * 5 - d * 3, p + m * 14 - d * 3, p + m * 5 + d * 3], S_[2:], base=.6)
        hx, hy = X - 41, Y - 82; c.tex = 'scale'; c.poly([(hx + 9, hy - 11), (hx - 4, hy - 9), (hx - 21, hy + 3), (hx - 22, hy + 8), (hx - 8, hy + 7), (hx + 8, hy + 9)], S_[1:], base=.6); c.poly([(hx + 7, hy + 8), (hx - 8, hy + 9), (hx - 17, hy + 15), (hx - 6, hy + 16), (hx + 6, hy + 13)], S_, base=.46); c.tex = None; [c.tube([(hx - a, hy + 7), (hx - a - .6, hy + 12)], [1.2, .3], BONE) for a in (4, 8, 12, 16, 20)]; c.ball((hx - 3, hy - 2), 2.2, 1.6, W_('#8df0ff', '#ffffff'), True); [c.tube([(hx + 6, hy - 8 + k * 5), (hx + 18, hy - 16 + k * 6)], [2, .4], S_[2:]) for k in range(3)]
        c.tex = 'flesh'; [c.tube([(X + a, Y - v), (X + a + d, Y - v - h)], [1.8, 1.2], more(REEF)) for a, v, d, h in ((-46, 24, -5, 10), (-46, 24, 2, 14), (-45, 24, 7, 8), (46, 16, 5, 11), (45, 16, -3, 8))]; [c.ball((X + a, Y - v), 2.4, 2.4, more(REEF), base=.66) for a, v in ((-51, 35), (-44, 39), (-38, 33), (51, 28), (42, 25))]; c.tex = 'leaf'; [c.tube(bend_([(X + a, Y - 9), (X + a + 5, Y - 18), (X + a - 2, Y - 9 - h)]), np.linspace(1.6, .4, 10), more(KELP)) for a, h in ((-68, 24), (-76, 16), (70, 28), (76, 18), (30, 16))]; c.tex = None; [c.ball((X + a, Y - v), 1.8, 1.6, more(BONE)) for a, v in ((-60, 60), (-53, 66), (60, 44), (28, 62), (-29, 40), (-26, 30))]
    elif e == 'wind': # two wings of stone, bells between them, and the air going round in the gate
        F_ = more(W_('#5c5474', '#8c8298', '#c0b4b8', '#f0e4d8', '#ffffff')); BR = more(W_('#4a2c14', '#8a5a24', '#c8943c', '#f0cc70', '#fff2c0'))
        for s in (-1, 1):
            for lay, (n, l, R_, bs) in enumerate(((9, 45, F_[:4], .46), (7, 34, F_[1:], .56), (5, 22, F_[1:], .66))):
                for z in range(n): u = z / (n - 1); a = -pi / 2 + s * (.12 + 1.42 * u); p = np.array([X + s * (13 + 20 * u), Y - 92 + 16 * u + lay * 2]); d = np.array([cos(a), sin(a)]); m = np.array([-d[1], d[0]]); L = l * (1 - .34 * u); w = 5.2 - lay * .7; c.tex = 'feather'; c.poly([p - m * w * .5, p + d * L * .5 - m * w, p + d * L * .9 - m * w * .7, p + d * L, p + d * L * .86 + m * w * .8, p + d * L * .4 + m * w, p + m * w * .5], R_, base=bs, axis=(p, p + d * L))
        c.tex = 'stone'; c.ball((X, Y - 98), 12, 12, st[1:], base=.6); crest(c, 'wind', X, Y - 98, 9); c.tex = 'water'
        for k in range(5): t = k * 1.26; q = [(X + cos(t + z * .3) * (19 - k * 2.6), Y - b - 24 - k * 6 + sin(t + z * .3) * (6 + k)) for z in range(15)]; c.tube(q, np.interp(range(15), [0, 10, 14], [.5, 2.6, .8]), g, base=.6)
        c.tex = 'iron'; [(c.tube([(X + a, Y - 76), (X + a, Y - 76 + h)], [.6, .6], BR[:2]), c.poly([(X + a - 1.6, Y - 76 + h), (X + a + 1.6, Y - 76 + h), (X + a + 3.6, Y - 67 + h), (X + a - 3.6, Y - 67 + h)], BR, base=.6), c.ball((X + a, Y - 65.6 + h), 1.2, 1.2, BR)) for a, h in ((-40, 14), (-30, 22), (30, 20), (40, 12))]
        c.tex = 'cloth'; [c.poly([(X + a, Y - v), (X + a + s_ * 16, Y - v + 3), (X + a + s_ * 24, Y - v + 1), (X + a + s_ * 18, Y - v + 7), (X + a, Y - v + 7)], more(W_('#4a2a5c', '#7c4c94', '#b484c0', '#e8c8e8')), base=.56) for a, v, s_ in ((-62, 88, -1), (62, 66, 1))]
    else:
        BK = more(W_('#1c1410', '#3a281e', '#5e432f', '#8a6846', '#c0a078')); c.tex = 'bark'
        for q, w in (([(-76, 0), (-50, 30), (-30, 74), (4, 98)], 8), ([(78, 0), (48, 24), (36, 74), (-2, 102)], 7.4), ([(-54, 0), (-34, 20), (-44, 60), (-14, 92)], 4.6), ([(56, 0), (30, 18), (46, 58), (16, 94)], 4.6), ([(-10, 92), (-40, 108), (-62, 84), (-72, 112)], 4), ([(8, 94), (38, 112), (58, 92), (72, 104)], 3.6)): b_ = bend([(X + a, Y - v) for a, v in q], 9); c.tube(b_, np.linspace(w, w * .3, len(b_)), BK, base=.52)
        c.tex = 'moss'; [c.cloud([(X + a + r.uniform(-1, 1) * q, Y - v + r.uniform(-.6, .6) * q, q * r.uniform(.36, .6)) for _ in range(8)], R_, bs) for a, v, q, R_, bs in ((0, 106, 17, GREEN[:4], .44), (-26, 104, 13, GREEN[1:5], .5), (28, 106, 13, GREEN[1:5], .5), (-68, 112, 12, GREEN[:5], .5), (68, 108, 12, GREEN[:5], .5), (4, 114, 13, GREEN[2:], .6), (-56, 26, 8, GREEN[1:], .5), (58, 20, 8, GREEN[1:], .5))]
        c.tex = 'leaf'; [c.tube(bend_([(X + a, Y - v), (X + a + 3, Y - v + h * .5), (X + a - 2, Y - v + h)]), np.linspace(1.5, .5, 10), GREEN[1:5]) for a, v, h in ((-15, 82, 24), (-7, 84, 15), (9, 84, 28), (16, 80, 14), (-44, 96, 26), (-34, 100, 16), (46, 98, 30), (54, 96, 18))]; [leaf(c, (X + a, Y - v), t, 12, 4, GREEN[1:]) for a, v, t in ((-15, 58, 100), (9, 56, 80), (-44, 70, 95), (46, 68, 85), (-74, 118, -120), (78, 114, -50), (-12, 120, -110), (18, 122, -60))]
        c.tex = 'flesh'; [mush(c, X + a, Y - v, h, q, more(REEF), LIME) for a, v, h, q in ((-38, 24, 12, 7), (-30, 24, 7, 4.6), (40, 24, 9, 6), (-80, 0, 9, 5), (82, 0, 12, 7))]; c.tex = None; [c.ball((X, Y - 92), q, q * 1.2, R_, gl) for q, R_, gl in ((9, BK, False), (6.4, W_('#6a8030', '#a8c050', '#e0ec90'), True), (3, W_('#fbffd8', '#ffffff'), True))]; [c.tube(P((s * 9, 84), (s * 11, 93), (s * 5, 102)), [1.8, 1.6, .8], BK) for s in (-1, 1)]
        [c.ball((X + a, Y - b - v), .9, .9, W_('#c8dc70', '#f4ffc0'), True) for a, v in ((-9, 12), (6, 24), (-3, 38), (11, 40), (3, 8))]
    c.finish(); return c.image(), c.glow_image()


if __name__ == '__main__':
    c = Set(110, 88); gate(c, 55, 84); c.finish(); q = c.image(); q.alpha_composite(c.glow_image()); q.save(f'{O}/gate.png', optimize=True)
    if sys.argv[1:] == ['signs']: signs().save(f'{O}/signs.png', optimize=True); sys.exit()
    a, b = decor(); a.save(f'{O}/decor.png', optimize=True); b.save(f'{O}/decor_glow.png', optimize=True); signs().save(f'{O}/signs.png', optimize=True)
    for e in ('braid',): a, g_ = altar(e); a.save(f'{O}/altar_{e}.png', optimize=True); g_.save(f'{O}/altar_{e}_glow.png', optimize=True)
    c = camp(); a = c.image(); a.alpha_composite(c.glow_image()); a.save(f'{O}/camp.png', optimize=True); S = Image.new('RGBA', (40 * N, 56))
    for f in range(N): c = Canvas(40, 56); flame(c, 20, 55, f, N, .86); c.finish(); S.paste(c.glow_image(), (40 * f, 0))
    S.save(f'{O}/flame.png', optimize=True)
