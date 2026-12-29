"""
Paints the four beasts: assets/sprites/<name>.png, <name>_glow.png and their moves in sprites.json.
antler: a stag of dead wood. lure: a thing from the bottom. kiln: a furnace that walks. roc: a bird
as big as the weather. Each painter gets the move's name, t (0..1 through it) and a phase.
Usage: python tools/build_bosses.py [name ...]
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from pixels import ramp, rgb
from fine import Fine as Canvas, more
from build_sprites import OUT, pack, smear, strand
from build_type import BARK, FOAM, GOLD, HOT, LEAF, PALE, RED, bend, leaf
W, H, X, Y = 340, 410, 150, 330
sin, cos, pi = math.sin, math.cos, math.pi
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def key(t, *K): # (time, value) pairs, eased between
    for (a, u), (b, v) in zip(K, K[1:]):
        if t <= b: return u + (v - u) * ease((t - a) / max(1e-6, b - a))
    return K[-1][1]
def turn(o, a): c_, s_ = cos(math.radians(a)), sin(math.radians(a)); o = np.array(o, float); return lambda x, y: o + np.array([(x - o[0]) * c_ - (y - o[1]) * s_, (x - o[0]) * s_ + (y - o[1]) * c_])
BONE = more(ramp('#3e362c', '#6e6250', '#a29474', '#d2c49c', '#f6ecd0')); DEAD = more(ramp('#120e10', '#2a201e', '#46362c', '#6a523e', '#957658', '#bfa078')); BARK_ = more(ramp('#1a1210', '#38281e', '#5c4230', '#866448', '#b48c62')); LICH = more(ramp('#26301e', '#445028', '#6c7436', '#9c9a4c', '#ccc27c')); GREY = more(ramp('#3a4034', '#646c54', '#949a7a', '#c4c8a4')); SHELF = more(ramp('#5a3020', '#94542e', '#cc8848', '#f0c084')); HOOF = more(ramp('#0c0a0c', '#221c1e', '#40363a', '#6a5c5c'))
def along(P, t): n = len(P) - 1; i = min(n - 1, int(t * n)); f = t * n - i; return np.array(P[i]) * (1 - f) + np.array(P[i + 1]) * f
def twist(c, P, r, ram, n, tw, th, ph=0., t0=0., t1=1.): # strands wound round a limb
    for k in range(n):
        q = []; 
        for t in np.linspace(t0, t1, 16): p = along(P, t); d = along(P, min(1, t + .04)) - along(P, max(0, t - .04)); d = d / (np.hypot(*d) or 1); w = r(t) if callable(r) else r; q.append(p + np.array([-d[1], d[0]]) * w * sin(t * tw + k * 2 * pi / n + ph) * .82)
        c.tube(q, [th * (1 - .4 * abs(t - .4)) for t in np.linspace(0, 1, 16)], ram, base=.5 + .12 * cos(k * 2.1))
def hang(c, p, l, ram, ph, r=1.5, n=5): c.tube(bend([p, (p[0] + sin(ph) * 1.4, p[1] + l * .5), (p[0] + sin(ph + 1) * 2.6, p[1] + l)], n), np.linspace(r, .4, 2 * n + 1), ram)


def antler(c, mv, t, ph):
    """A stag the wood made for itself out of what had fallen."""
    run = mv == 'run'; rear = key(t, (0, 0), (.12, 5), (.36, -36), (.48, -38), (.55, 9), (.68, 6), (1, 0)) if mv == 'b' else key(t, (0, 0), (.2, 5), (.28, 7), (.34, -7), (.8, -3), (.88, 8), (1, 0)) if mv == 'a' else key(t, (0, 0), (.34, 8), (.46, -11), (.62, -7), (1, 0)) if mv == 'c' else key(t, (0, 0), (.25, 4), (.42, -8), (.8, -7), (1, 0)) if mv == 'd' else 0; low = key(t, (0, 0), (.16, .8), (.3, 1.05), (.8, 1), (1, 0)) if mv == 'a' else key(t, (0, 0), (.36, 1.15), (.46, -.9), (.62, -.7), (1, 0)) if mv == 'c' else key(t, (0, 0), (.36, -.4), (.52, .75), (.7, .5), (1, 0)) if mv == 'b' else key(t, (0, 0), (.22, .6), (.4, -1.2), (.82, -1.1), (1, 0)) if mv == 'd' else .5 if mv == 'stunned' else 0; lean = key(t, (0, 0), (.24, -26), (.34, 22), (.8, 16), (.88, -18), (1, 0)) if mv == 'a' else key(t, (0, 0), (.36, -20), (.55, 18), (1, 0)) if mv == 'b' else key(t, (0, 0), (.34, -20), (.46, 30), (.64, 18), (1, 0)) if mv == 'c' else 0; crouch = key(t, (0, 0), (.24, 11), (.34, 0), (.8, 2), (.88, 13), (1, 0)) if mv == 'a' else key(t, (0, 0), (.12, 9), (.36, -4), (.48, -6), (.55, 17), (.7, 9), (1, 0)) if mv == 'b' else key(t, (0, 0), (.34, 10), (.46, -3), (1, 0)) if mv == 'c' else key(t, (0, 0), (.25, 8), (.42, -2), (1, 0)) if mv == 'd' else 0
    fall = ease(t * 1.4) if mv == 'fall' else 0; bob = (sin(ph * 2) * 2.4 if run or mv == 'a' else sin(ph) * 1.4) + fall * 46 + crouch + (sin(t * 60) * 1.6 if mv == 'd' and .4 < t < .84 else 0); g = ramp('#8cb040', '#d8ec90', '#fcffe8') * np.array([1, .96, .7]); B = turn((X - 46, Y - 66), rear); P = lambda x, y: B(X + x + lean * .4, Y - y + bob); gal = run or mv == 'a' and .28 < t < .88; sp = ph * (1 if run else 3); wind = (10 if gal else 2) + 3 * sin(ph)
    def leg(x, s_, near, hind):
        c.dim = 1 if near else .62; k = 1 if near else .9
        if gal: a = sin(sp + s_) * (28 if run else 46); lift = max(0, cos(sp + s_)) * (19 if run else 27)
        elif mv == 'a' and t <= .3 and not hind and near: a = 18 - 30 * (t * 7 % 1); lift = 16 * sin(pi * (t * 7 % 1)) # pawing at the ground
        elif mv == 'a' and t >= .84: a, lift = (26 if not hind else 34) * key(t, (.84, 0), (.89, 1), (1, 0)), 0 # all four of them dug in
        elif fall: a, lift = 26 * fall * (1 if hind else -1), 0
        elif mv == 'b' and not hind: a = key(t, (0, 0), (.36, 34), (.48, 40), (.55, 20 if near else 30), (1, 0)); lift = key(t, (0, 0), (.36, 44), (.48, 52), (.55, 0), (1, 0))
        else: a, lift = 0, 0
        up = mv == 'b' and not hind and t < .54; h = P(x + (4 if hind else -2), 88 if hind else 82); f = P(x + a, 7 + lift) if up else np.array([X + x + a + lean * .4 + (-6 if hind else 2), Y - 7 - lift]); m = (h + f) / 2; kn = m + np.array([9 - a * .1, -13] if hind else [7 + lift * .5, -2]); hk = m + np.array([-13 - lift * .4, 12] if hind else [-1 - lift * .5, 17]); c.tex = 'bark'
        L = bend([h, kn, hk, f + (0, -5)], 7); c.tube(L, np.interp(np.linspace(0, 1, 22), [0, .2, .42, .62, .72, .9, 1], ([17, 15, 9, 5.6, 4.2, 3.6, 4.4] if hind else [13, 12, 8, 6, 4.2, 3.6, 4.4])) * k, DEAD, base=.5)
        twist(c, L, lambda u: np.interp(u, [0, .3, .6, 1], [15, 10, 5, 3.4]) * k, BARK_, 3, 6.5, 2.2 * k, s_, .04, .9); c.ball(hk + (-1, 0), 4.6 * k, 4.2 * k, BARK_, base=.6); c.tex = 'fur'; [hang(c, f + (q, -9), 7, LICH, ph + q, 1.6, 3) for q in (-4, -1, 3)]; c.tex = None
        for q, w in ((-4.6, 6), (1.2, 7.4)): c.poly([f + (q, -6), f + (q + w * .72, -6), f + (q + w, 6.4), f + (q - .8, 6.4)], HOOF, base=.56)
        c.dim = 1
    leg(-40, .9, False, True); leg(38, 2.6, False, False); c.tex = 'moss'; [hang(c, P(-66 - q, 96 - q), 24 + q * 2, LICH, ph + q, 2.4) for q in (0, 3, 6)]
    # inside: dark, and something still burning; then ribs of branch over it
    sp_ = bend([P(-60, 96), P(-34, 104), P(0, 99), P(32, 106), P(52, 112)], 7); be = bend([P(-58, 74), P(-28, 62), P(6, 58), P(36, 68), P(54, 84)], 7); c.tex = None; c.poly([*sp_, *be[::-1]], ramp('#0a0a0a', '#14140f', '#20221a'), curve=False, base=.4); core = P(6, 82 + sin(ph) * 1.2); [c.ball(core, r_, r_ * .84, np.array([q_] * 2), True) for r_, q_ in ((13, rgb('#3c4a1c')), (9.4, rgb('#7c9634')), (6, rgb('#cce078')), (3, rgb('#fcffe0')))]
    c.tex = 'bark'
    for i in range(8): u = .12 + i * .105; a_, b_ = along(sp_, u), along(be, u + .03); c.tube(bend([a_ + (0, 4), (a_ + b_) / 2 + (-6 - 2 * sin(i * 2.), 0), b_ + (2, 0)], 6), np.linspace(3.6, 2, 13), BARK_ if i % 2 else DEAD, base=.6)
    for i in range(5): u0 = .02 + i * .03; q_ = [along(sp_, u) * (1 - v) + along(be, u) * v for u, v in zip(np.linspace(u0, .98 - i * .02, 14), .06 + i * .02 + .05 * np.sin(np.linspace(0, 6, 14) + i))]; c.tube(q_, np.linspace(5, 3.4, 14), DEAD if i % 2 else BARK_, base=.56)
    for i in range(5): q_ = [along(be, u) + (0, -2 - i * 2.4 + 1.6 * sin(u * 9 + i)) for u in np.linspace(.02, .99 - i * .01, 14)]; c.tube(q_, np.linspace(4.4, 3.2, 14), DEAD if i % 2 else BARK_, base=.44)
    for x, y, r_ in ((-52, 88, 21), (46, 96, 19)): # haunch and shoulder: roots wound into muscle
        o = P(x, y); c.ball(o, r_, r_ * .95, DEAD, base=.5)
        for i in range(6): a0 = i * 1.05 + .4; c.tube([o + np.array([cos(a0 + z * 2.3), sin(a0 + z * 2.3)]) * r_ * (1 - z * .74) for z in np.linspace(0, 1, 13)], np.linspace(3.4, 1.4, 13), BARK_ if i % 2 else DEAD, base=.6)
    c.tex = None; [(c.poly([P(x - w, y), P(x + w, y + 1), P(x + w * .7, y + 4.4), P(x - w * .6, y + 4.6)], SHELF, curve=True, base=.66), c.tube([P(x - w + 1, y), P(x + w - 1, y + .6)], [.7, .7], SHELF[-2:])) for x, y, w in ((-30, 78, 6.4), (-24, 70, 5), (-34, 69, 4), (34, 84, 5.4), (39, 76, 4))]
    # what lives on its back
    c.tex = 'moss'; c.cloud([(*(along(sp_, u) + (0, -2 - 4 * sin(u * 17) ** 2)), 7 + 5 * sin(u * 23 + 1) ** 2) for u in np.linspace(.02, .96, 17)], LICH, .54); [hang(c, along(sp_, u) + (0, 4), 9 + 13 * abs(sin(u * 31)), LICH if i % 3 else GREY, ph + i, 1.9) for i, u in enumerate(np.linspace(.06, .92, 19))]
    c.tex = 'leaf'; [leaf(c, along(sp_, u) + (0, -7), a_ + 5 * sin(ph + u * 9), l_, 2.6, LICH) for u in (.1, .32, .55, .78) for a_, l_ in ((-62, 12), (-34, 15), (-6, 17), (24, 15), (54, 12))]; c.tex = None
    for u, h, r_ in ((.2, 9, 5.6), (.25, 6, 4), (.66, 10, 6), (.72, 6, 4)): p = along(sp_, u) + (0, -7); c.tube([p, p + (.6, -h)], [1.6, 1.3], BONE); c.poly([p + (-r_, -h), p + (-r_ * .6, -h - r_ * .7), p + (0, -h - r_ * .95), p + (r_ * .6, -h - r_ * .7), p + (r_, -h)], more(ramp('#5a2020', '#983838', '#d0604c', '#f4a080')), curve=True, base=.62); [c.ball(p + (q_ * r_, -h - r_ * z_), .8, .7, BONE[-3:]) for q_, z_ in ((-.4, .3), (.1, .6), (.5, .25))]
    leg(-48, 0., True, True); leg(46, 1.7, True, False)
    hx, hy = 92 + low * 14, 150 - max(0, low) * 64 - min(0, low) * 16; nk = bend([P(44, 104), P(70, (106 + hy) / 2 + 4), P(hx - 7, hy)], 7); c.tex = 'bark'; c.tube(nk, np.linspace(17, 7.6, 15), DEAD, base=.46); twist(c, nk, lambda u: 17 - 9.6 * u, BARK_, 5, 4.2, 3.4, .4); twist(c, nk, lambda u: 16 - 9 * u, DEAD, 3, -5, 2.4, 1.); c.tex = 'fur'; [hang(c, along(nk, u) + (3 - u * 2, 9 - u * 4), 15 + 9 * sin(i * 1.9) ** 2 - low * 4, GREY if i % 3 == 0 else LICH, ph + i * .7 + wind * .02, 2.3) for i, u in enumerate(np.linspace(.0, .95, 15))]
    a = 14 + low * 46; Q = turn(P(hx, hy), a + rear * .4); o = P(hx, hy); q = lambda u, v: Q(o[0] + u, o[1] - v)
    for near in (False, True): # antlers as wide as a door
        c.dim = 1 if near else .66; k = 1 if near else .84; ox = 3 if near else -5; c.tex = 'bone'; main = bend([q(-4 + ox, 8), q(-18 + ox * 2, 26), q(-19 + ox * 3, 48), q(-2 + ox * 4, 70), q(20 + ox * 4, 86), q(26 + ox * 4, 104)], 7); n_ = len(main); c.ball(q(-4 + ox, 9), 5.4 * k, 4.4 * k, BONE, base=.56); c.tube(main, np.linspace(5, 1, n_) * k, BONE, base=.6)
        for i, (dx, dy, sub) in ((5, (25, 7, 1)), (11, (30, 13, 1)), (17, (27, 22, 0)), (23, (22, 24, 0)), (9, (-20, 13, 0)), (15, (-24, 17, 1)), (21, (-18, 24, 0)), (28, (-10, 20, 0))):
            e = main[min(i, n_ - 1)]; d = (q(dx, dy) - q(0, 0)) * k; tn = bend([e, e + d * .5 + (0, 3), e + d + (0, -6)], 5); c.tube(tn, np.linspace(3.1, .4, 11) * k, BONE, base=.6)
            if sub: c.tube(bend([tn[5], tn[5] + d * .22 + (0, -7), tn[5] + d * .3 + (0, -14)], 4), np.linspace(1.9, .3, 9) * k, BONE, base=.62)
            c.tex = 'moss'; i % 2 and hang(c, tn[6], 11 + i % 5, GREY, ph + i, 1.3, 4); c.tex = 'bone'
            if near and i in (11, 21, 28): c.tex = None; f_ = tn[8]; c.tube([f_, f_ + (sin(ph + i), 8)], [.4, .4], BARK_); c.ball(f_ + (sin(ph + i), 11), 3.1, 3.6, g, True); c.tube([f_ + (-2.4 + sin(ph + i), 7.6), f_ + (2.4 + sin(ph + i), 7.6)], [.9, .9], BARK_); c.tex = 'bone'
        c.tex = 'leaf'; near and [leaf(c, main[min(z, n_ - 1)], a_, 9, 2.6, LICH) for z, a_ in ((8, 60), (13, -70), (19, 74), (25, -58), (31, 40))]; c.dim = 1
    gap = 3 + (4 if mv in ('b', 'c') and .3 < t < .7 else 9 if mv == 'd' and .34 < t < .86 else 0) + (6 if fall else 0); c.tex = 'bone'; c.poly([q(2, -7), q(18, -9 - gap * .5), q(33, -10 - gap), q(32, -13.6 - gap), q(16, -14 - gap * .6), q(2, -11)], BONE, base=.48); [c.tube([q(12 + i * 3.6, -9.4 - gap * (.4 + i * .1)), q(12 + i * 3.6, -6.4 - gap * (.4 + i * .1))], [1.1, .7], BONE[-4:]) for i in range(6)]
    c.poly([q(-12, 3), q(-7, 10), q(3, 12), q(12, 8), q(24, 3), q(36, 0), q(41, -4), q(40, -8), q(28, -9), q(14, -8), q(2, -9), q(-9, -7)], BONE, curve=True, base=.58, axis=(q(-10, 0), q(40, -4))); c.tube([q(-3, -5), q(8, -3), q(18, -5), q(27, -7)], [2, 1.7, 1.4, .8], BONE, base=.7); c.tex = None; c.ball(q(5, 2.4), 5.2, 4.4, ramp('#0a0808', '#1a1412')); c.ball(q(6.4, 2), 2.4, 1.6, g, True); c.poly([q(33, -1), q(39, -3.4), q(37, -6), q(31, -4.4)], ramp('#0a0808', '#1e1614'), base=.4); [c.tube([q(13 + i * 3.8, -8), q(13.4 + i * 3.8, -11.4)], [1.3, .8], BONE[-4:]) for i in range(6)]; [c.tube([q(*a_), q(*b_), q(*d_)], [.5, .6, .3], BONE[:2]) for a_, b_, d_ in (((-4, 11), (1, 7), (-1, 3)), ((14, 6), (19, 2), (17, -2)), ((25, 1), (28, -3), (26, -6)))]
    c.tex = 'leaf'; [leaf(c, q(-8, 3), z, 17 - i * 3, 4 - i * .5, DEAD if i else LICH) for z, i in ((-104, 0), (-80, 1))]; c.tex = 'fur'; [hang(c, q(4 + i * 4, -11 - gap * .5), 8 - i, GREY, ph + i, 1.4, 3) for i in range(4)]; c.tex = None


def lure(c, mv, t, ph):
    """It has been down there with its light on for a very long time."""
    D = more(ramp('#04080f', '#0a1626', '#132c42', '#1f4c60', '#33747e', '#64a6a0')); U = more(ramp('#2c3c48', '#5a7078', '#94a8a4', '#d0dccc')); GUM_ = more(ramp('#1a060e', '#3c0f20', '#6c2036', '#a4404e', '#d87c78')); TH = more(ramp('#5a5648', '#9c9676', '#dcd4aa', '#fffbe4')); G = ramp('#38b8c8', '#8cf4ec', '#ffffff'); FN = more(ramp('#0a1c2c', '#163e54', '#2c7080', '#5cb0a8', '#a8e4d0'))
    gape = {'a': key(t, (0, .2), (.36, 1), (.5, 1), (.58, 0), (1, .2)), 'b': key(t, (0, .2), (.3, .1), (.42, .8), (.85, .7), (1, .2)), 'c': key(t, (0, .2), (.12, .7), (.3, .1), (.46, .3), (.56, 1.1), (.68, .2), (1, .2)), 'd': key(t, (0, .2), (.3, 1.15), (.85, 1.1), (1, .2)) + .08 * sin(t * 50), 'fall': .8, 'stunned': .6}.get(mv, .22 + .06 * sin(ph)); longer = key(t, (0, 1), (.34, .86), (.42, 1.24), (.56, 1.1), (1, 1)) if mv == 'a' else 1; tilt = {'d': key(t, (0, 0), (.3, -22), (.85, -18), (1, 0)), 'c': key(t, (0, 0), (.12, -20), (.24, 58), (.4, 66), (.5, -64), (.66, -58), (.78, 14), (1, 0)), 'fall': 60 * ease(t), 'a': key(t, (0, 0), (.34, -12), (.56, 9), (1, 0))}.get(mv, 3 * sin(ph)); C = np.array([X - 4, Y - 88 + 3 * sin(ph)]) + (key(t, (0, 0), (.34, -30), (.46, 26), (.56, 20), (1, 0)) if mv == 'a' else 0, 0); R = turn(C, tilt); P = lambda x, y: R(C[0] + x * longer, C[1] - y / longer ** .7); sw = sin(ph) * (2.2 if mv == 'a' and .34 < t < .6 else 1.6 if mv == 'd' else 1)
    def fin(o, rays, ram, web=.86): # rays with torn skin between them
        tips = [P(*r_) for r_ in rays]; o_ = [P(*q) for q in o]; c.tex = 'flesh'; edge_ = []
        for i, tp in enumerate(tips): b_ = along(o_, i / (len(tips) - 1)); edge_.append(b_ + (tp - b_) * web); i < len(tips) - 1 and edge_.append((b_ + (tp - b_) * .62 + along(o_, (i + 1) / (len(tips) - 1)) + (tips[i + 1] - along(o_, (i + 1) / (len(tips) - 1))) * .62) / 2)
        c.poly([*o_, *edge_[::-1]], ram, base=.44); c.tex = None; [c.tube(bend([along(o_, i / (len(tips) - 1)), (along(o_, i / (len(tips) - 1)) + tp) / 2 + (0, 1.4), tp], 4), np.linspace(2.2, .4, 9), ram, base=.74) for i, tp in enumerate(tips)]
    fin([(-88, 14 - sw * 7), (-94, 0 - sw * 8), (-86, -12 - sw * 7)], [(-118, 48 - sw * 11), (-128, 32 - sw * 11), (-122, 14 - sw * 10), (-118, 2 - sw * 9), (-124, -12 - sw * 9), (-130, -28 - sw * 9), (-114, -42 - sw * 9)], FN)
    fin([(-54, 34), (-30, 44), (0, 46), (24, 40)], [(-74, 58 + 3 * sin(ph)), (-60, 72 + 3 * sin(ph + 1)), (-42, 77 + 3 * sin(ph + 2)), (-22, 80 + 3 * sin(ph + 3)), (0, 74 + 3 * sin(ph + 4)), (14, 64)], FN, .8); fin([(-44, -34), (-24, -40), (-8, -40)], [(-66, -58 - sw * 5), (-52, -70 - sw * 4), (-34, -72 + sw * 3), (-16, -64 + sw * 3)], FN)
    c.tex = 'scale'; tl = bend([P(-34, 4), P(-70, 3 + sw * 4), P(-94, 4 - sw * 8)], 7); c.tube(tl, np.linspace(36, 9, 15), D, base=.5); hull = [P(-46, 26), P(-20, 45), P(16, 47), P(48, 36), P(62, 14), P(54, -14), P(28, -36), P(-8, -44), P(-42, -32), P(-56, -4)]; c.poly(hull, D, curve=True, base=.5, round_=30, axis=(P(-60, 0), P(60, 0))); c.tex = 'flesh'; c.poly([P(-44, -26), P(-10, -30), P(26, -28), P(30, -36), P(0, -45), P(-30, -40)], U, curve=True, base=.56)
    c.tex = 'stone'; [c.ball(P(x, y), r_, r_ * .8, D, base=.66) for x, y, r_ in ((-30, 30, 3.4), (-16, 37, 2.8), (-2, 32, 3.8), (-40, 18, 2.6), (10, 39, 2.6), (-24, 21, 2.4), (-50, 6, 2.6), (2, 41, 2))]
    for x, y, r_ in ((-34, 9, 3.6), (-28, 13, 2.8), (-36, 3, 2.6), (-14, 28, 3)): c.tex = None; c.ball(P(x, y), r_, r_ * .9, U, base=.64); c.ball(P(x + .4, y), r_ * .45, r_ * .4, ramp('#0c1418', '#1c2a30')) # barnacles
    for i in range(4): q = [P(-12 + i * 5.4, 18 - i), P(-16 + i * 5.4, 4), P(-12 + i * 5.4, -14 + i)]; c.tube(bend(q, 5), [1.2, 1.9, 2.4, 2.8, 3, 3, 2.8, 2.6, 2.2, 1.8, 1.2], D[:3]); c.tube([p_ + (2.6, 0) for p_ in bend(q, 5)], [.7] * 11, D[-5:-2], base=.6) # gills
    lip = 28 * gape; c.tex = 'flesh'; mouth = [P(6, 5 + lip * .6), P(34, 13 + lip), P(66, 7 + lip * .8), P(73, -4), P(64, -17 - lip * 1.3), P(34, -28 - lip * 1.1), P(8, -15)]; c.poly(mouth, GUM_[:6], base=.3, round_=16); c.tex = None; c.ball(P(18, -5), 9, 10 + lip * .34, ramp('#0c0206', '#1a060c')); c.tex = 'flesh'; c.tube(bend([P(14, -14 - lip * .5), P(32, -17 - lip * .8 + sin(ph * 2)), P(50, -14 - lip * .9)], 6), np.linspace(8, 3.4, 13), GUM_, base=.6)
    for row, (n, l0, z) in enumerate(((9, 9, .6), (8, 17, 1.))): # two rows, none of them straight
        for i in range(n):
            u = (i + .4 * row) / n; x = 11 + u * 60; jt = sin(i * 3.7 + row * 2) * 3; l = l0 * (.7 + .5 * abs(sin(i * 2.3 + row))); a_ = P(x, 12 + lip * (.94 - .5 * abs(u - .5)) - (2 if row else 5)); b_ = P(x + 2, -25 - lip * (1.14 - .3 * abs(u - .4)) + (3 if row else 6)); c.tube(bend([a_, a_ + (P(jt * .4, -l * .5) - P(0, 0)), a_ + (P(jt, -l) - P(0, 0))], 3), np.linspace(2.4, .3, 7) * z, TH, base=.6); c.tube(bend([b_, b_ + (P(-jt * .4, l * .55) - P(0, 0)), b_ + (P(-jt * .7, l * 1.12) - P(0, 0))], 3), np.linspace(2.7, .3, 7) * z, TH, base=.6)
    c.tex = 'scale'; ul = bend([P(0, 10 + lip * .6), P(34, 18 + lip), P(72, 9 + lip * .8)], 7); ll = bend([P(-2, -20), P(34, -34 - lip * 1.1), P(72, -19 - lip * 1.3)], 7); c.tube(ul, np.interp(np.linspace(0, 1, 15), [0, .5, 1], [10, 8, 4.6]), D, base=.58); c.tube(ll, np.interp(np.linspace(0, 1, 15), [0, .5, 1], [12, 9, 4.6]), D, base=.44); c.tex = 'flesh'; c.tube([p_ + (0, 5.4) for p_ in ul[2:-1]], [1.7] * 12, GUM_[4:], base=.56); c.tube([p_ + (0, -6.6) for p_ in ll[2:-1]], [1.8] * 12, GUM_[4:], base=.6)
    c.tex = None; [(c.tube(bend([P(16 + i * 9, -37 - lip), P(15 + i * 9 + sw, -47 - lip), P(17 + i * 9 - sw, -55 - lip + i)], 4), np.linspace(1.6, .4, 9), D[3:]), c.ball(P(17 + i * 9 - sw, -56 - lip + i), 1.3, 1.3, G, True)) for i in range(5)]
    e = P(32, 32 + lip * .3); c.tex = 'scale'; c.ball(e, 9, 7, D, base=.62); c.tex = None; c.ball(e + (1, .6), 5.4, 4, ramp('#04080c', '#0c1820')); c.ball(e + (2.4, .8), 2.6, 1.8, G, True); c.tex = 'scale'; c.tube([e + (-8, -4), e + (1, -6.4), e + (9, -2)], [2.4, 3.2, 1.8], D, base=.7); c.tex = None
    [c.ball(P(x, y), r_, r_, G, True) for x, y, r_ in [(-62 + i * 9, 7 + 7 * sin(i * .55 + .6), 1.2 + .7 * sin(i * 2) ** 2) for i in range(8)] + [(-48 + i * 8, -20 - i * 1.4, 1.1) for i in range(7)]]; [c.tube([P(*z) for z in q], [.8, .9, .5], G[:2], True) for q in (((-38, -6), (-30, -9), (-20, -7)), ((-44, 24), (-36, 28), (-28, 26)))]
    fin([(-20, 4), (-26, -4), (-22, -14)], [(-54, 6 + sw * 8), (-62, -10 + sw * 9), (-60, -26 + sw * 9), (-46, -36 + sw * 8), (-32, -34 + sw * 6)], FN); c.tex = 'iron'; h_ = P(-8, 40); c.tube([h_, h_ + np.array([-22, -26])], [1.5, 1.3], more(ramp('#241c1c', '#50403a', '#8a6a54'))); c.tube(bend([h_ + (-22, -26), h_ + (-36, -14 + sw * 2), h_ + (-46, 4 + sw * 3)], 5), [.8] * 11, BARK_) # somebody tried, once
    c.tex = 'scale'; s = bend([P(18, 42), P(24, 72), P(56, 90 + 4 * sin(ph)), P(86, 74 + 7 * sin(ph + .6))], 8); c.tube(s, np.linspace(4.6, 1.5, 25), D, base=.62); c.tex = None; [c.tube([s[i], s[i] + (sin(i * 2.) * 4, 5 + sin(ph + i) * 1.4)], [1, .3], FN) for i in range(3, 23, 3)]; big = 1 + (.5 if mv == 'b' and t > .3 else 0) + .1 * sin(ph * 3); b = s[-1] + (0, 7); [c.tube(bend([b + (a_ * 3, 6), b + (a_ * 6 + sw, 13), b + (a_ * 5 - sw, 21 + 3 * (a_ == 0))], 4), np.linspace(1.5, .3, 9), FN) for a_ in (-1, 0, 1)]; [c.ball(b, r_ * big, r_ * 1.1 * big, np.array([rgb(q_)] * 2), True) for r_, q_ in ((9, '#1c8498'), (7.4, '#48c8d0'), (5.2, '#a4f8ee'), (2.8, '#ffffff'))]; c.tube([b + (-6, -7), b + (0, -9.6), b + (6, -7)], [1.6, 2.4, 1.6], D[3:])


def kiln(c, mv, t, ph):
    """Somebody built it to fire clay. Nobody told it to stop."""
    S = more(ramp('#0e080a', '#22161a', '#3e2a28', '#644438', '#8e664c', '#bc9470')); S2 = more(ramp('#0c0a0e', '#1e1c22', '#38343a', '#5a5456', '#867c76')); IR = more(ramp('#121016', '#2c2832', '#504a56', '#7e7680', '#b4acb0')); L = ramp('#d8461a', '#ff8a2a', '#ffc44a', '#fff0a8'); F_ = more(ramp('#7c1610', '#c8341a', '#f8702a', '#ffb03c', '#ffe48c', '#fffbe0'))
    run = mv == 'run'; st = sin(ph); up = {'a': key(t, (0, 0), (.36, 1.05), (.5, 1.12), (.56, -.9), (.8, -.9), (1, 0)), 'd': key(t, (0, 0), (.3, .9), (.82, .9), (1, 0))}.get(mv, 0); beat = .5 + .5 * sin((t - .42) / .055 * 2 * pi) if mv == 'b' and .4 < t < .92 else 0; grip = {'c': key(t, (0, 0), (.24, 1), (.88, 1), (1, 0)), 'b': key(t, (0, 0), (.2, 1), (.9, 1), (1, 0))}.get(mv, 0); back = {'a': key(t, (0, 0), (.36, -13), (.5, -15), (.56, 17), (.8, 13), (1, 0)), 'b': key(t, (0, 0), (.36, -4), (.42, 5), (1, 0)), 'c': key(t, (0, 0), (.3, -12), (.42, 9), (.86, 7), (1, 0)), 'd': key(t, (0, 0), (.3, -12), (.82, -10), (1, 0)), 'fall': 60 * ease(t)}.get(mv, st * 5 if run else 0); door = {'c': key(t, (0, .2), (.3, 1), (.88, 1), (1, .2)), 'b': .6, 'd': .9}.get(mv, .24 + .05 * sin(ph)); sag = {'a': key(t, (0, 0), (.14, 7), (.38, -9), (.5, -11), (.56, 21), (.78, 14), (1, 0)), 'b': key(t, (0, 0), (.36, 17), (.42, 4), (.9, 4), (1, 0)) + 9 * beat, 'd': key(t, (0, 0), (.2, 10), (.32, -7), (.82, -5), (1, 0)) + sin(t * 70) * 1.5 * (.3 < t < .84), 'c': key(t, (0, 0), (.3, -3), (.42, 8), (.86, 6), (1, 0)), 'fall': 40 * ease(t), 'stunned': 8}.get(mv, abs(st) * 3 if run else sin(ph)); C = np.array([X, Y - 40.]); R = turn(C, back); P = lambda x, y: R(X + x, Y - y + sag)
    def vein(q, w=1.4): c.tex = None; c.tube(q, [w + .7] * len(q), np.array([rgb('#5a1410')] * 2)); c.tube(q, np.linspace(w, w * .5, len(q)), L[1:3], True)
    def rock(o, w, h, ram, k, a=0.): # a boulder with chipped corners
        r_ = np.random.default_rng(int(k * 7 + 500)); pts = [o + np.array([cos(z) * w * r_.uniform(.84, 1.08), sin(z) * h * r_.uniform(.84, 1.08)]) for z in np.linspace(0, 2 * pi, 9)[:-1] + a]; c.tex = 'stone'; c.poly(pts, ram, base=.54, round_=min(w, h) * .5)
    def flame(p, w, l, k): c.tex = 'flame'; [c.tube(bend([p + (z * w * .5, 2), p + (z * w * .7 + 2.4 * sin(ph * 2 + k + z), -l * .5 * v), p + (z * w * .3 + 4 * sin(ph * 2 + k + z + 1), -l * v)], 5), np.linspace(w * .62, .4, 11), F_, True) for z, v in ((-1, .66), (1, .74), (0, 1))]; c.tex = None
    def foot(s, dm):
        c.dim = dm; dx = s * 27 + (cos(ph + (0 if s < 0 else pi)) * 15 if run else 0); ly = max(0, sin(ph + (0 if s < 0 else pi))) * 12 if run else 0; h = P(s * 23, 46); f = np.array([X + dx, Y - 9 - ly]); m = (h + f) / 2; rock(m + (s * 2, -8), 15, 13, S, 3 + s); rock(m + (s * 3, 6), 14, 11, S2, 6 + s, .4); c.tex = 'iron'; c.poly([m + (-15 + s * 2, -1), m + (15 + s * 2, -1), m + (15 + s * 2, 4), m + (-15 + s * 2, 4)], IR, base=.58); [c.ball(m + (x + s * 2, 1.5), 1.3, 1.3, IR[-4:]) for x in (-10, -3, 4, 11)]
        rock(f + (1, 0), 19, 9.4, S2, 9 + s, .2); [rock(f + (x, 4), 6, 5, S, 12 + x + s) for x in (-11, 1, 13)]; vein([m + (-6, -16), m + (-1, -9), m + (-4, -2)], 1.2); vein([f + (-9, -6), f + (-2, -2), f + (6, -5)], 1.1); c.dim = 1
    def arm(s, dm):
        c.dim = dm; a = P(s * 53, 116); e = P(s * 70 + up * 4 * s, 84 + up * 62) if up >= 0 else P(s * 58 + 26, 62); h = P(s * 46 + 12, 34 + up * 142) if up > 0 else P(s * 40 + 34 - up * 10, 34 + up * 44) if up else P(s * 60 + 10 + (st * s * 10 if run else 0), 34 + 3 * sin(ph)); 
        if up < 0: e = P(s * 34 + 40, 70); h = np.array([X + (112 if s > 0 else 78), Y - 14 - 30 * (1 + up)]) # on the floor, in front of him, the two of them together
        if grip: q_ = P(s * 40 + 4, 74 if mv == 'c' else 56); e = e * (1 - grip) + P(s * 82, 78) * grip; h = h * (1 - grip) + q_ * grip
        d = h - e; d = d / (np.hypot(*d) or 1); n = np.array([-d[1], d[0]])
        rock((a + e) / 2 + (0, 2), 13, 17, S2, 20 + s); [vein([a + (e - a) * u + (z, 0), a + (e - a) * (u + .16) + (-z, 1), a + (e - a) * (u + .3) + (z * .6, 0)], 1.3) for u, z in ((.25, 5), (.6, -4))]; rock(a, 19, 17, S, 23 + s, .3); c.tex = 'iron'; [c.poly([a + (cos(z) * 13, sin(z) * 11 - 2), a + (cos(z + .3) * 13, sin(z + .3) * 11 - 2), a + (cos(z + .15) * 24, sin(z + .15) * 21 - 3)], IR, base=.62) for z in (-2.5, -1.9, -1.3, -.7)]
        ln = np.hypot(*(h - e)); rock(e, 13, 12, S2, 26 + s); rock(e + d * ln * .34, 15, 15, S, 29 + s); rock(e + d * ln * .7, 16, 15, S2, 31 + s, .3); c.tex = 'iron'
        for u in (ln * .16, ln * .54): q = e + d * u; w = 14 + u * .14; c.poly([q - n * w - d * 2.6, q + n * w - d * 2.6, q + n * w + d * 2.6, q - n * w + d * 2.6], IR, base=.58); [c.ball(q + n * z * w, 1.4, 1.4, IR[-4:]) for z in (-.7, -.25, .25, .7)]
        rock(h, 17, 14, S, 32 + s); [(rock(h + n * z * 6 + d * 11, 5.4, 7, S2 if i % 2 else S, 35 + i + s), rock(h + n * z * 6 + d * 19, 4.4, 5, S, 40 + i + s)) for i, z in enumerate((-2, -.7, .7, 2))]; rock(h - n * 15 * s + d * 4, 5, 8, S, 45 + s); vein([h - n * 10, h - n * 3 + d * 5, h + n * 4 + d * 1, h + n * 11 + d * 5], 1.5); vein([e + d * 14 - n * 6, e + d * 20, e + d * 25 - n * 4], 1.3)
        c.tex = None; ch = [e + n * 12 * -s + np.array([sin(ph + i * .5) * i * .5 - s * 1, i * 5.4]) for i in range(5)]; [(c.ball(p_, 2.6 if i % 2 else 1.6, 3.2, IR, base=.56), c.ball(p_, 1.1 if i % 2 else .5, 1.6, ramp('#0a080c', '#141016'))) for i, p_ in enumerate(ch)]; c.dim = 1
    arm(-1, .66); foot(-1, .68)
    for x, h, k in ((-34, 46, 0), (31, 56, 1)): # chimneys, bent, and caked in soot
        c.dim = 1 if k else .82; c.tex = 'stone'; c.poly([P(x - 12, 130), P(x - 8, 132 + h), P(x + 8, 132 + h), P(x + 12, 130)], S2, base=.52, round_=8)
        for r_ in range(int(h / 8)): y = 134 + r_ * 8; [c.poly([P(x + z + .6 + (r_ % 2) * 3 - 9, y), P(x + z + 6.4 + (r_ % 2) * 3 - 9, y), P(x + z + 6.4 + (r_ % 2) * 3 - 9, y + 6.6), P(x + z + .6 + (r_ % 2) * 3 - 9, y + 6.6)], S if (r_ * 3 + z) % 4 else S2, base=.5 + .12 * sin(r_ * 5 + z)) for z in (0, 7)]
        c.tex = 'iron'; [c.poly([P(x - w, y), P(x + w, y), P(x + w, y + 5), P(x - w, y + 5)], IR, base=.6) for w, y in ((12, 128 + h), (11, 146))]; [c.ball(P(x + z, 130.4 + h), 1.2, 1.2, IR[-4:]) for z in (-8, -3, 3, 8)]; flame(P(x, 133 + h), 9 + 3 * beat, 24 + 34 * beat if mv == 'b' and .36 < t < .94 else 46 if mv == 'd' and .28 < t < .86 else 17, k * 2.); c.dim = 1
    c.tex = 'stone'; c.poly([P(-46, 40), P(-60, 88), P(-50, 134), P(-20, 150), P(20, 150), P(50, 134), P(60, 88), P(46, 40), P(0, 30)], S[:6], base=.4, round_=24)
    for r_ in range(12): # every brick is its own
        y = 36 + r_ * 9.6; hw = 46 + 13 * sin(min(1, (y - 36) / 104) * pi * .92) - max(0, y - 118) * .9
        for i in range(-6, 7):
            x0, x1 = i * 11 + (r_ % 2) * 5.5, i * 11 + 10 + (r_ % 2) * 5.5; x0, x1 = max(x0, -hw), min(x1, hw)
            if x1 - x0 < 3 or (abs((x0 + x1) / 2 - 2) < 31 and 46 < y < 94): continue
            v = np.random.default_rng(r_ * 40 + i + 20).random(3); j_ = 1.4 * (v[2] - .5); c.tex = 'stone'; c.poly([P(x0 + .5, y + j_), P(x1 - .4, y + j_ * .5), P(x1 - .4, y + 8.6 + j_), P(x0 + .5, y + 8.7)], S2 if v[1] > .8 else S, base=.34 + .22 * v[0] + .16 * (1 - (x0 + hw) / (2 * hw)) + .08 * (y - 80) / 60, round_=1.8)
    c.tex = 'iron'
    for y, w in ((40, 48), (101, 60), (134, 47)): c.poly([P(-w, y), P(0, y - 4), P(w, y), P(w, y + 6), P(0, y + 2), P(-w, y + 6)], IR, base=.56, round_=2); [c.ball(P(x, y + 3 - 4 * (1 - abs(x) / w)), 1.5, 1.5, IR[-4:]) for x in np.linspace(-w + 5, w - 5, 11)]
    fr = [P(-31, 44), P(-34, 78), P(-22, 98), P(3, 105), P(28, 97), P(39, 78), P(36, 44)]; c.poly(fr, IR, base=.56, round_=5); [c.ball(p_, 1.8, 1.8, IR[-4:]) for p_ in (P(-31.6, 54), P(-32, 70), P(-26, 88), P(-13, 98), P(3, 101), P(19, 98), P(32, 88), P(37, 70), P(36, 54))]
    m = [P(-25, 49), P(-26, 77), P(-16, 91), P(3, 97), P(22, 90), P(31, 77), P(30, 49)]; c.tex = None; c.poly(m, np.array([rgb('#5c120c')] * 2), True); c.tex = 'flame'; [c.tube(bend([P(-18 + i * 8.4, 50), P(-18 + i * 8.4 + 3 * sin(ph * 2 + i), 60 + 12 * door), P(-16 + i * 7.6 + 4 * sin(ph * 2 + i + 1), 70 + (12 + 14 * door) * (.6 + .4 * sin(i * 2.1 + ph) ** 2))], 5), np.linspace(8 + 3 * door, .5, 11), F_, True) for i in range(6)]; c.tex = 'stone'; [c.ball(P(-20 + i * 7.6, 50 + 2 * sin(i * 3)), 5, 4, S2, base=.4) for i in range(7)]; c.tex = None; [c.ball(P(-18 + i * 9, 51), 2, 1.4, L[1:3], True) for i in range(5)]
    if door < .8: # a grate with teeth in it
        c.tex = 'iron'; [c.tube([P(x, 48), P(x + .6, 95 - abs(x - 2) * .42)], [2.1, 1.9], IR, base=.52) for x in (-17, -8, 2, 12, 22)]; c.tube([P(-25, 66), P(30, 66)], [1.8, 1.8], IR, base=.6); [c.poly([P(x - 4, 82 + (5 if abs(x - 2) < 12 else 0)), P(x + 4, 82 + (5 if abs(x - 2) < 12 else 0)), P(x, 73)], IR, base=.64) for x in (-13, -3, 7, 17)]
    [vein([P(*z) for z in q]) for q in (((-54, 92), (-46, 104), (-50, 116), (-40, 126)), ((-46, 104), (-39, 108)), ((50, 108), (43, 118), (47, 128)), ((-42, 46), (-36, 40), (-24, 42)), ((44, 60), (51, 70), (47, 80), (54, 90)), ((-20, 112), (-10, 118), (4, 114)), ((-10, 118), (-12, 128)))]
    gz = P(44, 114); c.tex = 'iron'; c.ball(gz, 7.4, 7.4, IR, base=.6); c.tex = None; c.ball(gz, 5.2, 5.2, BONE, base=.6); a_ = -2 + 2.4 * door + .2 * sin(ph * 4); c.tube([gz, gz + (cos(a_) * 4, sin(a_) * 4)], [.8, .5], np.array([rgb('#a82018')] * 2)) # it still has its gauge
    c.tex = 'stone'; hd = [P(-21, 144), P(-20, 164), P(-10, 175), P(6, 176), P(17, 167), P(21, 146)]; c.poly(hd, S, base=.52, round_=9); [c.poly([P(x0, y), P(x1, y), P(x1, y + 7), P(x0, y + 7)], S2 if i % 2 else S, base=.46 + .1 * sin(i * 3), round_=1.6) for i, (x0, x1, y) in enumerate(((-19, -9, 147), (-8, 3, 147), (4, 15, 147), (-15, -4, 166), (-3, 9, 167)))]; c.tex = 'iron'; c.poly([P(-22, 155), P(20, 157), P(21, 165), P(-21, 163)], IR, base=.52, round_=2); c.tex = None; c.poly([P(-8, 158), P(15, 159), P(15, 163), P(-8, 162)], np.array([rgb('#4a0e0a')] * 2)); c.poly([P(-5, 159), P(14, 160), P(14, 162.4), P(-5, 161.6)], L[1:3], True); c.tex = 'iron'; c.poly([P(-25, 142), P(24, 142), P(22, 149), P(-23, 149)], IR, base=.6, round_=2); [c.ball(P(x, 145.6), 1.5, 1.5, IR[-4:]) for x in (-19, -10, 0, 10, 19)]; [c.poly([P(x - 4, 175), P(x + 4, 175), P(x + 1, 175 + h_)], IR, base=.62) for x, h_ in ((-9, 9), (0, 14), (9, 9))]
    foot(1, 1.); arm(1, 1.); c.tex = None


def roc(c, mv, t, ph):
    """The bird the weather belongs to."""
    F_ = more(ramp('#3a3248', '#665c70', '#9c9094', '#d0c4b4', '#f2e8d0', '#fffdf6')); BR = more(ramp('#2a1c24', '#54383a', '#8a6048', '#c0905c', '#e8c484')); G = more(ramp('#5a3412', '#94601c', '#d09a34', '#f4ce64', '#fff4bc')); K = more(ramp('#1c1420', '#3c303c', '#645460', '#988890')); TQ = more(ramp('#0c3a40', '#187078', '#40b0a8', '#a4ecd8')); gl = ramp('#ffb040', '#ffe894', '#ffffff')
    beat = {'a': key(t, (0, .4), (.3, 1.2), (.42, -.2), (.8, -.1), (.88, 1.1), (1, .4)), 'b': key(t, (0, 0), (.14, 1.1)) if t < .14 else cos((t - .17) / .13 * 2 * pi) * 1.05, 'c': key(t, (0, 0), (.36, 1.25), (.46, 1.3), (.53, -1.15), (.7, -.8), (1, 0)), 'd': key(t, (0, 0), (.28, 1.1), (.84, 1.05), (1, 0)) + .08 * sin(t * 60), 'fall': 1.1, 'stunned': .2}.get(mv, sin(ph)); fold = 1 if mv == 'a' and .35 < t < .82 else 0; tilt = {'a': key(t, (0, 0), (.3, -34), (.4, 46), (.8, 38), (.88, -30), (1, 0)), 'b': -26 + 8 * sin((t - .24) / .13 * 2 * pi), 'c': key(t, (0, 0), (.36, -32), (.46, -34), (.54, 18), (.7, 12), (1, 0)), 'd': key(t, (0, 0), (.28, -34), (.84, -30), (1, 0)), 'fall': 70 * ease(t)}.get(mv, -4 + 3 * sin(ph + 1)); C = np.array([X - 4, Y - 78 + beat * 5]); R = turn(C, tilt); P = lambda x, y: R(C[0] + x, C[1] - y)
    def quill(b_, q, w, ram, bars=True): # one feather: vane, shaft, bars, a tip dipped in brown
        l = np.hypot(*q) or 1; d = q / l; v = np.array([-d[1], d[0]]) * w; c.tex = 'feather'; c.poly([b_ - v * .4, b_ + q * .3 - v, b_ + q * .74 - v, b_ + q * .95 - v * .5, b_ + q, b_ + q * .9 + v * .7, b_ + q * .6 + v, b_ + q * .2 + v * .8, b_ + v * .4], ram, curve=True, base=.58, axis=(b_, b_ + q))
        if bars: c.tex = None; c.poly([b_ + q * .8 - v * .86, b_ + q * .95 - v * .4, b_ + q, b_ + q * .9 + v * .6, b_ + q * .77 + v * .8], BR, curve=True, base=.56); [c.tube([b_ + q * u - v * .8, b_ + q * (u + .03), b_ + q * u + v * .8], [.8, .9, .8], BR, base=.6) for u in (.52, .66)]
    def wing(k, near):
        c.dim = 1 if near else .62; o = P(8, 14); a = 64 * beat + (8 if near else 16); g = math.radians
        if fold: tip = P(-112, 12 if near else 24); el = P(-34, 28 if near else 36)
        else: el = o + np.array([-20 * k, -44 * k * sin(g(a)) - 10]); tip = el + np.array([-56 * k, -70 * k * sin(g(a * 1.15)) + 4])
        at = lambda u: o + (el - o) * min(1, u * 2) if u < .5 else el + (tip - el) * (u - .5) * 2; sp = lambda u, z: np.array([-10 - 36 * u, (54 - 6 * u) * (.46 if fold else 1) + 18 * sin(g(-a)) * u]) * k * z
        c.tex = None; c.poly([at(u) for u in np.linspace(0, 1, 7)] + [at(u) + sp(u, .7) for u in np.linspace(1, 0, 7)], F_[1:5], curve=True, base=.4)
        for i in range(15): u = 1 - i / 14; quill(at(u), sp(u, 1.06 if i % 2 else 1.), 5.6 * k, F_)
        for i in range(12): u = 1 - i / 11; quill(at(u), sp(u, .62), 5 * k, F_ if i % 2 else F_[2:], False)
        for i in range(13): u = 1 - i / 12; quill(at(u), sp(u, .34), 4.2 * k, F_[3:], False)
        c.tex = 'fur'; c.tube(bend([o, el, tip], 7), np.linspace(10, 3.6, 15) * k, F_, base=.62); c.tex = 'iron'
        for u in (.3, .5, .72): p_ = at(u); d = at(min(1, u + .05)) - at(u - .05); d = d / (np.hypot(*d) or 1); n = np.array([-d[1], d[0]]); w = (10 - 6 * u) * k + 1; c.poly([p_ - n * w - d * 3, p_ + n * w - d * 3, p_ + n * w + d * 3, p_ - n * w + d * 3], G, base=.58, round_=2); c.tex = None; c.ball(p_, 2.2, 2.2, TQ, base=.66); c.tex = 'iron'
        c.dim = 1
    wing(.84, False)
    for i, a in enumerate((26, -14, 16, -4, 6)): b_ = P(-34, 2 + (a - 6) * .12); quill(b_, P(-94 - 8 * cos(i * 2), a - 8 + 4 * sin(ph + i)) - b_, 6.4, F_); e = P(-94 - 8 * cos(i * 2), a - 8 + 4 * sin(ph + i)); c.tex = None; c.ball(e, 3.4, 2.8, G, base=.6); c.ball(e, 1.4, 1.2, TQ, base=.7) # an eye at the end of each
    c.tex = 'fur'; bd = bend([P(-44, -2), P(-14, 0), P(16, 6), P(38, 17)], 7); c.tube(bd, np.interp(np.linspace(0, 1, 22), [0, .3, .65, 1], [10, 21, 23, 12]), F_, base=.52)
    for r_ in range(5): # breast, feather over feather
        for i in range(9): u = .1 + i * .1 + (r_ % 2) * .05; p_ = along(bd, min(1, u)) + (P(0, 15 - r_ * 8.6 + 3 * sin(u * 3)) - P(0, 0)); c.tex = None; c.poly([p_ + (4, -3), p_ + (3.6, 3), p_ + (-1, 5.4), p_ + (-5, 2), p_ + (-4, -3)], F_ if (i + r_) % 3 else F_[2:], curve=True, base=.6 - r_ * .055); c.tube([p_ + (3, 0), p_ + (-2, 1.6)], [.5, .4], F_[2:4])
    reach = key(t, (.3, 0), (.42, -.6), (.8, -.4), (.88, 1.5), (1, .3)) if mv == 'a' else 0
    for s in (0, 1):
        c.dim = 1 if s else .7; a = P(-8 + s * 14, -14); f = P(3 + s * 16 + reach * 14, -42 - reach * 4 + 2 * sin(ph + s)); m = (a + f) / 2 + (-4, 0); c.tex = 'fur'; c.tube([a, m], [10, 6], F_, base=.5); [quill(a + (z, 5), (m - a) * .9 + (z * .4, 5), 2.8, F_[2:], False) for z in (-6, -1, 5)]; c.tex = 'scale'; c.tube([m, f], [3.6, 3], G, base=.52); c.tex = 'iron'; c.tube([m + (-4, 2), m + (4, 3)], [2, 2], TQ); c.tex = None
        for z, w in ((-10, 0), (0, 1), (8, 1), (14, 1)): kn = f + (z * .6, 6); c.tube([f, kn], [2.7, 2.5], G, base=.56); c.ball(kn, 2.7, 2.4, G, base=.62); c.tube(bend([kn, kn + (z * .3 + 2, 6), kn + (z * .3 - 2, 12)], 4), np.linspace(2.4, .3, 9), K, base=.62)
        c.dim = 1
    hd = P(58, 33); nk = bend([P(28, 14), P(46, 23), hd], 7); c.tex = 'fur'; c.tube(nk, np.linspace(17, 11, 15), F_, base=.56); [quill(along(nk, .1 + i * .11) + (P(0, 11 - i * .5) - P(0, 0)) * (1 if z else -1), (P(-15, 7 if z else -9) - P(0, 0)), 3.4, F_[2:], False) for z in (1, 0) for i in range(6)]
    c.tex = 'iron'; cl = along(nk, .3); d = along(nk, .36) - along(nk, .24); d = d / np.hypot(*d); n = np.array([-d[1], d[0]]); c.poly([cl - n * 17 - d * 4, cl + n * 17 - d * 4, cl + n * 16 + d * 4, cl - n * 16 + d * 4], G, base=.58, round_=3); c.tex = None; [c.ball(cl + n * z, 2.6 if z else 3.6, 2.6 if z else 3.6, TQ, base=.66) for z in (-11, -5.6, 0, 5.6, 11)]; [c.poly([cl + n * z + d * -4, cl + n * (z + 3) - d * 4, cl + n * (z + 1.5) - d * 13], G, base=.6) for z in (-15, -9, -3, 3, 9)]
    qh = turn(hd, tilt * .6); z = lambda u, v: qh(hd[0] + u, hd[1] - v); op = 9 if mv == 'd' and .24 < t < .88 else 6 if mv in ('b', 'fall') or mv == 'c' and .3 < t < .6 else 1.4; [quill(z(-6, 7 + i), z(-30 - i * 5, 6 + i * 9 + 2 * sin(ph + i)) - z(-6, 7 + i), 3.2, F_ if i % 2 else G, i % 2 == 0) for i in range(6)]
    c.tex = 'fur'; c.ball(hd, 13.4, 12, F_, base=.58); c.tex = 'bone'; c.poly([z(7, -3 - op * .5), z(20, -5 - op), z(24, -7 - op), z(18, -9.4 - op), z(6, -8)], G[:6], base=.46); c.poly([z(6, 8), z(15, 9), z(26, 5), z(34, -2), z(34.6, -11), z(30, -8), z(26, -4), z(16, -3), z(6, -4)], G, curve=False, base=.6, round_=4); c.tex = None; c.tube([z(9, -2.6), z(18, -2.4), z(26, -4)], [.7, .7, .5], G[:2]); c.ball(z(16, 4), 1.5, 1, G[:1].repeat(2, 0)); c.tex = 'iron'; c.poly([z(-10, 7), z(-2, 12), z(9, 11), z(12, 7), z(4, 7), z(-6, 3)], G, base=.62, round_=2); c.tex = None; c.ball(z(2, 9.4), 2.4, 2, TQ, base=.7); c.poly([z(-5, 4), z(8, 5), z(10, 1), z(2, -1), z(-5, 1)], K, curve=True, base=.4); c.ball(z(4, 2.6), 2.5, 1.5, gl, True); c.tube([z(-3, 6), z(5, 6), z(11, 3.6)], [1.4, 1.8, 1], F_, base=.7)
    wing(1.12, True)


MOVES = dict(idle=8, run=10, a=20, b=20, c=20, d=14, stunned=4, fall=9); FAST = dict(antler=dict(a=(.3, .36), b=(.49, .57), c=(.38, .48)), lure=dict(a=(.35, .47), c=(.55, .63)), kiln=dict(a=(.5, .58)), roc=dict(a=(.31, .42), c=(.47, .55)))
def still(fn, mv, t, i, n): c = Canvas(W, H); fn(c, mv, t, 2 * pi * i / n if mv in ('idle', 'run', 'stunned') else 2 * pi * t * 1.5); c.finish(); out = c.image(), c.glow_image(); c.c = c.a = c.id = c.glow = c.C = c.A = c.G = None; return out
def film(name, fn):
    A, B, info = [], [], {}
    for mv, n in MOVES.items():
        info[mv] = [len(A), n]
        for i in range(n): t = i / (n - 1); a, b = still(fn, mv, t, i, n); w = FAST[name].get(mv); go = w and w[0] <= t <= w[1] + .5 / (n - 1); P_ = [still(fn, mv, t - k / (n - 1), i, n) for k in (1.1, .8, .5, .25)] if go else []; A.append(smear(a, [q[0] for q in P_]) if go else a); B.append(smear(b, [q[1] for q in P_]) if go else b)
    a, fa = pack(A, X, Y); b, fb = pack(B, X, Y); a.quantize(200, method=2).save(f'{OUT}/{name}.png', optimize=True); b.save(f'{OUT}/{name}_glow.png', optimize=True); return name, dict(moves=info, art=1, lit=fa, shine=fb)
ALL = dict(antler=antler, lure=lure, kiln=kiln, roc=roc)
def one(n): return film(n, ALL[n])
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    path = f'{OUT}/sprites.json'; got = {}
    with ProcessPoolExecutor(4) as ex:
        for n, r in ex.map(one, sys.argv[1:] or ALL): got[n] = r
    info = {**json.load(open(path)), **got} # read again only now: somebody else may have been painting too
    json.dump(info, open(path, 'w'), separators=(',', ':')); print({n: os.path.getsize(f'{OUT}/{n}.png') // 1024 for n in ALL if os.path.exists(f'{OUT}/{n}.png')}, 'KB')
