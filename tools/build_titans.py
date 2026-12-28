"""What the three become with nothing held back: assets/sprites/<hero>_t.png (+ _glow), entries in sprites.json.
All three share one skeleton (rig) and nothing else: Ashka a furnace of black armour and blue fire with wings, Maren a queen
of the deep on a skirt of arms, Linden an oak in flower. ALIAS says which of these moves stands for each of the hero's own."""
import json, math, os, sys
from multiprocessing import Pool
import numpy as np
from pixels import ramp
from fine import Fine as Canvas, more
from build_sprites import pack
from build_calls import FIRE, CHARR, WAVE_, FOAM_, GREEN, THORN, PINK, bend, leaf, lick
from build_bosses import key, ease, twist
from crests import AB
OUT = os.path.join(os.path.dirname(__file__), '../assets/sprites'); sin, cos, pi = math.sin, math.cos, math.pi; W, H, X, Y = 330, 250, 160, 236
MOVES = dict(idle=8, run=10, air=2, hit1=11, hit2=11, slam=13, roar=12)
BL = more(FIRE[:, ::-1]); OBS = more(ramp('#0c0c18', '#1a1c30', '#30344e', '#525878', '#8890b0')); SIL = more(ramp('#1c2440', '#44547c', '#7c90b8', '#c0d0e8', '#ffffff')); PK = more(PINK); BK = more(ramp('#1c1410', '#3a281e', '#5e432f', '#8a6846', '#c0a078')); SH = more(ramp('#0a2434', '#14465c', '#2a7484', '#5cb0ac', '#b0e8d4')); PEARL = more(ramp('#3c4c68', '#7c90a8', '#b8ccd0', '#ecf8f0', '#ffffff')); GOLDEN = more(ramp('#4a3018', '#8a6028', '#c89a40', '#f4d684', '#fff6d0')); ABF = more(ramp('#58c8cc', '#a4f8f4', '#ffffff'))

TOOTHY = more(ramp('#5a4634', '#a08660', '#dcc89c', '#fff6dc'))
def joint(a, b, l1, l2, s): # where the elbow or the knee has to be
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = min(np.hypot(*d), l1 + l2 - .01); u = d / (np.hypot(*d) or 1); k = (l1 * l1 - l2 * l2 + L * L) / (2 * L or 1); h = math.sqrt(max(0, l1 * l1 - k * k)); return a + u * k + np.array([-u[1], u[0]]) * h * s
def rig(mv, t, ph):
    b = sin(ph); r = dict(hip=(0, 54 + b), lean=4 + b, fh=(34, 58 + 2 * b), bh=(12, 54 - 2 * b), ff=(16, 0), bf=(-20, 0), open=.16 + .06 * b)
    if mv == 'run': r.update(hip=(2, 50 + 3 * abs(sin(ph))), lean=17, ff=(6 + 34 * cos(ph), max(0, 17 * sin(ph))), bf=(6 - 34 * cos(ph), max(0, -17 * sin(ph))), fh=(22 - 30 * cos(ph), 62 + 8 * sin(ph)), bh=(18 + 30 * cos(ph), 62 - 8 * sin(ph)), open=.3)
    if mv == 'air': r.update(hip=(0, 60), lean=9 - 8 * t, ff=(20, 22 - 8 * t), bf=(-20, 10 + 10 * t), fh=(42, 92 - 20 * t), bh=(-34, 96 - 14 * t), open=.8 - .3 * t)
    if mv == 'hit1': r.update(lean=key(t, (0, 4), (.24, -13), (.42, 22), (.66, 20), (1, 4)), fh=(key(t, (0, 34), (.24, -26), (.4, 106), (.66, 102), (1, 34)), key(t, (0, 58), (.24, 84), (.4, 96), (.66, 92), (1, 58))), bh=(key(t, (0, 12), (.24, 40), (.42, -30), (1, 12)), key(t, (0, 54), (.24, 76), (.42, 66), (1, 54))), ff=(key(t, (0, 16), (.4, 34), (.7, 34), (1, 16)), 0), bf=(key(t, (0, -20), (.4, -30), (1, -20)), 0), open=.3)
    if mv == 'hit2': a = key(t, (0, -1.2), (.24, -2.5), (.46, .9), (.68, 1.2), (1, -1.0)); R = key(t, (0, 40), (.24, 48), (.44, 66), (.7, 58), (1, 40)); r.update(lean=key(t, (0, 4), (.24, 16), (.48, -12), (.7, -10), (1, 4)), fh=(14 + R * cos(a), 92 + R * sin(a)), bh=(key(t, (0, 12), (.3, 34), (.5, -36), (1, 12)), key(t, (0, 54), (.3, 60), (.5, 84), (1, 54))), hip=(0, key(t, (0, 54), (.24, 44), (.48, 60), (1, 54))), ff=(24, 0), bf=(-26, 0), open=.5)
    if mv == 'slam': y = key(t, (0, 60), (.34, 154), (.44, 154), (.54, 12), (.76, 12), (1, 58)); x = key(t, (0, 34), (.34, 2), (.44, 2), (.54, 62), (.76, 62), (1, 34)); r.update(hip=(key(t, (0, 0), (.44, -6), (.54, 10), (.76, 10), (1, 0)), key(t, (0, 54), (.4, 63), (.54, 36), (.76, 36), (1, 54))), lean=key(t, (0, 4), (.36, -20), (.54, 44), (.76, 42), (1, 4)), fh=(x, y), bh=(x - 12, y + 4), ff=(28, 0), bf=(-30, 0), open=key(t, (0, .2), (.4, 1), (.6, .5), (1, .2)))
    if mv == 'roar': k = key(t, (0, 0), (.22, -.5), (.4, 1), (.8, 1), (1, 0)); r.update(hip=(0, 54 - 7 * max(0, -k) * 2 + 4 * max(0, k)), lean=4 - 16 * k, fh=(34 + 34 * k, 58 + 46 * k + 2 * sin(t * 60)), bh=(12 - 66 * k, 54 + 52 * k), ff=(26, 0), bf=(-28, 0), open=max(.16, 1.1 * k))
    a = math.radians(r['lean']); hx, hy = r['hip']; q = lambda x, y: np.array([hx + x * cos(a) + y * sin(a), hy - x * sin(a) + y * cos(a)]); r.update(chest=q(3, 36), neck=q(8, 54), head=q(16, 66), fs=q(12, 46), bs=q(-9, 47), belly=q(1, 16), q=q)
    r['fe'] = joint(r['fs'], r['fh'], 31, 32, -1); r['be'] = joint(r['bs'], r['bh'], 30, 31, -1); r['fk'] = joint((hx + 7, hy), r['ff'], 29, 31, 1); r['bk'] = joint((hx - 7, hy), r['bf'], 29, 31, 1)
    d = np.array(r['fh']) - r['fs']; L = np.hypot(*d); r['fh'] = r['fs'] + d * min(1, 62 / (L or 1)); d = np.array(r['bh']) - r['bs']; L = np.hypot(*d); r['bh'] = r['bs'] + d * min(1, 60 / (L or 1)); return r
def P(*q): return [(X + p[0], Y - p[1]) for p in q]
def mixp(a, b, k): return np.array(a) * (1 - k) + np.array(b) * k

def ashka(c, mv, t, ph): # black plate over a blue furnace
    r = rig(mv, t, ph); q = r['q']; hx, hy = r['hip']; o = r['open']
    def wing(s, dim): # feathers of fire from behind the shoulders
        c.dim = dim; root = q(-12, 44) if s else q(-6, 46)
        for lay, (R_, n, l0, w) in enumerate(((BL[:4], 9, 92, 7), (BL[1:5], 7, 70, 5.4), (BL[3:], 5, 44, 4))):
            for z in range(n): u = z / (n - 1); a = pi * (.98 - (.62 * u * (.5 + o)) - .1 * s) + .05 * sin(ph + z); l = l0 * (1 - .42 * abs(u - .55)) * (.74 + .34 * o); x, y = P(root)[0]; lick(c, (x - u * 3, y - u * 4), -a, l, w * (1 - .2 * u), ph + z * 1.2 + lay, R_, .5)
        c.dim = 1
    def arm(s, e, h, back):
        c.dim = .66 if back else 1; c.tex = 'iron'; c.tube(P(s, e), [8.4, 7], OBS); c.tube(P(e, h), [8, 10.4], OBS, base=.56); m = mixp(e, h, .5); d = np.array(h) - e; d /= np.hypot(*d) or 1; n = np.array([-d[1], d[0]]); n = n if n[1] > 0 else -n
        c.poly(P(mixp(e, h, .06) + n * 8, mixp(e, h, .16) + n * 17, mixp(e, h, .5) + n * 11, mixp(e, h, .96) + n * 13, mixp(e, h, .98) - n * 7, mixp(e, h, .1) - n * 8), SIL[:4], base=.5, axis=(P(e)[0], P(h)[0])); c.tex = None; [c.tube(P(mixp(e, h, k) + n * 11, mixp(e, h, k + .05) - n * 8), [1.4, 1.4], GOLDEN) for k in (.2, .86)]; c.tube(P(mixp(e, h, .3) + n * 6, mixp(e, h, .5) - n * 1, mixp(e, h, .74) + n * 5), [1.4, 1.7, 1], BL[2:], True)
        c.tex = 'iron'; c.ball(P(np.array(h) + d * 5)[0], 11, 10, OBS, base=.54); c.tex = None; [c.ball(P(np.array(h) + d * 12 + n * k)[0], 3.7, 3.5, SIL, base=.56) for k in (-6.4, -1.8, 2.8, 7.2)]; c.tex = 'flame'; x, y = P(np.array(h) + d * 2)[0]; [lick(c, (x - d[0] * 4 + n[0] * k, y + d[1] * 4 - n[1] * k), math.atan2(d[1], -d[0]) + k * .05, 25 - abs(k), 4.4, ph * 2 + k, BL[1:5], .7) for k in (-7, 0, 7)]
        c.tex = 'iron'; sx = np.array(s); c.ball(P(sx + (0, 2))[0], 13.4, 12, SIL[:4], base=.52); c.poly(P(sx + (-12, 0), sx + (-16, 15), sx + (-5, 11), sx + (1, 24), sx + (7, 11), sx + (15, 13), sx + (12, -1)), OBS, base=.56); c.tex = None; c.tube(P(sx + (-11, -3), sx + (0, -8), sx + (11, -4)), [1.4, 1.8, 1.4], GOLDEN); x, y = P(sx + (0, 9))[0]; c.tex = 'flame'; [lick(c, (x + k * 6, y), -pi / 2 - .5 + k * .16, 20 - 5 * abs(k), 3.6, ph * 2 + k * 2, BL[2:], .7) for k in (-1, 0, 1)]; c.dim = 1
    def leg(k, f, back):
        c.dim = .66 if back else 1; h = (hx - 7, hy) if back else (hx + 7, hy); f = np.array(f, float); c.tex = 'iron'; c.tube(P(h, k), [10.6, 8], OBS); c.tube(P(k, f + (0, 7)), [8, 7], OBS, base=.54); d = f - k; c.poly(P(k + (-7, 6), k + (0, 14), k + (9, 5), f + (8, 10), f + (0, 7), f + (-7, 10)), SIL[:4], base=.5); c.tex = None; c.tube(P(k + (1, 1), mixp(k, f, .5) + (2, 0), f + (2, 12)), [1.5, 1.2, .8], BL[2:], True); c.tex = 'iron'; c.poly(P(f + (-9, 0), f + (-8, 9), f + (5, 11), f + (18, 5), f + (20, 0)), OBS[1:], base=.56); c.tex = None; [c.tube(P(f + (x, 5), f + (x + 4.6, 0)), [2, .5], SIL) for x in (10, 14.6)]; c.dim = 1
    wing(1, .66); arm(r['bs'], r['be'], r['bh'], True); leg(r['bk'], r['bf'], True); wing(0, 1)
    c.tex = 'cloth'; [c.poly(P(q(a, 2), q(a + 6, 2), (hx + a + 9 - r['lean'] * .8 + 3 * sin(ph + a), hy - 34), (hx + a - 3 - r['lean'] * .8 + 3 * sin(ph + a), hy - 40)), more(ramp('#10143a', '#1e2c78', '#3450b8', '#5c88e8')), base=.5) for a in (-13, -6, 1, 7)]
    c.tex = 'iron'; c.tube(P(q(0, 0), q(1, 16), q(3, 34)), [13, 13, 19], OBS, base=.52); c.poly(P(q(-17, 30), q(-15, 50), q(-2, 56), q(14, 53), q(23, 38), q(18, 22), q(3, 15), q(-11, 19)), SIL[:4], base=.48, round_=6); c.tex = None; c.poly(P(q(3, 24), q(-3, 36), q(5, 47), q(15, 37)), BL[2:], True); c.tube(P(q(3, 22), q(-6, 36), q(5, 50), q(18, 37), q(3, 22)), [1.8] * 5, GOLDEN)
    [c.tube(P(q(a, b), q(a2, b2)), [1.3, .7], BL[2:5], True) for a, b, a2, b2 in ((-6, 36, -15, 42), (-5, 30, -13, 24), (16, 36, 21, 42), (4, 22, 4, 10), (13, 28, 17, 22))]; c.tex = 'iron'; [c.poly(P(q(-12 + k, 14 - k * .3), q(12, 14 - k * .3), q(13, 9 - k * .3), q(-13 + k, 9 - k * .3)), OBS[1:], base=.56) for k in (0, 7)]; c.tex = None; c.poly(P(q(-13, 4), q(14, 4), q(15, -3), q(-14, -3)), GOLDEN, base=.56); c.ball(P(q(4, 0))[0], 5, 5, BL[3:], True)
    leg(r['fk'], r['ff'], False); hd = r['head']; hq = lambda a, b: hd + np.array([a * cos(math.radians(r['lean'] * .5)) + b * sin(math.radians(r['lean'] * .5)), -a * sin(math.radians(r['lean'] * .5)) + b * cos(math.radians(r['lean'] * .5))])
    c.tex = 'iron'; c.tube(P(r['neck'], hd), [8, 8], OBS[:3]); x, y = P(hq(-4, 6))[0]; c.tex = 'flame'; [lick(c, (x - abs(k) * .4, y + 4 - k * 2), -pi * (.66 + k * .055) + .06 * sin(ph + k), 44 - 3.4 * abs(k - 1), 6, ph + k * 1.4, BL[(0 if k % 2 else 1):], .7) for k in range(-2, 6)]
    c.tex = 'iron'; c.poly(P(hq(-11, -6), hq(-12, 8), hq(-4, 16), hq(7, 14), hq(15, 5), hq(16, -3), hq(9, -11), hq(-3, -12)), SIL[:4], base=.52, round_=5); c.poly(P(hq(1, 4), hq(16, 1), hq(18, -5), hq(9, -13), hq(1, -9)), OBS, base=.56); c.tex = None; c.poly(P(hq(3, 4), hq(15, 2.4), hq(14, -.6), hq(4, 0)), BL[3:], True); [c.tube(P(hq(a, -6), hq(a + 1, -10)), [.7, .6], BL[2:4], True) for a in (5, 8.6, 12)]
    [c.tube(bend(P(hq(2 - s * 4, 12), hq(8 - s * 14, 27), hq(24 - s * 16, 34)), 5), np.linspace(4, .5, 11), GOLDEN) for s in (1, 0)]; arm(r['fs'], r['fe'], r['fh'], False)
    if mv in ('slam', 'roar', 'hit1') or o > .7: [c.ball((X + (z * 53 % 140) - 60, Y - (z * 37 % 130) - 20 - t * 12), .9, .9, BL[4:], True) for z in range(9)]

def maren(c, mv, t, ph): # she has no feet down there
    r = rig(mv, t, ph); q = r['q']; hx, hy = r['hip']; o = r['open']; sway = 8 * cos(ph) if mv == 'run' else 3 * sin(ph)
    def arms_(back): # the skirt: eight arms, each with its own mind
        for k in range(4): s = (-1, 1, -1, 1)[k]; a = (30, 24, 52, 48)[k] * s; z = k + (4 if back else 0); c.dim = .62 if back else 1; L = bend(P((hx + s * 4, hy + 2), (hx + a * .5 + sway * .3, hy - 18), (hx + a * .8 - r['lean'] * 1.1 + 5 * sin(ph + z), 10), (hx + a * (1.12 + .3 * o) - r['lean'] * 1.6 + 7 * sin(ph + z * 1.7), 3 + 9 * max(0, sin(ph + z * 2.1)))), 8); R_ = np.linspace(9 if not back else 8, 1, len(L)); c.tex = 'scale'; c.tube(L, R_, SH if (z % 2) else AB[:5], base=.52); c.tex = None; [c.ball((L[i][0], L[i][1] + R_[i] * .55), R_[i] * .36, R_[i] * .3, ABF, base=.6) for i in range(5, len(L) - 1, 2)]
        c.dim = 1
    def arm(s, e, h, back):
        c.dim = .66 if back else 1; s, e, h = map(np.array, (s, e, h)); c.tex = 'scale'; c.tube(P(s, e), [6.4, 5.2], SH); c.tube(P(e, h), [5.6, 4.4], SH, base=.56); d = h - e; d = d / (np.hypot(*d) or 1); n = np.array([-d[1], d[0]]); n = n if n[1] > 0 else -n
        c.tex = 'feather'; [c.poly(P(mixp(e, h, k) + n * 4, mixp(e, h, k) + n * (19 - 6 * j) - d * 9, mixp(e, h, k + .22) + n * 4), AB[2:], base=.56) for j, k in enumerate((.1, .32, .56))]; c.tex = None; [c.tube(P(mixp(e, h, k) + n * 5, mixp(e, h, k) - n * 5), [1.5, 1.5], PEARL) for k in (.08, .9)]; c.ball(P(h + d * 3)[0], 5.4, 5, SH, base=.6); [c.tube(P(h + d * 5 + n * k, h + d * 13 + n * k * 1.3), [1.8, .4], PEARL) for k in (-3.4, 0, 3.4)]
        c.tex = 'stone'; [c.poly(P(s + (-13 + j * 2, -1 + j * 6), s + (-9, 9 + j * 6), s + (4, 12 + j * 6), s + (13 - j * 2, 3 + j * 5), s + (8, -4 + j * 5)), PEARL[:4] if j != 1 else SH[1:], curve=True, base=.5 + .05 * j) for j in range(3)]; c.dim = 1
    c.tex = 'cloth'; M = [q(-10, 50), q(4, 52)]; fl = 1 + .5 * o # a mantle like the wing of a ray
    c.dim = .8; c.poly(P(q(2, 50), q(-14, 52), (hx - 46 * fl, hy + 20 + 6 * sin(ph)), (hx - 66 * fl, hy - 16 + 8 * sin(ph + 1)), (hx - 40 * fl, hy - 12), (hx - 48 * fl, hy - 40 + 5 * sin(ph + 2)), (hx - 24, hy - 26), (hx - 16, hy - 46), (hx - 2, hy)), more(ramp('#081226', '#12284c', '#1c4c78', '#2c7c9c')), base=.5); c.dim = 1; c.tex = None; [c.tube(bend(P(q(-6, 48), (hx - 20 - k * 8, hy + 20 - k * 8), (hx - (62 - k * 17) * fl, hy - 14 - k * 12 + 6 * sin(ph + k))), 5), np.linspace(1.6, .4, 11), AB[3:], base=.6) for k in range(3)]; [c.ball(P((hx - (30 + z * 5) * fl, hy + 2 - z * 5))[0], 1.4, 1.4, ABF, True) for z in range(5)]
    arms_(True); arm(r['bs'], r['be'], r['bh'], True); arms_(False)
    c.tex = 'scale'; c.tube(P(q(0, -4), q(0, 12), q(2, 30)), [14, 9.6, 14], SH, base=.52); c.tex = 'stone'; c.poly(P(q(-14, 32), q(-12, 48), q(2, 54), q(15, 48), q(18, 34), q(9, 24), q(-4, 24)), PEARL[:4], curve=True, base=.5); c.tex = None; [c.tube(bend(P(q(-13 + k * 2, 40 - k * 5), q(2, 32 - k * 5), q(17 - k * 2, 40 - k * 5)), 4), [1, 1.2, 1.3, 1.2, 1.1, 1, .9, .8, .7], SH[:3]) for k in range(3)]; c.ball(P(q(3, 38))[0], 5.6, 5.6, ABF, True); c.tube([(P(q(3, 38))[0][0] + 7.4 * cos(a), P(q(3, 38))[0][1] + 7.4 * sin(a)) for a in np.linspace(0, 2 * pi, 17)], [1.4] * 17, GOLDEN)
    c.tex = 'stone'; [c.poly(P(q(a - 6, 5), q(a + 6, 5), q(a + 5, -9), q(a, -15), q(a - 5, -9)), PEARL[:4] if k % 2 else SH[1:], base=.5, curve=True) for k, a in enumerate((-12, -4, 5, 13))]; c.tex = None; c.tube(P(q(-15, 5), q(0, 3), q(16, 5)), [2, 2.3, 2], GOLDEN)
    hd = r['head']; c.tex = 'scale'; c.tube(P(r['neck'], hd), [5.6, 6], SH); hq = lambda a, b: hd + (a, b)
    for k in range(7): a = pi * (.62 + k * .085); L = bend(P(hq(-4, 6), hq(-4 + 26 * cos(a), 8 + 20 * sin(a)), hq(-14 + 48 * cos(a + .2) - r['lean'] * .5, 6 + 30 * sin(a + .5) + 5 * sin(ph + k))), 6); c.tex = 'scale'; c.tube(L, np.linspace(5.4, .8, 13), AB[(k % 2):5], base=.54); c.tex = None; [c.ball(L[i], 1.3, 1.2, ABF) for i in (3, 6, 9)]
    c.tex = 'flesh'; c.poly(P(hq(-8, -5), hq(-8, 9), hq(1, 14), hq(10, 9), hq(12, 0), hq(7, -10), hq(-1, -11)), SH[1:], curve=True, base=.58); c.tex = 'stone'; c.poly(P(hq(-1, 9), hq(13, 6), hq(14, -2), hq(8, -5), hq(1, -2)), PEARL, base=.6); c.tex = None; c.tube(P(hq(2, 3), hq(13, 1.6)), [1.5, 1], ABF, True); [c.poly(P(hq(-7 + k * 5, 10 + k), hq(-8 + k * 6.4, 25 + (6, 11, 5, 0)[k]), hq(-2 + k * 5, 11 + k)), GOLDEN if k % 2 else PEARL, base=.6) for k in range(4)]
    h = np.array(r['fh']); e = np.array(r['fe']); d = h - e; d /= np.hypot(*d) or 1; dr = np.array([d[1], -d[0]]) if mv not in ('hit1', 'slam') else d; dr = np.array([.2, .98]) if mv in ('idle', 'run', 'air', 'roar') else np.array([.95, -.12]) if mv == 'slam' and t > .47 else dr # her trident
    A_, B_ = h - dr * 46, h + dr * 50; n = np.array([-dr[1], dr[0]]); c.tex = 'iron'; c.tube(P(A_, B_), [2.5, 2.5], GOLDEN); c.tex = 'water'; [c.poly(P(B_ + n * k - dr * 2, B_ + n * k * 1.5 + dr * 12, B_ + n * k * 1.3 + dr * 26, B_ + n * k * .5 + dr * 10), AB[2:], base=.6) for k in (-9, 9)]; c.poly(P(B_ - n * 4, B_ - n * 4.6 + dr * 16, B_ + dr * 36, B_ + n * 4.6 + dr * 16, B_ + n * 4), ABF, base=.62); c.tex = None; c.tube(P(B_ - n * 10, B_ + n * 10), [2.6, 2.6], GOLDEN); c.ball(P(B_)[0], 4, 4, ABF, True); arm(r['fs'], r['fe'], r['fh'], False)
    c.tex = 'moss'; c.cloud([(X + hx - 40 + z * 9, Y - 1, 4.4 + 1.8 * sin(z * 2 + ph)) for z in range(10)], ABF, .56)

def linden(c, mv, t, ph): # the oldest tree there is, and it has got up
    r = rig(mv, t, ph); q = r['q']; hx, hy = r['hip']; o = r['open']; rg = np.random.default_rng(5)
    def tuft(p, R_, z, seed=0): # leaves, then flowers you can count
        g = np.random.default_rng(abs(int(seed)) * 3 + 9); x, y = P(p)[0]; c.tex = 'moss'; c.cloud([(x + g.uniform(-1, 1) * z * .8, y + 3 + g.uniform(-.6, .6) * z * .7, z * g.uniform(.4, .6)) for _ in range(6)], GREEN[:5], .46); c.cloud([(x + g.uniform(-1, 1) * z * .7, y - 2 + g.uniform(-.7, .5) * z * .7, z * g.uniform(.28, .46)) for _ in range(6)], R_, .6); c.tex = None
        for _ in range(3): bx, by = x + g.uniform(-1, 1) * z * .7, y + g.uniform(-.7, .6) * z * .7; [c.ball((bx + 2 * cos(a), by + 2 * sin(a)), 1.7, 1.6, PK[2:], base=.56 + .1 * cos(a)) for a in np.arange(5) * 1.2566]; c.ball((bx, by), 1.1, 1.1, GOLDEN[2:])
    def limb(a, b, w0, w1, dim): c.dim = dim; L = bend(P(a, mixp(a, b, .5) + (2, 2), b), 6); c.tex = 'bark'; c.tube(L, np.linspace(w0, w1, 13), BK, base=.52); [c.tube([(p[0] + s * w0 * .5 * (1 - i / 16), p[1] + 1.4 * sin(i + s)) for i, p in enumerate(L)], np.linspace(2.6, 1.6, 13), BK[1:], base=.5) for s in (-.8, .7)]; c.dim = 1
    def arm(s, e, h, back):
        dim = .66 if back else 1; s, e, h = map(np.array, (s, e, h)); limb(s, e, 10, 8.4, dim); limb(e, h, 9.4, 12, dim); c.dim = dim; d = h - e; d = d / (np.hypot(*d) or 1); n = np.array([-d[1], d[0]]); n = n if n[1] > 0 else -n; c.tex = 'bark'; c.ball(P(h + d * 4)[0], 13, 12, BK, base=.54); [c.ball(P(h + d * (13 - abs(k) * .16) + n * k)[0], 5, 4.8, BK[1:], base=.56) for k in (-8.4, -2.8, 2.8, 8.4)]; [c.tube(P(h + d * 15 + n * k, h + d * 8 + n * (k - 1)), [2.6, 2], BK[2:], base=.6) for k in (-8.4, -2.8, 2.8, 8.4)]; c.poly(P(h + d * 8 + n * 11, h + d * 5 + n * 25, h + d * 1 + n * 11), TOOTHY, base=.6); c.tex = 'moss'; c.cloud([(*P(mixp(e, h, u) + n * 9)[0], 4.6 + sin(u * 20)) for u in (0, .2, .4, .6)], GREEN[1:], .52); c.tex = 'leaf'; [leaf(c, P(mixp(e, h, u) + n * 10)[0], -90 + 40 * sin(u * 30 + ph * .3), 13, 4.4, GREEN[1:]) for u in (.1, .5)]; c.tex = None; [c.ball(P(mixp(e, h, u) - n * 6)[0], 2.6, 2.6, ramp('#f0c060', '#fff0b0'), True) for u in (.3, .66)]; c.dim = dim; tuft(s + (0, 8), PK[1:], 16, 3 if back else 5); c.dim = 1
    def leg(k, f, back):
        h = (hx - 7, hy) if back else (hx + 7, hy); f = np.array(f, float); dim = .66 if back else 1; limb(h, k, 12.6, 9.6, dim); limb(k, f + (0, 5), 10, 10.6, dim); c.dim = dim; c.tex = 'bark'; [c.tube(bend(P(f + (0, 8), f + (a * .6, 6), f + (a, 0)), 4), np.linspace(5.6, 1.4, 9), BK, base=.54) for a in (-15, -6, 9, 21)]; c.tex = 'moss'; c.cloud([(*P(k + (a, 3))[0], 4) for a in (-6, 0, 6)], GREEN[1:], .52); c.dim = 1
    arm(r['bs'], r['be'], r['bh'], True); leg(r['bk'], r['bf'], True)
    for s, a, b, l in ((0, -12, 84, 1), (0, -30, 72, .8), (0, -34, 56, .7)): L = bend(P(q(-6, 40), q(a * .8, 60), q(a, b) + (3 * sin(ph), 0)), 6); c.dim = .8; c.tex = 'bark'; c.tube(L, np.linspace(6, 2, 13), BK); tuft(q(a, b) + (3 * sin(ph), 4), PK[1:], 17 * l + 5 * o, a); c.dim = 1 # what grows out of its back
    c.tex = 'bark'; c.tube(P(q(0, -4), q(0, 14), q(3, 34), q(4, 46)), [15, 16, 21, 15], BK, base=.52); [c.tube(bend(P(q(-14 + k * 7, -5), q(-12 + k * 7 + 4 * sin(k * 2), 20), q(-9 + k * 6, 48)), 6), np.linspace(3, 2, 13), BK[1:], base=.5) for k in range(5)]
    c.tex = None; c.poly(P(q(5, 20), q(-3, 30), q(3, 43), q(13, 40), q(16, 28)), ramp('#100c08', '#1c1408')); c.ball(P(q(6, 32))[0], 6.4 + sin(ph) * .5, 7, ramp('#88a040', '#c8dc70', '#f0f8b0'), True); c.ball(P(q(6, 33))[0], 3, 3.4, ramp('#fbffd8', '#ffffff'), True); c.tex = 'bark'; [c.tube(bend(P(q(a, 18), q(a + 2, 32), q(a - 1, 46)), 4), np.linspace(1.8, 1.2, 9), BK[1:]) for a in (2, 11)]; c.tex = 'moss'; c.cloud([(*P(q(-16 + k * 6, 48 + 3 * sin(k)))[0], 6 + sin(k * 2)) for k in range(6)], GREEN[1:], .52); c.tex = 'leaf'; [leaf(c, P(q(-14 + k * 5, 0))[0], 90 + 20 * sin(k + ph), 17, 5, GREEN[1:]) for k in range(7)]
    leg(r['fk'], r['ff'], False); hd = r['head']; hq = lambda a, b: hd + (a, b)
    for s, pts in ((.74, ((-6, 10), (-22, 26), (-16, 44))), (1, ((2, 12), (0, 32), (16, 46))), (1, ((-3, 12), (-12, 34), (-30, 40)))): L = bend(P(*[hq(a, b) for a, b in pts]), 6); c.dim = s; c.tex = 'bark'; c.tube(L, np.linspace(4.6, 1.6, 13), BK[1:], base=.56); [c.tube([L[i], (L[i][0] + g_, L[i][1] - 11)], [2, .5], BK[1:]) for i, g_ in ((5, 8), (8, -7))]; tuft(hq(*pts[2]) + (0, 3), PK[1:], 12 + 4 * o, pts[2][0]); c.dim = 1
    c.tex = 'bark'; c.poly(P(hq(-11, -8), hq(-12, 8), hq(-3, 16), hq(8, 13), hq(16, 4), hq(15, -4), hq(6, -13), hq(-5, -13)), BK[1:], base=.54, round_=5); c.poly(P(hq(0, 8), hq(17, 5), hq(18, 1), hq(3, 1)), BK[2:], base=.62); c.tex = None; c.tube(P(hq(5, 0), hq(14, -.6)), [1.7, 1.2], ramp('#c8dc70', '#f8ffd0'), True); c.tex = 'moss'; [c.tube(bend(P(hq(a, -8), hq(a + 3 + 2 * sin(ph + a), -20), hq(a - 2 + 3 * sin(ph + a), -31 + abs(a - 6))), 5), np.linspace(3, .6, 11), GREEN[1 + k % 2:], base=.56) for k, a in enumerate((-4, 0, 4, 8, 12))]
    arm(r['fs'], r['fe'], r['fh'], False); c.tex = None; [c.ball((X + 90 * sin(z * 2.4 + t), Y - 30 - (z * 31 + t * 40) % 150), 1.6, 1.1, PK[2:]) for z in range(8 if o > .4 else 4)]

GQ = more(ramp('#241640', '#4c3480', '#8464b8', '#bca4e4', '#ecdcff', '#ffffff')); VI = more(ramp('#120a24', '#241640', '#3c2868', '#5c4494', '#8c78c0')); GS = more(ramp('#c8b0f4', '#f0e4ff', '#ffffff'))
def kestrel(c, mv, t, ph): # what the sky would be, if it wore armour: four wings, a beaked helm, and a blade the length of each arm
    r = rig(mv, t, ph); q = r['q']; hx, hy = r['hip']; o = r['open']; fl = sin(ph * (1 if mv in ('idle', 'run') else 2))
    def wing(root, n, l0, a0, spread, dim, R0): # feathers in three rows, the longest at the tip
        c.dim = dim; root = np.array(root, float)
        for lay, (m, l, w, ram, bs) in enumerate(((n, l0, 6.4, R0[:4], .46), (n - 2, l0 * .68, 5.4, R0[1:5], .54), (n - 4, l0 * .4, 4.6, R0[2:], .62))):
            for z in range(m):
                u = z / (m - 1); a = a0 + spread * u + .04 * sin(ph + z * .7); d = np.array([cos(a), sin(a)]); nn = np.array([-d[1], d[0]]); p = root + np.array([-26 * (1 - u) * (.5 + o * .5), 16 * (1 - u) * (.4 + o)]) * (1 if lay < 2 else .7); L = l * (.72 + .28 * sin(pi * (.25 + .6 * (1 - u)))); c.tex = 'feather'; c.poly(P(p - nn * w * .5, p + d * L * .45 - nn * w, p + d * L * .86 - nn * w * .8, p + d * L, p + d * L * .82 + nn * w * .7, p + d * L * .4 + nn * w, p + nn * w * .5), ram, base=bs, axis=(P(p)[0], P(p + d * L)[0]))
        c.dim = 1
    def arm(s, e, h, back):
        c.dim = .66 if back else 1; s, e, h = map(np.array, (s, e, h)); d = h - e; d = d / (np.hypot(*d) or 1); n = np.array([-d[1], d[0]]); n = n if n[1] > 0 else -n; c.tex = 'iron'; c.tube(P(s, e), [7, 5.6], VI); c.tube(P(e, h), [6.4, 5.4], VI[1:], base=.56)
        for k in range(6): p = mixp(e, h, .08 + k * .17); a_ = 13 + 11 * (k / 5); c.tex = 'feather'; c.poly(P(p + n * 3 - d * 3, p + n * a_ * .7 - d * 11, p + n * a_ - d * 20, p + n * a_ * .55 - d * 6, p + n * 3 + d * 5), GQ[(k % 2) + 1:], base=.56) # quills along the arm
        c.tex = None; [c.tube(P(mixp(e, h, k) + n * 6, mixp(e, h, k) - n * 6), [1.5, 1.5], GOLDEN) for k in (.06, .94)]
        d = np.array([.94, .34]) if h[1] < 34 and mv == 'slam' else d
        for k in range(-3, 4): a = math.atan2(d[1], d[0]) + k * .2 * (.7 + o * .5); v = np.array([cos(a), sin(a)]); m = np.array([-v[1], v[0]]); L = 44 - 3.4 * abs(k); b_ = h + d * 3; c.tex = 'feather'; c.poly(P(b_ + v * 4 - m * 1.6, b_ + v * L * .62 - m * 4.6, b_ + v * L, b_ + v * L * .62 + m * 4.6, b_ + v * 4 + m * 1.6), GQ[1 + k % 2:], base=.6) # a fan of blades
        c.tex = None; c.tube(P(*[h + d * 3 + np.array([cos(math.atan2(d[1], d[0]) + k * .1 * (.7 + o * .5)), sin(math.atan2(d[1], d[0]) + k * .1 * (.7 + o * .5))]) * 21 for k in range(-6, 7)]), [1.5] * 13, GOLDEN); c.tex = 'iron'; c.ball(P(h)[0], 6.6, 6.2, VI[1:], base=.6)
        c.tex = 'iron'; c.poly(P(s + (-14, -3), s + (-15, 8), s + (-4, 15), s + (9, 12), s + (14, 1), s + (4, -6)), GQ[:4], base=.54, round_=5); c.tex = None; c.tube(P(s + (-14, -2), s + (0, -7), s + (13, 0)), [1.4, 1.7, 1.4], GOLDEN); c.tex = 'feather'; [c.poly(P(s + (-9 + k * 6, 9), s + (-17 + k * 6, 25 - k * 2), s + (-3 + k * 6, 11)), GQ[2:], base=.6) for k in range(3)]; c.dim = 1
    def leg(k, f, back):
        c.dim = .66 if back else 1; h = (hx - 7, hy) if back else (hx + 7, hy); f = np.array(f, float); c.tex = 'iron'; c.tube(P(h, k), [9, 6.6], VI); c.tube(P(k, f + (0, 7)), [6.4, 4.4], VI[1:], base=.54); c.tex = 'feather'; [c.poly(P(mixp(h, k, u) + (-6, 2), mixp(h, k, u) + (-15, -9), mixp(h, k, u) + (2, -7)), GQ[1:], base=.56) for u in (.2, .5, .8)]; c.tex = 'iron'; c.poly(P(k + (-6, 5), k + (2, 13), k + (8, 4), f + (5, 12), f + (-5, 11)), GQ[:4], base=.52); c.tex = None; [c.tube(bend(P(f + (0, 7), f + (a * .5, 6), f + (a, 0)), 4), np.linspace(3.4, .7, 9), GOLDEN, base=.56) for a in (-13, 9, 16, 22)]; c.dim = 1
    wing(q(-8, 48), 11, 104, pi * (.98 - .1 * o) + .1 * fl, -(1.0 + .5 * o), .66, GQ); wing(q(-8, 34), 8, 74, pi * 1.2 - .1 * fl, -(.5 + .2 * o), .56, GQ)
    arm(r['bs'], r['be'], r['bh'], True); leg(r['bk'], r['bf'], True)
    c.tex = 'feather'; [c.poly(P(q(-9 + k * 2, 0), (hx - 20 - k * 7 - r['lean'], hy - 26 + 4 * sin(ph + k)), (hx - 30 - k * 8 - r['lean'], hy - 40 + k * 7 + 4 * sin(ph + k)), (hx - 12 - k * 4, hy - 10)), GQ[(k % 2):], base=.5) for k in range(4)] # a tail
    wing(q(-4, 50), 11, 98, pi * (.86 - .12 * o) + .12 * fl, -(.95 + .55 * o), 1, GQ)
    c.tex = 'iron'; c.tube(P(q(0, -2), q(1, 14), q(3, 32)), [11, 10, 16], VI, base=.54); c.poly(P(q(-14, 30), q(-13, 47), q(0, 54), q(13, 50), q(20, 37), q(13, 22), q(2, 12), q(-9, 20)), GQ[:4], base=.5, round_=6); c.tex = 'feather'
    for row in range(4): [c.poly(P(q(-10 + row * 2 + k * 6.4, 46 - row * 8), q(-7 + row * 2 + k * 6.4, 35 - row * 8), q(-4 + row * 2 + k * 6.4, 46 - row * 8)), GQ[1 + (row + k) % 2:], base=.58) for k in range(5 - row)]
    c.tex = None; c.tube([(P(q(4, 38))[0][0] + (9 - z * .5) * cos(z * .62 + ph), P(q(4, 38))[0][1] + (9 - z * .5) * sin(z * .62 + ph)) for z in range(17)], np.linspace(2, .5, 17), GS, True); c.ball(P(q(4, 38))[0], 3.4, 3.4, GS, True); c.tube(P(q(-13, 3), q(1, 1), q(14, 3)), [2, 2.4, 2], GOLDEN)
    c.tex = 'cloth'; [c.poly(P(q(a - 4, 2), q(a + 4, 2), (hx + a + 6 - r['lean'] * .7 + 3 * sin(ph + a), hy - 30), (hx + a - r['lean'] * .8 + 3 * sin(ph + a), hy - 40), (hx + a - 6 - r['lean'] * .7 + 3 * sin(ph + a), hy - 30)), more(ramp('#1c1038', '#3c2470', '#6444a4', '#9c80d0')), base=.52) for a in (-9, 0, 9)]
    leg(r['fk'], r['ff'], False); hd = r['head']; hq = lambda a, b: hd + (a, b)
    c.tex = 'iron'; c.tube(P(r['neck'], hd), [6.4, 6.4], VI); c.tex = 'feather'; [c.poly(P(hq(-5 - k * 1.4, 9 - k * 2), hq(-22 - k * 3, 23 - k * 7 + 3 * sin(ph + k)), hq(-40 + k * 2, 27 - k * 10 + 4 * sin(ph + k)), hq(-10 - k, 4 - k * 2.4)), GQ[1 + k % 2:], base=.58) for k in range(5)]
    c.tex = 'iron'; c.poly(P(hq(-11, -6), hq(-11, 8), hq(-3, 15), hq(8, 13), hq(15, 5), hq(12, -8), hq(0, -12)), GQ[:4], base=.54, round_=5); c.tex = None; c.poly(P(hq(7, 9), hq(20, 6), hq(32, -5), hq(33, -12), hq(24, -7), hq(12, -6)), GOLDEN, base=.6, curve=True); c.tube(P(hq(12, -1), hq(24, -4), hq(31, -9)), [.7, .7, .4], GOLDEN[:2]); c.tube(P(hq(3, 3), hq(13, 1)), [1.7, 1.1], GS, True)
    arm(r['fs'], r['fe'], r['fh'], False); c.tex = 'feather'; [c.poly([(X + 100 * sin(z * 2.4 + t), Y - 24 - (z * 37 + t * 60) % 170), (X + 100 * sin(z * 2.4 + t) + 6, Y - 27 - (z * 37 + t * 60) % 170), (X + 100 * sin(z * 2.4 + t) + 11, Y - 23 - (z * 37 + t * 60) % 170)], GQ[2:], base=.6) for z in range(9 if o > .4 else 4)]

ALL = dict(ashka=ashka, maren=maren, linden=linden, kestrel=kestrel)
ALIAS = {'ashka': dict(hit1='punch1 flurry blast comet air1 kick', hit2='wheel punch2 backfist knee air2 air3 turn roll', slam='meteor axe dive air4', roar='burst upper transform victory', run='sprint dash skid fly', air='hover hurt fall', idle='land'),
         'maren': dict(hit1='whip1 lance serpent air1', hit2='ribbon whip2 twirl spin air2 air3 turn roll', slam='crash dive air4 rain', roar='raise undertow transform victory', run='sprint dash skid carve', air='hurt fall', idle='land'),
         'linden': dict(hit1='lash cast1 air1 thorns', hit2='sweep whirl waltz air2 air3 turn roll', slam='slam_ dive air4 plant', roar='oak transform victory', run='sprint dash skid', air='perch glide hurt fall', idle='land'),
         'kestrel': dict(hit1='fan1 dash_ air1 lance', hit2='fan2 gyre air2 air3 turn roll', slam='gale dive air4', roar='raise loft transform victory cyclone', run='sprint dash skid soar', air='hurt fall', idle='land')}
def film(n):
    A, B, info = [], [], {}
    for mv, k in MOVES.items():
        info[mv] = [len(A), k]
        for i in range(k): c = Canvas(W, H); t = i / max(1, k - 1); ALL[n](c, mv, t, 2 * pi * i / k if mv in ('idle', 'run') else 2 * pi * t); c.finish(); A.append(c.image()); B.append(c.glow_image())
    a, fa = pack(A, X, Y); b, fb = pack(B, X, Y); a.quantize(220, method=2).save(f'{OUT}/{n}_t.png', optimize=True); b.save(f'{OUT}/{n}_t_glow.png', optimize=True); al = {}
    for mv, names in ALIAS[n].items():
        for q in names.split(): al[q.rstrip('_')] = mv
    for q, mv in al.items(): info.setdefault(q, info[mv])
    return n + '_t', dict(moves=info, art=1, lit=fa, shine=fb)
if __name__ == '__main__':
    with Pool(3) as p: R = p.map(film, sys.argv[1:] or list(ALL))
    J = json.load(open(f'{OUT}/sprites.json')); J.update(dict(R)); json.dump(J, open(f'{OUT}/sprites.json', 'w'), separators=(',', ':')); print([k for k, _ in R])
