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
    skin, coat, dark, iron, gold = auto('#b97a50'), ramp('#4a1420', '#7c1f22', '#b03426', '#d9543a'), ramp('#1c1622', '#2c2230', '#44323e', '#5e4650'), ramp('#2a2c3a', '#454a5c', '#6c7488', '#a2acba', '#d8dde0'), ramp('#6a3a18', '#b0702a', '#e6a83e', '#ffdc7e'); hair = ramp('#7c1a16', '#b82c16', '#e4561c', '#f88c2a', '#ffc04a'); hot = ramp('#ff9a2e', '#ffc650', '#ffe894'); T = b.s['torso'] * b.k + 1.6
    def limb_leg(s):
        b.far(c, 'shin' + s); a, k, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; m = k + (f - k) * .52; c.tube([k, f], [2.0, 1.8], gold); shoe(c, b, s, dark, 2.0, 4.4); c.tube([a, a + (k - a) * .55, k, m], [3.6, 4.6, 4.5, 2.6], dark); c.tube([m - b.unit(f - k) * .3, m + b.unit(f - k) * .9], [2.5, 2.3], coat); b.near(c)
    def gaunt(s):
        b.far(c, 'hand' + s); a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); L = np.hypot(*(h - e)); n = np.array([u[1], -u[0]]); c.tube([a, a + (e - a) * .4, e], [2.7, 3.0, 2.3], skin)
        if L < 4.5: c.ball(e + (h - e) * .3, 4.0, 4.0, iron); c.ball(h, 3.9, 3.8, iron, base=.64); c.tube([h - (2, .6), h + (2, .6)], [.7, .7], gold); b.near(c); return  # pointing at us: all fist
        c.tube([e + u * .4, e + u * min(3.4, L * .5), h - u * .6], [2.6, 3.8, 3.4], iron); c.tube([e + u * .2 - n * 2.4, e + u * .2 + n * 2.4], [.9, .9], gold); c.tube([h, h + u * 1.8], [3.4, 3.0], iron); c.tube([e + (h - e) * .5 - n * 1.7, e + (h - e) * .5 + n * 1.7], [.6, .6], G, True); c.tube([h + u * 2.8 - n * 1.9, h + u * 2.8 + n * 1.9], [.9, .9], gold); b.near(c)
    away = b.sees('torso', 0, 1) < -.1; fa, na = b.order('hand'); fl, nl = b.order('foot')
    tail = lambda: strand(c, b.T(1.5, 3, -3.2), w['cloth'] * .9 + 14, 7, 2.3, 2.5, 1.2, coat, 13, w['ph'])
    if not away: tail()
    gaunt(fa); limb_leg(fl)
    mane = lambda L, inner: [(strand(c, b.H(x, u, z), a + (92 - a) * min(1, w['hair'] / 80) if w['hair'] > 0 else a + w['hair'] * .5, n, 2.2, r, .4, hair, 15, w['ph'] + u + x), strand(c, b.H(x, u, z), a + (92 - a) * min(1, w['hair'] / 80) if w['hair'] > 0 else a + w['hair'] * .5, n - 3, 2.1, r * .42, .4, hot, 15, w['ph'] + u + x, 0, True) if inner else None) for x, u, z, a, n, r in L]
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
    if away: mane(behind, True)
    gaunt(na); q = b.J['arm' + na]; b.far(c, 'arm' + na); c.ball(q + (0, .2), 4.0, 3.2, coat, base=.66); b.near(c)


def maren(c, b, w):
    """Water: tall and very still, a tide-singer. A long gown that moves like a slow wave, wide sleeves, hair to her waist."""
    skin, gown, deep, foam, aqua = auto('#7c4c34'), ramp('#173a62', '#1f5688', '#2f7cae', '#58a8cc', '#9ad6e2'), ramp('#0e1838', '#16264e', '#213a6c', '#335488'), ramp('#7ea6b4', '#b4d2d8', '#e0f0ee', '#ffffff'), ramp('#1f7488', '#3fa6b4', '#7cd8d6', '#c8fbf2'); hair = ramp('#0e1230', '#182046', '#26356a', '#3c5594'); glow = ramp('#8df0ff', '#d4fcff', '#ffffff')
    fl = lambda k, a=1.: math.sin(w['ph'] * 1.0 + k) * a; blow = w['cloth'] * .11; T = b.s['torso'] * b.k + 1.4; hip, kR, kL, fR, fL = b.J['hips'], b.J['shinR'], b.J['shinL'], b.J['footR'], b.J['footL']; away = b.sees('torso', 0, 1) < -.1; fa, na = b.order('hand')
    def sleeve(s, top):
        b.far(c, 'hand' + s); a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); L = np.hypot(*(h - e)); c.tube([h - u * 1.6, h + u * 1.6], [1.4, 1.2], skin); c.tube([a, e, h - u * min(1.4, L * .3)], [2.2, 1.9, 2.3], top); q = h - u * 1.2; d = math.radians(w['cloth'] * .7 + fl(2, 5)); v = np.array([-math.sin(d), math.cos(d)])
        c.poly([e + u * min(1.6, L * .3), q + u * .6, q + v * 5 + u * .5, q + v * 10.5 - u * 2.4 - (1.4, 0), q + v * 7 - u * 4.6, e + v * 1.8], top, curve=True, base=.5); c.poly([q + u * .4, q + v * 5 + u * .2, q + v * 9 - u * 1.8, q + v * 4 - u * 1.4], deep, curve=True, base=.4); c.tube([q + u * .5, q + v * 5 + u * .3, q + v * 9.6 - u * 2.2], [.6, .6, .4], foam); b.near(c)
    lock = lambda: strand(c, b.H(-.6, 6.0, -3.6), 20 + w['hair'] * .9, 12, 2.1, 3.2, 1.0, hair, 11, w['ph'], -8)
    e = lock() if not away else None; sleeve(fa, deep)
    def skirt(knee, foot, ram, wd, ln, k): # from the waist over a knee to the hem, pulled back by the wind
        back = min(kR[0], kL[0], hip[0]) - 1.5; lo = max(fR[1], fL[1], hip[1] + 14) + .6; c.poly([b.t(3.4, 1.6), (max(knee[0], hip[0]) + 3.0, knee[1] - 1), (foot[0] + wd * .7 - blow * .3 + fl(k, .6), lo - ln), (foot[0] - wd * .2, lo + .4), (min(foot[0], back) - wd * .7 - blow, lo - ln * .2 + fl(k + 1, .7)), (min(foot[0], back) - wd - blow * 1.7 + fl(k + 2, .8), lo - ln - blow * .5), (back - 1.4 - blow * .5, (hip[1] + lo) / 2), b.t(-3.6, 2)], ram, curve=True, tilt=(-.34, -.3))
        for x in (.15, .5, .82): q = np.array([(foot[0] + wd * .5) * x + (min(foot[0], back) - wd - blow) * (1 - x), lo - ln * .8]); c.tube([b.t(2 * x - 1, 0), (np.array(b.t(2 * x - 1, 0)) + q) / 2 + (1.5 - blow * .3, 0), q], [.25, .5, .9], np.array([ram[0] * .5 + ram[1] * .5] * 2))
    ff, nf = b.order('foot'); K_, F_ = {'R': kR, 'L': kL}, {'R': fR, 'L': fL}; b.far(c, 'foot' + ff); shoe(c, b, ff, deep, 1.5, 3.4); b.near(c); skirt(K_[ff], F_[ff], deep, 7.5, .4, 3); kn, fn = K_[nf], F_[nf]; c.tube([b.J['leg' + nf], kn, fn], [2.7, 2.3, 1.5], skin); shoe(c, b, nf, foam, 1.5, 3.6); back = min(kn[0], hip[0])
    lo = max(fR[1], fL[1], hip[1] + 14); K = [b.t(1.6, 2), (hip[0] + (kn[0] - hip[0]) * .7 + .8, kn[1] - 3), (back + .6 + (fn[0] - back) * .3 - blow * .4, lo - 5), (back - 4.0 - blow + fl(1, .7), lo - .2), (back - 11 - blow * 1.6 + fl(2, .9), lo - 2.2 - blow * .5), (back - 4 - blow * .7, (hip[1] + lo) / 2), b.t(-4.0, 2)]; c.poly(K, gown, curve=True, tilt=(-.34, -.3)); c.tube([K[1], K[2], K[3], K[4]], [.35, .55, .6, .5], foam)
    for x, y in ((.3, 1), (.62, 2)): q = (np.array(K[3]) * (1 - x) + np.array(K[4]) * x) - (0, 1.5); c.tube([b.t(-y * .8, 0), (np.array(b.t(-y, 0)) + q) / 2 + (1, 0), q], [.25, .5, .8], np.array([gown[1]] * 2))
    c.loft(*b.trunk([(-.6, 3.8, 3.0, 0), (T * .3, 2.7, 2.2, .2), (T * .62, 4.4, 3.3, .5), (T * .88, 4.6, 2.8, 0), (T + .8, 2.6, 2.0, 0)]), gown)
    if not away: c.poly([b.T(-2.4, T + .4, 1.4), b.T(2.4, T + .4, 1.4), b.T(1.5, T * .76, 3.3), b.T(0, T * .6, 3.7), b.T(-1.5, T * .76, 3.3)], skin, curve=True, base=.6); c.tube([b.T(-2.9, T + .6, .8), b.T(-1.7, T * .74, 3.3), b.T(0, T * .55, 3.8), b.T(1.7, T * .74, 3.3), b.T(2.9, T + .6, .8)], [.6, .6, .7, .6, .6], foam); c.tube([b.T(0, T * .5, 3.4), b.T(0, 2.4, 3.0)], [.35, .35], foam)
    c.loft([b.T(0, .6, 0), b.T(0, 2.8, 0)], [b.wide('torso', 3.9, 3.1)] * 2, aqua)
    if not away: c.ball(b.T(0, 1.7, 3.2), 1.3, 1.3, glow, True); strand(c, b.T(-.6, 1, 3.0), w['cloth'] * .3 - w['front'] * .8, 8, 2.1, 1.1, .7, aqua, 8, w['ph'] + 2)
    face(c, b, skin); c.poly([b.H(0, 2, -4.4), b.H(4.4, 6, -2), b.H(4.4, 9, 1.6), b.H(1.6, 11.4, 2.8), b.H(-1.6, 11.6, 2.4), b.H(-5.0, 9, .8), b.H(-5.2, 5, -.8), b.H(-3.6, 1, -3.0)] if not away else [b.H(-5, 1, 0), b.H(-5.2, 8, 0), b.H(-2, 11.8, 0), b.H(2, 11.8, 0), b.H(5.2, 8, 0), b.H(5, 1, 0), b.H(0, -.6, -4)], hair, curve=True, base=.6)
    if not away: c.tube([b.H(-.4, 9.8, 3.6), b.H(-3.6, 8.2, 3.6), b.H(-4.8, 4.4, 1.8)], [1.1, 1.0, .4], hair, base=.62); c.tube([b.H(.4, 9.8, 3.6), b.H(3.6, 8, 3.4), b.H(4.4, 5, 2.2)], [1.0, .8, .3], hair, base=.6)
    R_ = np.linspace(-math.pi, math.pi, 13)[:-1]; pts = sorted(R_, key=lambda a: b.sees('head', math.sin(a), math.cos(a)))
    for a in pts[::2]: q = b.H(math.sin(a) * 4.4, 9.8, math.cos(a) * 4.4); far_ = b.sees('head', math.sin(a), math.cos(a)) < 0; c.dim = .7 if far_ else 1.0; c.tube([q, b.H(math.sin(a) * 5.4, 9.8 + (6.6 if abs(a) < .6 else 4.6), math.cos(a) * 5.0)], [.95, .25], aqua)
    c.dim = 1.0; band = [a for a in np.linspace(-2, 2, 11) if b.sees('head', math.sin(a), math.cos(a)) > -.05]
    if len(band) > 1: c.tube([b.H(math.sin(a) * 4.9, 9.2, math.cos(a) * 4.9) for a in band], [.6] * len(band), foam)
    if b.sees('head', 0, 1) > -.1: c.ball(b.H(0, 9.0, 5.0), 1.2, 1.4, glow, True)
    if away: e = lock()
    c.ball(e, 1.4, 1.7, glow, True); sleeve(na, gown); b.far(c, 'arm' + na); c.ball(b.J['arm' + na], 2.7, 2.3, gown, base=.66); b.near(c)


def linden(c, b, w):
    """Grass: a small, round, very old root-keeper. Mostly hat and beard, with a sapling growing out of the pot on his back."""
    skin, robe, bark, moss, clay = auto('#b9835a'), ramp('#2a2e20', '#414a2a', '#5f6a38', '#83894e'), ramp('#241a18', '#3e2c24', '#604636', '#8a6a4e'), ramp('#4c5a3a', '#7c8a5a', '#b0b88a', '#e0e2c0', '#f6f4de'), ramp('#5a2a20', '#8c4630', '#ba6a44', '#dc9468'); leaf, glow = ramp('#24361e', '#3c5628', '#5f7c34', '#8ca244', '#c0c868'), ramp('#c9e88a', '#ecffb8', '#ffffff')
    T = b.s['torso'] * b.k + 1.6; sw = w['cloth'] * .10; fl = lambda k, a=1.: math.sin(w['ph'] + k) * a; away = b.sees('torso', 0, 1) < -.1; fa, na = 'L', 'R'  # the staff hand is always painted last
    def leaf_(p, ang, L, r, ram=leaf): g = math.radians(ang); d = np.array([math.sin(g), -math.cos(g)]); n = np.array([-d[1], d[0]]); p = np.array(p, float); c.poly([p, p + d * L * .3 + n * r, p + d * L * .7 + n * r * .8, p + d * L, p + d * L * .7 - n * r * .8, p + d * L * .3 - n * r], ram, curve=True, base=.6); c.tube([p, p + d * L * .85], [.25, .2], np.array([ram[1]] * 2))
    def armb(s): b.far(c, 'hand' + s); a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); L = np.hypot(*(h - e)); c.tube([a, e, e + u * min(2.4, L * .5)], [3.0, 3.1, 3.7], robe); c.tube([e + u * min(2.2, L * .4), h], [1.8, 1.9], skin); c.ball(h + u * .4, 2.3, 2.2, skin); b.near(c)
    def legb(s): b.far(c, 'foot' + s); a, k, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; c.tube([a, k, f], [3.1, 2.9, 2.5], bark); shoe(c, b, s, bark, 2.4, 4.8); c.tube([f - b.unit(f - k) * 1.5 - (1.8, 0), f - b.unit(f - k) * 1.5 + (1.8, 0)], [.7, .7], moss); b.near(c)
    def pack():
        P = b.T(0, T * .62, -8.6); up = b.tup; c.tube([P + up * 2, P + up * 7 - (1.0, 0), P + up * 12 - (1.5 + sw * .5, 0)], [.9, .8, .5], bark); [leaf_(P + up * y - (x, 0), a + fl(i, 5) - sw * 3, L, r) for i, (x, y, a, L, r) in enumerate(((1, 7.4, -72, 6.4, 1.9), (1, 9, 52, 5.6, 1.7), (1.4, 11, -44, 6.6, 2.0), (1.5, 12, 14, 6.4, 1.9)))]; r_ = b.wide('torso', 4.2, 3.6)
        c.loft([P - up * 4.6, P + up * 2.4], [r_ * .68, r_], clay); c.loft([P + up * 1.6, P + up * 3.6], [r_ * 1.12, r_ * 1.12], clay, base=.66); c.tube([P + up * 3.6 - (r_ * .8, 0), P + up * 3.6 + (r_ * .8, 0)], [.6, .6], bark)
    if not away: pack()
    armb('L'); fl_, nl = b.order('foot'); legb(fl_); legb(nl); c.loft(*b.trunk([(-4.6, 6.4, 6.2, 0), (T * .1, 7.0, 6.8, .4), (T * .5, 6.6, 6.2, .5), (T * .86, 5.4, 4.4, 0), (T + 1.4, 3.0, 2.8, 0)]), robe); c.poly([b.t(-5.8 - sw, -3.4 + fl(2, .5)), b.t(1 - sw, -5.2 + fl(1, .4)), b.t(6.0, -4.0), b.t(5.8, -1.6), b.t(-5.8, -1.4)], robe, curve=True, base=.4)
    c.loft([b.T(0, T * .08, .3), b.T(0, T * .24, .3)], [b.wide('torso', 7.3, 7.0)] * 2, bark)
    if not away: c.tube([b.T(-4.6, T * .9, 2.4), b.T(-1, T * .54, 6.4), b.T(4.4, T * .2, 5.0)], [.7, .7, .7], clay); c.ball(b.T(-5.4, T * .06, 4.0), 2.1, 2.4, clay)
    else: pack()
    face(c, b, skin, beard=True); f = b.sees('head', 0, 1)
    if f > -.1: c.ball(b.H(0, 4.2, 5.6), 1.6, 1.4, skin, base=.68)
    if f > -.4: # the beard lies on his chest and swings
        c.poly([b.H(-4.4, 5.0, .6), b.H(-3.0, 3.0, 3.8), b.H(0, 3.2, 5.0), b.H(3.0, 3.0, 3.8), b.H(4.4, 5.0, .6), b.H(4.0, -1, 3.0), b.H(2.2 - sw * .2, -5.4, 4.6), b.H(0, -11, 5.4) + (-sw * .8 + fl(0, .6), 0), b.H(-2.2, -5.4, 4.6), b.H(-4.0, -1, 3.0)], moss, curve=True, base=.68); [c.tube([b.H(x, 1.4, 4.6), b.H(x * .8, -3, 5.0) - (sw * .3, 0), b.H(x * .3, -8, 5.2) + (-sw * .7 + fl(0, .5), 0)], [.2, .5, .2], np.array([moss[1]] * 2)) for x in (-2.4, 0, 2.4)]; c.tube([b.H(-4.0, 2.4, 4.0), b.H(0, 3.7, 5.6), b.H(4.0, 2.4, 4.0)], [.5, 1.3, .5], moss, base=.78); [c.tube([b.H(x * 3.6, 6.8, 3.6), b.H(x * .8, 6.7, 5.0)], [.8, .9], moss, base=.78) for x in (1, -1)]
    # the hat: one enormous leaf, a brim you can see round
    A = np.linspace(-math.pi, math.pi, 25)[:-1]; brim = lambda R, y, d: [b.H(math.sin(a) * R * (1 + .12 * math.cos(2 * a)), y - d * abs(math.sin(a)) ** 2 + fl(a, .4), math.cos(a) * R * 1.05 - .6) for a in A]; c.poly(brim(13.4, 9.6, 1.4), leaf, base=.34, tilt=(-.1, .1)); c.poly([q - (0, 1.6) for q in brim(12.8, 9.9, 1.2)], leaf, base=.62, tilt=(-.2, -.5)); [c.tube([b.H(0, 12, 0), b.H(math.sin(a) * 7, 11.4, math.cos(a) * 7), b.H(math.sin(a) * 11.8, 10.2 - abs(math.sin(a)), math.cos(a) * 12)], [.45, .4, .25], np.array([leaf[1]] * 2)) for a in (-2.3, -1.2, .2, 1.3, 2.4)]
    c.loft([b.H(0, 11.4, -.4), b.H(0, 14.8, -.8), b.H(-.4, 17.4, -2.6)], [b.wide('head', 6.0, 6.0) * b.s['hs'], b.wide('head', 4.8, 4.8) * b.s['hs'], 1.6], leaf, base=.62); c.tube([b.H(0, 16.6, -2.2), b.H(0, 18.2, -6), b.H(0, 16.4, -11) - (sw * .8, fl(2, .7))], [2.4, 1.6, .4], leaf, base=.7); c.loft([b.H(0, 11.2, -.4), b.H(0, 13.0, -.5)], [b.wide('head', 6.3, 6.3) * b.s['hs']] * 2, clay)
    if b.sees('head', -.6, .8) > 0: [c.ball(b.H(-3.6 + x, 13.4 + y, 4.8), 1.1, 1.1, ramp('#c86a88', '#f0a8bc', '#ffe0e4')) for x, y in ((0, 0), (1.6, .8), (.5, 1.8))]
    h = b.J['handR']; f = b.pose.get('armR', (0, 0, 0))[0] + b.pose.get('foreR', (0, 0, 0))[0]; g = math.radians(w.get('staff', 8) + max(0, -f - 70) * .5); d = np.array([math.sin(g), -math.cos(g)]); n = np.array([-d[1], d[0]])
    c.tube([h - d * 14, h - d * 5 + n * .7, h + d * 7 - n * .6, h + d * 16 + n * .8, h + d * 21 + n * 3.6, h + d * 25 + n * 2.4, h + d * 25.4 - n * 1.4], [1.0, 1.4, 1.3, 1.5, 1.3, 1.0, .4], bark); q = h + d * 20.6 - n * .4; c.tube([h + d * 25 - n * .8, q + d * 2], [.25, .25], bark); c.ball(q, 2.3, 2.7, glow, True); leaf_(h + d * 17 + n * .8, math.degrees(g) + 70, 5, 1.5); leaf_(h + d * 13, math.degrees(g) - 60, 4.4, 1.3); armb('R')


# ---------------------------------------------------------------- what they become
def shard(c, a, ang, L, r, ram, glow=False):
    g = math.radians(ang); d = np.array([math.sin(g), -math.cos(g)]); n = np.array([-d[1], d[0]]); a = np.array(a, float)
    c.poly([a - n * r, a + d * L * .3 - n * r * 1.1, a + d * L, a + d * L * .25 + n * r * .2], ram, glow, base=.8, tilt=(0, 0)); c.poly([a + n * r, a + d * L * .3 + n * r, a + d * L, a + d * L * .25 + n * r * .1], ram, glow, base=.4, tilt=(0, 0))


def claws(c, h, u, k, r, L, ram, n=3, spread=1.5):
    v = np.array([u[1], -u[0]]); [c.tube([h + v * q * r * .6, h + v * q * r * spread * .7 + u * L * .5, h + v * q * r * .5 + u * L], [r * .42, r * .36, .2], ram) for q in np.linspace(-1, 1, n)]


def titan_sun(c, b, w):
    """Sunfire. Ashka burned down to what was always underneath: a small star, wearing what is left of her."""
    k = b.k / 26; ash, ember, gold = ramp('#1c0f16', '#341a20', '#55282a', '#7c3a30'), ramp('#a82a18', '#e4561c', '#ff9a2e', '#ffd25e'), ramp('#b0702a', '#e6a83e', '#ffdc7e', '#fff6cc'); iron = ramp('#2a1a20', '#4e2e30', '#7c4a40', '#b87a54'); hot, white, red = ramp('#ffb93e', '#ffe08a', '#fff0b0'), ramp('#fff0b0', '#fffbe0', '#ffffff'), ramp('#d8401c', '#f0702a'); T = b.s['torso'] * b.k + 1.6 * k; ph = w['ph']; C = b.T(0, T * .95, -3 * k); fa, na = b.order('hand'); fl, nl = b.order('foot')
    for i in range(16): # the corona behind her
        a = math.radians(i * 22.5 + 5 * math.sin(ph + i)); d = np.array([math.sin(a), -math.cos(a)]); L = (7 + 6 * (i % 2) + 1.8 * math.sin(ph * 2 + i * 1.9)) * k; c.poly([C + d * 13 * k + np.array([-d[1], d[0]]) * 3.0 * k, C + d * (13 * k + L), C + d * 13 * k - np.array([-d[1], d[0]]) * 3.0 * k], red if i % 2 else hot, True)
    c.ball(C, 15.6 * k, 15.6 * k, red, True); c.ball(C, 13.8 * k, 13.8 * k, ramp('#f08a2c', '#f08a2c'), True); c.ball(C, 11 * k, 11 * k, ramp('#ffb93e', '#ffb93e'), True)
    def armf(s):
        b.far(c, 'hand' + s); a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); n = np.array([u[1], -u[0]]); c.tube([a, a + (e - a) * .45, e], [3.4 * k, 3.6 * k, 2.4 * k], ash); c.tube([a + (e - a) * .2, a + (e - a) * .55, e], [.6 * k, .9 * k, .5 * k], hot, True); c.tube([e, e + (h - e) * .5, h], [2.8 * k, 4.8 * k, 4.4 * k], iron); [c.tube([e + (h - e) * t - n * 3.4 * k, e + (h - e) * t + n * 3.4 * k], [.8 * k, .8 * k], hot, True) for t in (.34, .68)]; c.ball(h + u * 1.8 * k, 4.6 * k, 4.4 * k, iron); c.tube([h + u * 4 * k - n * 2.6 * k, h + u * 4 * k + n * 2.6 * k], [1.2 * k, 1.2 * k], hot, True)
        strand(c, e - n * 2.4 * k, 96 + 14 * math.sin(ph) + w['hair'] * .2, 3, 2.4 * k, 1.8 * k, .3 * k, red, 14, ph, 0, True)
        b.near(c)
    armf(fa)
    def legf(s): b.far(c, 'foot' + s); a, q, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; c.tube([a, a + (q - a) * .45, q, q + (f - q) * .4, f], [4.0 * k, 4.6 * k, 3.0 * k, 3.2 * k, 2.0 * k], ash); c.tube([a + (q - a) * .3, q, q + (f - q) * .5, f], [.6 * k, .9 * k, .9 * k, .4 * k], hot, True); shoe(c, b, s, iron, 2.2 * k, 5.4 * k); b.near(c)
    legf(fl); legf(nl); c.loft(*b.trunk([(-1.4 * k, 4.2 * k, 3.4 * k, 0), (T * .26, 3.6 * k, 3.0 * k, 0), (T * .6, 6.6 * k, 4.2 * k, .3 * k), (T * .88, 7.4 * k, 4.0 * k, 0), (T + 1.4 * k, 4.0 * k, 3.0 * k, 0)]), ash)
    if b.sees('torso', 0, 1) > -.1:
        c.poly([b.T(-4.6 * k, T * .84, 4 * k), b.T(0, T * .92, 5 * k), b.T(4.6 * k, T * .84, 4 * k), b.T(3 * k, T * .46, 4.4 * k), b.T(0, T * .3, 4.6 * k), b.T(-3 * k, T * .46, 4.4 * k)], hot, True); c.poly([b.T(-2.4 * k, T * .76, 4.4 * k), b.T(0, T * .82, 5 * k), b.T(2.4 * k, T * .76, 4.4 * k), b.T(0, T * .46, 4.8 * k)], white, True)
    c.loft([b.T(0, -.6 * k, 0), b.T(0, 2.6 * k, 0)], [b.wide('torso', 4.6 * k, 3.8 * k)] * 2, gold); strand(c, b.T(-1 * k, 0, 3.6 * k), w['cloth'] * .3 - w['front'], 6, 3.2 * k, 2.8 * k, .5 * k, ember, 9, ph)
    for x, z, a, n, r_, m_ in ((1, -3, 100, 9, 4.6, red), (-1, -1, 126, 10, 5.0, red), (0, 0, 124, 7, 3.0, hot), (-1, 2, 150, 7, 3.6, red), (-1, 2, 150, 5, 2.0, hot)): strand(c, b.H(x * k, 14 * k, (z - 4) * k), a + (96 - a) * min(1, max(0, w['hair']) / 90), n, 3.4 * k, r_ * k, .4 * k, m_, 14, ph + x, 26, True)
    c.tube([b.J['neck'] - b.up * 2 * k, b.H(0, 3 * k, 0)], [2.0 * k, 2.0 * k], ash); c.ball(b.H(0, 7.6 * k, 0), 6.8 * k, 7.6 * k, ash, base=.3)
    if b.sees('head', 0, 1) > -.1: c.poly([b.H(-5.6 * k, 13 * k, 3 * k), b.H(0, 14.4 * k, 5 * k), b.H(5.6 * k, 13 * k, 3 * k), b.H(5 * k, 5 * k, 4 * k), b.H(0, -1 * k, 6 * k), b.H(-5 * k, 5 * k, 4 * k)], gold, curve=True, base=.86); c.tube([b.H(-3.8 * k, 8.4 * k, 5 * k), b.H(0, 7.4 * k, 6.6 * k), b.H(3.8 * k, 8.4 * k, 5 * k)], [.8 * k, 1.2 * k, .8 * k], ash[:2]) # a mask of gold with one slit in it
    armf(na); b.far(c, 'arm' + na); q = b.J['arm' + na]; c.ball(q, 4.0 * k, 3.2 * k, iron, base=.66); shard(c, q + (-2 * k, -1 * k), -58, 7 * k, 1.8 * k, iron); b.near(c)


def titan_abyss(c, b, w):
    """Abyss. The bottom of the sea stood up. Maren is in there somewhere, lit by the things that live around her."""
    k = b.k / 26; deep, skin_, fin, foam = ramp('#081224', '#0f2140', '#19365c', '#285680'), ramp('#0f2a46', '#1c4a6c', '#2f7892', '#5ab0ba'), ramp('#123a5c', '#1f6488', '#3aa0b4', '#84dcd8'), ramp('#58a8cc', '#9ad6e2', '#e2fdff'); glow, lure = ramp('#4fe0e8', '#a8fff4', '#ffffff'), ramp('#8df0ff', '#e2fdff', '#ffffff'); T = b.s['torso'] * b.k + 1.4 * k; ph = w['ph']; H = np.array(b.J['hips']); low = b.o[1] + 1; pull = w['cloth'] * .16; fa, na = b.order('hand'); m = lambda q, a_=1: math.sin(ph + q) * a_ * k
    # a coiled tail: down, along the ground, and up again behind
    S = [H + (0, 0), H + (3 * k + m(0, .6), 12 * k), (H[0] - 1 * k, low - 7 * k), (H[0] - 13 * k - pull * .4, low - 5 * k), (H[0] - 25 * k - pull, low - 7 * k + m(1)), (H[0] - 33 * k - pull * 1.3, low - 17 * k + m(2, 1.6)), (H[0] - 32 * k - pull * 1.5, low - 28 * k + m(2.6, 2.4))]; S = [np.array(q, float) for q in S]
    for _ in range(2): S = [S[0]] + [q for a, b_ in zip(S[:-1], S[1:]) for q in (a * .75 + b_ * .25, a * .25 + b_ * .75)] + [S[-1]]
    R_ = [k * (6.6 + 1.6 * math.sin(math.pi * min(1, i / (len(S) - 1) * 1.8)) if i < len(S) * .5 else 6.6 * (1 - (i / (len(S) - 1) - .5) * 1.75) + .3) for i in range(len(S))]; e = S[-1]; c.poly([e, e + (-9 * k, -7 * k + m(3, 2)), e + (-13 * k, -2 * k + m(3, 2)), e + (-7 * k, 3 * k), e + (2 * k, -11 * k + m(3.4, 2)), e + (6 * k, -9 * k)], fin, curve=True, base=.7)
    c.tube(S, R_, deep); c.tube([q + (r_ * .1, r_ * .42) for q, r_ in zip(S[2:-4], R_[2:-4])], [r_ * .42 for r_ in R_[2:-4]], skin_, base=.6); [c.ball(S[i] + (-R_[i] * .3, -R_[i] * .35), .9 * k, .9 * k, glow, True) for i in range(4, len(S) - 3, 3)]
    for i in range(5, len(S) - 6, 5): q = S[i]; c.poly([q + (-3 * k, -R_[i] * .8), q + (-7 * k, -R_[i] - 5 * k + m(i, .8)), q + (2 * k, -R_[i] * .8)], fin, base=.8)
    def armm(s):
        b.far(c, 'hand' + s); a, e_, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e_); n = np.array([u[1], -u[0]]); c.tube([a, a + (e_ - a) * .4, e_, h], [3.0 * k, 2.8 * k, 2.0 * k, 2.2 * k], skin_); v = np.array([-math.sin(math.radians(pull * 3 + 14)), math.cos(math.radians(pull * 3 + 14))]); c.poly([e_ + (a - e_) * .3, e_ + v * 5 * k, e_ + (h - e_) * .2 + v * 15 * k + (m(1, 1.4), 0), e_ + (h - e_) * .45 + v * 9 * k, e_ + (h - e_) * .7 + v * 14 * k + (m(2, 1.4), 0), h + v * 5 * k, h], fin, base=.56); [c.tube([e_ + (h - e_) * t, e_ + (h - e_) * t + v * L * k], [.5 * k, .3 * k], skin_) for t, L in ((.2, 12), (.7, 11))]; claws(c, h, u, k, 2.6 * k, 7 * k, foam); [c.ball(e_ + (h - e_) * t, .8 * k, .8 * k, glow, True) for t in (.2, .5, .8)]; b.near(c)
    armm(fa); hair = lambda x, z, n, a: strand(c, b.H(x * k, 7 * k, z * k), a + w['hair'] * .5 + m(x, 3), n, 3.6 * k, 3.0 * k, .5 * k, deep if n % 2 else skin_, 22, ph + x, 26)
    for q in ((2, -4, 11, 40), (0, -5, 13, 58), (-2, -4, 12, 30)): hair(*q)
    c.loft(*b.trunk([(-3 * k, 6.2 * k, 5.6 * k, 0), (T * .26, 4.4 * k, 3.6 * k, 0), (T * .6, 6.0 * k, 4.2 * k, .4 * k), (T * .88, 6.4 * k, 3.6 * k, 0), (T + 1.2 * k, 3.4 * k, 2.6 * k, 0)]), skin_)
    if b.sees('torso', 0, 1) > -.1: c.poly([b.T(0, T * .84, 3.6 * k), b.T(2.0 * k, T * .66, 4.2 * k), b.T(0, T * .46, 4.2 * k), b.T(-2.0 * k, T * .66, 4.2 * k)], lure, True); [c.tube([b.T(x * k, T * y, 3.8 * k), b.T(x * 1.9 * k, T * (y - .06), 2.6 * k)], [.7 * k, .4 * k], glow, True) for x in (-2, 2) for y in (.4, .28)]
    for s_ in (-1, 1): q = b.T(s_ * 6 * k, T * .92, 0); [c.poly([q, q + ((-6 if s_ < 0 else 5) * k, (-9 - y) * k + m(y, 1)), q + ((-9 if s_ < 0 else 8) * k, (-3 - y) * k), q + ((-3 if s_ < 0 else 3) * k, 3 * k)], fin, base=.72) for y in (2,)]
    c.tube([b.J['neck'] - b.up * 2 * k, b.H(0, 3 * k, 0)], [1.8 * k, 1.8 * k], skin_); c.ball(b.H(0, 6 * k, -.4 * k), 4.6 * k, 5.6 * k, skin_, base=.62); c.poly([b.H(-4.6 * k, 5 * k, 0), b.H(-3 * k, 11 * k, 0), b.H(1 * k, 13 * k, -1 * k), b.H(4.6 * k, 9 * k, 0), b.H(3.6 * k, 8.4 * k, 3 * k), b.H(-1 * k, 9.4 * k, 4 * k)], deep, curve=True, base=.66)
    if b.sees('head', 0, 1) > -.1: c.tube([b.H(-2.4 * k, 6.4 * k, 4 * k), b.H(0, 6 * k, 5 * k), b.H(2.4 * k, 6.4 * k, 4 * k)], [.8 * k, 1.0 * k, .8 * k], lure, True)
    for a, L in ((-1.6, 10), (-.7, 13), (.3, 11), (1.3, 8)): q = b.H(math.sin(a) * 4 * k, 11 * k, math.cos(a) * 2 * k); c.tube([q, q + (math.sin(a) * 3 * k, -L * .6 * k), q + (math.sin(a) * 5.4 * k + m(a, .8), -L * k)], [1.3 * k, 1.0 * k, .4 * k], fin, base=.7)
    q = b.H(0, 12 * k, 3 * k); L_ = [q, q + (5 * k, -9 * k), q + (13 * k, -9 * k + m(0, 1.4)), q + (16 * k, -3 * k + m(.6, 1.8))]; c.tube(L_, [1.0 * k, .9 * k, .7 * k, .5 * k], skin_); c.ball(L_[-1] + (0, 1.6 * k), 2.8 * k, 2.8 * k, lure, True); armm(na)


def titan_elder(c, b, w):
    """Elderwood. The forest Linden has been carrying a seed of all this time. It walks, and things flower where it has been."""
    k = b.k / 26; bark, pale, moss = ramp('#1e1512', '#38271e', '#5a4030', '#86664a'), ramp('#5a4030', '#8a6a4e', '#b89670', '#d8c09c'), ramp('#2c3a20', '#4a5c2a', '#748238', '#a4ac58'); leaf, pink, glow = ramp('#232c1e', '#3a4628', '#596232', '#828242', '#b0a862'), ramp('#a04a68', '#d87c98', '#f4b4c4', '#ffe4e8'), ramp('#e8a04a', '#ffd88a', '#fff4d0'); T = b.s['torso'] * b.k + 1.6 * k; ph = w['ph']; fa, na = b.order('hand'); fl, nl = b.order('foot'); sw = w['cloth'] * .05 * k; m = lambda q, a_=1: math.sin(ph + q) * a_ * k; r = np.random.default_rng(6)
    def crown(P, L, dim=1.): c.dim = dim; c.cloud([(P[0] + x * k - sw, P[1] + y * k + m(i, .3), q * k) for i, (x, y, q) in enumerate(L)], leaf, .56); [c.ball(P + (x * k - sw + q * k * dx, y * k + q * k * dy), 1.3 * k, 1.2 * k, pink, base=.7) for i, (x, y, q) in enumerate(L) for dx, dy in ((-.4, -.5), (.5, -.1), (.1, .4), (-.6, .1)) if (i + (dx > 0)) % 2 == 0 or dy > 0]; c.dim = 1.
    B = b.T(0, T * 1.0, -5 * k); crown(B, ((-15, -4, 8), (-8, -14, 9), (2, -18, 9), (11, -13, 8), (-17, 5, 6), (15, -5, 6)), .74); c.tube([b.T(0, T * .7, -4 * k), B + (-4 * k, -4 * k), B + (-9 * k - sw, -12 * k)], [3.6 * k, 2.8 * k, 1.2 * k], bark); c.tube([b.T(0, T * .8, -4 * k), B + (4 * k, -8 * k), B + (9 * k - sw, -13 * k)], [3 * k, 2.2 * k, 1 * k], bark)
    def arme(s):
        b.far(c, 'hand' + s); a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); n = np.array([u[1], -u[0]]); c.tube([a, a + (e - a) * .5, e, e + (h - e) * .5, h], [5.2 * k, 5.0 * k, 4.0 * k, 5.4 * k, 4.8 * k], bark); [c.tube([a + (e - a) * .2 + n * q * k, e + n * q * 1.2 * k, h + n * q * k], [.4 * k, .6 * k, .4 * k], bark[:2] * .8) for q in (-1.8, .8)]; claws(c, h + u * 2 * k, u, k, 5.4 * k, 8 * k, pale, 4, 1.4); c.cloud([(q_[0], q_[1], z * k) for q_, z in ((e + n * -3.4 * k, 3.0), (e + n * -3 * k + u * 4 * k, 2.4))], moss, .62); q = a + (e - a) * .5 + n * -4.4 * k; c.tube([q, q + (-3 * k, -6 * k)], [1.2 * k, .5 * k], bark); c.poly([q + (-3 * k, -5 * k), q + (-8 * k, -9 * k), q + (-5 * k, -12 * k), q + (-1 * k, -9 * k)], leaf, curve=True, base=.74); b.near(c)
    def lege(s): b.far(c, 'foot' + s); a, q, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; c.tube([a, q, f - (0, 1 * k)], [5.4 * k, 4.8 * k, 5.4 * k], bark); [c.tube([f - (0, 2 * k), f + (x * k, 0), f + (x * 1.8 * k, 1.6 * k)], [2.4 * k, 1.8 * k, .5 * k], bark) for x in (-5, 1, 6)]; c.cloud([(q[0] - 2 * k, q[1], 2.8 * k), (q[0] + 2 * k, q[1] + 1.4 * k, 2.2 * k)], moss, .62); b.near(c)
    arme(fa); lege(fl); lege(nl); c.loft(*b.trunk([(-3 * k, 7.4 * k, 6.6 * k, 0), (T * .24, 6.6 * k, 6.0 * k, 0), (T * .6, 9.4 * k, 7.0 * k, .6 * k), (T * .9, 10.4 * k, 6.4 * k, 0), (T + 2 * k, 6.0 * k, 5.0 * k, 0)]), bark)
    [c.tube([b.T(x * k, -1 * k, 6.2 * k), b.T(x * 1.2 * k, T * .4, 6.2 * k), b.T(x * 1.5 * k, T * .86, 5.6 * k)], [.5 * k, .7 * k, .4 * k], bark[:2] * .8) for x in (-4.4, -2, 3, 5)] if b.sees('torso', 0, 1) > -.1 else None
    if b.sees('torso', 0, 1) > -.1: q = b.T(0, T * .52, 7 * k); c.tube([q + (-1 * k, -6 * k), q + (.8 * k, -2 * k), q + (-.6 * k, 2 * k), q + (.6 * k, 7 * k)], [.8 * k, 2.4 * k, 2.6 * k, .8 * k], bark[:2] * .55); c.tube([q + (0, -4 * k), q + (.8 * k, -1.6 * k), q + (-.4 * k, 2 * k), q + (.4 * k, 5 * k)], [.3 * k, .9 * k, 1.0 * k, .3 * k], glow, True) # split bark, and a light kept in it
    c.cloud([(*b.T(x * k, T * .98 + y * k, 2 * k), q * k) for x, y, q in ((-9, 1, 4.0), (-5, 3, 4.0), (4, 3.4, 3.8), (8.6, 1, 4.0))], moss, .6)
    c.ball(b.H(0, 5 * k, 0), 6.2 * k, 6.8 * k, pale, base=.5); 
    if b.sees('head', 0, 1) > -.1: c.tube([b.H(-3 * k, 6.6 * k, 4.6 * k), b.H(0, 6 * k, 5.8 * k), b.H(3 * k, 6.6 * k, 4.6 * k)], [1.0 * k, 1.2 * k, 1.0 * k], glow, True); c.poly([b.H(-5 * k, 4.6 * k, 2 * k), b.H(0, 4 * k, 6 * k), b.H(5 * k, 4.6 * k, 2 * k), b.H(4 * k, -4 * k, 4 * k), b.H(1 * k, -13 * k, 6 * k) + (m(0, .6) - sw, 0), b.H(-3 * k, -6 * k, 5 * k)], moss, curve=True, base=.72); c.tube([b.H(0, 5.6 * k, 5.6 * k), b.H(0, 3.6 * k, 7 * k)], [1.2 * k, 1.5 * k], bark, base=.76)
    crown(b.H(0, 15 * k, -1 * k), ((-9, 0, 5.6), (-5, -5, 6.4), (2, -7, 6.6), (8, -3, 5.6), (11, 2, 4.2), (-12, 4, 4), (0, -1, 6))); [c.tube([b.H(x * k, 10 * k, 2 * k), b.H(x * 1.9 * k, 18 * k, 1 * k), b.H(x * 2.9 * k, 27 * k, 0)], [1.5 * k, 1.1 * k, .4 * k], pale) for x in (-4, 4)]; arme(na)


# ---------------------------------------------------------------- foes: each kind has one shape, and each element grows its own things on it
EL = dict(fire=(ramp('#3a1218', '#74201c', '#b83c1e', '#e8742c'), ramp('#ffb648', '#ffe08a', '#fff6cc')), water=(ramp('#10284a', '#1c4a72', '#2f7c9c', '#66b8c4'), ramp('#7ff0f0', '#c8ffff', '#ffffff')), grass=(ramp('#1e2a1a', '#38491f', '#5f702c', '#94a048'), ramp('#d8f088', '#f4ffc4', '#ffffff')))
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
    else: [(c.tube([H + (x, y), H + (x - .4, y - h_)], [1.1, .9], belly), c.poly([H + (x - r_, y - h_ + 1), H + (x - r_ * .6, y - h_ - 2.4), H + (x + r_ * .6, y - h_ - 2.4), H + (x + r_, y - h_ + 1)], ramp('#8c3a40', '#bc6050', '#e09a78'), curve=True, base=.66)) for x, y, h_, r_ in ((-8, -6, 4, 3.4), (-2, -11, 6, 4.4), (3.4, -12, 3, 2.8))]
    c.tube([H + (8, 1), H + (10, 5), (H[0] + 9 + (6 if hop else 0), k - 1 if not hop else H[1] + 7)], [2.4, 1.8, 1.3], m); hind(2, m)


def shell(c, b, w, el):
    """A walking wall. Nothing gets through the front of it; come from behind, or from above."""
    m, g = EL[el]; skin = ramp('#4a4034', '#75664e', '#a08e6a'); H = np.array(b.J['hips']) + (b.J['torso'][0] - b.J['hips'][0], 0); k = max(b.J['footR'][1], b.J['footL'][1]); s = math.sin(w['ph']); st = ramp('#1c1b25', '#34333f', '#54535e', '#807f86'); t_ = b.tup[0] * 10
    [c.tube([H + (x, 2), (H[0] + x + (s if q else -s) * 2.4, k - 1.4)], [2.8, 2.4], skin * (.72 if q else 1)) for x, q in ((-8, 1), (4, 1), (-5, 0), (8, 0))]; c.tube([H + (8, -1), H + (15 + t_, -2 + s * .4), H + (19 + t_, -1)], [3.4, 3.2, 2.2], skin); c.tube([H + (17 + t_, .8), H + (20 + t_, .4)], [.4, .4], skin[:2] * .6)
    dome = [H + (-16, 3), H + (-15, -8), H + (-8, -17), H + (2, -19), H + (10, -14), H + (14, -5), H + (14, 3)]; c.poly(dome, {'fire': st, 'water': m, 'grass': ramp('#241a18', '#3e2c24', '#604636', '#8a6a4e')}[el], curve=True, base=.6)
    if el == 'fire': [c.tube([H + p for p in P], [.9] * (len(P) - 1) + [.4], g, True) for P in (((-12, -4), (-7, -8), (-8, -14)), ((-7, -8), (0, -7), (3, -14)), ((0, -7), (5, -1)))]
    elif el == 'water': c.tube([H + (math.cos(a) * (13 - a * 1.7) - 1, -6 - math.sin(a) * (10 - a * 1.3)) for a in np.linspace(.2, 6.6, 18)], [1.0] * 17 + [.5], m[:2]); [c.tube([H + (x, y), H + (x - 1, y - 5), H + (x + 1, y - 7)], [1.3, 1.1, .8], ramp('#8c3a5a', '#c86a88', '#f0a8bc')) for x, y in ((-7, -15), (-2, -18), (3, -17))]
    else: [c.tube([H + (x, -1), H + (x + .6, -9), H + (x + 2.4, -15)], [.6, .6, .4], ramp('#241a18', '#3e2c24')) for x in (-10, -4, 2)]; c.cloud([(H[0] + x, H[1] + y, r_) for x, y, r_ in ((-10, -14, 3.6), (-4, -18, 4.2), (3, -18, 3.4))], m, .62)
    c.poly([H + (11, -17), H + (17 + t_ * .5, -14), H + (19 + t_ * .5, -4), H + (17 + t_ * .5, 4), H + (12, 5), H + (13.6, -5)], st if el != 'fire' else m, curve=True, base=.7); c.tube([H + (15.4 + t_ * .5, -11), H + (17 + t_ * .5, -4), H + (15.4 + t_ * .5, 1)], [.9, 1.1, .9], g, True)


# ---------------------------------------------------------------- filming
HA = dict(px=31, torso=.44, sh=.2, upper=.27, fore=.29, hip=.1, thigh=.39, shin=.4, foot=.06, head=.16, hs=.86, lift=.85)   # compact, broad
HM = dict(px=32.5, torso=.5, sh=.11, upper=.31, fore=.32, hip=.06, thigh=.5, shin=.52, foot=.05, head=.16, hs=.84, lift=1.1)    # tall, narrow
HL = dict(px=28, torso=.5, sh=.2, upper=.24, fore=.26, hip=.12, thigh=.25, shin=.25, foot=.09, head=.2, hs=.98, lift=.55, neck=.03)  # small, round
TC = dict(px=50, torso=.5, sh=.25, upper=.38, fore=.42, hip=.11, thigh=.44, shin=.46, foot=.07, head=.17, view=36, neck=.13, hs=.95)              # Sunfire: a fighter's build, twice the size
TS = dict(px=52, torso=.54, sh=.3, upper=.42, fore=.44, hip=.08, thigh=.4, shin=.42, foot=.06, head=.17, view=34, neck=.05, hs=.86, bulk=1.25)    # Abyss: tall over a coiled tail
TD = dict(px=50, torso=.56, sh=.32, upper=.42, fore=.5, hip=.15, thigh=.32, shin=.32, foot=.1, head=.17, view=34, neck=-.02, hs=.86, bulk=1.75, lift=.7)  # Elderwood: a trunk that walks, knuckles near the ground
HERO_MOVES = lambda own: {'idle': 12, 'run': 16, 'sprint': 12, 'air': 11, 'roll': 12, 'skid': 6, 'land': 6, 'dash': 6, 'hurt': 5, 'fall': 10, 'victory': 12, 'transform': 18, **own}
CAST = dict(
    ashka=(ashka, HA, 'ashka', (150, 130), HERO_MOVES(dict(air1=11, air2=14, air3=13, air4=16, punch1=11, punch2=11, upper=12, knee=11, backfist=13, kick=15, axe=16, dive=8, blast=15, comet=13, fly=10, hover=12, turn=9))), maren=(maren, HM, 'maren', (170, 136), HERO_MOVES(dict(air1=12, air2=15, air3=12, air4=16, whip1=12, whip2=12, lance=12, twirl=16, crash=16, spin=16, dive=8, raise_=16, carve=10, turn=10))),
    linden=(linden, HL, 'linden', (150, 118), HERO_MOVES(dict(air1=11, air2=15, air3=13, air4=16, cast1=11, sweep=12, whirl=16, slam=16, dive=8, plant=16, perch=10, glide=10, turn=10))),
    titan_sun=(titan_sun, TC, 'titan', (260, 200), dict(idle=10, run=14, swipeR=13, swipeL=13, smash=16, roar=12)), titan_abyss=(titan_abyss, TS, 'titan', (260, 200), dict(idle=10, run=14, swipeR=13, swipeL=13, smash=16, roar=12)),
    titan_elder=(titan_elder, TD, 'titan', (260, 200), dict(idle=10, run=14, swipeR=13, swipeL=13, smash=16, roar=12)))
IMP = dict(px=22, torso=.38, sh=.17, upper=.26, fore=.3, hip=.1, thigh=.24, shin=.24, foot=.07, head=.2); SPIT = dict(px=22, torso=.5, sh=.3, upper=.2, fore=.22, hip=.16, thigh=.22, shin=.24, foot=.06, head=.1)
BRUTE = dict(px=30, torso=.6, sh=.3, upper=.44, fore=.46, hip=.13, thigh=.38, shin=.38, foot=.12, head=.3, view=38, neck=.12); WARD = dict(px=62, torso=.5, sh=.24, upper=.4, fore=.42, hip=.09, thigh=.44, shin=.44, foot=.06, head=.18, view=34, neck=.06, hs=.84, line=0)
for e in EL:
    f = lambda fn, e=e: (lambda c, b, w: fn(c, b, w, e))
    CAST['imp_' + e] = (f(imp), IMP, 'imp', (84, 64), dict(idle=8, run=12, windup=9, claw=9, hurt=3, stunned=6, fall=6)); CAST['spitter_' + e] = (f(spitter), SPIT, 'imp', (84, 68), dict(idle=8, run=12, spit=14, hurt=3, stunned=6, fall=6))
    CAST['brute_' + e] = (f(brute), BRUTE, 'titan', (150, 120), dict(idle=8, run=12, smash=18, hurt=3, stunned=6, fall=7)); CAST['warden_' + e] = (f(warden), WARD, 'titan', (270, 220), dict(idle=8, run=10, smash=14, swipeR=11, swipeL=11, roar=11, stunned=6, fall=9))


SMALL = dict(px=22, torso=.5, sh=.2, upper=.2, fore=.2, hip=.12, thigh=.2, shin=.2, foot=.05, head=.1)
for e in EL:
    f = lambda fn, e=e: (lambda c, b, w: fn(c, b, w, e))
    CAST['moth_' + e] = (f(moth), SMALL, 'imp', (90, 72), dict(idle=8, run=8, dive=6, hurt=3, stunned=6, fall=6)); CAST['drifter_' + e] = (f(drifter), SMALL, 'imp', (76, 84), dict(idle=10, run=10, spit=12, hurt=3, stunned=6, fall=6))
    CAST['toad_' + e] = (f(toad), SMALL, 'imp', (90, 64), dict(idle=8, run=10, leap=9, hurt=3, stunned=6, fall=6)); CAST['shell_' + e] = (f(shell), SMALL, 'imp', (100, 70), dict(idle=8, run=12, bash=13, hurt=3, stunned=6, fall=6))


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
    return dict(torso=(30 + 3 * s, 0, 0), head=(-26, 0, 0), legR=(-58 - 4 * c, 0, -6), shinR=(76 + 5 * c, 0, 0), legL=(18, 0, 8), shinL=(56 + 5 * c, 0, 0), armR=(-66 + 4 * s, 0, -8), foreR=(-24, 0, 0), armL=(54 + 10 * s, 0, 30), foreL=(-30, 0, 0), root=(0, -.22 + .02 * s, 0)), {**w, 'cloth': 70, 'hair': 54, 'staff': 64}


def aloft(who, move, n, i):
    """How each of them stays up: Ashka lies along her own fire, or stands on it; Maren carves up the face of her wave; Linden kneels on his root, or hangs under his hat."""
    ph = 2 * math.pi * i / n; s, c = math.sin(ph), math.cos(ph); w = dict(ph=ph, cloth=84, hair=66, front=44)
    if move == 'fly': return dict(tumble=1, hips=(58, 0, 0), torso=(14 + 2 * s, 0, 0), head=(-62, 0, 0), armR=(18 + 4 * s, 0, -18), armL=(18 - 4 * s, 0, 18), foreR=(-4, 0, 0), foreL=(-4, 0, 0), legR=(4 + 7 * s, 0, -3), shinR=(16 + 6 * c, 0, 0), legL=(4 - 7 * s, 0, 3), shinL=(16 - 6 * c, 0, 0), root=(0, .1 + .02 * s, .1)), {**w, 'cloth': 92, 'hair': 74, 'front': -40}
    if move == 'hover': return dict(hips=(4, 0, 0), torso=(6 + 3 * s, 0, 0), head=(-6, 0, 0), armR=(26 + 4 * c, 0, -36), armL=(20 - 4 * c, 0, 36), foreR=(-8, 0, 0), foreL=(-8, 0, 0), legR=(-34 + 5 * s, 0, 0), shinR=(58 + 6 * c, 0, 0), legL=(8 - 4 * s, 0, 0), shinL=(28 + 5 * c, 0, 0), root=(0, .08 + .03 * s, 0)), {**w, 'cloth': 30 + 14 * s, 'hair': 34 + 12 * s, 'front': 20}
    if move == 'carve': return dict(hips=(0, -34, 0), torso=(-8 + 3 * s, 10, 0), head=(-4, 20, 0), legR=(-62 - 4 * c, 0, -10), shinR=(60 + 6 * c, 0, 0), legL=(10 + 3 * c, 0, 16), shinL=(56 + 6 * c, 0, 0), armR=(-126 + 9 * s, 0, -30), foreR=(-10, 0, 0), armL=(30 + 8 * c, 0, 60), foreL=(-10, 0, 0), root=(0, -.16 + .025 * s, 0)), {**w, 'cloth': 62, 'hair': 48}
    if move == 'perch': return dict(torso=(14 + 2 * s, 0, 0), head=(-10, 0, 0), legR=(-84, 0, -4), shinR=(100, 0, 0), legL=(-10, 0, 6), shinL=(82, 0, 0), armR=(-34, 0, -46), foreR=(-46, 0, 0), armL=(-52, 0, 8), foreL=(-20, 0, 0), root=(0, -.32 + .012 * s, 0)), {**w, 'cloth': 14 + 6 * s, 'hair': 10, 'front': 10, 'staff': -22}
    return dict(torso=(4 + 5 * s, 0, 0), head=(-8, 0, 0), armR=(-172, 0, -20), armL=(-172, 0, 20), foreR=(-6, 0, 0), foreL=(-6, 0, 0), legR=(-16 + 12 * s, 0, 0), shinR=(26, 0, 0), legL=(8 + 12 * s, 0, 0), shinL=(30, 0, 0), root=(0, 0, 0)), {**w, 'cloth': 40 + 16 * s, 'hair': 50, 'front': 10, 'staff': 84}  # glide


SPINS = ('spin', 'backfist', 'twirl', 'whirl', 'air2'); STAFF = dict(sweep=(-30, 96, 60), whirl=(80, 92, 60), slam=(-60, 104, 80), turn=(4, 0, 50))
def pose(stance, move, i, n, floaty):
    """The pose, and how hair and cloth are blown, for frame i of n."""
    if move in ('idle', 'run'):
        p, ph = base(stance, n, i, move, floaty); r = move == 'run'; return p, dict(ph=ph, cloth=58 if r else 6, hair=36 if r else 0, front=26 if r else 0, staff=-24 if stance == 'linden' else 8)
    st, _ = base(stance, 8, 0, 'idle', floaty)
    if move == 'sprint': return sprint(stance, n, i)
    if move in ('fly', 'hover', 'carve', 'perch', 'glide'): return aloft(stance, move, n, i)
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
    if move == 'axe' or move == 'air3' and stance == 'ashka' or move == 'air4' and stance == 'linden': p['tumble'] = 1
    if move[:3] == 'air' and move[3:].isdigit(): v = math.sin(t * math.pi); q = {('linden', '1'): (-30, 120, 100), ('linden', '2'): (90, 90, 60), ('linden', '3'): (0, 0, 20), ('linden', '4'): (-90, 130, 110)}.get((stance, move[3:]), (8, 8, 8)); return p, dict(ph=t * 7, cloth=60 + 60 * v, hair=60 + 40 * v, front=-24 + 40 * v, staff=q[0] + (q[1] - q[0]) * min(1, t / .4) if t < .4 else q[1] + (q[2] - q[1]) * (t - .4) / .6)
    if move == 'turn': return p, dict(ph=t * 8, cloth=110 - 40 * t, hair=100 - 40 * t, front=-20 + 50 * t, staff=STAFF['turn'][0])
    if move == 'dive': return p, dict(ph=t * 6, cloth=150, hair=130, front=-60, staff=170)
    air = move in ('dash', 'kick', 'comet', 'knee', 'upper', 'axe', 'crash') or move in SPINS; q = STAFF.get(move, (8, 8, 8)); v = math.sin(t * math.pi)
    return p, dict(ph=t * 6, cloth=(70 if air else 34 if move not in ('fall', 'stunned', 'windup') else 4) * (v * .7 + .3), hair=(60 if air else 22) * v, front=14 * v, swell=(.16 * min(1, t / .6) if t < .66 else -.1) if move == 'spit' else 0, staff=q[0] + (q[1] - q[0]) * min(1, t / .42) if t < .42 else q[1] + (q[2] - q[1]) * (t - .42) / .58)


def paint(who, p, wind, w, h, foot=6, x=.44):
    """One picture of someone, as (lit, shining)."""
    draw, size, *_ = CAST[who]; c = Canvas(w, h); c.thin, c.wide, c.reach = size.get('thin', (1, 1, 1)); draw(c, Body(size, p, w * x, h - foot), wind); c.finish(); return c.image(), c.glow_image()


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
        for i in range(cnt): a, b = paint(who, *pose(stance, mv, i, cnt, who == 'titan_abyss'), w, h); A.append(a); B.append(b)
    ax, ay = round(w * .44 * ART), (h - 6) * ART; a, fa = pack(A, ax, ay); b, fb = pack(B, ax, ay)
    a.save(f'{OUT}/{who}.png', optimize=True); b.save(f'{OUT}/{who}_glow.png', optimize=True); return dict(moves=info, art=ART, lit=fa, shine=fb)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); want = sys.argv[1:] or list(CAST); path = f'{OUT}/sprites.json'; info = json.load(open(path)) if os.path.exists(path) else {}
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        for who, r in zip(want, ex.map(film, want)): info[who] = r
    json.dump(info, open(path, 'w'), separators=(',', ':')); print(len(want), 'sheets', sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT)) // 1024, 'KB')
