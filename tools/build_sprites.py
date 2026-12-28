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
from pixels import ART, Canvas, auto, ramp, rgb
from fine import Fine, more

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
        V = math.radians(s.get('view', 38)); c, q = math.cos(V), math.sin(V); self.R = R; self.k = k; self.s = s; self.pose = pose
        # the camera stands before him and to his right, a little above: +z goes right across the screen, -x comes toward us and down
        self.cam = np.array([-c, .16, q]); self.o = np.array([ox, oy]); self.P = P; self.c, self.q = c, q
        self.J = {n: self.at(v) for n, v in P.items()}; self.D = {n: v @ self.cam for n, v in P.items()}
        f = R['head'] @ np.array([0, 0, 1.]); self.face = f[2] * c + f[0] * q if not pose.get('tumble') else 1; u = R['head'] @ np.array([0, 1., 0]); self.up = self.unit((u[2] * c + u[0] * q, -u[1]))
        self.fwd = np.array([-self.up[1], self.up[0]]) * (1 if self.face >= -.15 else -1); u = R['torso'] @ np.array([0, 1., 0]); self.tup = self.unit((u[2] * c + u[0] * q, -u[1])); self.tf = np.array([-self.tup[1], self.tup[0]])
    def at(self, v): return self.o + np.array([v[2] * self.c + v[0] * self.q, -v[1] - (v[0] * self.c - v[2] * self.q) * .13]) * self.k
    def T(self, x, y, z): return self.at(self.P['hips'] + self.R['torso'] @ (np.array([x, y, z], float) / self.k))  # a point on the trunk, in pixels: x to his left, y up from the hips, z out of his chest
    def H(self, x, y, z): return self.at(self.P['head'] + self.R['head'] @ (np.array([x, y, z], float) * self.s.get('hs', 1) / self.k))  # and on the head: y up from the neck, z out of his face
    def sees(self, part, x, z, y=0.): return (self.R[part] @ self.unit((x, y, z))) @ self.cam  # above 0: that side of him is turned to us
    def wide(self, part, w, d): a = self.R[part] @ np.array([1., 0, 0]); b = self.R[part] @ np.array([0, 0, 1.]); f = lambda v: abs(v[2] * self.c + v[0] * self.q); return math.hypot(w * f(a), d * f(b))  # how broad something w by d looks from here
    def trunk(self, lv): return [self.T(0, y, z) for y, _, _, z in lv], [self.wide('torso', w, d) for _, w, d, _ in lv]
    def order(self, what): return sorted('LR', key=lambda s: self.D[what + s])  # the far one first
    def far(self, c, what): d = self.D[what] - self.D['hips']; c.dim = float(np.clip(.93 + d * 1.0, .66, 1)); c.fat = float(np.clip(1 + d * .55, .84, 1.16))  # paint it as far away as it is
    def near(self, c): c.dim = c.fat = 1.0
    @staticmethod
    def unit(v): v = np.array(v, float); return v / (np.linalg.norm(v) or 1)
    def h(self, f, u): f *= self.s.get('hs', 1); u *= self.s.get('hs', 1); return self.J['head'] + self.fwd * f + self.up * u  # a point on the head: f toward the face, u up from the neck
    def t(self, f, u): return self.J['hips'] + self.tf * f + self.tup * u  # on the trunk: f to the front, u up from the hips


def strand(c, a, ang, n, step, r0, r1, ram, wave=0., ph=0., curl=0., glow=False, base=.52):
    """A lock of hair, a sash end, a ribbon: a chain that thins to its tip. ang 0 = down, 90 = back."""
    p = np.array(a, float); r0 *= c.thin; r1 *= c.thin; step *= c.reach; P = [p]; R = [r0]
    for i in range(n): t = i / n; g = math.radians(ang + curl * t + math.sin(ph + i * .9) * wave * (.3 + t)); p = p + np.array([-math.sin(g), math.cos(g)]) * step; P.append(p); R.append(r0 + (r1 - r0) * (i + 1) / n)
    c.tube(P, R, ram, glow, base); return p


def leg(c, b, s, cloth, boot, r=(3.3, 2.7, 2.1), band=None):
    a, k, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; r = [q * (c.thin if c.thin < 1 else 1) for q in r]; d = b.unit(f - k); fw = np.array([d[1], -d[0]]) if d[1] >= 0 else np.array([-d[1], d[0]])
    c.tube([a, k], [r[0], r[1]], cloth); c.tube([k, k + (f - k) * .35, f], [r[1], r[1] * 1.05, r[2]], boot); toe = f + fw * r[1] * 1.5 + d * .8
    c.tube([f + d * .6, toe], [r[2], r[2] * .72], boot)
    if band is not None: c.limb(k + d * 1.5 - fw * 1.6, k + d * 1.5 + fw * 1.6, .8, .8, band)


def shoe(c, b, s, ram, r=2.0, long=4.2):
    """A foot, flat to its shin's way."""
    k, f = b.J['shin' + s], b.J['foot' + s]; d = b.unit(f - k); fw = np.array([d[1], -d[0]]) if d[1] >= 0 else np.array([-d[1], d[0]]); c.tube([f - d * .4 - fw * .8, f + fw * long * .5 + d * .5, f + fw * long + d * 1.0], [r, r, r * .6], ram)


def face(c, b, skin, r=5.0, beard=False):
    """A head that turns: skull, jaw, nose and ear each sit where they are on it, and go out of sight when they should."""
    q = r * b.s.get('hs', 1); c.tube([b.J['neck'] - b.up * 1.8, b.H(0, 2.6, 0)], [q * .38, q * .4], skin, base=.34); c.ball(b.H(0, r + 1.0, -.4), b.wide('head', q * .9, q * 1.0), q * 1.02, skin); f = b.sees('head', 0, 1)
    if f > -.35: c.ball(b.H(0, r * .52, r * .3), b.wide('head', q * .66, q * .72), q * .66, skin, base=.56)
    for x in (-1, 1):
        if b.sees('head', x, -.1) > .25: c.ball(b.H(x * r * .92, r * .9, -.3), q * .14, q * .22, skin, base=.62)
    if f > -.05: c.tube([b.H(-r * .56, r * 1.14, r * .8), b.H(0, r * 1.1, r * .98), b.H(r * .56, r * 1.14, r * .8)], [.45, .5, .45], np.array([skin[1]] * 2))  # no eyes: only the shade under the brow
    if f > -.2: c.tube([b.H(0, r * 1.05, r * .92), b.H(0, r * .72, r * 1.12)], [.4, .72], skin, base=.74)
    if f > .1 and not beard: c.tube([b.H(-r * .24, r * .26, r * .86), b.H(r * .24, r * .26, r * .86)], [.3, .3], np.array([skin[0]] * 2))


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
G = ramp('#ffb84a', '#ffe08a', '#fff6cc')
def ashka(c, b, w):
    """Fire: compact and broad, a pit fighter. Iron gauntlets as big as her head, loose trousers, a mane that is mostly flame."""
    skin, coat, dark, iron, gold = auto('#b97a50'), ramp('#4a1420', '#7c1f22', '#b03426', '#d9543a'), ramp('#1c1622', '#2c2230', '#44323e', '#5e4650'), ramp('#2a2c3a', '#454a5c', '#6c7488', '#a2acba', '#d8dde0'), ramp('#6a3a18', '#b0702a', '#e6a83e', '#ffdc7e'); hair = ramp('#7c1a16', '#b82c16', '#e4561c', '#f88c2a', '#ffc04a'); hot = ramp('#ff9a2e', '#ffc650', '#ffe894'); g_ = G; up = w.get('power', 0)
    if up: hair = ramp('#1a1c78', '#2c3cc8', '#3f6cff', '#7cb0ff', '#c0e0ff'); hot = ramp('#ff7a1e', '#ffb03c', '#ffe89a'); old_ = ramp('#8c1e14', '#d8401a', '#ff7c22', '#ffb648', '#ffe490'); pale = ramp('#8cc0ff', '#d0ecff', '#ffffff'); coat = ramp('#0a0a16', '#14162c', '#20264c', '#36407c'); dark = ramp('#08080f', '#10101e', '#1a1c32', '#2a3052'); iron = ramp('#1c2244', '#34407c', '#5c74b8', '#a0bce8', '#eef6ff'); g_ = ramp('#ff7a1e', '#ffb03c', '#fff0b8'); skin = ramp('#08080f', '#10101e', '#1a1c32', '#2a3052', '#4a5a90'); iron = ramp('#0c0c18', '#181a30', '#2c3258', '#4c5a94', '#8ca0dc')
    crack = lambda P, r=.55: c.tube(P, [r] * (len(P) - 1) + [r * .5], g_, True) if up else None # where it shows
    T = b.s['torso'] * b.k + 1.6
    def limb_leg(s):
        b.far(c, 'shin' + s); a, k, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; m = k + (f - k) * .52; c.tube([k, f], [2.0, 1.8], gold); shoe(c, b, s, dark, 2.0, 4.4); [strand(c, k + (f - k) * q, 120 + w['cloth'] * .1 + d_, 6, 2.0, r2, .3, r_, 26, w['ph'] * 1.5 + q * 5, 30, r_ is hot) for r_, r2 in ((hair, 2.6), (hot, 1.2)) for q, d_ in ((.55, 26), (1., -14))] if up else None; c.tube([a, a + (k - a) * .55, k, m], [3.6, 4.6, 4.5, 2.6], dark); c.tube([m - b.unit(f - k) * .3, m + b.unit(f - k) * .9], [2.5, 2.3], coat)
        if up: c.tube([m, f, f + (2.4, 1.0)], [2.9, 2.7, 1.4], hair, base=.62); c.tube([m + b.unit(f - k), f + (.4, .4)], [1.6, 1.5], hot, True); crack([a + (1, 1), a + (k - a) * .5 + (1.6, 0), a + (k - a) * .75 + (.2, 0), k + (.8, 0)])
        b.near(c)
    def gaunt(s):
        b.far(c, 'hand' + s); a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); L = np.hypot(*(h - e)); n = np.array([u[1], -u[0]]); v_ = u if L > 3 else np.array([1., 0])
        if w.get('arms') == 1 and s == 'R' and not up: slag(c, h, v_, w)
        if w.get('arms') == 2 and not up: cinder(c, h, v_, w, s == 'R')
        c.tube([a, a + (e - a) * .4, e], [2.7, 3.0, 2.3], skin)
        if L < 4.5 and up: c.ball(h, 5.2, 5.2, hair, base=.62); c.ball(h, 2.8, 2.8, hot, True); b.near(c); return
        if L < 4.5: c.ball(e + (h - e) * .3, 4.0, 4.0, iron); c.ball(h, 3.9, 3.8, iron, base=.64); c.tube([h - (2, .6), h + (2, .6)], [.7, .7], gold); b.near(c); return  # pointing at us: all fist
        if up: # from the elbow on there is no arm any more
            ph = w['ph'] * 1.4 + (s == 'R') * 2; back_ = math.degrees(math.atan2(u[0], -u[1])); [strand(c, e + (h - e) * q + n * k, back_ + d_, 6, 2.3, 2.6, .3, old_ if k > 0 else hair, 20, ph + k, d_ * .6) for q, k, d_ in ((.5, 1.6, 20), (.5, -1.6, -20), (.95, 0, 4))]
            c.tube([e - u * 1.6, e + u * 2, h - u * .5, h + u * 2.6], [2.0, 3.4, 4.7, 3.6], hair, base=.6); c.tube([e + u * 1.2, h - u * .6, h + u * 1.8], [.8, 2.3, 1.7], hot, True); crack([a + (e - a) * .1, a + (e - a) * .5 + n * 1.2, e]); b.near(c); return
        c.tube([e + u * .4, e + u * min(3.4, L * .5), h - u * .6], [2.6, 3.8, 3.4], iron); c.tube([e + u * .2 - n * 2.4, e + u * .2 + n * 2.4], [.9, .9], gold); c.tube([h, h + u * 1.8], [3.4, 3.0], iron); c.tube([e + (h - e) * .5 - n * 1.7, e + (h - e) * .5 + n * 1.7], [.6 + up * .5, .6 + up * .5], g_, True); c.tube([h + u * 2.8 - n * 1.9, h + u * 2.8 + n * 1.9], [.9, .9], gold); b.near(c)
    away = b.sees('torso', 0, 1) < -.1; fa, na = b.order('hand'); fl, nl = b.order('foot')
    def tail():
        strand(c, b.T(1.5, 3, -3.2), w['cloth'] * .9 + 14, 7, 2.3, 2.5, 1.2, coat, 13, w['ph'])
        if up: # a collar of fire that streams out behind her
            for q, (x, a, n, r) in enumerate(((2.4, 58, 12, 3.0), (-2.4, 76, 13, 3.4))): a += w['cloth'] * .42; strand(c, b.T(x, T * .98, -2.8), a, n, 2.4, r, .4, hair if q else old_, 22, w['ph'] + q * 1.9, 26); strand(c, b.T(x, T * .98, -2.8), a, n - 3, 2.3, r * .5, .3, hot, 22, w['ph'] + q * 1.9, 26, True)
    if not away: tail()
    gaunt(fa); limb_leg(fl)
    rise = lambda a: a + (168 - a) * .62 * up * (1 - min(1, max(0, w['hair']) / 160)); mane = lambda L, inner: [(strand(c, b.H(x, u, z), rise(a + (92 - a) * min(1, w['hair'] / 80) if w['hair'] > 0 else a + w['hair'] * .5), n + 4 * up, 2.2 + .5 * up, r * (1 + .3 * up), .4, old_ if up and abs(x) < 1 else hair, 15, w['ph'] + u + x), strand(c, b.H(x, u, z), rise(a + (92 - a) * min(1, w['hair'] / 80) if w['hair'] > 0 else a + w['hair'] * .5), n - 3 + 4 * up, 2.1 + .5 * up, r * (.42 + .24 * up), .4, (pale if abs(x) < 1 else hot) if up else hot, 15, w['ph'] + u + x, 0, True) if inner else None) for x, u, z, a, n, r in L]
    behind = [(2.4, 7.4, -3.0, 82, 7, 3.4), (-2.4, 7.8, -3.0, 92, 8, 3.9), (0, 4, -3.4, 62, 7, 3.6)]
    if not away: mane(behind, True)
    limb_leg(nl); lv = [(-1.4, 4.0, 3.3, 0), (T * .26, 3.6, 2.9, .2), (T * .58, 5.6, 3.7, .3), (T * .86, 6.6, 3.5, 0), (T + .8, 3.6, 2.6, -.2)]; c.loft(*b.trunk(lv), skin)
    if not away: # what a pit does to a body
        c.tube([b.T(-2.6, T * .6, 3.6), b.T(0, T * .57, 3.9), b.T(2.6, T * .6, 3.6)], [.35, .4, .35], np.array([skin[1]] * 2)); c.tube([b.T(0, T * .52, 3.8), b.T(0, T * .18, 3.1)], [.35, .3], np.array([skin[1]] * 2))
    for s_ in (1, -1): # her jacket: two halves, open down the front
        if b.sees('torso', s_, -.2) > -.55: c.poly([b.T(s_ * 1.8, T * .97, 3.0), b.T(s_ * 3.4, T * .6, 3.9), b.T(s_ * 2.8, T * .34, 3.3), b.T(s_ * 4.4, T * .32, 0), b.T(s_ * 1.4, T * .32, -3.1), b.T(0, T * .9, -3.4), b.T(s_ * 1.6, T + 1.4, -1.4), b.T(s_ * 5.6, T * .98, -.4), b.T(s_ * 6.2, T * .7, .6)] if s_ < 0 or not away else [b.T(s_ * 1.8, T * .97, 3.0), b.T(s_ * 3.2, T * .4, 3.4), b.T(s_ * 4.6, T * .34, 0), b.T(0, T * .32, -3.2), b.T(0, T, -3.0), b.T(s_ * 5.8, T * .96, -.4)], coat, curve=True, base=.6 if s_ < 0 else .5)
    c.tube([b.T(-2.6, T + .8, 1.6), b.T(-3.0, T + 1.6, -1.2), b.T(0, T + 2.0, -2.4), b.T(3.0, T + 1.4, -1.0)], [1.3, 1.6, 1.6, 1.2], coat, base=.68); c.loft([b.T(0, -.8, 0), b.T(0, 3.0, 0)], [b.wide('torso', 4.2, 3.6)] * 2, gold); c.loft([b.T(0, 3.0, 0), b.T(0, 4.0, 0)], [b.wide('torso', 4.0, 3.3)] * 2, coat)
    if away: tail()
    else: strand(c, b.T(-1.6, .4, 3.4), w['cloth'] * .3 - w['front'], 5, 2.1, 1.9, 1.2, coat, 8, w['ph'] + 2)
    face(c, b, skin); top = [(2.6, 9.4, 1.6, 118, 6, 2.8), (-2.2, 9.8, -1.6, 112, 8, 4.0), (-.4, 10.6, 1.8, 134, 7, 3.6)]; mane(sorted(top, key=lambda q: b.sees('head', q[0], q[2])), True); c.tube([b.H(math.sin(a) * 4.9, 7.8 + .4 * math.cos(a), math.cos(a) * 4.9 - .3) for a in np.linspace(-1.9, 1.9, 9) if b.sees('head', math.sin(a), math.cos(a)) > -.1] or [b.H(0, 8, 0)], [1.0] * max(1, len([a for a in np.linspace(-1.9, 1.9, 9) if b.sees('head', math.sin(a), math.cos(a)) > -.1])), gold) if len([a for a in np.linspace(-1.9, 1.9, 9) if b.sees('head', math.sin(a), math.cos(a)) > -.1]) > 1 else None
    if up and not away: [crack([b.T(x * T, T * y, 4.0) for x, y in P], .7) for P in (((-.02, 1.0), (.05, .84), (-.03, .7), (.04, .5), (-.02, .3)), ((.05, .84), (.2, .76), (.24, .6)), ((-.03, .7), (-.2, .74), (-.26, .56)))]  # it shows through the skin
    if up and b.sees('head', 0, 1) > -.1: crack([b.H(3.6, 7.4, 3.2), b.H(2.0, 5.2, 4.6), b.H(2.8, 3.4, 4.0), b.H(1.6, 1.4, 3.8)], .5); crack([b.H(-3.4, 6.4, 3.4), b.H(-2.2, 4.0, 4.4), b.H(-2.8, 2.0, 3.6)], .5)
    if away: mane(behind, True)
    gaunt(na); q = b.J['arm' + na]; b.far(c, 'arm' + na); c.ball(q + (0, .2), 4.0, 3.2, coat, base=.66); b.near(c)


def maren(c, b, w):
    """Water: tall and very still, a tide-singer. A long gown that moves like a slow wave, wide sleeves, hair to her waist."""
    skin, gown, deep, foam, aqua = auto('#7c4c34'), ramp('#173a62', '#1f5688', '#2f7cae', '#58a8cc', '#9ad6e2'), ramp('#0e1838', '#16264e', '#213a6c', '#335488'), ramp('#7ea6b4', '#b4d2d8', '#e0f0ee', '#ffffff'), ramp('#1f7488', '#3fa6b4', '#7cd8d6', '#c8fbf2'); hair = ramp('#0e1230', '#182046', '#26356a', '#3c5594'); glow = ramp('#8df0ff', '#d4fcff', '#ffffff'); up = w.get('power', 0)
    if up: gown = ramp('#06142c', '#0a2444', '#0f3c60', '#1c6480', '#48b0b8'); deep = ramp('#040a1c', '#08142e', '#0c2040', '#143458'); hair = ramp('#0f5c78', '#1f94a8', '#48d0d8', '#a4f8f4'); foam = ramp('#38c4d0', '#80f0ec', '#d8fffc', '#ffffff'); aqua = ramp('#38b0c0', '#74e8e4', '#c0fff8', '#ffffff'); skin = ramp('#0a5470', '#1490a4', '#38ccd0', '#8cf4ec', '#e8fffc')
    fl = lambda k, a=1.: math.sin(w['ph'] * 1.0 + k) * a; blow = w['cloth'] * .11; T = b.s['torso'] * b.k + 1.4; hip, kR, kL, fR, fL = b.J['hips'], b.J['shinR'], b.J['shinL'], b.J['footR'], b.J['footL']; away = b.sees('torso', 0, 1) < -.1; fa, na = b.order('hand')
    def sleeve(s, top):
        b.far(c, 'hand' + s); a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); L = np.hypot(*(h - e)); v_ = u if L > 3 else np.array([1., 0]); trident(c, h, v_, w) if w.get('arms') == 1 and s == 'R' else moon(c, h, v_, w) if w.get('arms') == 2 else None; c.tube([h - u * 1.6, h + u * 1.6], [1.4, 1.2], skin); c.tube([a, e, h - u * min(1.4, L * .3)], [2.2, 1.9, 2.3], top); q = h - u * 1.2; d = math.radians(w['cloth'] * .7 + fl(2, 5)); v = np.array([-math.sin(d), math.cos(d)])
        c.poly([e + u * min(1.6, L * .3), q + u * .6, q + v * 5 + u * .5, q + v * 10.5 - u * 2.4 - (1.4, 0), q + v * 7 - u * 4.6, e + v * 1.8], top, curve=True, base=.5); c.poly([q + u * .4, q + v * 5 + u * .2, q + v * 9 - u * 1.8, q + v * 4 - u * 1.4], deep, curve=True, base=.4); c.tube([q + u * .5, q + v * 5 + u * .3, q + v * 9.6 - u * 2.2], [.6, .6, .4], foam); b.near(c)
    lock = lambda: ([strand(c, b.H(x, 7.0, -3.4), a + w['hair'] * .5, n, 2.7, r_, .5, hair if q else foam, 24, w['ph'] + x, 14, not q) for x, a, n, r_, q in ((2.4, 70, 13, 2.9, 1), (-2.4, 94, 13, 3.3, 1), (0, 120, 12, 3.1, 1), (1, 146, 9, 2.6, 1), (-2.4, 94, 10, .9, 0))], strand(c, b.H(-.6, 6.0, -3.6), 50 + w['hair'] * .6, 13, 2.5, 3.6, 1.0, hair, 20, w['ph'], -8))[1] if up else strand(c, b.H(-.6, 6.0, -3.6), 20 + w['hair'] * .9, 12, 2.1, 3.2, 1.0, hair, 11, w['ph'], -8)
    def fin(p, ang, L, r): # thin skin between spines, lit at the edge
        g = np.radians(ang + np.linspace(-34, 34, 5)); D = np.stack([-np.sin(g), np.cos(g)], -1); p = np.array(p, float); T_ = [p + d * L * (1 - .16 * (i % 2)) for i, d in enumerate(D)]; c.poly([p] + T_, aqua[:3], base=.5); [c.tube([p, q], [.5, .25], foam[1:]) for q in T_[::2]]; c.tube(T_, [.45] * 5, glow, True)
    def pour(s): # an arm that is a stream, and does not end where a hand would
        b.far(c, 'hand' + s); a, e_, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e_); n = np.array([u[1], -u[0]]); d = 30 + w['cloth'] * .6; [strand(c, e_ + (h - e_) * q, d + k, 7, 2.3, r_, .4, aqua, 24, w['ph'] * 1.2 + q * 4, 20) for q, k, r_ in ((.3, 6, 1.7), (.9, 14, 2.0))]
        c.tube([a, e_, h, h + u * 4.5], [2.5, 2.4, 3.1, .8], skin, base=.6); c.tube([a + n * .6, e_ + n * .8, h + n * .6], [.5, .6, .9], glow, True); c.ball(h + u * .6, 1.5, 1.5, glow, True); b.near(c)
    if up and not away: fin(b.T(0, T * .95, -2.6), 92 + w['cloth'] * .16 + fl(1, 6), 21, 1); fin(b.T(0, T * .45, -2.6), 60 + w['cloth'] * .26 + fl(2, 6), 15, 1)
    e = lock() if not away else None; pour(fa) if up else sleeve(fa, deep)
    def skirt(knee, foot, ram, wd, ln, k): # from the waist over a knee to the hem, pulled back by the wind
        back = min(kR[0], kL[0], hip[0]) - 1.5; lo = max(fR[1], fL[1], hip[1] + 14) + .6; c.poly([b.t(3.4, 1.6), (max(knee[0], hip[0]) + 3.0, knee[1] - 1), (foot[0] + wd * .7 - blow * .3 + fl(k, .6), lo - ln), (foot[0] - wd * .2, lo + .4), (min(foot[0], back) - wd * .7 - blow, lo - ln * .2 + fl(k + 1, .7)), (min(foot[0], back) - wd - blow * 1.7 + fl(k + 2, .8), lo - ln - blow * .5), (back - 1.4 - blow * .5, (hip[1] + lo) / 2), b.t(-3.6, 2)], ram, curve=True, tilt=(-.34, -.3))
        for x in (.15, .5, .82): q = np.array([(foot[0] + wd * .5) * x + (min(foot[0], back) - wd - blow) * (1 - x), lo - ln * .8]); c.tube([b.t(2 * x - 1, 0), (np.array(b.t(2 * x - 1, 0)) + q) / 2 + (1.5 - blow * .3, 0), q], [.25, .5, .9], np.array([ram[0] * .5 + ram[1] * .5] * 2))
    ff, nf = b.order('foot'); K_, F_ = {'R': kR, 'L': kL}, {'R': fR, 'L': fL}; b.far(c, 'foot' + ff); shoe(c, b, ff, deep, 1.5, 3.4); b.near(c); skirt(K_[ff], F_[ff], deep, 7.5, .4, 3); kn, fn = K_[nf], F_[nf]; c.tube([b.J['leg' + nf], kn, fn], [2.7, 2.3, 1.5], skin); shoe(c, b, nf, foam, 1.5, 3.6); back = min(kn[0], hip[0])
    lo = max(fR[1], fL[1], hip[1] + 14); K = [b.t(1.6, 2), (hip[0] + (kn[0] - hip[0]) * .7 + .8, kn[1] - 3), (back + .6 + (fn[0] - back) * .3 - blow * .4, lo - 5), (back - 4.0 - blow + fl(1, .7), lo - .2), (back - 11 - blow * 1.6 + fl(2, .9), lo - 2.2 - blow * .5), (back - 4 - blow * .7, (hip[1] + lo) / 2), b.t(-4.0, 2)]; c.poly(K, gown, curve=True, tilt=(-.34, -.3)); c.tube([K[1], K[2], K[3], K[4]], [.35, .55, .6, .5], foam)
    for x, y in ((.3, 1), (.62, 2)): q = (np.array(K[3]) * (1 - x) + np.array(K[4]) * x) - (0, 1.5); c.tube([b.t(-y * .8, 0), (np.array(b.t(-y, 0)) + q) / 2 + (1, 0), q], [.25, .5, .8], np.array([gown[1]] * 2))
    c.loft(*b.trunk([(-.6, 3.8, 3.0, 0), (T * .3, 2.7, 2.2, .2), (T * .62, 4.4, 3.3, .5), (T * .88, 4.6, 2.8, 0), (T + .8, 2.6, 2.0, 0)]), gown)
    if not away: c.poly([b.T(-2.4, T + .4, 1.4), b.T(2.4, T + .4, 1.4), b.T(1.5, T * .76, 3.3), b.T(0, T * .6, 3.7), b.T(-1.5, T * .76, 3.3)], skin, curve=True, base=.6); c.tube([b.T(-2.9, T + .6, .8), b.T(-1.7, T * .74, 3.3), b.T(0, T * .55, 3.8), b.T(1.7, T * .74, 3.3), b.T(2.9, T + .6, .8)], [.6, .6, .7, .6, .6], foam); c.tube([b.T(0, T * .5, 3.4), b.T(0, 2.4, 3.0)], [.35, .35], foam)
    if up: # the hem breaks and runs
        for k, x in enumerate(np.linspace(0, 1, 4)): q = np.array(K[1]) * 0 + np.array([fn[0] + 3, lo]) * (1 - x) + np.array(K[4]) * x; strand(c, q - (0, 4), 92 + fl(k, 14), 7, 2.2, 2.6, .5, gown[2:], 26, w['ph'] * 1.3 + k * 1.7, -70); c.ball(q + (fl(k, 1), -1.4), 1.2, 1.2, glow, True)
    if up: [c.ball(np.array(K[1]) * (1 - x) + np.array(K[4]) * x + (y, -3 - y), .8, .8, glow, True) for x, y in ((.15, 1), (.4, -1), (.62, 1.5), (.82, 0))]  # small lights, as on things that live far down
    c.loft([b.T(0, .6, 0), b.T(0, 2.8, 0)], [b.wide('torso', 3.9, 3.1)] * 2, aqua)
    if not away: c.ball(b.T(0, 1.7, 3.2), 1.3, 1.3, glow, True); strand(c, b.T(-.6, 1, 3.0), w['cloth'] * .3 - w['front'] * .8, 8, 2.1, 1.1, .7, aqua, 8, w['ph'] + 2)
    face(c, b, skin); c.poly([b.H(0, 2, -4.4), b.H(4.4, 6, -2), b.H(4.4, 9, 1.6), b.H(1.6, 11.4, 2.8), b.H(-1.6, 11.6, 2.4), b.H(-5.0, 9, .8), b.H(-5.2, 5, -.8), b.H(-3.6, 1, -3.0)] if not away else [b.H(-5, 1, 0), b.H(-5.2, 8, 0), b.H(-2, 11.8, 0), b.H(2, 11.8, 0), b.H(5.2, 8, 0), b.H(5, 1, 0), b.H(0, -.6, -4)], hair, curve=True, base=.6)
    if not away: c.tube([b.H(-.4, 9.8, 3.6), b.H(-3.6, 8.2, 3.6), b.H(-4.8, 4.4, 1.8)], [1.1, 1.0, .4], hair, base=.62); c.tube([b.H(.4, 9.8, 3.6), b.H(3.6, 8, 3.4), b.H(4.4, 5, 2.2)], [1.0, .8, .3], hair, base=.6)
    R_ = np.linspace(-math.pi, math.pi, 13)[:-1]; pts = sorted(R_, key=lambda a: b.sees('head', math.sin(a), math.cos(a)))
    for a in pts[::2]: q = b.H(math.sin(a) * 4.4, 9.8, math.cos(a) * 4.4); far_ = b.sees('head', math.sin(a), math.cos(a)) < 0; c.dim = .7 if far_ else 1.0; c.tube([q, b.H(math.sin(a) * 5.4, 9.8 + (6.6 if abs(a) < .6 else 4.6) * (1 + .5 * up), math.cos(a) * 5.0)], [.95, .25], aqua)
    c.dim = 1.0; band = [a for a in np.linspace(-2, 2, 11) if b.sees('head', math.sin(a), math.cos(a)) > -.05]
    if len(band) > 1: c.tube([b.H(math.sin(a) * 4.9, 9.2, math.cos(a) * 4.9) for a in band], [.6] * len(band), foam)
    if b.sees('head', 0, 1) > -.1: c.ball(b.H(0, 9.0, 5.0), 1.2, 1.4, glow, True)
    if away: e = lock()
    c.ball(e, 1.4, 1.7, glow, True); pour(na) if up else sleeve(na, gown); b.far(c, 'arm' + na); c.ball(b.J['arm' + na], 2.7, 2.3, gown, base=.66); b.near(c)


def kestrel(c, b, w):
    """Wind: long and light, a swordsman of the high paths. A straw hat wider than his shoulders, a blank mask under it, trousers like a skirt, and a torn scarf twice his length that never comes down."""
    skin, ink_, hak, lilac, gold = auto('#a8704c'), ramp('#14101e', '#221c34', '#362e50', '#54487a', '#7c70a4'), ramp('#5c5270', '#948aa4', '#c8bcbc', '#eee2d0', '#ffffff'), ramp('#3a1a5c', '#5c2c8c', '#8448bc', '#ac74e0', '#d8b0f8'), ramp('#6a3a18', '#b0702a', '#e6a83e', '#ffdc7e'); straw = ramp('#4a3420', '#7c5a30', '#b48a4a', '#dcb870', '#f6e0a4'); bone = ramp('#8c8494', '#c8c0c0', '#f0e8dc', '#ffffff'); steel = ramp('#3c4258', '#7480a0', '#b4c4d8', '#eef6ff', '#ffffff'); quill = ramp('#4a3c5c', '#807090', '#b8a8b4', '#ece0d4', '#ffffff'); up = w.get('power', 0); arms = w.get('arms', 0); lume = ramp('#b89cff', '#e4d8ff', '#ffffff')
    if up: ink_ = ramp('#1c0c44', '#321870', '#5030a4', '#7c58d4', '#b49cf4'); hak = ramp('#5a40a8', '#8c74dc', '#c4b4f8', '#ece4ff', '#ffffff'); lilac = ramp('#4a28a0', '#7850dc', '#a888f8', '#d4c4ff', '#ffffff'); skin = ramp('#7050c0', '#a48cec', '#d4c8ff', '#f4f0ff', '#ffffff'); steel = ramp('#7c5cd8', '#b8a0ff', '#e4d8ff', '#ffffff', '#ffffff'); quill = ramp('#3c2478', '#6c4cb8', '#a48ce4', '#dcd0ff', '#ffffff')
    T = b.s['torso'] * b.k + 1.5; fl = lambda k, a=1.: math.sin(w['ph'] + k) * a; blow = min(1., max(0, w['cloth']) / 80.); away = b.sees('torso', 0, 1) < -.1; fa, na = b.order('hand'); ff, nf = b.order('foot')
    def feather(p, ang, L, r, ram, base=.56): # ang 0 hangs down, 90 streams back
        g = math.radians(ang); d = np.array([-math.sin(g), math.cos(g)]); n = np.array([-d[1], d[0]]); p = np.array(p, float); c.poly([p - n * r * .4, p + d * L * .4 - n * r, p + d * L * .82 - n * r * .8, p + d * L, p + d * L * .8 + n * r * .7, p + d * L * .4 + n * r, p + n * r * .4], ram, curve=True, base=base); c.tube([p, p + d * L * .86], [.4, .2], np.array([ram[1]] * 2))
    def turned(u, deg): g = math.radians(deg); return np.array([u[0] * math.cos(g) - u[1] * math.sin(g), u[0] * math.sin(g) + u[1] * math.cos(g)])
    def blade(h, u): # as long as he is tall, and it bends the way grass does
        d = turned(u, -16); n = np.array([d[1], -d[0]]); L = 33; q = lambda t, k=0.: h + d * (3 + L * t) + n * (k + 6.2 * t * t)
        c.tube([h - d * 5.6, h + d * 2.6], [1.15, 1.15], lilac[:4]); [c.ball(h - d * z, .55, .55, gold) for z in (0, 2.2, 4.4)]; c.tube([h + d * 2.7 - n * 2.3, h + d * 2.7 + n * 2.3], [1.0, 1.0], gold)
        c.poly([q(0, -1.3), q(.3, -1.5), q(.6, -1.5), q(.85, -1.2), q(1, .3), q(.84, 1.2), q(.6, 1.3), q(.3, 1.2), q(0, 1.1)], steel, base=.62); c.tube([q(t, 1.0 - .6 * t) for t in (0, .3, .6, .85, 1)], [.35, .5, .55, .5, .2], lume if up else bone[2:], bool(up)); strand(c, h - d * 5.8, 60 + w['cloth'] * .5, 6, 1.7, .8, .4, lilac, 20, w['ph'] * 1.3)
    def fan(h, u): # seven feathers on a gold pin
        sp = math.radians(26 + 40 * blow); a0 = math.atan2(u[1], u[0]); A = a0 + (np.arange(13) / 12 - .5) * 2 * sp; D = np.stack([np.cos(A), np.sin(A)], -1); L = 13
        for k in range(7): d = D[k * 2]; n = np.array([-d[1], d[0]]); c.poly([h + d * L * .6 - n * 2.4, h + d * L * .98 - n * 1.6, h + d * (L + 3.4), h + d * L * .98 + n * 1.6, h + d * L * .6 + n * 2.4], quill[1:], base=.62 if k % 2 else .5)
        c.poly([h] + [h + q * L * .8 for q in D], lilac[:4], base=.62); c.tube([h + q * L * .8 for q in D], [.7] * 13, gold); c.ball(h + u * .8, 1.6, 1.6, gold, base=.64)
    def glaive(h, u): # a pole, and a kite of a blade at the end of it
        d = turned(u, -8); n = np.array([d[1], -d[0]]); c.tube([h - d * 21, h, h + d * 17], [1.05, 1.25, 1.1], ink_[1:]); [c.tube([h + d * z - n * 1.1, h + d * z + n * 1.1], [.6, .6], gold) for z in (-20, -8, 9, 16)]; t = h + d * 17; c.poly([t - n * 1.6, t + d * 5 - n * 4.2, t + d * 19, t + d * 7 + n * 3.4, t + n * 1.6], steel, base=.6); c.tube([t + d * 1, t + d * 17], [.6, .3], bone[2:]); c.poly([t + n * 1.4, t + d * 4 + n * 7.4, t + d * 5 + n * 2.6], steel[1:], base=.66); [strand(c, t - n * k, 70 + w['cloth'] * .5 + k * 9, 8, 1.9, 1.2, .5, lilac, 24, w['ph'] * 1.4 + k) for k in (0, 1.4)]
    def arm(s):
        b.far(c, 'hand' + s); a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); L = np.hypot(*(h - e)); u = u if L > 3 else np.array([1., 0]); v = np.array([-math.sin(math.radians(20 + w['cloth'] * .7 + fl(1, 6))), math.cos(math.radians(20 + w['cloth'] * .7 + fl(1, 6)))])
        if arms == 0 and s == 'R': blade(h, u)
        if arms == 1: fan(h + u * 1.2, u)
        if arms == 2 and s == 'R': glaive(h, u)
        c.tube([e, h], [1.9, 1.5], hak, base=.44); [c.tube([e + (h - e) * q - (1.4, .4), e + (h - e) * q + (1.4, -.4)], [.4, .4], np.array([hak[1]] * 2)) for q in (.3, .6)]; c.ball(h, 1.7, 1.6, skin); c.poly([a + (0, -2.4), e + u * 2.2 - v * .6, e + u * 2.0 + v * 4.6, (a + e) / 2 + v * 5.4, a + v * 2.6], ink_, curve=True, base=.56); c.tube([e + u * 2.2 - v * .6, e + u * 2.0 + v * 4.4], [.5, .5], lilac[2:]); b.near(c)
    def legk(s): # cut so wide that you cannot tell where he means to go
        b.far(c, 'foot' + s); a, k, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; c.tube([k + (f - k) * .5, f], [1.6, 1.3], ink_[1:], base=.5); shoe(c, b, s, ink_, 1.5, 4.0); m = k + (f - k) * .72; o = np.array([-(1.5 + blow * 4.5), 0]); near_ = s == nf; r_ = hak if near_ else hak[:4]
        c.poly([a + (3.4, -1), k + (4.2, 0), m + (4.6, 1.2 + fl(1, .5)), m + (.6, 3.0 + fl(2, .5)), m + (-4.6, 2.0 + fl(3, .6)) + o, k + (-3.8, 0) + o * .6, a + (-3.4, -1)], r_, curve=True, base=.56 if near_ else .44); [c.tube([a + (x, 1), k + (x * 1.2, 0) + o * .3, m + (x * 1.5, 1.8) + o * .6], [.25, .4, .5], np.array([r_[1]] * 2)) for x in (-1.6, .6, 2.4)]; b.near(c)
    def funnel(half): # it turns, and it narrows, and it does not quite touch the ground
        kn = (b.J['shinR'] + b.J['shinL']) / 2; ft = (b.J['footR'] + b.J['footL']) / 2; hp = b.J['hips']; ft = np.array([ft[0] * .5 + kn[0] * .5 - blow * 5, max(b.J['footR'][1], b.J['footL'][1]) + 1])
        for i in range(8):
            u = i / 7; m = hp * (1 - u) ** 2 + kn * 2 * u * (1 - u) + ft * u * u; r = (4.4 + 7.0 * math.sin(u * 2.5)) * (1 - .52 * u) + .6; a0 = w['ph'] * 2 - i * 1.1; A = np.linspace(0, math.pi, 10) + (math.pi if half else 0); P = [m + np.array([math.cos(a) * r + fl(i * .8, .8), math.sin(a) * r * .26]) for a in A]; W_ = [(.5 + 1.7 * (.5 + .5 * math.sin(a * 1. + a0))) * (1 - .4 * u) for a in A]
            c.tube(P, W_, (quill[1:] if i % 3 else lilac[1:]) if not half else lilac[:4], base=.6 if not half else .4)
            if not half and i % 2 == 0: c.tube(P[2:8], [.3, .6, .7, .7, .6, .3], lume, True)
    nape = b.T(0, T + 1.0, -2.0)
    def scarf(): # two ends of it, torn, and each does as it likes
        for q, (a, n_, r) in enumerate(((44, 18, 3.0), (22, 14, 2.6))):
            g0 = a + w['cloth'] * .75 + 10 * math.sin(w['ph'] + q); e = strand(c, nape + (0, q * 1.4), g0, n_, 2.5, r, 1.7, lilac if q == 0 else lilac[:4], 24, w['ph'] + q * 1.7, 18 * blow + 6)
            for z, (da, L) in enumerate(((-26, 6), (4, 8.5), (30, 5))): strand(c, e, g0 + 18 * blow + da, 3, L / 3, 1.2, .3, lilac[1:], 10, w['ph'] + z)
    def wing(z, a0, dim): # small wings, all blade, half open and never quite still
        c.dim = dim; o = b.T(z, T * .92, -2.6); lift = a0 + fl(z, 7) - w['cloth'] * .12
        for k in range(9): a = 178 - lift - k * 13; feather(o + np.array([-k * 1.0, k * .6]), a, 41 - k * 3.1 - abs(k - 1) * .8, 3.0, quill if k % 2 else quill[1:], .6)
        g = math.radians(172 - lift); c.tube([o, o + np.array([-math.sin(g), math.cos(g)]) * 27], [2.0, .6], gold); g += .02; c.tube([o + np.array([-math.sin(g), math.cos(g)]) * 18, o + np.array([-math.sin(g), math.cos(g)]) * 43], [.8, .3], lume, True); c.dim = 1.
    if not away: scarf()
    if up and not away: wing(2.4, 34, .72); wing(-2.4, 48, 1.)
    if arms == 0 and not up and not away: q = b.T(3.4, 1.4, -1.6); g = math.radians(66 + w['cloth'] * .16); d = np.array([-math.sin(g), math.cos(g)]); c.tube([q - d * 7, q + d * 8, q + d * 19 - (0, 2)], [1.4, 1.3, 1.0], ink_[1:]); c.tube([q - d * 6.4, q - d * 7.4], [1.7, 1.7], gold) # the scabbard
    arm(fa)
    if up: funnel(True); c.tube([b.J['hips'], (b.J['shinR'] + b.J['shinL']) / 2], [4.0, 2.2], ink_); funnel(False)
    else: legk(ff); legk(nf)
    c.loft(*b.trunk([(-1.0, 3.6, 3.0, 0), (T * .3, 3.1, 2.6, .2), (T * .62, 4.6, 3.4, .4), (T * .88, 5.2, 3.0, 0), (T + .8, 2.5, 2.0, 0)]), ink_)
    if not away: c.poly([b.T(-1.8, T * .98, 2.4), b.T(1.8, T * .98, 2.4), b.T(.5, T * .56, 3.7), b.T(-.4, T * .56, 3.7)], hak[1:], base=.6); c.tube([b.T(2.4, T, 2.0), b.T(.2, T * .54, 3.9), b.T(-2.2, T * .3, 3.0)], [.7, .8, .6], lilac[2:]); c.tube([b.T(-2.4, T, 2.0), b.T(.2, T * .54, 3.9)], [.7, .8], lilac[1:])
    c.loft([b.T(0, -.8, 0), b.T(0, 2.8, 0)], [b.wide('torso', 4.0, 3.3)] * 2, lilac[:4], base=.5); c.tube([b.T(-3.6, 1.2, 1.4), b.T(0, 1.0, 3.5), b.T(3.6, 1.2, 1.4)], [.6, .7, .6], gold) if not away else None; strand(c, b.T(-2.0, .6, 2.4), w['cloth'] * .5 - w['front'] * .4, 6, 2.0, 1.3, .7, lilac, 10, w['ph'] + 2)
    if away: scarf(); [wing(z, 40, 1.) for z in (2.4, -2.4) if up]
    face(c, b, skin); f = b.sees('head', 0, 1); c.poly([b.H(-4.6, 9.4, .4), b.H(-4.9, 5, -1), b.H(-3.4, .8, -2.8), b.H(0, -.6, -4.4), b.H(3.4, .8, -2.8), b.H(4.9, 5, -1), b.H(4.6, 9.4, .4), b.H(0, 11, -3)], ink_, curve=True, base=.56)
    if f > -.2: # the mask: nothing on it but one stroke
        c.poly([b.H(-3.7, 8.2, 3.2), b.H(0, 8.8, 5.0), b.H(3.7, 8.2, 3.2), b.H(3.7, 4.0, 3.6), b.H(2.0, .8, 4.2), b.H(0, -.4, 5.0), b.H(-2.0, .8, 4.2), b.H(-3.7, 4.0, 3.6)], bone, curve=True, base=.68); c.tube([b.H(-1.0, 8.0, 5.2), b.H(-.6, 4.6, 5.6), b.H(-1.3, 1.6, 5.0)], [.5, .95, .3], lilac[1:4])
        if up: c.tube([b.H(1.6, 8.0, 4.8), b.H(.8, 5.4, 5.6), b.H(2.0, 3.2, 4.8), b.H(1.0, .8, 4.6)], [.5, .6, .5, .3], lume, True)
    c.tube([b.T(-3.4, T + .8, 1.0), b.T(-1.6, T + .4, 3.0), b.T(1.6, T + .4, 3.0), b.T(3.4, T + .8, 1.0)] if not away else [b.T(-3, T + 1, -1.6), b.T(3, T + 1, -1.6)], [1.7, 1.8, 1.8, 1.7] if not away else [2.1, 2.1], lilac, base=.62)
    if up: # the hat went first; what was under it has no end
        for k, (x, a, n_, r) in enumerate(((2.2, 96, 11, 2.4), (-2.2, 116, 12, 3.0), (0, 142, 11, 2.8), (1.0, 164, 8, 2.2))): strand(c, b.H(x, 9.4, -1.2), a + w['hair'] * .16, n_, 2.4, r, .4, quill if k % 2 else lilac[1:], 22, w['ph'] * 1.2 + k, 16); strand(c, b.H(x, 9.4, -1.2), a + w['hair'] * .16, n_ - 3, 2.4, r * .4, .2, lume, 22, w['ph'] * 1.2 + k, 16, True)
    else: # the hat, tipped over his face
        A = np.linspace(-math.pi, math.pi, 25)[:-1]; R_ = 13.2; rim = [b.H(math.sin(a) * R_, 9.8 - .2 * math.cos(a) + fl(a, .3), math.cos(a) * R_ * 1.02 - .8) for a in A]; c.poly([q + (0, 1.5) for q in rim], straw[:3], base=.34); c.poly(rim, straw, base=.6, tilt=(-.2, -.5)); top = b.H(0, 15.6, -1.4)
        for a in A[::2]: c.tube([top, b.H(math.sin(a) * R_ * .94, 10.1 - .2 * math.cos(a), math.cos(a) * R_ * .96 - .8)], [.3, .4], np.array([straw[1]] * 2))
        c.loft([b.H(0, 11.0, -.8), b.H(0, 13.8, -1.2), b.H(0, 16.6, -1.7)], [b.wide('head', 7.4, 7.4) * b.s['hs'], b.wide('head', 4.6, 4.6) * b.s['hs'], .9], straw, base=.62); c.loft([b.H(0, 11.2, -.8), b.H(0, 12.4, -1.0)], [b.wide('head', 7.3, 7.3) * b.s['hs'], b.wide('head', 6.2, 6.2) * b.s['hs']], lilac[:4]); [strand(c, b.H(x, 9.0, -3), 60 + w['hair'] * .5 + k * 14, 6, 1.9, 1.0, .4, lilac, 20, w['ph'] + k * 2) for k, x in enumerate((-2.4, -1))]
    arm(na)


def linden(c, b, w):
    """Grass: a small, round, very old root-keeper. Mostly hat and beard, with a sapling growing out of the pot on his back."""
    skin, robe, bark, moss, clay = auto('#b9835a'), ramp('#2a2e20', '#414a2a', '#5f6a38', '#83894e'), ramp('#241a18', '#3e2c24', '#604636', '#8a6a4e'), ramp('#4c5a3a', '#7c8a5a', '#b0b88a', '#e0e2c0', '#f6f4de'), ramp('#5a2a20', '#8c4630', '#ba6a44', '#dc9468'); leaf, glow = ramp('#24361e', '#3c5628', '#5f7c34', '#8ca244', '#c0c868'), ramp('#c9e88a', '#ecffb8', '#ffffff'); up = w.get('power', 0)
    if up: leaf = ramp('#6a3048', '#a85070', '#dc88a4', '#f8c0cc', '#fff0f0'); robe = ramp('#24160f', '#452a18', '#6e4722', '#a0712f'); glow = ramp('#ffb8c8', '#ffe8ec', '#ffffff'); skin = ramp('#3a2416', '#64401f', '#96652e', '#c89244', '#eac878'); bark = ramp('#2a1a14', '#54341e', '#8c5c2c', '#d49c48'); clay = ramp('#6a3a18', '#b0702a', '#e6a83e', '#ffdc7e'); moss = ramp('#8a4a62', '#c47890', '#eeb0c0', '#ffe0e6', '#ffffff'); sap = ramp('#ffb84a', '#ffe08a', '#fff6cc')
    T = b.s['torso'] * b.k + 1.6; sw = w['cloth'] * .10; fl = lambda k, a=1.: math.sin(w['ph'] + k) * a; away = b.sees('torso', 0, 1) < -.1; fa, na = 'L', 'R'  # the staff hand is always painted last
    def leaf_(p, ang, L, r, ram=leaf): g = math.radians(ang); d = np.array([math.sin(g), -math.cos(g)]); n = np.array([-d[1], d[0]]); p = np.array(p, float); c.poly([p, p + d * L * .3 + n * r, p + d * L * .7 + n * r * .8, p + d * L, p + d * L * .7 - n * r * .8, p + d * L * .3 - n * r], ram, curve=True, base=.6); c.tube([p, p + d * L * .85], [.25, .2], np.array([ram[1]] * 2))
    def bough(p, ang, L, r, k, dep=2): # a branch, its branches, and what is on them
        P = [np.array(p, float)]; g = math.radians(ang)
        for i in range(4): g += math.radians((14 if k % 2 else -14) * (i - 1) * .5 + fl(k + i, 2)); P.append(P[-1] + np.array([math.sin(g), -math.cos(g)]) * L / 4)
        c.tube(P, [r, r * .8, r * .65, r * .5, r * .3], bark, base=.56)
        if dep: bough(P[2], ang + 38, L * .6, r * .6, k + 1, dep - 1); bough(P[3], ang - 40, L * .55, r * .5, k + 2, dep - 1)
        else: c.cloud([(P[-1][0] + dx, P[-1][1] + dy, q) for dx, dy, q in ((0, 0, 3.4), (-3, 1.4, 2.6), (3, 1, 2.7), (.6, -2.8, 2.6))], leaf[1:], .56); c.ball(P[-1] + (.4, -.6), .9, .9, glow, True)
    def armb(s):
        if not up: return armb_(s)
        b.far(c, 'hand' + s); a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); n = np.array([u[1], -u[0]]); c.tube([a, a + (e - a) * .5 + n, e, h - u], [3.0, 2.5, 3.3, 2.7], bark); c.tube([a + n * .6, e + n * 1.1, h + n * .4], [.4, .55, .4], sap, True); [c.tube([h - u, h + u * 2.4 + n * k, h + u * 5.4 + n * k * 1.5], [1.4, 1.0, .35], bark, base=.62) for k in (-2, 0, 2)]; bough(e + (0, -1), -50 if s == 'L' else 24, 8, 1.1, 3 if s == 'L' else 5, 0); b.near(c)
    def armb_(s): b.far(c, 'hand' + s); a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); L = np.hypot(*(h - e)); c.tube([a, e, e + u * min(2.4, L * .5)], [3.0, 3.1, 3.7], robe); c.tube([e + u * min(2.2, L * .4), h], [1.8, 1.9], skin); c.ball(h + u * .4, 2.3, 2.2, skin); b.near(c)
    def legb(s):
        b.far(c, 'foot' + s); a, k, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; c.tube([a, k, f], [3.1, 2.9, 2.5], bark); shoe(c, b, s, bark, 2.4, 4.8); c.tube([f - b.unit(f - k) * 1.5 - (1.8, 0), f - b.unit(f - k) * 1.5 + (1.8, 0)], [.7, .7], moss)
        if up: [strand(c, f + (x, 1.0), a_, 4, 1.9, 1.5, .4, bark, 8, i, 30 if a_ > 0 else -30) for i, (x, a_) in enumerate(((2.4, -74), (3.6, -88), (-1.6, 80)))]; c.tube([a + (1.2, 1), k + (1, 0), f + (.6, -1)], [.4, .5, .4], sap, True)
        b.near(c)
    def pack():
        P = b.T(0, T * .62, -8.6); up = b.tup; c.tube([P + up * 2, P + up * 7 - (1.0, 0), P + up * 12 - (1.5 + sw * .5, 0)], [.9, .8, .5], bark); [leaf_(P + up * y - (x, 0), a + fl(i, 5) - sw * 3, L, r) for i, (x, y, a, L, r) in enumerate(((1, 7.4, -72, 6.4, 1.9), (1, 9, 52, 5.6, 1.7), (1.4, 11, -44, 6.6, 2.0), (1.5, 12, 14, 6.4, 1.9)))]; r_ = b.wide('torso', 4.2, 3.6)
        c.loft([P - up * 4.6, P + up * 2.4], [r_ * .68, r_], clay); c.loft([P + up * 1.6, P + up * 3.6], [r_ * 1.12, r_ * 1.12], clay, base=.66); c.tube([P + up * 3.6 - (r_ * .8, 0), P + up * 3.6 + (r_ * .8, 0)], [.6, .6], bark)
    if not away: pack()
    armb('L'); fl_, nl = b.order('foot'); legb(fl_); legb(nl); c.loft(*b.trunk([(-4.6, 6.4, 6.2, 0), (T * .1, 7.0, 6.8, .4), (T * .5, 6.6, 6.2, .5), (T * .86, 5.4, 4.4, 0), (T + 1.4, 3.0, 2.8, 0)]), robe); c.poly([b.t(-5.8 - sw, -3.4 + fl(2, .5)), b.t(1 - sw, -5.2 + fl(1, .4)), b.t(6.0, -4.0), b.t(5.8, -1.6), b.t(-5.8, -1.4)], robe, curve=True, base=.4)
    c.loft([b.T(0, T * .08, .3), b.T(0, T * .24, .3)], [b.wide('torso', 7.3, 7.0)] * 2, bark)
    if not away: c.tube([b.T(-4.6, T * .9, 2.4), b.T(-1, T * .54, 6.4), b.T(4.4, T * .2, 5.0)], [.7, .7, .7], clay); c.ball(b.T(-5.4, T * .06, 4.0), 2.1, 2.4, clay)
    else: pack()
    if up and not away: [c.tube([b.T(x * T * .5, T * y, 6.9 - abs(x) * 2) for x, y in P], [.7] * (len(P) - 1) + [.35], sap, True) for P in (((-.1, .1), (.14, .32), (-.06, .56), (.1, .82)), ((.14, .32), (.52, .5), (.6, .72)), ((-.06, .56), (-.5, .7)))] # sap, and it is alight
    face(c, b, skin, beard=True); f = b.sees('head', 0, 1)
    if f > -.1: c.ball(b.H(0, 4.2, 5.6), 1.6, 1.4, skin, base=.68)
    if f > -.4: # the beard lies on his chest and swings
        c.poly([b.H(-4.4, 5.0, .6), b.H(-3.0, 3.0, 3.8), b.H(0, 3.2, 5.0), b.H(3.0, 3.0, 3.8), b.H(4.4, 5.0, .6), b.H(4.0, -1, 3.0), b.H(2.2 - sw * .2, -5.4, 4.6), b.H(0, -11, 5.4) + (-sw * .8 + fl(0, .6), 0), b.H(-2.2, -5.4, 4.6), b.H(-4.0, -1, 3.0)], moss, curve=True, base=.68); [c.tube([b.H(x, 1.4, 4.6), b.H(x * .8, -3, 5.0) - (sw * .3, 0), b.H(x * .3, -8, 5.2) + (-sw * .7 + fl(0, .5), 0)], [.2, .5, .2], np.array([moss[1]] * 2)) for x in (-2.4, 0, 2.4)]; c.tube([b.H(-4.0, 2.4, 4.0), b.H(0, 3.7, 5.6), b.H(4.0, 2.4, 4.0)], [.5, 1.3, .5], moss, base=.78); [c.tube([b.H(x * 3.6, 6.8, 3.6), b.H(x * .8, 6.7, 5.0)], [.8, .9], moss, base=.78) for x in (1, -1)]
    # the hat: one enormous leaf, a brim you can see round
    A = np.linspace(-math.pi, math.pi, 25)[:-1]; brim = lambda R, y, d: [b.H(math.sin(a) * R * (1 + .12 * math.cos(2 * a)), y - d * abs(math.sin(a)) ** 2 + fl(a, .4), math.cos(a) * R * 1.05 - .6) for a in A]; c.poly(brim(13.4, 9.6, 1.4), leaf, base=.34, tilt=(-.1, .1)); c.poly([q - (0, 1.6) for q in brim(12.8, 9.9, 1.2)], leaf, base=.62, tilt=(-.2, -.5)); [c.tube([b.H(0, 12, 0), b.H(math.sin(a) * 7, 11.4, math.cos(a) * 7), b.H(math.sin(a) * 11.8, 10.2 - abs(math.sin(a)), math.cos(a) * 12)], [.45, .4, .25], np.array([leaf[1]] * 2)) for a in (-2.3, -1.2, .2, 1.3, 2.4)]
    c.loft([b.H(0, 11.4, -.4), b.H(0, 14.8, -.8), b.H(-.4, 17.4, -2.6)], [b.wide('head', 6.0, 6.0) * b.s['hs'], b.wide('head', 4.8, 4.8) * b.s['hs'], 1.6], leaf, base=.62); c.tube([b.H(0, 16.6, -2.2), b.H(0, 18.2, -6), b.H(0, 16.4, -11) - (sw * .8, fl(2, .7))], [2.4, 1.6, .4], leaf, base=.7); c.loft([b.H(0, 11.2, -.4), b.H(0, 13.0, -.5)], [b.wide('head', 6.3, 6.3) * b.s['hs']] * 2, clay)
    if b.sees('head', -.6, .8) > 0: [c.ball(b.H(-3.6 + x, 13.4 + y, 4.8), 1.1, 1.1, ramp('#c86a88', '#f0a8bc', '#ffe0e4')) for x, y in ((0, 0), (1.6, .8), (.5, 1.8))]
    if up: # it goes on growing out of the top of him
        bough(b.H(-3, 14, 0), -36, 15, 1.7, 2, 1); bough(b.H(3, 14, 0), 30, 14, 1.6, 3, 1); bough(b.H(0, 15, 0), -4, 11, 1.5, 4, 0)
    if up: # the hat has opened, and he wears what was inside it
        for a in sorted(np.linspace(-math.pi, math.pi, 9)[:-1], key=lambda a: b.sees('head', math.sin(a), math.cos(a))): p0 = b.H(math.sin(a) * 9, 10.6, math.cos(a) * 9); p1 = b.H(math.sin(a) * 15, 15 + fl(a, .7), math.cos(a) * 15); d = p1 - p0; leaf_(p0, math.degrees(math.atan2(d[0], -d[1])), np.hypot(*d) + 4, 3.0)
        for x in (-3.4, 0, 3.4): c.tube([b.H(x * .3, 17, 0), b.H(x, 23 + fl(x, .5), 0)], [.5, .4], bark); c.ball(b.H(x, 23.6 + fl(x, .5), 0), 1.3, 1.3, glow, True)
    h = b.J['handR']; f = b.pose.get('armR', (0, 0, 0))[0] + b.pose.get('foreR', (0, 0, 0))[0]; g = math.radians(w.get('staff', 8) + max(0, -f - 70) * .5); d = np.array([math.sin(g), -math.cos(g)]); n = np.array([-d[1], d[0]])
    if w.get('arms') and not up and w.get('staff', 8) in (8, -24): g = math.radians(-58 if w['arms'] == 1 else -70); d = np.array([math.sin(g), -math.cos(g)]); n = np.array([-d[1], d[0]]) # over his shoulder
    lo_ = max(b.J['footR'][1], b.J['footL'][1])
    if w.get('arms') == 1 and not up: # the bole of something that was standing in his way
        L_ = min(21., (lo_ - 8 - h[1]) / d[1]) if d[1] > .2 else 21.; c.tube([h - d * 13, h, h + d * (L_ - 4)], [1.3, 1.5, 1.6], bark); k = h + d * L_; n = n * (1 if abs(n[1]) < .5 or d[1] < .2 or k[1] + 14 * abs(n[1]) < lo_ else max(.5, (lo_ - k[1]) / (14 * abs(n[1])))); c.tex = 'bark'; c.tube([k - n * 11, k - n * 4, k + n * 4, k + n * 10.5], [6.0, 6.8, 6.8, 6.2], bark, base=.5); c.tex = None
        for x in (-11.4, 10.9): e_ = k + n * x; c.ball(e_, 3.0 + 2.8 * abs(d[1]), 3.0 + 2.8 * abs(d[0]), ramp('#8a6a44', '#c09a64', '#e4c890', '#f6e6bc'), base=.6); c.ball(e_, 1.6 + 1.2 * abs(d[1]), 1.6 + 1.2 * abs(d[0]), ramp('#6a4a2c', '#94703e', '#c09a5c'), base=.6)
        for x in (-6, 6): c.tube([k + n * x - d * 6.6, k + n * x + d * 6.6], [.9, .9], clay)
        [leaf_(k + n * x + d * 6, math.degrees(g) + a_, 6, 1.9) for x, a_ in ((-3, -24), (1, 10), (4, 44))]; armb('R')
    elif w.get('arms') == 2 and not up: # for cutting what was planted
        c.tube([h - d * 17, h - d * 4 + n * 1.2, h + d * 10 - n * .8, h + d * 24], [1.1, 1.4, 1.3, 1.2], bark); k = h + d * 24; q = lambda t, r_: k + n * (24 * t) - d * (13 * t * t - 4 * t) - d * r_; c.poly([q(0, 2.6), q(.3, 3.4), q(.6, 3.6), q(.85, 2.6), q(1.04, 0), q(.8, -.6), q(.5, -2.0), q(.2, -2.6), q(0, -2.0)], ramp('#3c4a34', '#72845a', '#b4c08c', '#eaf0c8', '#ffffff'), base=.6); c.tube([q(t, 2.6 - 2.4 * t) for t in (.1, .4, .7, 1)], [.35, .55, .5, .2], glow, True); c.tube([k - d * 1.6, k + d * 2.4], [1.9, 1.6], clay); leaf_(k + d * 1.5, math.degrees(g) - 50, 6, 1.7); armb('R')
    else: c.tube([h - d * 14, h - d * 5 + n * .7, h + d * 7 - n * .6, h + d * 16 + n * .8, h + d * 21 + n * 3.6, h + d * 25 + n * 2.4, h + d * 25.4 - n * 1.4], [1.0, 1.4, 1.3, 1.5, 1.3, 1.0, .4], bark); q = h + d * 20.6 - n * .4; c.tube([h + d * 25 - n * .8, q + d * 2], [.25, .25], bark); c.ball(q, 2.3, 2.7, glow, True); leaf_(h + d * 17 + n * .8, math.degrees(g) + 70, 5, 1.5); leaf_(h + d * 13, math.degrees(g) - 60, 4.4, 1.3); armb('R')


# ---- what they carry. h: the hand, u: which way the forearm points. All of it hangs off the hand, so every move can use it.
def turned(u, deg): g = math.radians(deg); return np.array([u[0] * math.cos(g) - u[1] * math.sin(g), u[0] * math.sin(g) + u[1] * math.cos(g)])
IRON, BRASS, WOOD_ = ramp('#22222e', '#3e4252', '#6a7082', '#a2a8b4', '#dcdcd8'), ramp('#6a3a18', '#b0702a', '#e6a83e', '#ffdc7e'), ramp('#241a18', '#3e2c24', '#604636', '#8a6a4e')
def slag(c, h, u, w): # a slab of iron that has never once been let cool
    d = turned(u, -20); n = np.array([d[1], -d[0]]); q = lambda t, k: h + d * (4 + 36 * t) + n * k; c.tube([h - d * 7, h + d * 4], [1.3, 1.4], WOOD_); c.ball(h - d * 7.4, 1.8, 1.8, BRASS); c.tube([h + d * 3.6 - n * 4.6, h + d * 3.6 + n * 4.6], [1.5, 1.5], BRASS)
    c.poly([q(0, -3), q(.2, -4.4), q(.62, -4.8), q(.86, -5.2), q(1.04, 1.8), q(.8, 4.4), q(.4, 4.0), q(.18, 4.2), q(0, 3)], IRON, base=.56); hot = ramp('#c8401a', '#ff8a2a', '#ffd070', '#fff4c0'); c.tube([q(.06, 0), q(.26, 1.0), q(.42, -.8), q(.64, .7), q(.88, -.4)], [.8, .9, .7, .9, .4], hot, True); c.tube([q(.2, 4.0), q(.4, 3.8), q(.8, 4.2), q(1.03, 1.8)], [.4, .6, .7, .4], hot, True)
def cinder(c, h, u, w, k): # a chain, and a hooked blade that is still in the fire
    out = min(1, max(0, w['cloth'] - 12) / 46); g = math.degrees(math.atan2(-u[0], u[1])); a = g * out + (8 + 6 * math.sin(w['ph'] + k)) * (1 - out); n = 5 + round(5 * out); P = [np.array(h, float)]
    for i in range(n): r_ = math.radians(a + 13 * math.sin(w['ph'] * 1.4 + i * .8 + k) * (.4 + out)); P.append(P[-1] + np.array([-math.sin(r_), math.cos(r_)]) * 2.7)
    for i, q in enumerate(P[:-1]): c.ball(q, 1.15 if i % 2 else .8, .8 if i % 2 else 1.15, IRON[1:], base=.62)
    e = P[-1]; d = Body.unit(P[-1] - P[-3]); m = np.array([d[1], -d[0]]); c.poly([e - m * 2.2, e + d * 5 - m * 3.4, e + d * 12 - m * 1.4, e + d * 14.6 + m * 3.2, e + d * 8.6 + m * 1.8, e + d * 3.4 + m * 3.2, e + m * 1.8], IRON[1:], base=.6); hot = ramp('#c8401a', '#ff8a2a', '#ffd070', '#fff4c0'); c.tube([e + d * 1 - m * .4, e + d * 7 - m * .8, e + d * 13 + m * 1.6], [.7, .9, .3], hot, True)
SEA_, GOLD_ = ramp('#0e3a4a', '#1f7488', '#3fa6b4', '#7cd8d6', '#c8fbf2'), ramp('#5a4a30', '#94804a', '#d0b870', '#f6ecb4')
def trident(c, h, u, w): # it belonged to a king, who did not need it any more
    d = turned(u, -6); n = np.array([d[1], -d[0]]); c.tube([h - d * 24, h, h + d * 19], [1.0, 1.25, 1.2], SEA_[:4]); [c.tube([h + d * z - n * 1.3, h + d * z + n * 1.3], [.6, .6], GOLD_) for z in (-23, -10, 8, 17)]; t = h + d * 19; c.tube([t - n * 6 + d * 3, t - n * 5 , t, t + n * 5, t + n * 6 + d * 3], [.9, 1.4, 1.8, 1.4, .9], GOLD_); lit = ramp('#8df0ff', '#d4fcff', '#ffffff')
    for k, L in ((-6, 13), (0, 18), (6, 13)): b_ = t + n * k; c.poly([b_ - n * 1.2, b_ + d * L * .72 - n * 1.9, b_ + d * (L + 1), b_ + d * L * .72 + n * 1.9, b_ + n * 1.2], GOLD_[1:], base=.62); c.tube([b_ + d * 3, b_ + d * L * .8], [.5, .3], lit, True)
    c.ball(t - d * .4, 1.6, 1.6, lit, True); [strand(c, t - d * 3, 60 + w['cloth'] * .5 + k * 16, 6, 1.8, 1.0, .4, SEA_[1:], 18, w['ph'] + k) for k in (0, 1)]
def moon(c, h, u, w): # a ring with an edge, thinner at the hand
    m = h + u * 6.4; a0 = math.atan2(-u[1], -u[0]); A = a0 + np.linspace(0, 2 * math.pi, 23); P = [m + np.array([math.cos(a), math.sin(a)]) * 8.6 for a in A]; r = [.9 + 1.9 * (1 - abs(1 - 2 * k / 22)) ** .8 for k in range(23)]; c.tube(P, r, GOLD_[1:], base=.6); c.tube([m + np.array([math.cos(a), math.sin(a)]) * 10.4 for a in A[4:-4]], [.45] * 15, ramp('#8df0ff', '#d4fcff', '#ffffff'), True)


def shard(c, a, ang, L, r, ram, glow=False):
    g = math.radians(ang); d = np.array([math.sin(g), -math.cos(g)]); n = np.array([-d[1], d[0]]); a = np.array(a, float)
    c.poly([a - n * r, a + d * L * .3 - n * r * 1.1, a + d * L, a + d * L * .25 + n * r * .2], ram, glow, base=.8, tilt=(0, 0)); c.poly([a + n * r, a + d * L * .3 + n * r, a + d * L, a + d * L * .25 + n * r * .1], ram, glow, base=.4, tilt=(0, 0))


def claws(c, h, u, k, r, L, ram, n=3, spread=1.5):
    v = np.array([u[1], -u[0]]); [c.tube([h + v * q * r * .6, h + v * q * r * spread * .7 + u * L * .5, h + v * q * r * .5 + u * L], [r * .42, r * .36, .2], ram) for q in np.linspace(-1, 1, n)]


# ---------------------------------------------------------------- foes: each kind has one shape, and each element grows its own things on it
EL = dict(fire=(ramp('#3a1218', '#74201c', '#b83c1e', '#e8742c'), ramp('#ffb648', '#ffe08a', '#fff6cc')), water=(ramp('#10284a', '#1c4a72', '#2f7c9c', '#66b8c4'), ramp('#7ff0f0', '#c8ffff', '#ffffff')), grass=(ramp('#1e2a1a', '#38491f', '#5f702c', '#94a048'), ramp('#d8f088', '#f4ffc4', '#ffffff')),
          wind=(ramp('#3a3050', '#6e6284', '#a898ac', '#e4d4cc'), ramp('#fff0c0', '#fff8e0', '#ffffff')))
def imp(c, b, w, el):
    """A hunched, long-armed thief of a thing with one great horned head."""
    m, g = EL[el]; bone = ramp('#6a5e50', '#a89a80', '#e0d4b4'); dark = m[:3] * .72; T = b.s['torso'] * b.k + 1.6
    def armi(s, r_): a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); c.tube([a, e, h], [1.8, 1.5, 2.1], r_); claws(c, h, u, 1, 2.2, 5, bone)
    def legi(s, r_): a, k, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; c.tube([a, k, f], [2.8, 1.9, 1.4], r_); shoe(c, b, s, r_, 1.3, 4.2)
    armi('L', dark); legi('L', dark); e = strand(c, b.t(-3, 1), 74 + w['cloth'] * .3, 7, 2.3, 2.2, .6, m, 26, w['ph'] * 1.3, 60)
    if el == 'fire': [shard(c, e, a + 10 * math.sin(w['ph']), L, 1.9, g, True) for a, L in ((-70, 6), (-20, 7.5))]
    elif el == 'water': c.poly([e, e + (-5, -5), e + (-2.6, 0), e + (-4, 4.6)], g, True)
    else: c.poly([e, e + (-2.4, -3.4), e + (-7, -2.4), e + (-3, 1.6)], m, curve=True, base=.8)
    legi('R', m); c.poly([b.t(-5.4, T * .9), b.t(-1, T + 1.6), b.t(4, T), b.t(4, T * .4), b.t(3, -1), b.t(-3.2, -1), b.t(-4.6, T * .4)], m, curve=True)
    for i in range(3):
        p = b.t(-4.4, T * (.34 + i * .34)); shard(c, p, -66 + i * 14, 6.4, 1.8, g if el == 'fire' else m, el == 'fire') if el != 'grass' else c.poly([p, p + (-4, -4.6), p + (-6.4, -1), p + (-3, 1.4)], m, curve=True, base=.86)
    if el == 'water': c.poly([b.h(-4, 1), b.h(-10, 2), b.h(-8, 6), b.h(-10.4, 10), b.h(-4, 9)], m, base=.8)
    c.poly([b.h(-5.4, 3), b.h(-3, .2), b.h(4, -.8), b.h(9.8, 1.4), b.h(9.4, 4.2), b.h(6, 8), b.h(0, 10.4), b.h(-5, 8)], m, curve=True, base=.62); c.poly([b.h(3, 1.8), b.h(9.6, 2.6), b.h(8, .4), b.h(4, -.2)], ramp('#1a0c14')); [c.poly([b.h(f, 2.8), b.h(f + 1.5, 2.9), b.h(f + .7, .9)], bone, base=.9) for f in (4.2, 6.2, 8)]; c.tube([b.h(2, 6.6), b.h(8, 5.2)], [.8, .6], dark)
    for f, a in ((-3.4, 26), (.8, 4)): strand(c, b.h(f, 8.8), 180 - a, 5, 2.1, 2.0, .3, bone, 0, 0, -70)
    armi('R', m)


def spitter(c, b, w, el):
    """A walking pot of its element, all belly and spout."""
    m, g = EL[el]; dark = m[:3] * .72; T = b.s['torso'] * b.k; q = 1 + w.get('swell', 0); C = b.t(0, T * .7)
    for s, r_ in (('L', dark), ('R', m)): a, k, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; c.tube([a, k, f], [2.2, 1.8, 1.4], r_); shoe(c, b, s, r_, 1.4, 4)
    if el == 'fire': [strand(c, C + (x, -7 * q), 180 + a + 8 * math.sin(w['ph'] + x), 5, 2.2, r, .3, g, 10, w['ph'] + x, 0, True) for x, a, r in ((-3, 22, 2.4), (0, 2, 3.0), (3, -16, 2.2))]
    elif el == 'water': c.poly([C + (-3, -7), C + (-9, -14), C + (-12, -5), C + (-15, 1), C + (-8, 4)], m, base=.84); c.poly([C + (-7, 0), C + (-17, -5), C + (-14, 1), C + (-17, 7)], dark)
    else: [strand(c, C + (-1, -6), 180 + a, 5, 2.6, 2.6, .5, m, 6, w['ph'], b_, base=.7) for a, b_ in ((50, 90), (20, 60), (-14, -60))]
    c.ball(C, 9.6 * q, 9.0 * q, m); c.tube([C + (-6 * q, 4.6), C + (0, 7 * q), C + (6 * q, 4.6)], [.5, .8, .5], dark); [c.ball(C + (x * q, y * q), r, r, g, True) for x, y, r in ((-4.4, -2.6, 1.7), (-5, 2.4, 1.2), (-.6, 3.4, 1.4))]
    c.tube([C + (5 * q, .4), C + (10.4 * q, .2)], [4.4, 3.6], m, base=.66); c.ball(C + (11.4 * q, .2), 2.0, 2.8, g, True)


def brute(c, b, w, el):
    """A boulder that got up. One arm is far too big."""
    m, g = EL[el]; st = ramp('#1c1b25', '#34333f', '#54535e', '#807f86'); T = b.s['torso'] * b.k + 3; tuft = lambda p, L: (shard(c, p, -30, L, 2.2, g, True), shard(c, p + (2.6, 0), 8, L * .8, 2.0, g, True)) if el == 'fire' else ([c.tube([p + (x, 1), p + (x * 1.6, -L * .6), p + (x * 1.2 + 1, -L)], [1.5, 1.3, 1.0], m, base=.7) for x in (-2.6, 0, 2.6)]) if el == 'water' else c.cloud([(p[0] + x, p[1] - y, r) for x, y, r in ((-3.6, 1, 3), (0, 3, 3.6), (3.4, 1, 2.8))], m, .62)
    def A(s, z): a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); n = np.array([u[1], -u[0]]); c.tube([a, e], [4.0 * z, 3.0 * z], st); c.tube([e, h], [3.2 * z, 4.2 * z], st); q = h + u * 1.5; c.poly([q - u * 5 * z + n * 3.6 * z, q + n * 5.6 * z, q + u * 4.6 * z + n * 3 * z, q + u * 4.4 * z - n * 3 * z, q - n * 5.6 * z, q - u * 5 * z - n * 3.4 * z], st, base=.6); c.tube([q - u * 2 * z + n * 2 * z, q + u * 1.4 * z, q - n * 3 * z], [.8, .9, .5], g, True)
    A('L', .8)
    for s in 'LR': a, k, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; c.tube([a, k, f], [4.2, 3.8, 3.8], st); shoe(c, b, s, st, 2.8, 4.6)
    c.poly([b.t(-11, T * .72), b.t(-7, T + 2), b.t(1, T + 3.6), b.t(8, T * .94), b.t(9, T * .56), b.t(5.4, -2), b.t(-5.4, -2), b.t(-9.4, T * .3)], st, curve=True, base=.6); c.tube([b.t(-5, T * .84), b.t(-1.6, T * .6), b.t(-3.4, T * .36), b.t(0, T * .1)], [.9, 1.0, .9, .4], g, True); c.tube([b.t(-1.6, T * .6), b.t(3, T * .5), b.t(5.4, T * .28)], [.9, .8, .4], g, True); tuft(b.t(-7, T * .98), 11)
    c.poly([b.h(-3.4, 0), b.h(4, -2), b.h(8.4, 1), b.h(7.6, 6), b.h(1, 8), b.h(-4, 5)], st, base=.72); c.tube([b.h(2, 3.6), b.h(8, 3)], [.9, .8], st[:2]); A('R', 1.15); tuft(b.J['armR'] + (-1, -3.4), 9)
    pl = ramp('#2c2a36', '#4c4a58', '#777584', '#a8a6b0', '#d0ced4') # slabs that have grown on it, and what lives between them
    for q in ([b.t(-10, T * .9), b.t(-6, T + 4), b.t(-1, T + 3), b.t(-3, T * .74), b.t(-9, T * .66)], [b.t(-1, T * .8), b.t(5, T * .92), b.t(8, T * .6), b.t(3, T * .5)], [b.t(-7, T * .5), b.t(-2, T * .56), b.t(-3, T * .2), b.t(-7, T * .24)], [b.t(0, T * .36), b.t(5, T * .4), b.t(5, T * .06), b.t(1, T * .04)]): c.poly(q, pl, base=.56)
    for s in 'LR': k, f = b.J['shin' + s], b.J['foot' + s]; c.poly([k + (-4.6, 2), k + (-3, -4), k + (3.4, -4.4), k + (5, 1.6), k + (1, 4)], pl, base=.54)
    a, h = b.J['armR'], b.J['handR']; c.poly([a + (-7, 2), a + (-6, -6), a + (0, -8.4), a + (6, -5), a + (6.6, 2), a + (0, 4)], pl, base=.56); u = b.unit(h - b.J['foreR']); n = np.array([u[1], -u[0]]); [c.poly([h + u * 1 + n * (k_ - 2), h + u * 7 + n * (k_ - 1.6), h + u * 7 + n * (k_ + 1.6), h + u * 1 + n * (k_ + 2)], pl[1:], base=.56) for k_ in (-4, 0, 4)]
    if el == 'fire': [c.tube([b.t(x0, T * y0), b.t(x1, T * y1)], [1.1, .8], g, True) for x0, y0, x1, y1 in ((-8, .6, -2, .72), (-2, .56, 0, .3), (3, .46, 7, .5))]; [shard(c, b.t(-9 + i * 3.4, T * (.96 + .06 * i)), -40 + i * 12, 9 - i, 2.2, g, True) for i in range(4)]
    elif el == 'water': [c.tube([b.t(-9 + i * 3, T * (.94 + .05 * i)), b.t(-13 + i * 3, T * (1.16 + .06 * i)), b.t(-11 + i * 3, T * (1.34 + .06 * i))], [2, 1.7, 1.1], ramp('#8c3a5a', '#c86a88', '#f0a8bc')) for i in range(3)]; [c.ball(b.t(x, T * y), 1.6, 1.5, g, True) for x, y in ((-5, .62), (2, .7), (3, .24))]
    else: c.cloud([(*b.t(-9 + i * 2.6, T * (.98 + .05 * math.sin(i * 2))), 3.4) for i in range(5)], m, .56); [c.tube([b.t(x, T * .5), b.t(x + 1, T * .3), b.t(x - 1, T * .1)], [1.2, .9, .4], m) for x in (-6, 0, 5)]


def keeper(c, b, w, el):
    """What a shrine sends when somebody has solved it: the shrine itself, stood up. Its roof across its shoulders, its gate for a chest, and the light still burning in it."""
    m, g = EL[el]; brute(c, b, w, el); T = b.s['torso'] * b.k + 3; rock, tile, gold = ramp('#24222e', '#454452', '#727080', '#a8a4ac', '#d8d2cc'), more(m), ramp('#6a3a18', '#b0702a', '#e6a83e', '#ffdc7e'); q = lambda x, y: b.t(x, T * y)
    c.poly([q(-6, .16), q(-6, .74), q(-2, .92), q(3, .92), q(7, .74), q(7, .16)], rock, base=.5); c.poly([q(-3.6, .18), q(-3.6, .62), q(.4, .8), q(4.6, .62), q(4.6, .18)], ramp('#08060c', '#100c18', '#1a1424')) # the gate
    for k in range(3): c.ball(q(.5, .36 + .1 * k + .02 * math.sin(w['ph'] * 2 + k)), 3.0 - k * .8, 3.4 - k * .8, g, True)
    [c.tube([q(x, .14), q(x, .72)], [1.2, 1.1], gold) for x in (-4.6, 5.6)]
    for lay, (y, wd, h) in enumerate(((1.0, 19, 6.5), (1.32, 12, 6))): # two roofs, turned up at the ends
        c.poly([q(-wd - 3, y + .16), q(-wd + 1, y), q(0, y - .06), q(wd - 1, y), q(wd + 3, y + .16), q(wd * .5, y + h / T * .8), q(0, y + h / T * 1.1), q(-wd * .5, y + h / T * .8)], tile[1:], base=.54); [c.tube([q(x, y - .02), q(x * .5, y + h / T * .86)], [.5, .4], np.array([tile[0]] * 2)) for x in np.linspace(-wd + 3, wd - 3, 7 - 2 * lay)]; c.tube([q(-wd - 3.4, y + .18), q(-wd + 1, y + .01), q(0, y - .05), q(wd - 1, y + .01), q(wd + 3.4, y + .18)], [.6, 1.0, 1.1, 1.0, .6], gold)
    c.tube([q(0, 1.56), q(0, 1.78)], [1.2, .5], gold); c.ball(q(0, 1.66), 1.7, 1.7, g, True)
    for x in (-17, 17): p0 = q(x, 1.02); s_ = 2.2 * math.sin(w['ph'] + x); c.tube([p0, p0 + (s_ * .4, 5)], [.4, .4], gold); c.ball(p0 + (s_, 7), 2.2, 2.7, g, True) # lanterns


def warden(c, b, w, el):
    """The boss: it kept the elements in balance, until it began to wear them. A robed judge with a broken halo."""
    m, g = EL[el]; k = b.k / 26; st, gold, robe = ramp('#1a1826', '#332f42', '#565064', '#8a828e'), ramp('#5a3c1c', '#96682a', '#cf9c40', '#f4d684'), ramp('#120e1c', '#221a30', '#382c48', '#544262'); T = b.s['torso'] * b.k + 4 * k; ph = w['ph']; H = np.array(b.J['hips']); lo = max(b.J['footR'][1], b.J['footL'][1]) + 1 * k; pull = w['cloth'] * .3 * k; cl = b.h(-1 * k, 6 * k)
    A_ = [math.radians(a) for a in range(-150, 91, 20)]; c.tube([cl + np.array([math.sin(a), -math.cos(a)]) * 17 * k for a in A_], [.9 * k] * len(A_), gold)
    for i, a in enumerate((-132, -96, -60, -24, 12, 48)): d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a))]); shard(c, cl + d * 16 * k, a, (12 if i % 2 else 8) * k, 1.8 * k, gold); c.ball(cl + d * 17 * k, 1.7 * k, 1.7 * k, g, True)
    def armw(s):
        a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); n = np.array([u[1], -u[0]]); c.tube([a, e, e + (h - e) * .5], [2.9 * k, 2.4 * k, 1.8 * k], st); v = np.array([-.3 - pull * .05, 1.]); c.poly([a + (e - a) * .55 + n * 2.4 * k, e + n * 2.6 * k, h - u * 2.5 * k + n * 2.4 * k, h - u * 3 * k + v * 9 * k, e + v * 6 * k], m, curve=True, base=.6); c.tube([h - u * 3.4 * k + n * 2 * k, h - u * 3.4 * k + v * 7.4 * k], [.8 * k, .5 * k], gold); c.tube([h - u * 3 * k, h], [1.7 * k, 2 * k], st); claws(c, h, u, k, 2.4 * k, 6 * k, st, 4)
        c.poly([a + (-5.6 * k, 2.4 * k), a + (-4.6 * k, -2.4 * k), a + (0, -4.6 * k), a + (4.8 * k, -2 * k), a + (5.4 * k, 2.6 * k)], gold, curve=True, base=.6); shard(c, a + (-2.6 * k, -2 * k), -34, 10 * k, 2 * k, gold)
    armw('L')
    for s in 'LR': shoe(c, b, s, st, 1.9 * k, 5 * k)
    f = lambda x, a_=1: math.sin(ph + x) * a_ * k; fr, bk = max(b.J['shinR'][0], b.J['shinL'][0], H[0] + 2 * k), min(b.J['shinR'][0], b.J['shinL'][0], H[0] - 2 * k)
    c.poly([b.t(3.4 * k, 1 * k), (fr + 3.4 * k, (H[1] + lo) / 2), (fr + 4.4 * k + f(0), lo - 2 * k), (fr - 2 * k, lo), ((fr + bk) / 2, lo - 2.4 * k), (bk - 5 * k - pull * .6, lo + f(1, .5)), (bk - 11 * k - pull + f(2), lo - 2 * k), (bk - 5 * k - pull * .5, (H[1] + lo) / 2), b.t(-3.6 * k, 1 * k)], robe, curve=True)
    c.poly([b.t(-.4 * k, 1 * k), b.t(3 * k, 1 * k), (fr + 2.4 * k + f(0), lo - 7 * k), (fr - .6 * k + f(1), lo - 4 * k), (fr - 3 * k + f(0), lo - 7.4 * k)], m, base=.56); c.tube([b.t(1.4 * k, 0), (fr - .5 * k + f(1), lo - 5 * k)], [.7 * k, .7 * k], gold)
    c.poly([b.t(-6 * k, T - .6 * k), b.t(-1 * k, T + 1.4 * k), b.t(5.6 * k, T), b.t(6.4 * k, T * .72), b.t(3.2 * k, T * .3), b.t(3.4 * k, 0), b.t(-3.6 * k, 0), b.t(-3.4 * k, T * .3), b.t(-6.4 * k, T * .7)], st, curve=True, base=.6); c.tube([b.t(-3.6 * k, 1 * k), b.t(3.6 * k, 1.4 * k)], [1.5 * k, 1.5 * k], gold); c.ball(b.t(2 * k, T * .66), 3.2 * k, 3.2 * k, gold); c.ball(b.t(2.2 * k, T * .66), 2.0 * k, 2.0 * k, g, True)
    c.poly([b.t(-6.4 * k, T * .9), b.t(-3 * k, T + 3 * k), b.t(3 * k, T + 2.4 * k), b.t(6 * k, T * .92), b.t(0, T * .84)], m, curve=True, base=.7); c.tube([b.J['neck'], b.h(0, 3 * k)], [1.7 * k, 1.7 * k], st)
    c.poly([b.h(-5 * k, 1 * k), b.h(-1 * k, -1 * k), b.h(3 * k, 0), b.h(4 * k, 10 * k), b.h(0, 13 * k), b.h(-5.4 * k, 9.6 * k)], robe, curve=True, base=.72); c.poly([b.h(.4 * k, -.6 * k), b.h(3.4 * k, -2.4 * k), b.h(5.6 * k, 2.6 * k), b.h(5.2 * k, 9.6 * k), b.h(1 * k, 10.4 * k)], gold, base=.6); c.poly([b.h(2 * k, 6.4 * k), b.h(5.2 * k, 6 * k), b.h(5.2 * k, 4.4 * k), b.h(2.4 * k, 4.6 * k)], g, True); armw('R')


def moth(c, b, w, el):
    """A night flyer. Ember wings, a ray's fins, or two torn leaves."""
    m, g = EL[el]; dark = m[:3] * .7; T = b.s['torso'] * b.k; C = b.t(0, T * .9); up = b.tup; f = math.sin(w['ph'] * 2) if w.get('cloth', 0) != 150 else -.9; rt = lambda L, a: np.array([-math.sin(math.radians(a)), -math.cos(math.radians(a))]) * L
    def wing(R, ram, z):
        a = 20 - f * 62 * z
        if el == 'water': c.poly([R + (3, 0), R + rt(12, a - 16), R + rt(23, a + 6), R + rt(14, a + 34), R + rt(9, a + 62), R + (-6, 2)], ram, curve=True, base=.62)
        elif el == 'grass': c.poly([R, R + rt(11, a - 26), R + rt(20, a - 14), R + rt(26, a + 4), R + rt(18, a + 24), R + rt(9, a + 34)], ram, curve=True, base=.64); c.tube([R, R + rt(13, a), R + rt(22, a + 2)], [.6, .5, .3], ram[:2] * .8); [c.tube([R + rt(8 + q * 5, a), R + rt(11 + q * 5, a + (16 if q % 2 else -16))], [.35, .25], ram[:2] * .8) for q in range(3)]
        else: c.poly([R, R + rt(15, a - 26), R + rt(24, a - 12), R + rt(19, a + 6), R + rt(22, a + 20), R + rt(14, a + 34), R + rt(12, a + 52)], ram, curve=False, base=.62); c.tube([R + rt(15, a - 24), R + rt(23, a - 12), R + rt(18.4, a + 6), R + rt(21, a + 20), R + rt(13.4, a + 34)], [.6, .8, .6, .8, .5], g, True)
    wing(C + (1, -2), dark, .85); c.tube([C + (5, 1), C, C + (-5, 2.4), C + (-10, 5 + f)], [3.0, 3.8, 2.8, .8], m); [c.tube([C + (x, -1.6), C + (x - .6, 4)], [.5, .5], dark) for x in (-2.6, -5)]
    if el == 'water': strand(c, C + (-9, 5), 76 + f * 12, 7, 2.4, 1.0, .3, m, 20, w['ph'])
    c.ball(C + (-9, 5 + f), 1.7, 1.5, g, True); c.ball(C + (6.4, .4), 3.6, 3.3, m, base=.66); c.tube([C + (8.4, 2), C + (11, 4.4)], [.9, .3], ramp('#a89a80', '#e0d4b4')); [c.tube([C + (7, -2), C + (10 + x, -6.4), C + (12 + x, -6)], [.5, .4, .3], m) for x in (-1.4, 1.2)]; wing(C + (0, -1.6), m, 1.0)


def drifter(c, b, w, el):
    """It hangs in the air and lets things fall: a brazier on chains, a jellyfish, a spore pod with its roots out."""
    m, g = EL[el]; dark = m[:3] * .7; T = b.s['torso'] * b.k; q = 1 + .09 * math.sin(w['ph']) + w.get('swell', 0); C = b.t(0, T * 1.7); ph = w['ph']; iron = ramp('#1a1820', '#322e3a', '#565060', '#86808c')
    if el == 'fire':
        [c.tube([C + (x * .7, 4), C + (x + math.sin(ph + x) * 1.2, 12), C + (x * .8 + math.sin(ph + x + 1) * 2, 20)], [.8, .7, .6], iron) for x in (-7, 0, 7)]; [c.ball(C + (x * .8 + math.sin(ph + x + 1) * 2, 21), 1.8, 1.8, iron) for x in (-7, 0, 7)]
        for x, L, r_ in ((-5, 9, 3.4), (4.6, 8, 3.2), (0, 15, 4.6)): strand(c, C + (x, 0), 180 + 7 * math.sin(ph + x), 5, L / 5 * q, r_, .3, ramp('#b8321c', '#f0702a'), 12, ph + x, 0, True)
        strand(c, C + (0, 0), 180, 4, 2.4 * q, 2.6, .3, g, 10, ph, 0, True); c.poly([C + (-11, -1), C + (11, -1), C + (8.6, 5.4), C + (4, 8), C + (-4, 8), C + (-8.6, 5.4)], iron, base=.6); c.tube([C + (-11.4, -1), C + (11.4, -1)], [1.3, 1.3], iron, base=.78); [c.tube([C + (x, 1.4), C + (x * .8, 5)], [.7, .6], g, True) for x in (-5, 0, 5)]
    elif el == 'water':
        [strand(c, C + (x, 3), math.sin(ph + x) * 12, 8, 2.5, 1.2, .4, dark if abs(x) > 4 else m, 16, ph + x) for x in (-7, -3.4, 0, 3.4, 7)]; c.poly([C + (-12 * q, 3), C + (-11 * q, -5), C + (-6 * q, -11 / q), C + (6 * q, -11 / q), C + (11 * q, -5), C + (12 * q, 3), C + (6, 5), C + (0, 3), C + (-6, 5)], m, curve=True, base=.62); c.ball(C + (0, -2.6), 4.2 * q, 3.4, g, True); c.tube([C + (-10.4 * q, 1.4), C + (0, .4), C + (10.4 * q, 1.4)], [.7, .9, .7], ramp('#86ccd0', '#c8ffff'))
    elif el == 'wind': # a bronze bell that nobody hung up
        br = ramp('#4a2c14', '#8a5a24', '#c8943c', '#f0cc70'); [strand(c, C + (x, 6), x * 4 + math.sin(ph + x) * 16, 9, 2.4, 1.5, .5, r_, 24, ph + x) for x, r_ in ((-7, m), (-2.4, ramp('#6c4088', '#a878bc', '#e0c0e4')), (2.4, m), (7, ramp('#6c4088', '#a878bc', '#e0c0e4')))]; c.poly([C + (-3.4, -11), C + (3.4, -11), C + (7 * q, -5), C + (8.6 * q, 3), C + (12 * q, 7), C + (-12 * q, 7), C + (-8.6 * q, 3), C + (-7 * q, -5)], br, curve=True, base=.6); c.tube([C + (-11.6 * q, 6.4), C + (11.6 * q, 6.4)], [1.3, 1.3], br, base=.76); c.tube([C + (-7.4 * q, -2), C + (7.4 * q, -2)], [.7, .7], br[:2]); c.ball(C + (0, -13), 2.4, 2.2, br); c.ball(C + (0, 1.4), 3, 2.6, g, True)
    else:
        [strand(c, C + (x, 5), x * 3 + math.sin(ph + x) * 9, 7, 2.4, 1.3, .4, ramp('#2b1f1a', '#4e382a', '#74563c'), 18, ph + x) for x in (-6, -2, 2, 6)]; c.ball(C + (0, -1), 10.4 * q, 9 * q, m); c.poly([C + (-13 * q, -2), C + (-8 * q, -11 * q), C + (0, -14 * q), C + (8 * q, -11 * q), C + (13 * q, -2), C + (0, -5)], ramp('#5a2430', '#8c3a40', '#bc6050', '#e09a78'), curve=True, base=.62); [c.ball(C + (x * q, y * q), r_, r_ * .8, ramp('#e8d8b0', '#fff6dc')) for x, y, r_ in ((-6, -7, 1.7), (0, -10.6, 1.9), (6, -6.6, 1.5))]; [c.ball(C + (x, 2 + abs(x) * -.12), 1.3, 1.3, g, True) for x in (-5, 0, 5)]


def toad(c, b, w, el):
    """All mouth and hind legs. It sits, then it is on you."""
    m, g = EL[el]; dark = m[:3] * .72; belly = ramp('#8a7a58', '#c4b080', '#ecdcb0'); hop = w.get('cloth', 6) > 30; k = max(b.J['footR'][1], b.J['footL'][1]) if not hop else b.J['hips'][1] + 9; H = np.array((b.J['hips'][0], k - 6.6 if not hop else b.J['hips'][1] + 1)); s = math.sin(w['ph'])
    def hind(x, r_): c.tube([H + (x - 3, 1), H + (x + 3, -3 + s), H + (x - 5, 3)], [4.2, 3.2, 1.8], r_) if not hop else c.tube([H + (x - 3, 0), H + (x - 8, 4), H + (x - 14, 6 + s)], [4, 2.8, 1.5], r_); f = H + ((x - 5, 0) if not hop else (x - 14, 0)); c.tube([(f[0], k - .6) if not hop else f + (0, 7), (f[0] + 6, k - .4) if not hop else f + (-5, 10)], [1.5, 1.2], r_)
    hind(-3, dark); c.poly([H + (-12, 0), H + (-9, -9), H + (0, -14), H + (9, -13), H + (15, -8), H + (15.6, -3), H + (11, 2.6), H + (0, 5), H + (-9, 4)], m, curve=True, base=.62); c.poly([H + (2, 3.6), H + (14.6, -2.6), H + (11, 3), H + (4, 5)], belly, curve=True); c.ball(H + (9, 1), 4.4 + s * .5, 3 + s * .5, g, True); c.tube([H + (3, -3.6), H + (9, -2.6), H + (15.4, -5)], [.5, .6, .5], dark[:2] * .6)
    c.ball(H + (7.6, -13), 3.2, 2.8, m, base=.72)
    if el == 'fire': [shard(c, H + (x, y), a, L, 2.2, g, True) for x, y, a, L in ((-8, -7, -46, 7), (-3, -11.4, -24, 9), (2.4, -12.6, -6, 7))]
    elif el == 'water': c.poly([H + (-11, -4), H + (-15, -12), H + (-8, -11), H + (-6, -18), H + (0, -13), H + (3, -18), H + (5, -12)], m, base=.86)
    elif el == 'wind': [c.poly([H + (x + 1.6, y + 1), H + (x - 1, y - 7), H + (x - 6, y - L), H + (x - 5, y - 4), H + (x - 2, y + 1)], ramp('#6e6284', '#a898ac', '#ece0d4', '#ffffff'), base=.58) for x, y, L in ((-7, -6, 11), (-3, -10, 13), (1, -12, 12), (5, -12, 9))]
    else: [(c.tube([H + (x, y), H + (x - .4, y - h_)], [1.1, .9], belly), c.poly([H + (x - r_, y - h_ + 1), H + (x - r_ * .6, y - h_ - 2.4), H + (x + r_ * .6, y - h_ - 2.4), H + (x + r_, y - h_ + 1)], ramp('#8c3a40', '#bc6050', '#e09a78'), curve=True, base=.66)) for x, y, h_, r_ in ((-8, -6, 4, 3.4), (-2, -11, 6, 4.4), (3.4, -12, 3, 2.8))]
    c.tube([H + (8, 1), H + (10, 5), (H[0] + 9 + (6 if hop else 0), k - 1 if not hop else H[1] + 7)], [2.4, 1.8, 1.3], m); hind(2, m)


def shell(c, b, w, el):
    """A walking wall. Nothing gets through the front of it; come from behind, or from above."""
    m, g = EL[el]; skin = ramp('#4a4034', '#75664e', '#a08e6a'); H = np.array(b.J['hips']) + (b.J['torso'][0] - b.J['hips'][0], 0); k = max(b.J['footR'][1], b.J['footL'][1]); s = math.sin(w['ph']); st = ramp('#1c1b25', '#34333f', '#54535e', '#807f86'); t_ = b.tup[0] * 10
    [c.tube([H + (x, 2), (H[0] + x + (s if q else -s) * 2.4, k - 1.4)], [2.8, 2.4], skin * (.72 if q else 1)) for x, q in ((-8, 1), (4, 1), (-5, 0), (8, 0))]; c.tube([H + (8, -1), H + (15 + t_, -2 + s * .4), H + (19 + t_, -1)], [3.4, 3.2, 2.2], skin); c.tube([H + (17 + t_, .8), H + (20 + t_, .4)], [.4, .4], skin[:2] * .6)
    dome = [H + (-16, 3), H + (-15, -8), H + (-8, -17), H + (2, -19), H + (10, -14), H + (14, -5), H + (14, 3)]; c.poly(dome, {'fire': st, 'water': m, 'grass': ramp('#241a18', '#3e2c24', '#604636', '#8a6a4e'), 'wind': ramp('#4c4460', '#7c7290', '#b0a4b0', '#e4d8d0')}[el], curve=True, base=.6)
    if el == 'fire': [c.tube([H + p for p in P], [.9] * (len(P) - 1) + [.4], g, True) for P in (((-12, -4), (-7, -8), (-8, -14)), ((-7, -8), (0, -7), (3, -14)), ((0, -7), (5, -1)))]
    elif el == 'water': c.tube([H + (math.cos(a) * (13 - a * 1.7) - 1, -6 - math.sin(a) * (10 - a * 1.3)) for a in np.linspace(.2, 6.6, 18)], [1.0] * 17 + [.5], m[:2]); [c.tube([H + (x, y), H + (x - 1, y - 5), H + (x + 1, y - 7)], [1.3, 1.1, .8], ramp('#8c3a5a', '#c86a88', '#f0a8bc')) for x, y in ((-7, -15), (-2, -18), (3, -17))]
    elif el == 'wind': [c.poly([H + (x + 2, y), H + (x - 5, y - 9), H + (x - 11, y - 11), H + (x - 5, y - 2)], ramp('#6e6284', '#a898ac', '#ece0d4', '#ffffff'), base=.56) for x, y in ((8, -12), (2, -16), (-4, -15), (-10, -9))]; c.tube([H + (-13, -2), H + (-4, -6), H + (6, -4), H + (12, -1)], [.8, 1, 1, .8], ramp('#b0702a', '#e6a83e', '#ffdc7e'))
    else: [c.tube([H + (x, -1), H + (x + .6, -9), H + (x + 2.4, -15)], [.6, .6, .4], ramp('#241a18', '#3e2c24')) for x in (-10, -4, 2)]; c.cloud([(H[0] + x, H[1] + y, r_) for x, y, r_ in ((-10, -14, 3.6), (-4, -18, 4.2), (3, -18, 3.4))], m, .62)
    c.poly([H + (11, -17), H + (17 + t_ * .5, -14), H + (19 + t_ * .5, -4), H + (17 + t_ * .5, 4), H + (12, 5), H + (13.6, -5)], st if el != 'fire' else m, curve=True, base=.7); c.tube([H + (15.4 + t_ * .5, -11), H + (17 + t_ * .5, -4), H + (15.4 + t_ * .5, 1)], [.9, 1.1, .9], g, True)


# ---------------------------------------------------------------- filming
HA = dict(px=31, torso=.44, sh=.2, upper=.27, fore=.29, hip=.1, thigh=.39, shin=.4, foot=.06, head=.16, hs=.86, lift=.85)   # compact, broad
HM = dict(px=32.5, torso=.5, sh=.11, upper=.31, fore=.32, hip=.06, thigh=.5, shin=.52, foot=.05, head=.16, hs=.84, lift=1.1)    # tall, narrow
HK = dict(px=32, torso=.46, sh=.145, upper=.27, fore=.29, hip=.07, thigh=.45, shin=.47, foot=.05, head=.16, hs=.84, lift=1.05)    # long, light
HL = dict(px=28, torso=.5, sh=.2, upper=.24, fore=.26, hip=.12, thigh=.25, shin=.25, foot=.09, head=.2, hs=.98, lift=.55, neck=.03)  # small, round
HERO_MOVES = lambda own: {'idle': 12, 'run': 16, 'sprint': 12, 'air': 11, 'roll': 12, 'skid': 6, 'land': 6, 'dash': 6, 'hurt': 5, 'fall': 10, 'victory': 12, 'transform': 22, **own}
CAST = dict(
    ashka=(ashka, HA, 'ashka', (150, 130), HERO_MOVES(dict(air1=11, air2=14, air3=13, air4=16, punch1=11, punch2=11, upper=12, knee=11, backfist=13, kick=15, axe=16, dive=8, blast=15, comet=13, fly=10, hover=12, turn=9))), maren=(maren, HM, 'maren', (170, 136), HERO_MOVES(dict(air1=12, air2=15, air3=12, air4=16, whip1=12, whip2=12, lance=12, twirl=16, crash=16, spin=16, dive=8, raise_=16, carve=10, turn=10))),
    linden=(linden, HL, 'linden', (150, 118), HERO_MOVES(dict(air1=11, air2=15, air3=13, air4=16, cast1=11, sweep=12, whirl=16, slam=16, dive=8, plant=16, perch=10, glide=10, turn=10))),
    kestrel=(kestrel, HK, 'kestrel', (176, 140), HERO_MOVES(dict(air1=11, air2=14, air3=12, air4=16, fan1=11, fan2=11, gyre=16, loft=13, gale=16, dive=8, raise_=14, soar=10, turn=10))),)
IMP = dict(px=22, torso=.38, sh=.17, upper=.26, fore=.3, hip=.1, thigh=.24, shin=.24, foot=.07, head=.2); SPIT = dict(px=22, torso=.5, sh=.3, upper=.2, fore=.22, hip=.16, thigh=.22, shin=.24, foot=.06, head=.1)
BRUTE = dict(px=30, torso=.6, sh=.3, upper=.44, fore=.46, hip=.13, thigh=.38, shin=.38, foot=.12, head=.3, view=38, neck=.12); WARD = dict(px=62, torso=.5, sh=.24, upper=.4, fore=.42, hip=.09, thigh=.44, shin=.44, foot=.06, head=.18, view=34, neck=.06, hs=.84, line=0)
for e in EL:
    f = lambda fn, e=e: (lambda c, b, w: fn(c, b, w, e))
    CAST['imp_' + e] = (f(imp), IMP, 'imp', (84, 64), dict(idle=8, run=12, windup=9, claw=9, hurt=3, stunned=6, fall=6)); CAST['spitter_' + e] = (f(spitter), SPIT, 'imp', (84, 68), dict(idle=8, run=12, spit=14, hurt=3, stunned=6, fall=6))
    CAST['brute_' + e] = (f(brute), BRUTE, 'titan', (150, 120), dict(idle=8, run=12, smash=18, hurt=3, stunned=6, fall=7)); CAST['warden_' + e] = (f(warden), WARD, 'titan', (270, 220), dict(idle=8, run=10, smash=14, swipeR=11, swipeL=11, roar=11, stunned=6, fall=9))


for e in EL: CAST['keeper_' + e] = ((lambda e: lambda c, b, w: keeper(c, b, w, e))(e), {**BRUTE, 'px': 38}, 'titan', (210, 170), dict(idle=8, run=12, smash=18, roar=11, hurt=3, stunned=6, fall=7))
SMALL = dict(px=22, torso=.5, sh=.2, upper=.2, fore=.2, hip=.12, thigh=.2, shin=.2, foot=.05, head=.1)
for e in EL:
    f = lambda fn, e=e: (lambda c, b, w: fn(c, b, w, e))
    CAST['moth_' + e] = (f(moth), SMALL, 'imp', (90, 72), dict(idle=8, run=8, dive=6, hurt=3, stunned=6, fall=6)); CAST['drifter_' + e] = (f(drifter), SMALL, 'imp', (76, 84), dict(idle=10, run=10, spit=12, hurt=3, stunned=6, fall=6))
    CAST['toad_' + e] = (f(toad), SMALL, 'imp', (90, 64), dict(idle=8, run=10, leap=9, hurt=3, stunned=6, fall=6)); CAST['shell_' + e] = (f(shell), SMALL, 'imp', (100, 70), dict(idle=8, run=12, bash=13, hurt=3, stunned=6, fall=6))


CAST['linden'][4].update(lash=13, thorns=14)
# ---- and with the other two things each of them can carry: <hero>_2 and <hero>_3. Whatever is left out here is taken from the plain sheet's list
MORE = {'ashka_2': dict(sweep=13, crash=16, gale=16, slam=16), 'ashka_3': dict(whip1=12, whip2=12, twirl=16, spin=16, crash=16), 'maren_2': dict(loft=13, sweep=13, thorns=14), 'maren_3': dict(fan1=11, fan2=11, gyre=16, loft=13), 'linden_2': dict(crash=16, upper=12), 'linden_3': dict(gale=16, whip1=12, upper=12), 'kestrel_2': {}, 'kestrel_3': dict(lance=12, twirl=16, sweep=13)}
for h_ in MORE: fn, sp, st_, sz, mv = CAST[h_[:-2]]; CAST[h_] = ((lambda fn, k: lambda c, b, w: fn(c, b, {**w, 'arms': k}))(fn, int(h_[-1]) - 1), sp, st_, (sz[0] + 50, sz[1] + 40), {**mv, **MORE[h_]})  # these two he can do any day
# ---- the same four with nothing held back: no larger, only more so. Their own moves, and some they have only then
POWER = {'ashka': dict(flurry=14, wheel=15, burst=14, meteor=17), 'maren': dict(ribbon=14, rain=15, serpent=15, undertow=17), 'linden': dict(waltz=17, oak=17), 'kestrel': {}}
for h_ in POWER:
    fn, sp, st_, sz, mv = CAST[h_]; CAST[h_ + '_x'] = ((lambda fn: lambda c, b, w: fn(c, b, {**w, 'power': 1}))(fn), sp, st_, (sz[0] + 64, sz[1] + 52), {**mv, **POWER[h_], 'roar': 14})


def lerp(a, b, k): return tuple(p + (q - p) * k for p, q in zip(a, b))
def base(stance, n, i, kind, floaty):
    st = {**clips.STANCE['idle'], **clips.STANCE[stance]}
    for q, f in (('torso', 1.0), ('hips', 1.0)):
        if q in st: st[q] = (st[q][0], st[q][1] * f, st[q][2])
    if stance == 'titan': st.update(legR=(-26, 0, -4), shinR=(26, 0, 0), legL=(20, 0, 4), shinL=(14, 0, 0), armR=(-24, 0, -16), armL=(-46, 0, 20), foreR=(-34, 0, 0), foreL=(-50, 0, 0))
    if stance == 'imp': st.update(legL=(18, 0, 6))
    ph = 2 * math.pi * i / n; s, c = math.sin(ph), math.cos(ph)
    if kind == 'run':
        q = lambda v: max(0, v) ** 1.3; p = dict(legR=(-8 - 54 * s, 0, 0), legL=(-8 + 54 * s, 0, 0), shinR=(12 + 84 * q(math.cos(ph + .35)), 0, 0), shinL=(12 + 84 * q(-math.cos(ph + .35)), 0, 0), armR=(58 * s, 0, -8), armL=(-58 * s, 0, 8), foreR=(-70 + 18 * s, 0, 0), foreL=(-70 - 18 * s, 0, 0), torso=(21, 30 * s, 0), hips=(0, -14 * s, 0), head=(-14, -20 * s, 0), root=(0, abs(math.cos(ph + .3)) * .12 - .07, 0))
        if stance == 'titan': p = {a: tuple(x * .72 for x in v) if a != 'root' else v for a, v in p.items()}
        if stance == 'linden': p['armR'] = (-22 + 14 * s, 0, -44); p['foreR'] = (-56, 0, 0)
    else:
        p = dict(st); p['torso'] = lerp(p.get('torso', (0, 0, 0)), (p.get('torso', (0, 0, 0))[0] + 3 * s, p.get('torso', (0, 0, 0))[1], 0), 1); p['armR'] = tuple(np.add(p['armR'], (3 * c, 0, 0))); p['armL'] = tuple(np.add(p['armL'], (3 * c, 0, 0))); p['root'] = tuple(np.add(p.get('root', (0, 0, 0)), (0, s * .014, 0)))
    if floaty: p['root'] = (0, .22 + .07 * s, 0)
    return p, ph


def sprint(who, n, i):
    """Flat out, each in their own way: Ashka is thrown forward by the fire in her palms, Maren rides a wave, Linden stands on a running root."""
    ph = 2 * math.pi * i / n; s, c = math.sin(ph), math.cos(ph); w = dict(ph=ph, cloth=84, hair=66, front=44)
    if who == 'ashka':
        q = lambda v: max(0, v) ** 1.2; return dict(torso=(52, 22 * s, 0), hips=(0, -12 * s, 0), head=(-44, -12 * s, 0), legR=(-14 - 66 * s, 0, 0), legL=(-14 + 66 * s, 0, 0), shinR=(10 + 104 * q(math.cos(ph + .4)), 0, 0), shinL=(10 + 104 * q(-math.cos(ph + .4)), 0, 0),
            armR=(16 + 5 * s, 0, -16), armL=(20 - 5 * s, 0, 16), foreR=(-6, 0, 0), foreL=(-6, 0, 0), root=(0, abs(math.cos(ph + .3)) * .1 - .12, .1)), w
    if who == 'maren':
        return dict(hips=(0, -34, 0), torso=(16 + 4 * s, 10, 0), head=(-10, 20, 0), legR=(-46 - 4 * c, 0, -10), shinR=(62 + 6 * c, 0, 0), legL=(26 + 3 * c, 0, 16), shinL=(44 + 6 * c, 0, 0), armR=(-84 + 9 * s, 0, -20), foreR=(-14 + 8 * c, 0, 0), armL=(56 + 8 * c, 0, 34), foreL=(-16, 0, 0), root=(0, -.2 + .025 * s, 0)), {**w, 'cloth': 74, 'hair': 58}
    if who == 'kestrel': # skating on it, side on, one leg trailing, both fans held back like wings
        return dict(hips=(0, -20, 0), torso=(38 + 3 * s, 10, 0), head=(-30, 8, 0), legR=(-62 - 5 * c, 0, -6), shinR=(70 + 6 * c, 0, 0), legL=(42 + 4 * c, 0, 8), shinL=(24 + 5 * c, 0, 0), armR=(44 + 6 * s, 0, -52), armL=(44 - 6 * s, 0, 52), foreR=(-8, 0, 0), foreL=(-8, 0, 0), root=(0, -.16 + .03 * s, .04)), {**w, 'cloth': 88, 'hair': 74}
    return dict(torso=(30 + 3 * s, 0, 0), head=(-26, 0, 0), legR=(-58 - 4 * c, 0, -6), shinR=(76 + 5 * c, 0, 0), legL=(18, 0, 8), shinL=(56 + 5 * c, 0, 0), armR=(-66 + 4 * s, 0, -8), foreR=(-24, 0, 0), armL=(54 + 10 * s, 0, 30), foreL=(-30, 0, 0), root=(0, -.22 + .02 * s, 0)), {**w, 'cloth': 70, 'hair': 54, 'staff': 64}


def aloft(who, move, n, i):
    if move == 'soar': ph = 2 * math.pi * i / n; s, c = math.sin(ph), math.cos(ph); return dict(tumble=1, hips=(62, 0, 0), torso=(8 + 2 * s, 0, 0), head=(-58, 0, 0), armR=(6 + 5 * s, 0, -84), armL=(6 + 5 * s, 0, 84), foreR=(-8, 0, 0), foreL=(-8, 0, 0), legR=(6 + 4 * s, 0, -4), shinR=(14, 0, 0), legL=(2 - 4 * s, 0, 4), shinL=(26 + 5 * c, 0, 0), root=(0, .06 + .03 * s, 0)), dict(ph=ph, cloth=92, hair=80, front=-30)
    """How each of them stays up: Ashka lies along her own fire, or stands on it; Maren carves up the face of her wave; Linden kneels on his root, or hangs under his hat."""
    ph = 2 * math.pi * i / n; s, c = math.sin(ph), math.cos(ph); w = dict(ph=ph, cloth=84, hair=66, front=44)
    if move == 'fly': return dict(tumble=1, hips=(58, 0, 0), torso=(14 + 2 * s, 0, 0), head=(-62, 0, 0), armR=(18 + 4 * s, 0, -18), armL=(18 - 4 * s, 0, 18), foreR=(-4, 0, 0), foreL=(-4, 0, 0), legR=(4 + 7 * s, 0, -3), shinR=(16 + 6 * c, 0, 0), legL=(4 - 7 * s, 0, 3), shinL=(16 - 6 * c, 0, 0), root=(0, .1 + .02 * s, .1)), {**w, 'cloth': 92, 'hair': 74, 'front': -40}
    if move == 'hover': return dict(hips=(4, 0, 0), torso=(6 + 3 * s, 0, 0), head=(-6, 0, 0), armR=(26 + 4 * c, 0, -36), armL=(20 - 4 * c, 0, 36), foreR=(-8, 0, 0), foreL=(-8, 0, 0), legR=(-34 + 5 * s, 0, 0), shinR=(58 + 6 * c, 0, 0), legL=(8 - 4 * s, 0, 0), shinL=(28 + 5 * c, 0, 0), root=(0, .08 + .03 * s, 0)), {**w, 'cloth': 30 + 14 * s, 'hair': 34 + 12 * s, 'front': 20}
    if move == 'carve': return dict(hips=(0, -34, 0), torso=(-8 + 3 * s, 10, 0), head=(-4, 20, 0), legR=(-62 - 4 * c, 0, -10), shinR=(60 + 6 * c, 0, 0), legL=(10 + 3 * c, 0, 16), shinL=(56 + 6 * c, 0, 0), armR=(-126 + 9 * s, 0, -30), foreR=(-10, 0, 0), armL=(30 + 8 * c, 0, 60), foreL=(-10, 0, 0), root=(0, -.16 + .025 * s, 0)), {**w, 'cloth': 62, 'hair': 48}
    if move == 'perch': return dict(torso=(14 + 2 * s, 0, 0), head=(-10, 0, 0), legR=(-84, 0, -4), shinR=(100, 0, 0), legL=(-10, 0, 6), shinL=(82, 0, 0), armR=(-34, 0, -46), foreR=(-46, 0, 0), armL=(-52, 0, 8), foreL=(-20, 0, 0), root=(0, -.32 + .012 * s, 0)), {**w, 'cloth': 14 + 6 * s, 'hair': 10, 'front': 10, 'staff': -22}
    return dict(torso=(4 + 5 * s, 0, 0), head=(-8, 0, 0), armR=(-172, 0, -20), armL=(-172, 0, 20), foreR=(-6, 0, 0), foreL=(-6, 0, 0), legR=(-16 + 12 * s, 0, 0), shinR=(26, 0, 0), legL=(8 + 12 * s, 0, 0), shinL=(30, 0, 0), root=(0, 0, 0)), {**w, 'cloth': 40 + 16 * s, 'hair': 50, 'front': 10, 'staff': 84}  # glide


SPINS = ('spin', 'backfist', 'twirl', 'whirl', 'air2'); STAFF = dict(sweep=(-30, 96, 60), whirl=(80, 92, 60), slam=(-60, 104, 80), turn=(4, 0, 50), lash=(-40, 96, 60), thorns=(0, 6, 8), waltz=(90, 90, 20), oak=(0, 4, 6)); SPINS = (*SPINS, 'ribbon', 'waltz', 'wheel', 'gyre')
def pose(stance, move, i, n, floaty):
    """The pose, and how hair and cloth are blown, for frame i of n."""
    if move in ('idle', 'run'):
        p, ph = base(stance, n, i, move, floaty); r = move == 'run'; return p, dict(ph=ph, cloth=58 if r else 6, hair=36 if r else 0, front=26 if r else 0, staff=-24 if stance == 'linden' else 8)
    st, _ = base(stance, 8, 0, 'idle', floaty)
    if move == 'sprint': return sprint(stance, n, i)
    if move in ('fly', 'hover', 'carve', 'perch', 'glide', 'soar'): return aloft(stance, move, n, i)
    clip = move + '_' + stance if move in ('turn', 'air1', 'air2', 'air3', 'air4') else move
    K = clips.ALL[clip.rstrip('_')]['keys']; t = i / max(1, n - 1); t0 = t; j = max([q for q in range(len(K)) if K[q][0] <= t + 1e-6]); a = K[j]; b = K[min(j + 1, len(K) - 1)]; e = 0 if b[0] <= a[0] else (t - a[0]) / (b[0] - a[0]); e = e if move in ('air', 'roll', 'turn') else 1 - (1 - e) ** 2.4; p = dict(st)
    for q in set(a[1]) | set(b[1]): p[q] = lerp(a[1].get(q, b[1].get(q)), b[1].get(q, a[1].get(q)), e)
    if move not in SPINS and move != 'turn':
        for q, f in (('torso', .9), ('hips', .9)):
            if q in p: p[q] = (p[q][0], p[q][1] * f, p[q][2])
    if floaty: p['root'] = tuple(np.add(p.get('root', (0, 0, 0)), (0, .22, 0)))
    if move == 'air': return p, dict(ph=t * 5, cloth=16 + 100 * t, hair=-14 + 100 * t, front=36 - 26 * t)
    if move == 'roll': p['tumble'] = 1; return p, dict(ph=t * 9, cloth=70, hair=70, front=0)
    if move == 'skid': return p, dict(ph=t * 6, cloth=-40 + 50 * t, hair=-50 + 60 * t, front=50 - 40 * t)
    if move in ('axe', 'wheel') or move == 'air3' and stance == 'ashka' or move == 'air4' and stance == 'linden': p['tumble'] = 1
    if move[:3] == 'air' and move[3:].isdigit(): v = math.sin(t * math.pi); q = {('linden', '1'): (-30, 120, 100), ('linden', '2'): (90, 90, 60), ('linden', '3'): (0, 0, 20), ('linden', '4'): (-90, 130, 110)}.get((stance, move[3:]), (8, 8, 8)); return p, dict(ph=t * 9, cloth=26 + 58 * v, hair=14 + 46 * v - 22 * max(0, t - .7) / .3, front=-10 + 34 * v, staff=q[0] + (q[1] - q[0]) * min(1, t / .4) if t < .4 else q[1] + (q[2] - q[1]) * (t - .4) / .6)
    if move == 'turn': return p, dict(ph=t * 8, cloth=110 - 40 * t, hair=100 - 40 * t, front=-20 + 50 * t, staff=STAFF['turn'][0])
    if move == 'dive': return p, dict(ph=t * 6, cloth=150, hair=130, front=-60, staff=170)
    air = move in ('dash', 'kick', 'comet', 'knee', 'upper', 'axe', 'crash') or move in SPINS; q = STAFF.get(move, (8, 8, 8)); v = math.sin(t * math.pi)
    return p, dict(ph=t * 6, cloth=(70 if air else 34 if move not in ('fall', 'stunned', 'windup') else 4) * (v * .7 + .3), hair=(60 if air else 22) * v, front=14 * v, swell=(.16 * min(1, t / .6) if t < .66 else -.1) if move == 'spit' else 0, staff=q[0] + (q[1] - q[0]) * min(1, t / .42) if t < .42 else q[1] + (q[2] - q[1]) * (t - .42) / .58)


FOES_ = ('imp', 'spitter', 'brute', 'moth', 'drifter', 'toad', 'shell', 'warden', 'keeper')
class Beastly(Fine):
    """The fine brush for everything that is not a hero: it knows by a colour what a thing is made of, and lifts it out of the dark a little."""
    LIFT = 1.24
    def _as(self, ram, glow):
        ram = np.asarray(ram, float)
        if glow or len(ram) < 2: self.tex = None; return ram
        q = ram[len(ram) // 2]; hi, lo = q.max(), q.min(); sat = (hi - lo) / max(1, hi); r, g, b = q
        self.tex = 'stone' if sat < .2 else 'bone' if r > 140 and r > b * 1.2 and g > b * 1.1 and g > r * .74 else 'iron' if r > g > b * 1.6 and r > 110 and g > r * .55 else 'cloth' if hi < 90 and b > g else 'scale' if b >= r or r > g * 1.5 else 'leaf' if g >= r else 'bark'
        if len(ram) > 2: return np.clip(more(ram) * (self.LIFT if not (g > r and g > b) else 1.0) + 4, 0, 255)
        return ram
    def _small(self, r): self.tex = self.tex if r > 1.5 else None
    def tube(self, pts, radii, ram, glow=False, base=.52, light=None): ram = self._as(ram, glow); self._small(max(radii)); super().tube(pts, radii, ram, glow, base)
    def limb(self, a, b, ra, rb, ram, glow=False, **q): q.pop('light', None); q.pop('bulge', None); self.tube([a, b], [ra, rb], ram, glow, **q)
    def ball(self, c, rx, ry, ram, glow=False, **q): ram = self._as(ram, glow); self._small(max(rx, ry)); super().ball(c, rx, ry, ram, glow, **q)
    def poly(self, pts, ram, glow=False, **q): super().poly(pts, self._as(ram, glow), glow, **q)
    def cloud(self, balls, ram, base=.5): ram = self._as(ram, False); self.tex = 'moss'; super().cloud(balls, ram, base)
def paint(who, p, wind, w, h, foot=6, x=.44):
    """One picture of someone, as (lit, shining)."""
    draw, size, *_ = CAST[who]; c = (Beastly if who.split('_')[0] in FOES_ else Canvas)(w, h); c.thin, c.wide, c.reach = size.get('thin', (1, 1, 1)); draw(c, Body(size, p, w * x, h - foot), wind); c.finish(); return c.image(), c.glow_image()


def pack(ims, ax, ay):
    """Frames cut to what is in them and laid in rows: one sheet, and for each frame its x, y, w, h and where it sits from the feet."""
    cut = [(im.getbbox() or (0, 0, 1, 1)) for im in ims]; order = sorted(range(len(ims)), key=lambda i: cut[i][1] - cut[i][3]); x = y = row = 0; at = {}; W = 2048
    for i in order:
        w, h = cut[i][2] - cut[i][0], cut[i][3] - cut[i][1]
        if x + w + 2 > W: x = 0; y += row; row = 0
        at[i] = (x + 1, y + 1); x += w + 2; row = max(row, h + 2)
    S = Image.new('RGBA', (W, y + row)); fr = []
    for i, im in enumerate(ims): b = cut[i]; S.paste(im.crop(b), at[i]); fr.append([*at[i], b[2] - b[0], b[3] - b[1], b[0] - ax, b[1] - ay])
    b = S.getbbox() or (0, 0, 1, 1); return S.crop((0, 0, b[2] + 1, b[3] + 1)), fr


def film(who):
    _, size, stance, (w, h), moves = CAST[who]; A, B, info = [], [], {}
    for mv, cnt in moves.items():
        info[mv.rstrip('_')] = [len(A), cnt]
        for i in range(cnt): a, b = paint(who, *pose(stance, mv, i, cnt, False), w, h); A.append(a); B.append(b)
    ax, ay = round(w * .44 * ART), (h - 6) * ART; a, fa = pack(A, ax, ay); b, fb = pack(B, ax, ay)
    a.save(f'{OUT}/{who}.png', optimize=True); b.save(f'{OUT}/{who}_glow.png', optimize=True); return dict(moves=info, art=ART, lit=fa, shine=fb)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); want = sys.argv[1:] or list(CAST); path = f'{OUT}/sprites.json'; info = json.load(open(path)) if os.path.exists(path) else {}
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        for who, r in zip(want, ex.map(film, want)): info[who] = r
    json.dump(info, open(path, 'w'), separators=(',', ':')); print(len(want), 'sheets', sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT)) // 1024, 'KB')
