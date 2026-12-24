"""
Paints every character as pixel-art sheets: assets/sprites/<who>.png (+ _glow.png for the parts
that shine) and sprites.json (where each move's frames are). A small 3D skeleton takes the poses
in clips.py and is filmed from the side, turned a little toward us; each body part is then painted
as a lit pixel shape. Usage: python tools/build_sprites.py [who ...]
"""
import json, math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import clips
from pixels import Canvas, auto, ramp, rgb

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sprites')
PARENT = dict(torso='hips', head='torso', armR='torso', armL='torso', foreR='armR', foreL='armL', legR='hips', legL='hips', shinR='legR', shinL='legL')


def rot(e):
    x, y, z = (math.radians(a) for a in e); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])


class Body:
    """Joints of one pose, on screen. J[name] = (x, y); D[name] = how near us; face right."""
    def __init__(self, spec, pose, ox, oy):
        s = spec; k = s['px']; R = {}; P = {}
        off = dict(torso=(0, .1, 0), head=(0, s['torso'] + s.get('neck', 0), .01), armR=(-s['sh'], s['torso'] - .07, 0), armL=(s['sh'], s['torso'] - .07, 0), foreR=(0, -s['upper'], 0), foreL=(0, -s['upper'], 0),
                   legR=(-s['hip'], -.03, 0), legL=(s['hip'], -.03, 0), shinR=(0, -s['thigh'], 0), shinL=(0, -s['thigh'], 0))
        root = np.array(pose.get('root', (0, 0, 0)), float) * s.get('lift', 1)
        R['hips'] = rot(pose.get('hips', (0, 0, 0))); P['hips'] = np.array([0, s['thigh'] + s['shin'] + s['foot'], 0]) + root
        for n, par in PARENT.items(): R[n] = R[par] @ rot(pose.get(n, (0, 0, 0))); P[n] = P[par] + R[par] @ np.array(off[n])
        for a, b, L in (('handR', 'foreR', s['fore']), ('handL', 'foreL', s['fore']), ('footR', 'shinR', s['shin']), ('footL', 'shinL', s['shin'])): P[a] = P[b] + R[b] @ np.array([0, -L, 0]); R[a] = R[b]
        P['crown'] = P['head'] + R['head'] @ np.array([0, s['head'] * 2, 0]); P['neck'] = P['head']
        V = math.radians(s.get('view', 24)); c, q = math.cos(V), math.sin(V); self.R = R; self.k = k; self.s = s; self.pose = pose
        # the camera stands on his right side, a little in front: +z goes right across the screen, -x comes toward us
        self.J = {n: np.array([ox + (v[2] * c - v[0] * q) * k, oy - v[1] * k]) for n, v in P.items()}; self.D = {n: -v[0] * c - v[2] * q * .3 for n, v in P.items()}
        f = R['head'] @ np.array([0, 0, 1.]); self.face = f[2] * c - f[0] * q if not pose.get('tumble') else 1; u = R['head'] @ np.array([0, 1., 0]); self.up = self.unit((u[2] * c - u[0] * q, -u[1]))
        self.fwd = np.array([-self.up[1], self.up[0]]) * (1 if self.face >= -.15 else -1); u = R['torso'] @ np.array([0, 1., 0]); self.tup = self.unit((u[2] * c - u[0] * q, -u[1])); self.tf = np.array([-self.tup[1], self.tup[0]])
    @staticmethod
    def unit(v): v = np.array(v, float); return v / (np.hypot(*v) or 1)
    def h(self, f, u): f *= self.s.get('hs', 1); u *= self.s.get('hs', 1); return self.J['head'] + self.fwd * f + self.up * u  # a point on the head: f toward the face, u up from the neck
    def t(self, f, u): return self.J['hips'] + self.tf * f + self.tup * u  # on the trunk: f to the front, u up from the hips


def strand(c, a, ang, n, step, r0, r1, ram, wave=0., ph=0., curl=0.):
    """A lock of hair, a sash end, a ribbon: a chain that thins to its tip. ang 0 = down, 90 = back."""
    p = np.array(a, float); r0 *= c.thin; r1 *= c.thin; step *= c.reach
    for i in range(n):
        t = i / n; g = math.radians(ang + curl * t + math.sin(ph + i * .9) * wave * (.3 + t)); q = p + np.array([-math.sin(g), math.cos(g)]) * step
        c.limb(p, q, r0 + (r1 - r0) * t, r0 + (r1 - r0) * (t + 1 / n), ram); p = q
    return p


def arm(c, b, s, skin, sleeve, cuff, r=(2.5, 2.2, 1.9), glove=None, bare=False):
    a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; r = [q * c.thin for q in r]
    c.limb(a, e, r[0], r[1], skin if bare else sleeve); c.limb(e, h, r[1], r[2], glove if glove is not None else skin); m = e + (h - e) * .72
    if cuff is not None: c.limb(m - (h - e) * .12, m, r[2] + .7, r[2] + .7, cuff)
    c.ball(h, r[2] + .2, r[2] + .2, skin)


def leg(c, b, s, cloth, boot, r=(3.3, 2.7, 2.1), band=None):
    a, k, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; r = [q * (c.thin if c.thin < 1 else 1) for q in r]; d = b.unit(f - k); fw = np.array([d[1], -d[0]]) if d[1] >= 0 else np.array([-d[1], d[0]])
    c.limb(a, k, r[0], r[1], cloth); c.limb(k, f, r[1], r[2], boot); toe = f + fw * r[1] * 1.5 + d * .8
    c.limb(f + d * .6, toe, r[2], r[2] * .72, boot)
    if band is not None: c.limb(k + d * 1.5 - fw * 1.6, k + d * 1.5 + fw * 1.6, .8, .8, band)


def trunk(c, b, top, wide=(6.4, 4.6), base=.55):
    H = b.t(0, 0); T = b.s['torso'] * b.k + 1.6; w, v = wide[0] * c.wide, wide[1] * c.wide
    c.poly([b.t(-w * .55, T), b.t(w * .5, T), b.t(w * .62, T * .72), b.t(v * .5, T * .28), b.t(v * .56, -1), b.t(-v * .6, -1), b.t(-v * .56, T * .28), b.t(-w * .66, T * .74)], top, base=base); return T


def head(c, b, skin, eye, r=5.0):
    C = b.h(0, r + .6); q = r * b.s.get('hs', 1); c.limb(b.J['neck'] - b.up * 1.5, b.h(0, 2), 1.2, 1.2, skin, base=.35); c.ball(C, q, q * 1.08, skin)
    if b.face > -.15:
        c.poly([b.h(-1, .8), b.h(r * .8, .6), b.h(r * 1.0, r * .8), b.h(-1, r * .9)], skin); c.dot(*b.h(r + .1, r * .95), skin[3])
        for u in (r * .95, r * 1.18): c.dot(*b.h(r * .52, u), eye)
        c.dot(*b.h(r * .52, r * 1.5), skin[1]); c.dot(*b.h(r * .66, r * .38), skin[1])
    return C


# ---------------------------------------------------------------- the heroes
G = ramp('#ffd27a', '#fff0b4', '#ffffff')
def ashka(c, b, w):
    """Fire: a bare-armed brawler. Wine coat open to the waist, iron vents on the forearms, a mane that burns at the ends."""
    skin, coat, dark, iron, gold = auto('#c98a5e'), auto('#a3302a'), auto('#3a2a34'), auto('#6b7284'), auto('#d99a3a'); hair = ramp('#4a1a1c', '#8a2a1e', '#d1481f', '#f28a2c', '#ffd25e')
    vent = lambda s: [c.limb(b.J['fore' + s] + (b.J['hand' + s] - b.J['fore' + s]) * t, b.J['fore' + s] + (b.J['hand' + s] - b.J['fore' + s]) * (t + .06), .9, .9, G, True) for t in (.3, .62)]
    strand(c, b.t(-3, 2), w['cloth'] * .8 + 6, 6, 2.1, 3.0, 1.6, coat, 9, w['ph']); arm(c, b, 'L', skin, coat, None, (2.6, 2.6, 2.0), iron, True); leg(c, b, 'L', dark, auto('#5a2026'))
    for i, (u, a, n) in enumerate(((8.4, 84, 6), (6.4, 66, 7), (4, 48, 7))): strand(c, b.h(-3, u), a + w['hair'], n, 1.9, 2.4, .6, hair, 16, w['ph'] + i)
    leg(c, b, 'R', dark, auto('#6e262b'), band=gold); T = trunk(c, b, coat); c.poly([b.t(1.2, T), b.t(3.2, T), b.t(2.8, 2), b.t(.4, 1)], skin)
    c.limb(b.t(-3, 1), b.t(3, 1), 1.3, 1.3, gold); c.ball(b.t(2.2, 1), 1.2, 1.2, G, True); strand(c, b.t(1.6, 0), w['cloth'] * .25 - w['front'], 5, 2.2, 2.2, 1.4, coat, 6, w['ph'] + 2)
    head(c, b, skin, rgb('#2a1420')); 
    for f, u, a, n in ((-2.4, 8.6, 128, 5), (-.4, 10, 152, 6), (1.8, 10, 170, 5), (3.6, 9, 196, 3)): strand(c, b.h(f, u), a - (0 if b.face > -.15 else 60), n, 1.7, 2.1, .5, hair, 12, w['ph'] * 1.4 + f)
    c.limb(b.h(-4.6, 7.4), b.h(4.7, 8.2), 1.0, 1.0, gold); c.limb(b.h(-2.6, 4.2), b.h(-2.4, 7), 1.5, 1.7, dark)
    arm(c, b, 'R', skin, coat, None, (2.8, 2.8, 2.2), iron, True); vent('R'); c.ball(b.J['armR'] - b.tup * -.6, 3.0, 2.3, gold)


def maren(c, b, w):
    """Water: a tide-dancer. Long open coat, pearl at the brow, a braid that swings like a rope of water."""
    skin, coat, dark, foam, aqua = auto('#8d5a3c'), auto('#2f6796'), auto('#23345c'), auto('#c9dcdc'), auto('#4aa6b8'); hair = ramp('#141830', '#1f2b52', '#2f4a80', '#4f7cb4'); glow = ramp('#8df0ff', '#c8fbff', '#ffffff')
    strand(c, b.t(-2.6, 3), w['cloth'] + 6, 8, 2.2, 3.4, 2.0, coat, 10, w['ph']); arm(c, b, 'L', skin, coat, aqua); leg(c, b, 'L', dark, auto('#9db4b8'))
    e = strand(c, b.h(-3.6, 5.4), 34 + w['hair'] * .9, 9, 2.0, 2.2, 1.2, hair, 13, w['ph'], -12); c.ball(e, 1.6, 1.6, glow, True)
    leg(c, b, 'R', dark, foam, band=aqua); T = trunk(c, b, coat, (6.0, 4.2)); c.poly([b.t(.6, T), b.t(3, T), b.t(-1.6, 2), b.t(-3, 2)], dark); c.limb(b.t(-2.6, T - .4), b.t(2.8, T - .4), 1.3, 1.3, foam)
    c.limb(b.t(-2.6, 1), b.t(2.8, 1), 1.3, 1.3, aqua); strand(c, b.t(1.4, 0), w['cloth'] * .3 - w['front'], 6, 2.0, 1.6, .9, aqua, 9, w['ph'] + 2); strand(c, b.t(-2.2, 2), w['cloth'] * .7, 7, 2.1, 2.8, 1.7, coat, 9, w['ph'] + 1)
    head(c, b, skin, rgb('#0e1024')); c.ball(b.h(-1.4, 7.4), 5.0, 4.0, hair); c.limb(b.h(-3.4, 3.6), b.h(-3, 7), 2.0, 2.4, hair); c.limb(b.h(1.6, 8.8), b.h(3.8, 7.2), 1.2, .8, hair)
    c.limb(b.h(-4.4, 7.6), b.h(4.6, 7.5), .7, .7, foam); c.ball(b.h(4.2, 7.6), 1.2, 1.3, glow, True); strand(c, b.h(-2, 9.6), 118 + w['hair'] * .2, 3, 1.8, 1.1, .5, aqua)
    arm(c, b, 'R', skin, coat, aqua); c.ball(b.J['armR'], 2.8, 2.4, foam)


def linden(c, b, w):
    """Grass: a seed-keeper in a wide leaf hat and bark shoulders, with a staff that is still alive."""
    skin, coat, bark, straw, leaf = auto('#cfa27c'), auto('#4f5f34'), auto('#4e382a'), auto('#a88a4e'), ramp('#1c2a1e', '#34452a', '#566634', '#7f8a44', '#aeb268'); glow = ramp('#c9e88a', '#ecffb8', '#ffffff')
    strand(c, b.t(-2.6, 3), w['cloth'] * .8 + 4, 7, 2.2, 3.4, 2.4, coat, 7, w['ph']); arm(c, b, 'L', skin, coat, straw); leg(c, b, 'L', bark, auto('#6a5636'))
    strand(c, b.h(-3, 4.4), 14 + w['hair'] * .7, 6, 2.0, 2.4, 1.2, straw, 9, w['ph']); leg(c, b, 'R', bark, straw)
    T = trunk(c, b, coat, (6.8, 5.0)); c.limb(b.t(-3.4, T - 1), b.t(3, 2), .8, .8, straw); c.limb(b.t(-3, 1), b.t(3, 1), 1.3, 1.3, straw); c.ball(b.t(-2.4, .4), 1.9, 2.3, bark)
    strand(c, b.t(.8, 0), w['cloth'] * .3 - w['front'], 5, 2.2, 2.6, 1.8, coat, 6, w['ph'] + 1); head(c, b, skin, rgb('#241a18')); c.limb(b.h(-3, 3), b.h(-3, 6.4), 1.8, 2.0, straw)
    c.poly([b.h(-9.4, 6.4), b.h(9, 6.8), b.h(6, 9), b.h(-6, 9)], leaf, base=.5); c.poly([b.h(-5.6, 8.4), b.h(5.4, 8.6), b.h(2.4, 12.4), b.h(-2, 13.6), b.h(-4, 12)], leaf, base=.62); c.limb(b.h(-5, 8.8), b.h(5, 9), .8, .8, straw)
    strand(c, b.h(-1.4, 12.6), 140, 3, 1.6, .9, .6, bark); c.dot(*b.h(5.6, 9), rgb('#d98ea6')); c.dot(*b.h(4.8, 9.6), rgb('#f0c0cc'))
    h = b.J['handR']; f = b.pose.get('armR', (0, 0, 0))[0] + b.pose.get('foreR', (0, 0, 0))[0]; g = math.radians(w.get('staff', 8) + max(0, -f - 70) * .5); d = np.array([math.sin(g), -math.cos(g)])
    c.limb(h - d * 15, h + d * 19, 1.1, 1.0, bark); n = np.array([-d[1], d[0]])
    for q in (-1, 1): c.limb(h + d * 18, h + d * 23 + n * q * 3, .9, .7, bark); c.ball(h + d * 21 + n * q * 4.4, 2.0, 1.1, leaf, rot=g + q)
    c.ball(h + d * 22.4, 2.1, 2.5, glow, True); arm(c, b, 'R', skin, coat, straw); c.ball(b.J['armR'], 3.8, 2.8, bark); c.dot(*(b.J['armR'] + (-1, -2.4)), leaf[4]); c.dot(*(b.J['armR'] + (1, -2.6)), leaf[3])


# ---------------------------------------------------------------- what they become
def shard(c, a, ang, L, r, ram, glow=False):
    g = math.radians(ang); d = np.array([math.sin(g), -math.cos(g)]); n = np.array([-d[1], d[0]]); a = np.array(a, float)
    c.poly([a - n * r, a + d * L * .3 - n * r * 1.1, a + d * L, a + d * L * .25 + n * r * .2], ram, glow, base=.75); c.poly([a + n * r, a + d * L * .3 + n * r, a + d * L, a + d * L * .25 + n * r * .1], ram, glow, base=.4)


def giant(c, b, w, main, limb_, glow, back, crown, legs=True):
    """The frame the three giants share: tall and lean, wide at the shoulder, narrow at the waist, long hands."""
    k = b.k / 26
    back()
    def A(s):
        a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); n = u[::-1] * (1, -1); c.limb(a, e, 2.7 * k, 1.9 * k, main); c.limb(e, h, 2.1 * k, 2.3 * k, limb_); c.limb(e + (h - e) * .2, e + (h - e) * .7, .5 * k, .4 * k, glow, True)
        for q in (-1.3, -.1, 1.1): c.limb(h + n * q * k, h + n * q * k * 1.3 + u * 4.2 * k, .9 * k, .4 * k, limb_)
    A('L')
    if legs:
        for s in 'LR': leg(c, b, s, main, limb_, (3.1 * k, 2.2 * k, 1.7 * k)); q = b.J['shin' + s]; c.limb(q, q + (b.J['foot' + s] - q) * .6, .5 * k, .3 * k, glow, True)
    T = b.s['torso'] * b.k + 1.6 * k; c.poly([b.t(-5.4 * k, T), b.t(5 * k, T + .6 * k), b.t(5.6 * k, T * .72), b.t(2.6 * k, T * .3), b.t(3 * k, -1 * k), b.t(-3.2 * k, -1 * k), b.t(-2.8 * k, T * .3), b.t(-6 * k, T * .74)], main)
    for y in (.38, .5, .62): c.limb(b.t(.4 * k, T * y), b.t(3 * k, T * (y + .04)), .35 * k, .3 * k, limb_)  # ribs
    return T, A


def titan_cold(c, b, w):
    """Coldfire. Everything warm holds a little fire; she calls all of it home, and what is left is this."""
    k = b.k / 26; main, ice, glow = ramp('#142244', '#223f74', '#3464a4', '#5a97cc', '#a4d8f0'), ramp('#2f5f9c', '#5fa3d4', '#a0dcf4', '#d8f6ff', '#ffffff'), ramp('#c8f6ff', '#eaffff', '#ffffff')
    def back():
        for a, L, f in ((-74, 15, -4), (-50, 20, -3), (-26, 17, -1)): shard(c, b.t(f * k, b.s['torso'] * b.k * .9), a, L * k, 2 * k, ice)
    T, A = giant(c, b, w, main, ice, glow, back, None); c.poly([b.t(.6 * k, T * .86), b.t(3.6 * k, T * .74), b.t(1.8 * k, T * .44)], glow, True); C = b.h(0, 5 * k); c.ball(C, 3.7 * k, 4.6 * k, main)
    c.poly([b.h(0, 2 * k), b.h(6 * k, 2.4 * k), b.h(6 * k, 7 * k), b.h(0, 7 * k)], ice); c.limb(b.h(2.4 * k, 5.4 * k), b.h(5 * k, 5 * k), .9 * k, .7 * k, glow, True)
    for f, a, L in ((-4, -46, 11), (-2, -22, 14), (0.4, -4, 17), (3, 14, 12)): shard(c, b.h(f * k, 8.6 * k), a + math.sin(w['ph'] + f) * 5, L * k, 2 * k, ice if f != .4 else glow, f == .4)
    A('R'); shard(c, b.J['armR'] + (0, -1 * k), -28, 9 * k, 2.4 * k, ice); shard(c, b.J['armR'] + (0, 0), -62, 7 * k, 1.8 * k, ice)


def titan_storm(c, b, w):
    """Storm. The cloud is water that learned to fly; she remembered how."""
    k = b.k / 26; main, lit, glow = ramp('#161630', '#272a52', '#404680', '#626cae', '#9aa2d8'), ramp('#23244a', '#3c4176', '#5e68a6', '#8d98d0', '#c8d0f4'), ramp('#d8c4ff', '#f2e8ff', '#ffffff')
    puff = lambda P, r, n, s: [c.ball(P + np.array([math.cos(i * 2.4 + s) * r, math.sin(i * 1.7 + s) * r * .5 + math.sin(w['ph'] + i) * .8 * k]), (2.5 + (i % 3) * .5) * k, (2 + (i % 2) * .5) * k, lit if i % 2 else main) for i in range(n)]
    def back():
        for i in range(8): t = i / 7; c.ball(b.t(-t * 5 * k + math.sin(w['ph'] + t * 5) * 3 * k * t, -1 * k - t * 26 * k), (5.4 - t * 4.4) * k, (3.6 - t * 2.4) * k, main if i % 2 else lit)
        puff(b.t(-3.4 * k, b.s['torso'] * b.k), 4.4 * k, 6, 1)
    T, A = giant(c, b, w, main, lit, glow, back, None, False); puff(b.t(-1 * k, T + .6 * k), 4.6 * k, 5, 3)
    for p in (((1.6, .92), (.4, .66), (2.8, .6), (1, .3)), ((-1.8, .5), (-.6, .34), (-2, .2))): [c.limb(b.t(p[i][0] * k, p[i][1] * T), b.t(p[i + 1][0] * k, p[i + 1][1] * T), .9 * k, .7 * k, glow, True) for i in range(len(p) - 1)]
    c.ball(b.h(0, 5 * k), 3.6 * k, 4.6 * k, main); puff(b.h(-1.6 * k, 9 * k), 2.4 * k, 4, 5); c.limb(b.h(2 * k, 5.6 * k), b.h(5.2 * k, 5 * k), 1.0 * k, .7 * k, glow, True)
    for a in (-52, 34): q = b.h(-1 * k, 10 * k); g = math.radians(a); d = np.array([math.sin(g), -math.cos(g)]); m = q + d * 6 * k + (2 * k, 0); c.limb(q, m, 1.1 * k, .8 * k, glow, True); c.limb(m, q + d * 13 * k, .8 * k, .5 * k, glow, True)
    A('R')


def titan_diamond(c, b, w):
    """Diamond. Coal is a forest that waited; pressed long enough it still answers to him."""
    k = b.k / 26; coal, gem, glow = ramp('#0e0c14', '#1b1922', '#2b2934', '#464452', '#6c6a7c'), ramp('#5c86a8', '#92bcd2', '#c8e6f0', '#eefaff', '#ffffff'), ramp('#e6fbff', '#ffffff', '#ffffff')
    def back():
        for a, L, f in ((-82, 13, -4), (-58, 20, -4), (-34, 24, -2), (-14, 16, 0)): shard(c, b.t(f * k, b.s['torso'] * b.k * .88), a, L * k, 2.3 * k, gem)
    T, A = giant(c, b, w, coal, gem, glow, back, None); c.poly([b.t(.6 * k, T * .78), b.t(2.4 * k, T * .9), b.t(4 * k, T * .7), b.t(2 * k, T * .48)], glow, True); c.limb(b.t(-2.4 * k, T * .3), b.t(-.6 * k, T * .55), .5 * k, .5 * k, gem)
    c.poly([b.h(-3.6 * k, 1 * k), b.h(2.6 * k, -.4 * k), b.h(4.8 * k, 5 * k), b.h(3 * k, 10 * k), b.h(-3 * k, 10 * k), b.h(-4.6 * k, 6 * k)], coal); c.limb(b.h(1 * k, 5.6 * k), b.h(4.2 * k, 5.2 * k), .6 * k, .5 * k, glow, True)
    for f, a, L in ((-3.4, -30, 9), (-.6, -8, 13), (2.4, 12, 9)): shard(c, b.h(f * k, 9 * k), a, L * k, 2.2 * k, gem)
    A('R'); shard(c, b.J['armR'] + (-.6 * k, 0), -40, 10 * k, 2.3 * k, gem); shard(c, b.J['armR'] + (.8 * k, -.6 * k), -8, 7 * k, 1.8 * k, gem)


# ---------------------------------------------------------------- foes, one of each per element
EL = dict(fire=(ramp('#2c1016', '#5a1c1a', '#96301c', '#cf5a24', '#f49a3c'), ramp('#ffcf5a', '#fff0a8', '#ffffff')), water=(ramp('#0e1a34', '#173458', '#25597e', '#3f8ba6', '#86ccd0'), ramp('#7ff0f0', '#c8ffff', '#ffffff')), grass=(ramp('#161c16', '#29331f', '#465029', '#6c7436', '#a0a256'), ramp('#d8f088', '#f4ffc4', '#ffffff')))
def imp(c, b, w, el):
    m, g = EL[el]; bone = auto('#c8bca0'); arm_ = lambda s: (c.limb(b.J['arm' + s], b.J['fore' + s], 2, 1.8, m), c.limb(b.J['fore' + s], b.J['hand' + s], 2.2, 2.6, m), [c.limb(b.J['hand' + s], b.J['hand' + s] + b.unit(b.J['hand' + s] - b.J['fore' + s]) * 3.4 + (q, 0), .8, .4, bone) for q in (-1.6, .4, 2)])
    arm_('L'); leg(c, b, 'L', m, m, (2.4, 2, 1.7)); strand(c, b.t(-3, 1), 74 + w['cloth'] * .3, 7, 1.9, 1.8, .5, m, 26, w['ph'] * 1.3, 60); leg(c, b, 'R', m, m, (2.6, 2.2, 1.8)); T = trunk(c, b, m, (7, 5))
    for i in range(3): shard(c, b.t(-3.4, T * (.3 + i * .32)), -72 + i * 10, 5, 1.3, bone)
    C = b.h(1, 4.4); c.ball(C, 6.4, 5.2, m); c.poly([b.h(1, .6), b.h(8.6, 1.6), b.h(7.4, 4.6), b.h(1, 5)], m); c.limb(b.h(3, 2.2), b.h(8, 2.4), .7, .6, ramp('#1a0c14')); [c.dot(*b.h(f, 2.9), rgb('#f0e6cc')) for f in (4.4, 6.2, 7.8)]
    c.ball(b.h(3.6, 5.8), 1.5, 1.1, g, True); 
    for f, a in ((-1.6, -42), (1.4, -12)): strand(c, b.h(f, 8.4), 180 + a * -1, 4, 2.0, 1.6, .5, bone, 0, 0, -50)
    arm_('R')


def spitter(c, b, w, el):
    m, g = EL[el]; arm_ = lambda s: (c.limb(b.J['arm' + s], b.J['fore' + s], 1.4, 1.2, m), c.limb(b.J['fore' + s], b.J['hand' + s], 1.4, 1.0, m)); leg(c, b, 'L', m, m, (1.9, 1.6, 1.4)); arm_('L'); leg(c, b, 'R', m, m, (2, 1.7, 1.5))
    T = b.s['torso'] * b.k; sw = 1 + w.get('swell', 0); C = b.t(0, T * .7); 
    for i in range(6): strand(c, C + (-2, -5), 196 - i * 26 + math.sin(w['ph'] + i) * 6, 5, 2.2, 2.2, .5, m, 6, i, 24)
    c.ball(C, 9.4 * sw, 8.8 * sw, m); [c.ball(C + (x * sw, y * sw), r, r, g, True) for x, y, r in ((-4, -3, 1.2), (-5.6, 1.6, .9), (-1.6, 3.6, 1.1))]
    c.ball(C + (8 * sw, .4), 3.4, 4.0, m, base=.35); c.ball(C + (9.4 * sw, .4), 1.9, 2.5, g, True); c.ball(C + (3.6, -4.4), 1.7, 1.7, ramp('#f0f0dc')); c.dot(C[0] + 4.4, C[1] - 4.4, rgb('#1a1020')); c.dot(C[0] + 4.4, C[1] - 5.4, rgb('#1a1020')); arm_('R')


def brute(c, b, w, el):
    m, g = EL[el]; st = ramp('#17161f', '#2b2a35', '#454552', '#686872', '#97968f'); moss = m
    def A(s):
        a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; c.limb(a, e, 3.2, 2.6, st); c.limb(e, h, 3.2, 4.8, st); c.ball(h, 5.2, 4.8, st); q = e + (h - e) * .3; n = b.unit(h - e)[::-1] * (1, -1); c.limb(q - n * 3.4, q + n * 3.4, 1.2, 1.2, moss)
    A('L'); leg(c, b, 'L', st, st, (3.2, 3, 2.8)); leg(c, b, 'R', st, st, (3.4, 3.2, 2.9)); T = b.s['torso'] * b.k + 3; c.poly([b.t(-9, T - 2), b.t(-3, T + 3), b.t(6, T + 1), b.t(7.4, T * .62), b.t(3.6, 0), b.t(-3.8, 0), b.t(-9.4, T * .6)], st)
    for x0, y0, x1, y1 in ((-7, .8, -2, .55), (-2, .55, -4, .3), (5, .5, 2, .2)): c.limb(b.t(x0, T * y0), b.t(x1, T * y1), .5, .5, st[:2])
    c.poly([b.t(1, T * .72), b.t(5, T * .8), b.t(7, T * .58), b.t(3.4, T * .42)], g, True)
    for i in range(7): c.ball(b.t(-10 + i * 2.6, T + 1 + math.sin(i * 2) * 1.4 + (2 if 1 < i < 5 else 0)), 2.8, 2.0, moss)
    c.ball(b.h(2, 2), 5.2, 5.0, st); c.limb(b.h(3.4, 3), b.h(6.4, 2.6), .9, .8, g, True); c.limb(b.h(-2, 6), b.h(6.6, 5.6), 1.6, 1.3, st); shard(c, b.J['armL'] + (0, -4), -14, 10, 2.8, moss); A('R'); shard(c, b.J['armR'] + (-2, -4), -30, 12, 3.2, moss)


def warden(c, b, w, el):
    """The boss: it kept the elements in balance, until it began to wear them."""
    m, g = EL[el]; k = b.k / 26; st, gold = ramp('#1a1722', '#322c3c', '#544c5c', '#81777e', '#b8ab9c'), auto('#b98a3c'); T = b.s['torso'] * b.k + 4 * k; cl = b.t(-3 * k, T)
    for i, a in enumerate((-96, -72, -48, -24, 0, 24)):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q)]); c.limb(cl + d * 6 * k, cl + d * (23 + (i % 2) * 6) * k, 1.1 * k, .4 * k, m); c.ball(cl + d * (18 + (i % 2) * 4) * k, 1.2 * k, 1.2 * k, g, True)
    def A(s):
        a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; c.limb(a, e, 2.6 * k, 2 * k, st); c.limb(e, h, 2.3 * k, 2.8 * k, st); u = b.unit(h - e); n = u[::-1] * (1, -1); [c.limb(h + n * q * k, h + n * q * k * 1.3 + u * 5 * k, 1.1 * k, .4 * k, st) for q in (-1.8, -.5, .8, 2)]
        for t in (.12, .72): p = e + (h - e) * t; c.limb(p - n * 2.7 * k, p + n * 2.7 * k, .8 * k, .8 * k, gold)
        c.limb(e + (h - e) * .3, e + (h - e) * .58, .7 * k, .7 * k, g, True); c.ball(a - (0, .8 * k), 4.3 * k, 3 * k, m); c.limb(a + (-3.8 * k, 1.6 * k), a + (3.8 * k, 1.6 * k), .7 * k, .7 * k, gold); shard(c, a - (0, 1.6 * k), -30 if s == 'R' else -10, 8 * k, 1.6 * k, gold)
    A('L'); fl = lambda x: w['cloth'] * .32 * k + math.sin(w['ph'] + x) * 1.6 * k; q = b.J['hips'] + (0, (b.s['thigh'] + b.s['shin']) * b.k * .94); c.poly([b.t(1 * k, T), b.t(-5.4 * k, T), (q[0] - 13 * k - fl(0), q[1] - 2 * k), (q[0] - 10 * k - fl(1), q[1] + 1 * k), (q[0] - 7 * k - fl(2), q[1] - 2 * k), (q[0] - 3 * k - fl(3), q[1] + 1 * k), b.t(1 * k, 0)], m, tilt=(.3, -.35)); [c.limb(b.t((-4 + i * 1.6) * k, T * .8), (q[0] - (10 - i * 3) * k - fl(i), q[1] - 4 * k), .5 * k, .8 * k, m[:2]) for i in range(3)]; leg(c, b, 'L', st, st, (2.8 * k, 2.2 * k, 1.9 * k), gold); leg(c, b, 'R', st, st, (3 * k, 2.4 * k, 2 * k), gold)
    c.poly([b.t(-5.6 * k, T), b.t(5 * k, T), b.t(5.4 * k, T * .7), b.t(2.8 * k, T * .24), b.t(3.2 * k, 0), b.t(-3.4 * k, 0), b.t(-3 * k, T * .26), b.t(-6.2 * k, T * .72)], st); c.limb(b.t(-3.2 * k, 1 * k), b.t(3.2 * k, 1 * k), 1.1 * k, 1.1 * k, gold); [strand(c, b.t(x * k, 0), -w['front'] * .6 + a, 7, 3 * k, 2 * k, 1.1 * k, m, 5, w['ph'] + x) for x, a in ((1.8, -6), (-1.4, 8))]
    c.ball(b.t(1.6 * k, T * .66), 2.9 * k, 2.9 * k, gold); c.ball(b.t(1.8 * k, T * .66), 1.9 * k, 1.9 * k, g, True); C = b.h(0, 4 * k); c.ball(C, 3.6 * k, 4.6 * k, st)
    c.poly([b.h(.8 * k, -.8 * k), b.h(3 * k, -.8 * k), b.h(4.8 * k, 4 * k), b.h(4.2 * k, 9 * k), b.h(.4 * k, 9 * k)], gold); c.limb(b.h(2 * k, 5.4 * k), b.h(4 * k, 5 * k), .7 * k, .6 * k, g, True)
    for f, a in ((-3.4, -34), (-1.2, -14), (1.2, 4), (3.6, 22)): shard(c, b.h(f * k, 8.4 * k), a, 8 * k, 1.5 * k, g, True)
    A('R')


# ---------------------------------------------------------------- filming
H = dict(px=27, torso=.46, sh=.15, upper=.29, fore=.3, hip=.07, thigh=.45, shin=.46, foot=.05, head=.16, hs=.74, thin=(.66, .72, .92), line=0)  # small head, long legs, narrow waist, no outline
T_ = dict(px=52, torso=.5, sh=.23, upper=.38, fore=.4, hip=.09, thigh=.45, shin=.45, foot=.06, head=.17, view=34, grain=.26, neck=.06, hs=.82, line=0)
GEAR = dict(attack=22, cast=18)
HERO_MOVES = lambda own: {'idle': 12, 'run': 16, 'sprint': 12, 'air': 11, 'roll': 12, 'skid': 6, 'land': 6, 'dash': 6, 'hurt': 5, 'fall': 10, 'victory': 12, 'transform': 18, **own}
CAST = dict(
    ashka=(ashka, H, 'ashka', (112, 96), HERO_MOVES(dict(punch1=11, punch2=11, kick=15, blast=15, comet=13))), maren=(maren, H, 'maren', (112, 96), HERO_MOVES(dict(whip1=12, whip2=12, spin=16, raise_=16))),
    linden=(linden, H, 'linden', (112, 96), HERO_MOVES(dict(cast1=11, plant=16))),
    titan_cold=(titan_cold, T_, 'titan', (220, 170), dict(idle=10, run=14, swipeR=13, swipeL=13, smash=16, roar=12)), titan_storm=(titan_storm, T_, 'titan', (220, 170), dict(idle=10, run=14, swipeR=13, swipeL=13, smash=16, roar=12)),
    titan_diamond=(titan_diamond, T_, 'titan', (220, 170), dict(idle=10, run=14, swipeR=13, swipeL=13, smash=16, roar=12)))
IMP = dict(px=22, torso=.38, sh=.17, upper=.26, fore=.3, hip=.1, thigh=.24, shin=.24, foot=.07, head=.2); SPIT = dict(px=22, torso=.5, sh=.3, upper=.2, fore=.22, hip=.16, thigh=.22, shin=.24, foot=.06, head=.1)
BRUTE = dict(px=30, torso=.6, sh=.3, upper=.44, fore=.46, hip=.13, thigh=.38, shin=.38, foot=.12, head=.3, view=38, grain=.4, neck=.12); WARD = dict(px=62, torso=.5, sh=.24, upper=.4, fore=.42, hip=.09, thigh=.44, shin=.44, foot=.06, head=.18, view=34, grain=.26, neck=.06, hs=.84, line=0)
for e in EL:
    f = lambda fn, e=e: (lambda c, b, w: fn(c, b, w, e))
    CAST['imp_' + e] = (f(imp), IMP, 'imp', (84, 64), dict(idle=8, run=12, windup=9, claw=9, hurt=3, stunned=6, fall=6)); CAST['spitter_' + e] = (f(spitter), SPIT, 'imp', (84, 68), dict(idle=8, run=12, spit=14, hurt=3, stunned=6, fall=6))
    CAST['brute_' + e] = (f(brute), BRUTE, 'titan', (150, 120), dict(idle=8, run=12, smash=18, hurt=3, stunned=6, fall=7)); CAST['warden_' + e] = (f(warden), WARD, 'titan', (260, 210), dict(idle=8, run=10, smash=14, swipeR=11, swipeL=11, roar=11, stunned=6, fall=9))


def lerp(a, b, k): return tuple(p + (q - p) * k for p, q in zip(a, b))
def base(stance, n, i, kind, floaty):
    st = {**clips.STANCE['idle'], **clips.STANCE[stance]}
    for q, f in (('torso', .5), ('hips', .5)):
        if q in st: st[q] = (st[q][0], st[q][1] * f, st[q][2])
    if stance == 'titan': st.update(legR=(-26, 0, -4), shinR=(26, 0, 0), legL=(20, 0, 4), shinL=(14, 0, 0), armR=(-24, 0, -16), armL=(-46, 0, 20), foreR=(-34, 0, 0), foreL=(-50, 0, 0))
    if stance == 'imp': st.update(legL=(18, 0, 6))
    ph = 2 * math.pi * i / n; s, c = math.sin(ph), math.cos(ph)
    if kind == 'run':
        q = lambda v: max(0, v) ** 1.3; p = dict(legR=(-8 - 54 * s, 0, 0), legL=(-8 + 54 * s, 0, 0), shinR=(12 + 84 * q(math.cos(ph + .35)), 0, 0), shinL=(12 + 84 * q(-math.cos(ph + .35)), 0, 0), armR=(58 * s, 0, -8), armL=(-58 * s, 0, 8), foreR=(-70 + 18 * s, 0, 0), foreL=(-70 - 18 * s, 0, 0), torso=(21, 14 * s, 0), head=(-14, -7 * s, 0), root=(0, abs(math.cos(ph + .3)) * .12 - .07, 0))
        if stance == 'titan': p = {a: tuple(x * .72 for x in v) if a != 'root' else v for a, v in p.items()}
        if stance == 'linden': p['armR'] = (-30 + 14 * s, 0, -10); p['foreR'] = (-50, 0, 0)
    else:
        p = dict(st); p['torso'] = lerp(p.get('torso', (0, 0, 0)), (p.get('torso', (0, 0, 0))[0] + 3 * s, p.get('torso', (0, 0, 0))[1], 0), 1); p['armR'] = tuple(np.add(p['armR'], (3 * c, 0, 0))); p['armL'] = tuple(np.add(p['armL'], (3 * c, 0, 0))); p['root'] = tuple(np.add(p.get('root', (0, 0, 0)), (0, s * .014, 0)))
    if floaty: p['root'] = (0, .22 + .07 * s, 0)
    return p, ph


def sprint(who, n, i):
    """Flat out, each in their own way: Ashka is thrown forward by the fire in her palms, Maren rides a wave, Linden stands on a running root."""
    ph = 2 * math.pi * i / n; s, c = math.sin(ph), math.cos(ph); w = dict(ph=ph, cloth=84, hair=66, front=44)
    if who == 'ashka':
        q = lambda v: max(0, v) ** 1.2; return dict(torso=(52, 9 * s, 0), head=(-44, -5 * s, 0), legR=(-14 - 66 * s, 0, 0), legL=(-14 + 66 * s, 0, 0), shinR=(10 + 104 * q(math.cos(ph + .4)), 0, 0), shinL=(10 + 104 * q(-math.cos(ph + .4)), 0, 0),
            armR=(16 + 5 * s, 0, -16), armL=(20 - 5 * s, 0, 16), foreR=(-6, 0, 0), foreL=(-6, 0, 0), root=(0, abs(math.cos(ph + .3)) * .1 - .12, .1)), w
    if who == 'maren':
        return dict(hips=(0, -34, 0), torso=(16 + 4 * s, 10, 0), head=(-10, 20, 0), legR=(-46 - 4 * c, 0, -10), shinR=(62 + 6 * c, 0, 0), legL=(26 + 3 * c, 0, 16), shinL=(44 + 6 * c, 0, 0), armR=(-84 + 9 * s, 0, -20), foreR=(-14 + 8 * c, 0, 0), armL=(56 + 8 * c, 0, 34), foreL=(-16, 0, 0), root=(0, -.2 + .025 * s, 0)), {**w, 'cloth': 74, 'hair': 58}
    return dict(torso=(30 + 3 * s, 0, 0), head=(-26, 0, 0), legR=(-58 - 4 * c, 0, -6), shinR=(76 + 5 * c, 0, 0), legL=(18, 0, 8), shinL=(56 + 5 * c, 0, 0), armR=(-66 + 4 * s, 0, -8), foreR=(-24, 0, 0), armL=(54 + 10 * s, 0, 30), foreL=(-30, 0, 0), root=(0, -.22 + .02 * s, 0)), {**w, 'cloth': 70, 'hair': 54, 'staff': 64}


def pose(stance, move, i, n, floaty):
    """The pose, and how hair and cloth are blown, for frame i of n."""
    if move in ('idle', 'run'):
        p, ph = base(stance, n, i, move, floaty); r = move == 'run'; return p, dict(ph=ph, cloth=58 if r else 6, hair=36 if r else 0, front=26 if r else 0)
    st, _ = base(stance, 8, 0, 'idle', floaty)
    if move == 'sprint': return sprint(stance, n, i)
    K = clips.ALL[move.rstrip('_')]['keys']; t = i / max(1, n - 1); t0 = t; j = max([q for q in range(len(K)) if K[q][0] <= t + 1e-6]); a = K[j]; b = K[min(j + 1, len(K) - 1)]; e = 0 if b[0] <= a[0] else (t - a[0]) / (b[0] - a[0]); e = e if move in ('air', 'roll') else 1 - (1 - e) ** 2.4; p = dict(st)
    for q in set(a[1]) | set(b[1]): p[q] = lerp(a[1].get(q, b[1].get(q)), b[1].get(q, a[1].get(q)), e)
    if move != 'spin':
        for q, f in (('torso', .35), ('hips', .4)):
            if q in p: p[q] = (p[q][0], p[q][1] * f, p[q][2])
    if floaty: p['root'] = tuple(np.add(p.get('root', (0, 0, 0)), (0, .22, 0)))
    if move == 'air': return p, dict(ph=t * 5, cloth=16 + 100 * t, hair=-14 + 100 * t, front=36 - 26 * t)
    if move == 'roll': p['tumble'] = 1; return p, dict(ph=t * 9, cloth=70, hair=70, front=0)
    if move == 'skid': return p, dict(ph=t * 6, cloth=-40 + 50 * t, hair=-50 + 60 * t, front=50 - 40 * t)
    air = move in ('dash', 'kick', 'spin', 'comet'); v = math.sin(t * math.pi)
    return p, dict(ph=t * 6, cloth=(70 if air else 34 if move not in ('fall', 'stunned', 'windup') else 4) * (v * .7 + .3), hair=(60 if air else 22) * v, front=14 * v, swell=(.16 * min(1, t / .6) if t < .66 else -.1) if move == 'spit' else 0, staff=8)


def film(who):
    draw, size, stance, (w, h), moves = CAST[who]; n = sum(moves.values()); cols = max(1, 2048 // w); rows = -(-n // cols); A = Image.new('RGBA', (cols * w, rows * h)); B = A.copy(); info = {}; k = 0
    for mv, cnt in moves.items():
        info[mv.rstrip('_')] = [k, cnt]
        for i in range(cnt):
            p, wind = pose(stance, mv, i, cnt, who == 'titan_storm'); c = Canvas(w, h); c.grain = size.get('grain', 0); c.thin, c.wide, c.reach = size.get('thin', (1, 1, 1)); draw(c, Body(size, p, w * .44, h - 6), wind)
            if size.get('line', 1): c.outline(k=.3)
            at = ((k % cols) * w, (k // cols) * h); A.paste(c.image(), at); B.paste(c.glow_image(), at); k += 1
    A.save(f'{OUT}/{who}.png', optimize=True); B.save(f'{OUT}/{who}_glow.png', optimize=True); return dict(w=w, h=h, cols=cols, rows=rows, ox=round(w * .44), oy=h - 6, moves=info)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); want = sys.argv[1:] or list(CAST); path = f'{OUT}/sprites.json'; info = json.load(open(path)) if os.path.exists(path) else {}
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        for who, r in zip(want, ex.map(film, want)): info[who] = r
    json.dump(info, open(path, 'w'), separators=(',', ':')); print(len(want), 'sheets', sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT)) // 1024, 'KB')
