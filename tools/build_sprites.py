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
from bolts import VOLT, SPARK, ARC, SPARK_X, DARK, GLOAM, VOID, GLOAM_X, COPPER, zig, bolt, wisp
from pixels import ART, FINE, Canvas, auto, ramp, rgb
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
    def far(self, c, what): d = self.D[what] - self.D['hips']; c.dim = float(np.clip(.93 + d * 1.0, .66, 1)); c.fat = float(np.clip(1 + d * .55, .84, 1.16)) * self.s.get('fat', 1.)  # paint it as far away as it is
    def near(self, c): c.dim = 1.0; c.fat = self.s.get('fat', 1.)  # fat: how solidly somebody is built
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
    """A foot. On the ground it lies flat, whichever way the shin leans; off it, the toes point."""
    k, f = b.J['shin' + s], b.J['foot' + s]; d = b.unit(f - k); up_ = b.P['foot' + s][1] - b.s['foot']; flat = float(np.clip(1.15 - up_ / .09, 0, 1)) * (0 if b.pose.get('tumble') else 1); v = b.R['shin' + s] @ np.array([0, -.62 * (1 - flat), 1.]); v[1] *= 1 - flat
    w_ = np.array([v[2] * b.c + v[0] * b.q, -v[1] - (v[0] * b.c - v[2] * b.q) * .13]); fw = b.unit(w_); long = long * float(np.clip(np.hypot(*w_), .5, 1)); dn = np.array([0, 1.]) if flat > .5 else d
    c.tube([f - d * .4 - fw * 1.1, f + fw * long * .5 + dn * .5, f + fw * long + dn * .9], [r, r, r * .66], ram)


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
def turned(u, deg): g = math.radians(deg); return np.array([u[0] * math.cos(g) - u[1] * math.sin(g), u[0] * math.sin(g) + u[1] * math.cos(g)])
G = ramp('#ffb84a', '#ffe08a', '#fff6cc')
class Hot: # the same brush, in other colours
    def __init__(s, c, f): object.__setattr__(s, 'c', c); object.__setattr__(s, 'f', f or (lambda r: r))
    def __getattr__(s, k):
        v = getattr(s.c, k); return v if k not in ('tube', 'poly', 'ball') else (lambda *a, **q: v(*[s.f(np.asarray(x, float)) if isinstance(x, np.ndarray) and x.ndim == 2 and x.shape[1] == 3 else x for x in a], **q))
    def __setattr__(s, k, v): setattr(s.c, k, v)
AZURE = lambda r: r[:, ::-1]; DEEP = lambda r: np.clip(r * [.45, 1.18, 1.0] + [0, 16, 6], 0, 255)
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
        if w.get('arms') == 1: cinder(Hot(c, AZURE if up else None), h, v_, w, s == 'R')
        if w.get('arms') == 2: pinion(Hot(c, AZURE if up else None), a, h, w, s == 'R', v_)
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


def palm(c, h, u, m, skin, r=1.0): # a hand: a palm, a thumb, and fingers held together
    c.ball(h + u * .3, 1.75 * r, 1.6 * r, skin); [c.tube([h + u * .9 * r + m * k * r, h + u * 2.3 * r + m * k * .9 * r, h + u * (3.4 - abs(k - .2) * .6) * r + m * (k * .7 - .3) * r], [.72 * r, .66 * r, .45 * r], skin, base=.56 + .05 * k) for k in (-.8, 0, .8)]; c.tube([h - m * 1.0 * r, h + u * 1.3 * r - m * 1.9 * r], [.7 * r, .5 * r], skin, base=.62)
def maren(c, b, w):
    """Water: someone who grew up beside it. Dark hair to her waist that is still wet, and is only water by the end; a wrapped tunic the green of deep places, a split skirt with foam along its hem, bandaged hands, bare arms, sandals."""
    skin, hair, teal, pale, foam, aqua = auto('#8a563a'), ramp('#0e1424', '#1a2640', '#2b3f60', '#46648a'), ramp('#0b2434', '#123c50', '#1c5a6c', '#33808a', '#68aca8'), ramp('#7c94a0', '#b0c6c8', '#dce8e2', '#fbfdf6'), ramp('#7ea6b4', '#b4d2d8', '#e0f0ee', '#ffffff'), ramp('#1d5f86', '#3590ae', '#6cc4cc', '#bcecE8'); glow = ramp('#8df0ff', '#d4fcff', '#ffffff'); wood = ramp('#3e2a22', '#6a4a36', '#96704e'); up = w.get('power', 0); arms = w.get('arms', 0)
    if up: teal = ramp('#08506c', '#108ca0', '#30c8cc', '#8cf4ec', '#d8fffa'); hair = ramp('#0a4058', '#14707c', '#3cb4b4', '#a0f8f0'); pale = ramp('#48ccd0', '#a0f8f0', '#e8fffc', '#ffffff'); skin = ramp('#0a5470', '#1490a4', '#38ccd0', '#8cf4ec', '#e8fffc'); foam = ramp('#80f0ec', '#c0fff8', '#ffffff'); aqua = ramp('#38b0c0', '#74e8e4', '#c0fff8', '#ffffff')
    fl = lambda k, a=1.: math.sin(w['ph'] + k) * a; T = b.s['torso'] * b.k + 1.4; away = b.sees('torso', 0, 1) < -.1; fa, na = b.order('hand'); ff, nf = b.order('foot')
    def locks(k0, k1): # her hair, lock by lock
        for q, (x, y, z, a, n_, r0) in enumerate(((2.4, 5.4, -3.6, 4, 11, 2.7), (-2.4, 6.0, -3.8, 10, 12, 3.0), (0, 7.4, -4.2, 16, 13, 3.3))[k0:k1]): e = strand(c, b.H(x, y, z), a + w['hair'] * .5 + w['cloth'] * .5, n_, 2.5, r0, 1.0, hair if q % 2 else hair[1:], 15, w['ph'] + q * .8, 16); strand(c, e, a + 18 + w['hair'] * .5 + w['cloth'] * .5, 4, 2.0, 1.1, .3, aqua, 26, w['ph'] + q, 20)
    def arm(s):
        b.far(c, 'hand' + s); a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); L = np.hypot(*(h - e)); v_ = u if L > 3 else np.array([1., 0]); m = np.array([u[1], -u[0]])
        if arms == 1 and s == 'R': trident(Hot(c, DEEP if up else None), h, v_, w)
        if arms == 2: moon(Hot(c, DEEP if up else None), h, v_, w)
        c.tube([a, a + (e - a) * .5, e], [2.6, 2.6, 2.1], skin); c.tube([e, e + (h - e) * .4, h - u * .6], [2.1, 2.2, 1.6], skin); c.tube([e + (h - e) * .4, h - u * .3], [2.25, 1.8], pale, base=.56); [c.tube([e + (h - e) * k - m * 2, e + (h - e) * (k + .1) + m * 2], [.35, .35], pale[:2]) for k in (.5, .7)]; palm(c, h, v_, m, skin, 1.05)
        c.tube([a + (e - a) * .6 - m * 2.5, a + (e - a) * .6 + m * 2.5], [.7, .7], wood[1:]) # a cord above the elbow
        if up: strand(c, h, 30 + w['cloth'] * .6, 6, 2.3, 1.8, .4, aqua, 24, w['ph'] * 1.2, 20)
        b.near(c)
    def leg(s):
        b.far(c, 'foot' + s); a, k, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; d = b.unit(f - k); m = np.array([d[1], -d[0]]); c.tube([a, a + (k - a) * .5, k + d * 2], [3.7, 3.6, 2.9], teal[:4]); c.tube([k + d * 1.6, k + (f - k) * .45, f], [2.4, 2.5, 1.6], skin); [c.tube([k + (f - k) * q - m * 2.0, k + (f - k) * (q + .12) + m * 2.0], [.5, .5], pale) for q in (.5, .72)]; shoe(c, b, s, skin, 1.5, 4.4); c.tube([f + (-1.2, 2.0), f + (4.6, 2.2)], [.7, .6], wood); c.tube([f + d * .2 - m * 1.6, f + d * .2 + m * 1.9], [.55, .55], wood[1:]); b.near(c)
    def panel(x, z_, L, ram, lean, wide): # cloth from the hip, cut in one piece, that opens as she moves
        o = b.T(x, .8, z_); g = [math.radians(lean + w['cloth'] * (.34 + .26 * t) - w['front'] * .25 * (z_ > 0) + math.sin(w['ph'] + x - t * 1.6) * 7 * t) for t in (0, .5, 1)]; P = [o]
        for q in g: P.append(P[-1] + np.array([-math.sin(q), math.cos(q)]) * L / 3)
        n = [np.array([math.cos(q), math.sin(q)]) for q in (g[0], g[0], g[1], g[2])]; W_ = [wide * k for k in (.8, 1.05, 1.3, 1.45)]; lft = [p - m * r for p, m, r in zip(P, n, W_)]; rgt = [p + m * r for p, m, r in zip(P, n, W_)]; c.poly(lft + rgt[::-1], ram, base=.55, tilt=(-.35, -.2)); c.tube([P[0], P[1], P[2], P[3]], [.4, .5, .5, .3], ram[:2]); c.tube([lft[3], (lft[3] + rgt[3]) / 2 + n[3][::-1] * (-.8, .8), rgt[3]], [.8, .9, .8], foam)
    if not away: locks(0, 3)
    arm(fa); panel(2.6, -2.2, 23, teal[:4], 6, 4.0) if not away else None; leg(ff); leg(nf)
    c.loft(*b.trunk([(-1.4, 5.0, 3.8, 0), (T * .28, 3.7, 3.0, .2), (T * .62, 4.9, 3.7, .5), (T * .88, 5.0, 3.2, 0), (T + .8, 2.6, 2.1, 0)]), teal)
    if not away: c.poly([b.T(-3.4, T * .97, 2.0), b.T(.4, T * .97, 2.4), b.T(3.4, T * .36, 3.4), b.T(1.4, T * .3, 3.6)], pale, base=.55); c.poly([b.T(-1.6, T * .99, 2.4), b.T(1.8, T * .99, 2.4), b.T(.4, T * .74, 3.6)], skin, base=.56) # one side of it folded over the other
    panel(-2.4, -1.8 if not away else -2.6, 24, teal, 10, 4.4); panel(1.4, 2.8, 21, teal[1:], -4, 2.9) if not away else None
    c.loft([b.T(0, -.8, 0), b.T(0, 2.6, 0)], [b.wide('torso', 5.0, 4.0)] * 2, pale, base=.52); c.tube([b.T(-3.4, 1.2, 2.2), b.T(0, .6, 3.8), b.T(3.4, 1.2, 2.2)] if not away else [b.T(-3.4, 1, -2), b.T(3.4, 1, -2)], [.6] * (3 if not away else 2), wood[1:]); c.ball(b.T(0, 1, 4.2), 1.5, 1.5, foam) if not away else None
    if away: locks(0, 3)
    face(c, b, skin); f = b.sees('head', 0, 1)
    c.poly([b.H(-4.9, 3.0, -1), b.H(-5.2, 7.4, .4), b.H(-3.4, 10.6, 1.0), b.H(0, 11.6, .6), b.H(3.4, 10.6, 1.0), b.H(5.2, 7.4, .4), b.H(4.9, 3.0, -1), b.H(3.4, 1.4, -4.2), b.H(-3.4, 1.4, -4.2)], hair, curve=True, base=.58)
    if f > -.2: c.poly([b.H(-4.6, 6.4, 2.2), b.H(-3.6, 9.8, 3.6), b.H(.6, 10.6, 3.8), b.H(4.0, 9.4, 3.2), b.H(4.8, 5.8, 1.8), b.H(3.2, 7.8, 4.0), b.H(1.2, 8.9, 4.6), b.H(-2.2, 8.4, 4.6)], hair[1:], base=.6)
    for s_ in (1, -1):
        if b.sees('head', s_, .1) > .1: strand(c, b.H(s_ * 4.6, 7.0, 1.6), 4 + w['hair'] * .5 + w['cloth'] * .3, 6, 2.0, 1.2, .5, hair[1:], 12, w['ph'] + s_, 10); c.ball(b.H(s_ * 4.8, 7.6, -.6), 1.6, 1.6, foam); c.ball(b.H(s_ * 5.2, 7.6, -.6), .7, .7, glow, True) # a shell, and the light in it
    if up and f > -.1: c.tube([b.H(-3, 7.4, 4.8), b.H(0, 6.4, 5.4), b.H(3, 7.4, 4.8)], [.4, .6, .4], glow, True)
    arm(na)


def kestrel(c, b, w):
    """Wind: long and light, a swordsman of the high paths. A straw hat wider than his shoulders, a blank mask under it, trousers like a skirt, and a torn scarf twice his length that never comes down."""
    skin, ink_, hak, lilac, gold = auto('#a8704c'), ramp('#101820', '#1c2a34', '#2e424c', '#4a646c', '#7a949a'), ramp('#5c6a70', '#94a4a4', '#c8d0c4', '#eef0de', '#ffffff'), ramp('#1c3c40', '#34686c', '#5c9c98', '#94ccc0', '#d4f0e4'), ramp('#6a3a18', '#b0702a', '#e6a83e', '#ffdc7e'); straw = ramp('#4a3420', '#7c5a30', '#b48a4a', '#dcb870', '#f6e0a4'); bone = ramp('#8c8494', '#c8c0c0', '#f0e8dc', '#ffffff'); steel = ramp('#48707c', '#84b0b8', '#c4e4e4', '#f0fffc', '#ffffff'); quill = ramp('#40545a', '#748c8c', '#acc4ba', '#e8f0e0', '#ffffff'); up = w.get('power', 0); arms = w.get('arms', 0); lume = ramp('#a8e8dc', '#e0fff6', '#ffffff')
    if up: ink_ = ramp('#0c2c34', '#184c58', '#2c7480', '#54a4ac', '#a0dcdc'); hak = ramp('#40848c', '#78b8bc', '#b8e4e0', '#e8fffa', '#ffffff'); lilac = ramp('#28707c', '#48a4ac', '#84d4d0', '#c8f8ec', '#ffffff'); skin = ramp('#5c9ca4', '#94ccd0', '#ccf0ec', '#f0fffc', '#ffffff'); steel = ramp('#4c98a4', '#98d8dc', '#d4f8f4', '#ffffff', '#ffffff'); quill = ramp('#24545e', '#4c8c94', '#88c4c4', '#ccf0ec', '#ffffff')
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
    def glaive(h, u): # a pole, and at the end of it a wind going round so fast that it has come to a point
        d = turned(u, -8); n = np.array([d[1], -d[0]]); ph = w['ph'] * 3; c.tube([h - d * 21, h, h + d * 15], [1.05, 1.25, 1.1], ink_[1:]); [c.tube([h + d * z - n * 1.1, h + d * z + n * 1.1], [.6, .6], gold) for z in (-20, -8, 9)]; t = h + d * 14
        for half in (1, 0):
            for i in range(7): m = t + d * (1 + i * 3.7) + n * .7 * math.sin(ph + i); r = 8.4 * (1 - i / 7.2) ** .8; A = np.linspace(0, math.pi, 8) + (math.pi if half else 0) + ph * .2; P = [m + n * math.cos(a) * r + d * math.sin(a) * r * .34 for a in A]; c.tube(P, [(.7 + 1.5 * (.5 + .5 * math.sin(a * 2 + ph + i * 1.3))) for a in A], (quill[1:] if i % 2 else lilac[2:]) if not half else lilac[:3], base=.62 if not half else .42)
        c.tube([t + d * 8, t + d * 31], [.9, .2], lume, True); [strand(c, t + n * k, 70 + w['cloth'] * .5 + k * 9, 9, 2.0, 1.3, .5, lilac if k > 0 else quill, 24, w['ph'] * 1.4 + k) for k in (-3, 3)]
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


def juno(c, b, w):
    """Lightning: quick and never where he was. A cropped yellow jacket with its collar up over a dark suit, copper wound round both arms, a live baton in each hand, hair swept back, and a strip of dark glass where you would look for his eyes."""
    up = w.get('power', 0); arms = w.get('arms', 0); V, L = (ARC, SPARK_X) if up else (VOLT, SPARK)
    skin, suit, coat, cop, hair, glass = auto('#a86c46'), ramp('#12121c', '#20212e', '#343648', '#525670', '#7c829c'), ramp('#7c4808', '#c07c10', '#f0b41c', '#ffdc58', '#fff4b0'), COPPER, ramp('#a87c20', '#e0bc40', '#fff08c', '#ffffff'), ramp('#0c0c16', '#1a1c2c', '#30344c')
    if up: skin = ramp('#1c1c64', '#3440b4', '#6c84f0', '#b4c8ff', '#f0f6ff'); suit = ramp('#0c0c30', '#181c5c', '#2c349c', '#5464dc', '#98acff'); coat = ramp('#b87c0c', '#f0bc1c', '#ffe458', '#fff8bc', '#ffffff'); hair = ramp('#5c74f0', '#a8c0ff', '#fff6a8', '#ffffff')
    T = b.s['torso'] * b.k + 1.5; fl = lambda k, a=1.: math.sin(w['ph'] + k) * a; blow = min(1., max(0, w['cloth']) / 80.); away = b.sees('torso', 0, 1) < -.1; fa, na = b.order('hand'); ff, nf = b.order('foot'); r = np.random.default_rng(int(w['ph'] * 40) + 3)
    steel = ramp('#4c5468', '#8c98ac', '#ccd8e4', '#ffffff')
    def rod(h, u, near): # a baton: a wrapped grip in the fist, a copper collar, and the far half of it is live
        d = turned(u, -38 if near else -24); n = np.array([d[1], -d[0]]); c.tube([h - d * 5, h + d * 8], [.85, .85], suit[:4]); c.ball(h - d * 5.2, 1.0, 1.0, cop[1:]); [c.tube([h + d * z - n * .9, h + d * z + n * .9], [.4, .4], cop[2:]) for z in (3.6, 8.2)]
        c.tube([h + d * 8.8, h + d * 22.4], [.85, .8], V[2:5], base=.6); c.tube([h + d * 9.6, h + d * 22], [.42, .42], L, True); c.ball(h + d * 22.8, .95, .95, steel, base=.7)
    def bow(h, u, o): # two halves of a bolt, held together by his hand; the string is the thinnest spark there is. o: the hand that draws it
        d = np.array([1., 0.]) if abs(u[0]) < .35 else u; d = d / np.hypot(*d); n = np.array([-d[1], d[0]]); n = n if n[1] < 0 else -n; pull = max(0., float((h - o) @ d)); held = pull > 7 and abs(float((o - h) @ n)) < 11; tips = []
        for s in (-1, 1):
            P = [h + n * s * 2, h + n * s * 8 + d * 3.4, h + n * s * 11 - d * .6, h + n * s * 18 + d * 1.6 - d * held * 2, h + n * s * 20 - d * 3.6, h + n * s * 28 - d * (6.5 + 4 * held)]; c.tube(P, [2.5, 2.3, 2.1, 1.9, 1.6, .5], V[1:4], base=.5); c.tube(P, [1.6, 1.5, 1.3, 1.2, 1.0, .3], V[3:], base=.66); c.tube(P, [.6, .6, .5, .5, .4, .3], L, True); tips.append(P[-1])
            bolt(c, zig(P[2], P[2] + n * s * 4 + d * 8, 3, 1.5, r), .5, V, L); c.ball(P[3], 1.7, 1.7, cop[1:])
        q = o if held else h - d * 9; [c.tube([t, q], [.45, .45], L, True) for t in tips]; c.tube([h - n * 4, h + n * 4], [1.7, 1.7], suit[1:4]); [c.tube([h + n * k - d * 1.7, h + n * k + d * 1.7], [.5, .5], cop[2:]) for k in (-3.4, 3.4)]
        if held: P = zig(q, h + d * 15, 6, 1.7, r); bolt(c, P, 1.0, V, L); c.poly([P[-1] - n * 3.4, P[-1] + d * 8, P[-1] + n * 3.4, P[-1] + d * 1.6], V[3:], base=.72); c.poly([P[-1] - n * 1.4, P[-1] + d * 6, P[-1] + n * 1.4], L, True)
    def spear(h, u): # one bolt, caught halfway down
        d = turned(u, -4) if 'point' not in w else Body.unit(np.array(w['point'], float)); n = np.array([d[1], -d[0]]); P = [h - d * 26 + n, h - d * 14 - n * 2.4, h - d * 12 + n * 2, h, h + d * 13 - n * 2, h + d * 15 + n * 2.4, h + d * 27]; c.tube([h - d * 6, h + d * 6], [1.4, 1.4], suit[:3]); bolt(c, P[:4], 1.5, V, L); bolt(c, P[3:], 1.5, V, L); c.tube([h - d * 6, h + d * 6], [1.4, 1.4], suit[:3]); c.poly([h + d * 24 - n * 3.4, h + d * 30 - n * 1.6, h + d * 40, h + d * 29 + n * 3, h + d * 24 + n * 1.4], V[2:5], base=.66); c.poly([h + d * 26 - n * 1.4, h + d * 37, h + d * 27 + n], L, True); [bolt(c, zig(h + d * k, h + d * (k + 5) + n * s * 7, 3, 1.6, r), .6, V, L) for k, s in ((24, 1), (-20, -1), (30, -1))]
    def arm(s):
        b.far(c, 'hand' + s); a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); K = np.hypot(*(h - e)); v_ = u if K > 3 else np.array([1., 0]); m = np.array([u[1], -u[0]])
        if arms == 0: rod(h, v_, s == 'R')
        elif arms == 1: bow(h, v_, b.J['handL']) if s == 'R' else None
        elif s == 'R': spear(h, v_)
        c.tube([e, e + (h - e) * .45, h], [2.0, 1.9, 1.35], skin); c.tube([h - u * 2.2 - m * 1.7, h - u * 2.2 + m * 1.7], [.8, .8], cop, base=.62); palm(c, h, v_, m, skin, 1.05)
        c.tube([a, a + (e - a) * .55, e + u * .6], [2.7, 2.7, 2.5], coat, base=.58); c.tube([e + u * .4 - m * 2.6, e + u * .4 + m * 2.6], [.7, .7], coat[3:]) # the sleeve, pushed up to the elbow
        if up: c.tube([a, e, h], [.5, .7, .5], L, True)
        b.near(c)
    def leg_(s):
        b.far(c, 'foot' + s); a, k, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; d = b.unit(f - k); m = np.array([d[1], -d[0]]); c.tube([a, a + (k - a) * .5, k], [3.3, 3.2, 2.3], suit); c.tube([k, k + (f - k) * .4, f], [2.2, 2.4, 1.6], suit[1:]); c.tube([k - m * 2.4, k + m * 2.4], [1.0, 1.0], coat); c.tube([k + (f - k) * .5 - m * 2.4, k + (f - k) * .56 + m * 2.4], [.7, .7], cop); shoe(c, b, s, coat, 1.8, 4.6); c.tube([a + m * 1.9, k + m * 1.7], [.5, .5], coat[2:4]); c.tube([a + m * 1.9, k + m * 1.7, f + m], [.4, .5, .4], L, True) if up else None
        b.near(c)
    arm(fa); leg_(ff); leg_(nf); c.loft(*b.trunk([(-1.0, 3.8, 3.0, 0), (T * .3, 2.9, 2.4, .2), (T * .62, 4.2, 3.2, .4), (T * .9, 4.4, 2.8, 0), (T + .8, 2.4, 2.0, 0)]), suit); c.loft(*b.trunk([(T * .46, 4.7, 3.7, .3), (T * .7, 5.4, 4.0, .3), (T * .92, 5.4, 3.3, 0), (T + .9, 3.2, 2.4, 0)]), coat, base=.58)
    if not away: c.poly([b.T(-1.6, T * .98, 2.6), b.T(1.6, T * .98, 2.6), b.T(.9, T * .46, 3.9), b.T(-.9, T * .46, 3.9)], suit[:4], base=.5); c.tube([b.T(-1.6, T * .98, 2.7), b.T(-.9, T * .46, 4.0)], [.5, .5], coat[3:]); c.tube([b.T(1.6, T * .98, 2.7), b.T(.9, T * .46, 4.0)], [.5, .5], coat[3:]); c.poly([b.T(.6, T * .9, 3.6), b.T(-.8, T * .66, 4.2), b.T(0, T * .66, 4.2), b.T(-.6, T * .44, 4.0), b.T(.9, T * .72, 4.2), b.T(.2, T * .72, 4.2)], L, True)
    c.loft([b.T(0, -.6, 0), b.T(0, 1.4, 0)], [b.wide('torso', 4.0, 3.3)] * 2, cop, base=.55)
    face(c, b, skin); f = b.sees('head', 0, 1); c.poly([b.H(-4.6, 8.4, 1.4), b.H(-4.9, 4.6, -1.2), b.H(-3, .8, -3.4), b.H(3, .8, -3.4), b.H(4.9, 4.6, -1.2), b.H(4.6, 8.4, 1.4), b.H(0, 10.8, -1)], hair[:3], base=.56)
    if f > -.3: c.poly([b.H(-4.7, 6.9, 2.6), b.H(0, 7.2, 5.6), b.H(4.7, 6.9, 2.6), b.H(4.5, 4.6, 3.0), b.H(0, 4.5, 5.8), b.H(-4.5, 4.6, 3.0)], glass, base=.6); c.tube([b.H(-3.6, 5.8, 4.2), b.H(0, 5.9, 6.1), b.H(3.6, 5.8, 4.2)], [.35, .55, .35], L, True) # the glass, and what it is reading
    back_ = lambda a: math.radians(a + (96 - a) * min(1, max(0, w['hair']) / 80)); k = 1.25 if up else 1.
    for q, (x, y, z, a, L_, r0) in enumerate(((1.8, 4.6, -2.8, 58, 10, 3.6), (-1.8, 6.2, -2.4, 80, 14, 4.2), (.8, 7.8, -1.0, 104, 16.5, 4.4), (-.8, 9.0, .8, 130, 14, 4.0), (0, 9.2, 2.8, 156, 10, 3.2))): # each lock of it broken once, like the thing it copies
        g = back_(a) + fl(q, .07); d = np.array([-math.sin(g), math.cos(g)]); n = np.array([-d[1], d[0]]); o = b.H(x, y, z); l = L_ * k; c.poly([o - n * r0, o + d * l * .56 - n * r0 * .8, o + d * l * .50 - n * r0 * .1, o + d * l, o + d * l * .46 + n * r0 * 1.0, o + d * l * .54 + n * r0 * .3, o + n * r0], hair if q % 2 else hair[:3], base=.62); c.tube([o, o + d * l * .46, o + d * l * .9], [.7, .5, .2], L, True) if up else None
    c.poly([b.T(-4.6, T + .2, .6), b.T(-4.4, T + 4.4, -1.4), b.T(0, T + 3.4, -3.4), b.T(4.4, T + 4.4, -1.4), b.T(4.6, T + .2, .6), b.T(2.2, T - .6, 2.8), b.T(-2.2, T - .6, 2.8)], coat, base=.6) # the collar
    arm(na)
    if up: g = -.7 + fl(0); bolt(c, zig(b.T(4, T * .8, 0), b.T(4, T * .8, 0) + np.array([math.cos(g), math.sin(g)]) * 13, 4, 2.4, r), .8, V, L)


def morrow(c, b, w):
    """The dark: tall, stooped, and in no hurry. A long coat that stops being cloth somewhere below the knee, pale hair, no face to speak of, a broken ring standing behind his head, and one arm that is not his: it is what his shadow does when nobody asks it to behave."""
    up = w.get('power', 0); arms = w.get('arms', 0); D, L = (VOID, GLOAM_X) if up else (DARK, GLOAM)
    coat, trim, inner, pale, ash = ramp('#100a1e', '#20143c', '#362460', '#553c8c', '#8468c4'), ramp('#5a3c94', '#9470d0', '#ccb0f4', '#f4e8ff'), ramp('#07050c', '#100a1c', '#1c1230'), ramp('#6c6484', '#a89cc0', '#dcd2ec', '#ffffff'), ramp('#2c2438', '#4c4060', '#786a90', '#a898c0')
    if up: coat = ramp('#12040e', '#300a22', '#601238', '#a82454', '#f05c88'); trim = ramp('#a01c50', '#f0588c', '#ffa0bc', '#fff0f4'); pale = ramp('#c04470', '#ff8cac', '#ffd4e0', '#ffffff'); ash = ramp('#1c0614', '#3c0c28', '#6c1840', '#a83460')
    T = b.s['torso'] * b.k + 1.5; fl = lambda k, a=1.: math.sin(w['ph'] + k) * a; blow = min(1., max(0, w['cloth']) / 80.); away = b.sees('torso', 0, 1) < -.1; fa, na = b.order('hand'); ff, nf = b.order('foot')
    def claw(e, h, u, z=1.): # a man's arm, and over the hand of it something that is wearing him: long fingers, one joint too many
        m = np.array([u[1], -u[0]]); [wisp(c, e + (h - e) * q + m * s, math.atan2(-u[1], -u[0]) + s * .4, 9 * z, 2.2, w['ph'] * 1.4 + q * 5 + s, D[1:4], .9) for q, s in ((.55, 1), (.8, -1), (1., 1))]; c.tube([e + (h - e) * .45, h + u * .6], [2.3 * z, 2.7 * z], D[1:4], base=.55); c.ball(h + u * 1.6, 2.9 * z, 2.6 * z, D[1:4], base=.55)
        for k in range(4): g = (k - 1.5) * .26; d = turned(u, math.degrees(g)); o = h + u * 2.6 + m * (k - 1.5) * -1.35 * z; j_ = o + d * 5.4 * z; c.tube([o, j_, j_ + turned(d, -30 + 7 * fl(k)) * 5.6 * z], [1.25 * z, 1.1 * z, .25], D[2:5], base=.6); c.ball(j_, .95 * z, .95 * z, D[3:], base=.6)
        o = h + u * .6 + m * 2.4 * z; c.tube([o, o + turned(u, 46) * 3.6 * z, o + turned(u, 16) * 7.4 * z], [1.2 * z, 1.0 * z, .25], D[2:5], base=.6)
    def scythe(h, u): # as tall as he is, held in the middle, and the blade is a piece of the night with the light of the moon along one side of it
        ax = turned(u, -25 - 100 * max(0., u[1])); n = turned(ax, 90); wood = ramp('#1c1420', '#3c2c3c', '#66505c', '#98808a'); top = h + ax * 27; bot = h - ax * 20
        c.tube([bot, h - ax * 8 + n * .8, h + ax * 10 - n * .6, top], [1.0, 1.2, 1.2, 1.35], wood, base=.56); [c.tube([h + ax * z - n * 1.4, h + ax * z + n * 1.4], [.5, .5], trim[1:]) for z in (-20, 20, 24)]; q = lambda t, r_: top + n * (28 * t - 1) - ax * (17 * t * t - 6 * t) - ax * r_
        c.poly([q(-.10, -1.5), q(.12, -4.2), q(.4, -4.0), q(.72, -2.0), q(1.06, 1.2), q(.74, 2.8), q(.42, 3.4), q(.14, 3.2), q(-.10, 2.2)], np.vstack([D[1:4], pale[1:3]]), base=.5, tilt=(-.2, .5)); c.tube([q(t, 3.0 - 1.6 * t * t) for t in (.06, .3, .55, .8, 1.02)], [.5, .8, .75, .6, .2], L, True); c.tube([top - ax * 2.4 - n * 2, top - ax * 2.4 + n * 2], [1.0, 1.0], trim[1:])
    def lantern(h, u, near): # iron, on a chain, and what burns in it burns the wrong way
        a_, L_ = w.get('lan', (-4 - w['cloth'] * .5 + fl(1, 7), 11)); g = math.radians(a_); d = np.array([math.sin(g), math.cos(g)]); m = np.array([-d[1], d[0]]); n_ = max(3, int(L_ / 2.1)); sag = m * (0 if L_ < 13 else 2.4)
        for z in range(n_): q = z / n_; c.ball(h + d * (1.4 + L_ * q) + sag * math.sin(q * math.pi), .95 if z % 2 else .6, .6 if z % 2 else .95, ash[1:])
        o = h + d * L_; B_ = lambda a, b_: o + d * a + m * b_
        if L_ > 16: [wisp(c, B_(8, k), math.atan2(-d[1], -d[0]) + k * .12, 20, 3.4, w['ph'] * 1.7 + k, D[2:5], .8) for k in (-3, 0, 3)] # it streams when it goes fast
        c.poly([B_(0, -1.4), B_(0, 1.4), B_(2.6, 4.2), B_(2.6, -4.2)], ash, base=.6); c.poly([B_(2.6, -3.6), B_(2.6, 3.6), B_(12, 4.4), B_(12, -4.4)], D[:2], base=.4); c.poly([B_(11, -2.6), B_(7, -2.4), B_(3.6 + fl(3, .6), .2), B_(7.4, 2.2), B_(11, 2.6)], L, True); [c.tube([B_(2.6, k), B_(12, k * 1.2)], [.5, .5], ash[1:]) for k in (-3.6, 0, 3.6)]; c.poly([B_(12, -5), B_(12, 5), B_(14.4, 3.6), B_(14.4, -3.6)], ash, base=.55); wisp(c, B_(3, 0), -math.pi / 2, 14, 2.4, w['ph'] * 1.6, D[2:5], .9)
    def arm(s):
        b.far(c, 'hand' + s); a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); K = np.hypot(*(h - e)); v_ = u if K > 3 else np.array([1., 0]); m = np.array([u[1], -u[0]]); mine = s == 'L' and (arms == 0 or up) or up and arms == 0
        if arms == 1 and s == 'R': scythe(h, v_)
        if arms == 2 and s == 'R': lantern(h, v_, True)
        c.tube([a, a + (e - a) * .5, e], [2.9, 2.8, 2.3], coat, base=.54); c.tube([e, h - v_ * 1.4], [2.5, 1.9], coat[1:], base=.56); c.tube([h - v_ * 1.6 - m * 2.3, h - v_ * 1.6 + m * 2.3], [.9, .9], trim)
        if mine: claw(e, h, v_, 1.0 if not up else 1.25)
        else: palm(c, h, v_, m, pale[:3] * .92, 1.1)
        b.near(c)
    def leg_(s): b.far(c, 'foot' + s); a, k, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; c.tube([a, k, f], [2.9, 2.1, 1.5], inner[1:] if not up else coat[:3]); shoe(c, b, s, coat[1:4], 1.7, 4.6); b.near(c)
    H_, Kn, F_ = b.J['hips'], (b.J['shinR'] + b.J['shinL']) / 2, (b.J['footR'] + b.J['footL']) / 2
    def skirt(back): # it was a coat; lower down it is only the dark
        g = math.radians(4 + w['cloth'] * .55 + fl(0, 3)); d = np.array([-math.sin(g), math.cos(g)]); n = np.array([-d[1], d[0]]); n = n if n[0] > 0 else -n; o = H_ + np.array([0, -1.5]); L_ = 31 if up else 28; z = 1. if back else .8
        c.poly([o - n * 4.4, o + d * L_ * .5 - n * (7.5 + 5 * blow) * z, o + d * L_ * .92 - n * (9.5 + 6 * blow) * z, o + d * L_ * .98, o + d * L_ * .84 + n * 6.4 * z, o + d * L_ * .45 + n * 5.4, o + n * 4.0], coat[:4] if back else coat, curve=True, base=.42 if back else .56, tilt=(-.3, -.3))
        for q in range(6): u_ = q / 5; p = o + d * L_ * .8 + n * (-9 + 15 * u_ - 5 * blow * (1 - u_)) * z; wisp(c, p, math.atan2(d[1], d[0]) + .25 * (u_ - .5), 15 + 5 * fl(q * 1.7) + 4 * up, 3.6, w['ph'] * 1.3 + q * 1.9, D[1:4] if q % 2 else coat[1:4], .9, .5)
    def halo(): # a ring, broken in two places, and it keeps its distance
        o = b.H(0, 5.5, -3.0); R0 = 13.0 if not up else 16.5; w_ = b.wide('head', R0, R0 * .42)
        for a0, a1 in ((-2.75, -.45), (-.05, 1.25), (1.7, 3.05)): c.tube([o + np.array([math.cos(a) * w_, math.sin(a) * R0]) for a in np.linspace(a0 + fl(0, .05), a1 + fl(0, .05), 12)], np.interp(range(12), [0, 5, 11], [.5, 1.7, .4]), D[2:5], base=.62); c.tube([o + np.array([math.cos(a) * w_ * .93, math.sin(a) * R0 * .93]) for a in np.linspace(a0 + .1, a1 - .1, 10)], np.interp(range(10), [0, 4, 9], [.2, .7, .2]), L, True)
    if not away: halo()
    skirt(True); arm(fa); leg_(ff); leg_(nf); c.loft(*b.trunk([(-1.4, 4.2, 3.4, 0), (T * .3, 3.4, 2.8, .2), (T * .62, 5.0, 3.6, .3), (T * .88, 5.8, 3.3, 0), (T + 1.0, 3.0, 2.4, 0)]), coat, base=.54)
    if not away: c.poly([b.T(-2.2, T * 1.0, 2.6), b.T(2.2, T * 1.0, 2.6), b.T(1.3, T * .4, 3.8), b.T(.6, -.6, 3.6), b.T(-1.0, -.6, 3.6), b.T(-1.0, T * .4, 3.8)], inner, base=.5); [c.tube([b.T(s_ * 2.3, T, 2.7), b.T(s_ * 1.3, T * .4, 3.9), b.T(s_ * .9, -.8, 3.7)], [.55, .6, .5], trim) for s_ in (-1, 1)]; c.ball(b.T(0, T * .74, 3.8), 1.3, 1.3, L, True); c.tube([b.T(0, T * .74, 3.8), b.T(0, T * .44, 4.0)], [.5, .3], L, True)
    f0 = b.T(1.6, .4, 2.8); g = math.radians(w['cloth'] * .4 - w['front'] * .3 + fl(2, 4)); d = np.array([-math.sin(g), math.cos(g)]); m = np.array([-d[1], d[0]]); c.poly([f0 - m * 3.4, f0 + m * 3.0, f0 + d * 15 + m * 4.4, f0 + d * 23 + m * 1.4, f0 + d * 15 - m * 4.0], coat, curve=True, base=.58); wisp(c, f0 + d * 18, math.atan2(d[1], d[0]), 13, 3.4, w['ph'], D[1:4]); c.tube([f0 + m * 2.8, f0 + d * 15 + m * 4.0], [.5, .5], trim)
    c.loft([b.T(0, -.8, 0), b.T(0, 1.4, 0)], [b.wide('torso', 4.4, 3.6)] * 2, trim[:3], base=.5)
    face(c, b, ramp('#08060e', '#120c1e', '#1e1430', '#2c2044', '#3c2e58')); f = b.sees('head', 0, 1)
    if f > -.2: c.tube([b.H(-2.6, 5.6, 4.6), b.H(-1.4, 5.2, 5.4)], [.3, .5], L, True) if up else None; c.tube([b.H(-.2, 4.6, 5.8), b.H(.3, 1.6, 5.2)], [.5, .3], trim[1:3]) # nothing there but the light on the edge of it
    c.poly([b.T(-5.2, T + .4, .8), b.T(-6.0, T + 6.6, -1.8), b.T(-2.6, T + 3.6, -3.8), b.T(2.6, T + 3.6, -3.8), b.T(6.0, T + 6.6, -1.8), b.T(5.2, T + .4, .8), b.T(2.0, T - .8, 2.8), b.T(-2.0, T - .8, 2.8)], coat[1:], base=.6); c.tube([b.T(-6.0, T + 6.6, -1.8), b.T(-5.2, T + .4, .9), b.T(-2.0, T - .8, 3.0)], [.4, .7, .5], trim); c.tube([b.T(6.0, T + 6.6, -1.8), b.T(5.2, T + .4, .9), b.T(2.0, T - .8, 3.0)], [.4, .7, .5], trim)
    c.poly([b.H(-4.7, 7.6, 2.4), b.H(-5.0, 4.0, -1.0), b.H(-3.4, .4, -3.6), b.H(3.4, .4, -3.6), b.H(5.0, 4.0, -1.0), b.H(4.7, 7.6, 2.4), b.H(2, 10.8, 1.6), b.H(-2, 10.8, 1.6)], pale, curve=True, base=.56)
    for q, (x, y, z, a, n_, r0) in enumerate(((2.6, 8.2, -1.6, 14, 10, 2.5), (-2.6, 8.2, -1.6, 24, 12, 2.7), (0, 6.6, -4.0, 32, 13, 2.8), (-1.2, 10.2, 1.8, 40, 8, 2.0))): strand(c, b.H(x, y, z), a + w['hair'] * .8, n_ + 3 * up, 2.2, r0, .4, pale if q % 2 else pale[:3], 16, w['ph'] + q, 10)
    if f > .1: [c.tube([b.H(x0, 9.6, 3.4), b.H(x1, 6.6, 5.4), b.H(x2, 3.4, 5.2)], [1.3, 1.1, .3], pale, base=.62) for x0, x1, x2 in ((-1.4, -3.0, -3.6), (.6, 2.0, 3.4), (-.2, -.6, -1.6))]
    if away: halo()
    arm(na)

def linden(c, b, w):
    """Grass: tall and slow to turn, a warden the wood grew for itself. Branches like antlers out of a deep hood with nothing to be seen in it, a mantle of leaves down to his knees, plates of bark, and one shoulder that is mostly tree."""
    skin, robe, bark, moss, clay = auto('#8a5a3c'), ramp('#1a1c16', '#2a2e20', '#40472c', '#5c6640'), ramp('#241a18', '#3e2c24', '#604636', '#8a6a4e', '#b08e68'), ramp('#2c3420', '#4a5630', '#74803e', '#a8ac5c'), ramp('#5a2a20', '#8c4630', '#ba6a44', '#dc9468'); leaf, rust, glow = ramp('#1e2c1a', '#34481f', '#566c2c', '#869444', '#bcbc6c'), ramp('#4a2014', '#7c3a1c', '#b0602c', '#d89448'), ramp('#e0c868', '#fff0a8', '#ffffff'); up = w.get('power', 0)
    if up: leaf = ramp('#6a3048', '#a85070', '#dc88a4', '#f8c0cc', '#fff0f0'); rust = ramp('#a86a7c', '#e0a0b0', '#ffd8e0', '#ffffff'); robe = ramp('#24160f', '#452a18', '#6e4722', '#a0712f'); glow = ramp('#ffb8c8', '#ffe8ec', '#ffffff'); skin = ramp('#3a2416', '#64401f', '#96652e', '#c89244', '#eac878'); bark = ramp('#2a1a14', '#54341e', '#8c5c2c', '#d49c48', '#f0cc80'); clay = ramp('#6a3a18', '#b0702a', '#e6a83e', '#ffdc7e'); moss = ramp('#8a4a62', '#c47890', '#eeb0c0', '#ffe0e6')
    sap = ramp('#ffb84a', '#ffe08a', '#fff6cc'); T = b.s['torso'] * b.k + 1.6; fl = lambda k, a=1.: math.sin(w['ph'] + k) * a; blow = min(1., max(0, w['cloth']) / 80.); away = b.sees('torso', 0, 1) < -.1; fl_, nl = b.order('foot')
    def leaf_(p, ang, L, r, ram=leaf, base=.6): g = math.radians(ang); d = np.array([math.sin(g), -math.cos(g)]); n = np.array([-d[1], d[0]]); p = np.array(p, float); c.poly([p, p + d * L * .3 + n * r, p + d * L * .7 + n * r * .8, p + d * L, p + d * L * .7 - n * r * .8, p + d * L * .3 - n * r], ram, curve=True, base=base); c.tube([p, p + d * L * .85], [.25, .2], np.array([ram[1]] * 2))
    def bough(p, ang, L, r, k, dep=2): # a branch, its branches, and what is on them
        P = [np.array(p, float)]; g = math.radians(ang)
        for i in range(4): g += math.radians((14 if k % 2 else -14) * (i - 1) * .5 + fl(k + i, 2)); P.append(P[-1] + np.array([math.sin(g), -math.cos(g)]) * L / 4)
        c.tube(P, [r, r * .8, r * .65, r * .5, r * .3], bark, base=.56)
        if dep: bough(P[2], ang + 38, L * .6, r * .6, k + 1, dep - 1); bough(P[3], ang - 40, L * .55, r * .5, k + 2, dep - 1)
        else: c.cloud([(P[-1][0] + dx, P[-1][1] + dy, q) for dx, dy, q in ((0, 0, 3.4), (-3, 1.4, 2.6), (3, 1, 2.7), (.6, -2.8, 2.6))], leaf[1:], .56); c.ball(P[-1] + (.4, -.6), .9, .9, glow, True)
    def mantle(): # three rows of leaves, the lowest of them already turning
        for row, (y, L, r, ram, n) in enumerate(((.42, 19, 3.6, rust, 6), (.70, 17, 3.5, leaf[:4], 6), (.96, 14, 3.2, leaf, 5))):
            for i in range(n): x = 6.4 - i * 12.8 / (n - 1); a = 180 + 8 + row * 3 + w['cloth'] * (.72 - .06 * row) + fl(i * 1.3 + row, 5) + abs(x) * .9; leaf_(b.T(x * .8, T * y, -3.0), a, L + 2.4 * math.sin(i * 2.1 + row), r, ram, .5 + .05 * row)
    def armb(s):
        b.far(c, 'hand' + s); a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); L = np.hypot(*(h - e)); n = np.array([u[1], -u[0]])
        if up: c.tube([a, a + (e - a) * .5 + n, e, h - u], [3.0, 2.5, 3.3, 2.7], bark); c.tube([a + n * .6, e + n * 1.1, h + n * .4], [.4, .55, .4], sap, True); [c.tube([h - u, h + u * 2.4 + n * k, h + u * 5.4 + n * k * 1.5], [1.4, 1.0, .35], bark, base=.62) for k in (-2, 0, 2)]; bough(e + (0, -1), -50 if s == 'L' else 24, 8, 1.1, 3 if s == 'L' else 5, 0); b.near(c); return
        c.tube([a, e], [2.8, 2.3], robe); c.tube([e, h], [1.9, 1.6], skin); c.poly([e - u * 1.4 - n * 2.6, e + u * L * .7 - n * 2.3, e + u * L * .82, e + u * L * .7 + n * 2.3, e - u * 1.4 + n * 2.6], bark, base=.58); c.tube([e + u * 1.2 - n * 2.4, e + u * 1.2 + n * 2.4], [.6, .6], moss); c.ball(h + u * .4, 2.1, 2.0, skin); b.near(c)
    def legb(s):
        b.far(c, 'foot' + s); a, k, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; d = b.unit(f - k); n = np.array([d[1], -d[0]]); c.tube([a, a + (k - a) * .5, k], [3.6, 3.5, 2.6], robe); c.tube([k, f], [2.4, 1.9], robe); c.poly([k - d * 2.6 + n * 1.0, k - d * 1 + n * 3.4, k + (f - k) * .5 + n * 2.9, k + (f - k) * .86 + n * 2.0, k + (f - k) * .8 - n * 1.6, k + d * 1 - n * 2.0], bark, base=.58); [c.tube([k + (f - k) * q - n * 2.2, k + (f - k) * q + n * 2.6], [.5, .5], moss) for q in (.3, .66)]; shoe(c, b, s, bark, 2.0, 4.6)
        [c.tube([f + (x, .4), f + (x + 2.2, 1.6)], [.9, .4], bark) for x in (2.6, .4)]
        if up: [strand(c, f + (x, 1.0), a_, 4, 1.9, 1.5, .4, bark, 8, i, 30 if a_ > 0 else -30) for i, (x, a_) in enumerate(((2.4, -74), (3.6, -88), (-1.6, 80)))]; c.tube([a + (1.2, 1), k + (1, 0), f + (.6, -1)], [.4, .5, .4], sap, True)
        b.near(c)
    if not away: mantle()
    armb('L'); legb(fl_); legb(nl); c.loft(*b.trunk([(-1.6, 4.6, 3.8, 0), (T * .26, 4.2, 3.4, .2), (T * .58, 6.0, 4.2, .4), (T * .88, 6.6, 3.8, 0), (T + 1.0, 3.0, 2.6, 0)]), robe)
    if not away: # bark grown to fit
        c.poly([b.T(-4.6, T * .94, 2.6), b.T(0, T * .98, 4.2), b.T(4.6, T * .94, 2.6), b.T(4.4, T * .56, 3.8), b.T(1.6, T * .3, 4.2), b.T(0, T * .24, 4.2), b.T(-1.6, T * .3, 4.2), b.T(-4.4, T * .56, 3.8)], bark, base=.56); c.tube([b.T(.4, T * .94, 4.6), b.T(-.8, T * .74, 5.0), b.T(.6, T * .54, 4.9), b.T(-.2, T * .34, 4.6)], [.5, .8, .7, .3], glow if not up else sap, True)
        [c.tube([b.T(x, T * .9, 4.0), b.T(x * .9, T * .5, 4.3)], [.3, .3], np.array([bark[0]] * 2)) for x in (-3.0, 2.8)]
    for x, z in ((1.8, 0), (-2.4, 1)): g = 180 + w['cloth'] * .5 - w['front'] * .3 + fl(z, 5); leaf_(b.T(x, 1.2, 3.0 if not away else -2.6), g, 13, 3.0, leaf if z else moss)
    c.loft([b.T(0, -.8, 0), b.T(0, 1.8, 0)], [b.wide('torso', 4.9, 4.0)] * 2, clay)
    if away: mantle()
    # the hood, and nothing in it
    f = b.sees('head', 0, 1); c.poly([b.H(5.4, -1.0, -2.6), b.H(6.2, 5.6, 0), b.H(4.8, 10.2, 2.8), b.H(0, 12.4, 5.4), b.H(-4.8, 10.2, 2.8), b.H(-6.2, 5, 0), b.H(-5.6, -1.0, -2.6), b.H(-3.6, 3, -6.2), b.H(-1.6, 12.0, -5.6), b.H(0, 14.2, -1.8), b.H(2.6, 12.6, -2.4)] if not away else [b.H(-5.8, -1, 0), b.H(-6.2, 6, 0), b.H(-3, 12.8, 0), b.H(0, 14.2, 0), b.H(3, 12.8, 0), b.H(6.2, 6, 0), b.H(5.8, -1, 0), b.H(0, -2, -4)], moss, curve=True, base=.56)
    if f > -.2:
        c.poly([b.H(-3.9, 8.4, 4.0), b.H(0, 10.0, 5.8), b.H(3.9, 8.4, 4.0), b.H(4.0, 3.6, 4.2), b.H(1.8, -.2, 4.8), b.H(-1.8, -.2, 4.8), b.H(-4.0, 3.6, 4.2)], ramp('#06070a', '#0a0c0c', '#121610'), curve=True, base=.4); c.tube([b.H(-4.2, 8.4, 4.2), b.H(-2, 10.0, 5.6), b.H(0, 10.6, 6.2), b.H(2, 10.0, 5.6), b.H(4.2, 8.4, 4.2)], [.8, .9, 1.0, .9, .8], moss[1:], base=.66)
        if up: [c.ball(b.H(x, y, 5.6), r, r, sap, True) for x, y, r in ((0, 4.4, 1.0), (-1.4, 6.4, .5), (1.6, 6.8, .5))]
    c.tube([b.T(-5.0, T + 1.0, .6), b.T(-2.4, T + .6, 3.6), b.T(2.4, T + .6, 3.6), b.T(5.0, T + 1.0, .6)] if not away else [b.T(-4.4, T + 1, -1.6), b.T(4.4, T + 1, -1.6)], [2.2, 2.3, 2.3, 2.2] if not away else [2.4, 2.4], moss, base=.6)
    for s_ in sorted((1, -1), key=lambda k: b.sees('head', k, 0)): # antlers, or branches: he has never said which
        c.dim = .74 if b.sees('head', s_, 0) < 0 else 1.; A = lambda x, y, z: b.H(s_ * x, y, z); M = [A(2.8, 11.0, -.6), A(5.6, 15.4, -2.4), A(9.4, 19.4, -2.8), A(11.2, 25.0, -.6 + fl(s_, .3))]; c.tube(M, [1.8, 1.5, 1.2, .5], bark[1:], base=.62); [c.tube([A(*q0), A(*q1), A(*q2)], [1.1, .9, .4], bark[1:], base=.62) for q0, q1, q2 in (((5.6, 15.4, -2.4), (5.2, 18.6, 1.4), (6.2, 21.6, 4.0)), ((9.4, 19.4, -2.8), (13.0, 20.8, -4.4), (16.0, 24.0, -4.6)), ((4.2, 13.2, -1.6), (7.0, 13.4, 2.4), (8.6, 15.6, 5.0)))]
        if up: bough(M[3], 14 * s_, 9, 1.2, 2 + s_, 1); bough(A(16, 24, -4.6), 40 * s_, 6, .9, 3, 0)
        else: [leaf_(A(*q), a_, L, 1.6, r_) for q, a_, L, r_ in (((11.2, 25, -.6), 24, 6, leaf), ((11.2, 25, -.6), -40, 5, leaf), ((16, 24, -4.6), 64, 5.4, rust), ((6.2, 21.6, 4), 10, 4.6, leaf))]
        c.dim = 1.
    q = b.J['armL'] if b.order('hand')[1] == 'L' else b.T(6.2, T * .94, 0)
    h = b.J['handR']; f = b.pose.get('armR', (0, 0, 0))[0] + b.pose.get('foreR', (0, 0, 0))[0]; g = math.radians(w.get('staff', 8) + max(0, -f - 70) * .5); d = np.array([math.sin(g), -math.cos(g)]); n = np.array([-d[1], d[0]])
    if w.get('arms') and w.get('staff', 8) in (8, 32): g = math.radians(-58 if w['arms'] == 1 else -70); d = np.array([math.sin(g), -math.cos(g)]); n = np.array([-d[1], d[0]]) # over his shoulder
    lo_ = max(b.J['footR'][1], b.J['footL'][1])
    if w.get('arms') == 1: # the bole of something that was standing in his way
        L_ = min(21., (lo_ - 8 - h[1]) / d[1]) if d[1] > .2 else 21.; c.tube([h - d * 13, h, h + d * (L_ - 4)], [1.3, 1.5, 1.6], bark); k = h + d * L_; n = n * (1 if abs(n[1]) < .5 or d[1] < .2 or k[1] + 14 * abs(n[1]) < lo_ else max(.5, (lo_ - k[1]) / (14 * abs(n[1])))); c.tex = 'bark'; c.tube([k - n * 11, k - n * 4, k + n * 4, k + n * 10.5], [6.0, 6.8, 6.8, 6.2], bark, base=.5); c.tex = None
        for x in (-11.4, 10.9): e_ = k + n * x; c.ball(e_, 3.0 + 2.8 * abs(d[1]), 3.0 + 2.8 * abs(d[0]), ramp('#8a6a44', '#c09a64', '#e4c890', '#f6e6bc'), base=.6); c.ball(e_, 1.6 + 1.2 * abs(d[1]), 1.6 + 1.2 * abs(d[0]), ramp('#6a4a2c', '#94703e', '#c09a5c'), base=.6)
        for x in (-6, 6): c.tube([k + n * x - d * 6.6, k + n * x + d * 6.6], [.9, .9], clay)
        [leaf_(k + n * x + d * 6, math.degrees(g) + a_, 6, 1.9) for x, a_ in ((-3, -24), (1, 10), (4, 44))]; armb('R')
    elif w.get('arms') == 2: # for cutting what was planted
        c.tube([h - d * 17, h - d * 4 + n * 1.6, h + d * 10 - n * 1.4, h + d * 24], [1.2, 1.6, 1.5, 1.7], bark); [leaf_(h + d * z + n * (1 if z % 2 else -1), math.degrees(g) + (64 if z % 2 else -64), 5.4, 1.6) for z in (-11, -4, 7, 14)]; k = h + d * 24; q = lambda t, r_: k + n * (27 * t) - d * (15 * t * t - 5 * t) - d * r_; TH = ramp('#2c160e', '#64301c', '#a8582c', '#dc9858', '#f8dca0'); c.poly([q(-.06, 3.4), q(.2, 4.6), q(.5, 4.4), q(.8, 2.6), q(1.08, -.4), q(.8, -1.6), q(.5, -3.0), q(.2, -3.8), q(-.06, -3.0)], TH, curve=True, base=.58); c.tube([q(t, 2.0 - 1.8 * t) for t in (.05, .35, .7, 1.02)], [.7, .9, .6, .2], ramp('#ff9a5a', '#ffd8a0', '#ffffff'), True); [c.poly([q(t, -2.6), q(t + .1, -6.6), q(t + .13, -2.6)], TH[1:], base=.62) for t in (.16, .42)]
        PK = ramp('#a85070', '#dc88a4', '#f8c0cc', '#fff0f0'); [c.ball(k + np.array([math.cos(a), math.sin(a)]) * 3.4, 2.5, 2.3, PK, base=.52 + .1 * math.cos(a)) for a in np.arange(5) * 1.2566 + .3]; c.ball(k, 1.7, 1.6, glow, True); armb('R')
    else: c.tube([h - d * 14, h - d * 5 + n * .7, h + d * 7 - n * .6, h + d * 16 + n * .8, h + d * 21 + n * 3.6, h + d * 25 + n * 2.4, h + d * 25.4 - n * 1.4], [1.0, 1.4, 1.3, 1.5, 1.3, 1.0, .4], bark); q = h + d * 20.6 - n * .4; c.tube([h + d * 25 - n * .8, q + d * 2], [.25, .25], bark); c.ball(q, 2.3, 2.7, glow, True); leaf_(h + d * 17 + n * .8, math.degrees(g) + 70, 5, 1.5); leaf_(h + d * 13, math.degrees(g) - 60, 4.4, 1.3); armb('R')
    b.far(c, 'armR'); q = b.J['armR'] + (-1.6, 1.4); c.poly([q + (-4.8, 2.4), q + (-5.2, -2), q + (-2.4, -4.8), q + (2.0, -4.6), q + (4.2, -1.4), q + (3.8, 2.6), q + (0, 3.6)], bark, base=.6); c.tube([q + (-3.6, 1.2), q + (0, 2.0), q + (3.0, .8)], [.4, .4, .4], np.array([bark[0]] * 2)); c.poly([q + (-3.6, -2.4), q + (-3.4, -7.2), q + (-1.2, -4.4)], bark[1:], base=.62); c.cloud([(q[0] - 2.6, q[1] - 3.4, 1.7), (q[0] + .2, q[1] - 4.2, 1.9), (q[0] + 2.4, q[1] - 3.0, 1.5)], leaf[1:], .56); b.near(c)


# ---- what they carry. h: the hand, u: which way the forearm points. All of it hangs off the hand, so every move can use it.
def turned(u, deg): g = math.radians(deg); return np.array([u[0] * math.cos(g) - u[1] * math.sin(g), u[0] * math.sin(g) + u[1] * math.cos(g)])
IRON, BRASS, WOOD_ = ramp('#22222e', '#3e4252', '#6a7082', '#a2a8b4', '#dcdcd8'), ramp('#6a3a18', '#b0702a', '#e6a83e', '#ffdc7e'), ramp('#241a18', '#3e2c24', '#604636', '#8a6a4e')
def pinion(c, a, h, w, near, u): # a wing with a grip in it. The bar is in his fist, the bone of it lies along his arm, and every feather is on fire
    u = np.array(u, float); n = np.array([-u[1], u[0]]); n = n if n[1] > 0 or (abs(n[1]) < .1 and n[0] < 0) else -n; ph = w['ph'] * 1.6; F = [ramp('#6a0e12', '#a8241a', '#e0501c', '#f88a28'), ramp('#a8241a', '#ec5a1e', '#ff9628', '#ffc84a'), ramp('#e0501c', '#ff9628', '#ffd060', '#fff0b0')]; hot = ramp('#ffb03c', '#ffe08a', '#fff8d8'); gold = ramp('#6a3a18', '#b0702a', '#e6a83e', '#ffdc7e'); r0, r1 = h - u * 17 + n * 2.4, h + u * 15 + n * 2.4
    for lay, (m, l0, l1, r) in enumerate(((9, 15, 27, 3.3), (8, 11, 19, 2.9), (6, 7, 12, 2.4))):
        for z in range(m):
            q = z / (m - 1); p = r0 + (r1 - r0) * q; d = Body.unit(n * (1.05 - .55 * q) + u * (.95 * q ** 1.3 - .35 * (1 - q))); k = np.array([-d[1], d[0]]); ll = (l0 + (l1 - l0) * q) * (1 + .07 * math.sin(ph + z * 1.4 + lay)); b_ = 2.0 * math.sin(ph + z)
            c.poly([p - k * r * .45, p + d * ll * .45 - k * r, p + d * ll * .8 - k * r * .7 + k * b_ * .4, p + d * ll + k * b_, p + d * ll * .72 + k * r * .8, p + d * ll * .4 + k * r, p + k * r * .45], F[lay], base=.56)
            if lay == 1: c.tube([p + d * 3, p + d * ll * .8 + k * b_ * .3], [.6, .25], hot, True)
    c.tube([r0, r1], [1.3, 1.7], gold, base=.6); c.tube([h - u * 3.4, h - u * 3.4 + n * 2.6], [.9, .9], gold); c.tube([h + u * 3.4, h + u * 3.4 + n * 2.6], [.9, .9], gold); c.tube([h - u * 3.6, h + u * 3.6], [1.2, 1.2], ramp('#2a1812', '#4c2c1c', '#7c4c30')); c.poly([r1 + n * 1.6, r1 + u * 6 - n * .6, r1 - n * 1.8], gold[1:], base=.65)
def cinder(c, h, u, w, k): # a chain, and a hooked blade that is still in the fire
    out = min(1, max(0, w['cloth'] - 12) / 46); g = math.degrees(math.atan2(-u[0], u[1])); a = g * out + (8 + 6 * math.sin(w['ph'] + k)) * (1 - out); n = 5 + round(5 * out); P = [np.array(h, float)]
    for i in range(n): r_ = math.radians(a + 13 * math.sin(w['ph'] * 1.4 + i * .8 + k) * (.4 + out)); P.append(P[-1] + np.array([-math.sin(r_), math.cos(r_)]) * 2.7)
    for i, q in enumerate(P[:-1]): c.ball(q, 1.35 if i % 2 else .95, .95 if i % 2 else 1.35, ramp('#5c100e', '#b8361a', '#ff8a2a', '#ffd070'), base=.6)
    e = P[-1]; d = Body.unit(P[-1] - P[-3]); m = np.array([d[1], -d[0]]); c.poly([e - m * 2.2, e + d * 5 - m * 3.4, e + d * 12 - m * 1.4, e + d * 14.6 + m * 3.2, e + d * 8.6 + m * 1.8, e + d * 3.4 + m * 3.2, e + m * 1.8], ramp('#6a0e12', '#b8301a', '#f0681e', '#ffb03c', '#ffe08a'), base=.58); [strand(c, e + d * z, math.degrees(math.atan2(d[0], -d[1])) + a_, 4, 2.2, 1.7, .3, ramp('#a8241a', '#ec5a1e', '#ff9628', '#ffc84a'), 26, w['ph'] * 2 + z, 0) for z, a_ in ((4, 24), (8, -20))]; hot = ramp('#c8401a', '#ff8a2a', '#ffd070', '#fff4c0'); c.tube([e + d * 1 - m * .4, e + d * 7 - m * .8, e + d * 13 + m * 1.6], [.7, .9, .3], hot, True)
SEA_, GOLD_ = ramp('#0e3a4a', '#1f7488', '#3fa6b4', '#7cd8d6', '#c8fbf2'), ramp('#5a4a30', '#94804a', '#d0b870', '#f6ecb4')
def trident(c, h, u, w): # nobody made it: a current that has decided to be a spear, and three waves breaking off the end of it
    d = turned(u, -6); n = np.array([d[1], -d[0]]); ph = w['ph'] * 2; W_ = ramp('#0f3478', '#1c62b8', '#389ce0', '#80dcf0', '#d4fafa'); FO = ramp('#80dcf0', '#c8f4f8', '#ffffff'); lit = ramp('#8df0ff', '#d4fcff', '#ffffff')
    for o in (0, math.pi): P = [h + d * z + n * 1.7 * math.sin(z * .42 + ph + o) for z in np.linspace(-25, 20, 24)]; c.tube(P, np.interp(range(24), [0, 5, 23], [.3, 1.5, 1.7]), W_ if o else W_[1:], base=.5)
    t = h + d * 20
    for k, L, bend_ in ((-1, 15, -6.5), (0, 23, 0), (1, 15, 6.5)): q = [t + n * k * 1.5, t + d * L * .35 + n * (k * 5.6 + bend_ * .2), t + d * L * .75 + n * k * 6.6, t + d * L + n * (k * 5.0 + .8 * math.sin(ph))]; c.tube(q, [2.2, 2.5, 1.7, .3], W_[1:], base=.56); c.tube(q[1:], [.8, .7, .2], lit, True); [c.poly([q[1] + d * z + n * (k or 1) * 1.6, q[1] + d * (z - 4) + n * (k or 1) * 5.4, q[1] + d * (z - 2.4) + n * (k or 1) * 1.4], FO, base=.66) for z in ((3, 8) if k else (5, 11))]
    [c.tube([h + d * z + n * 1.8 * math.sin(z + ph), h + d * (z - 5) + n * (4.6 * math.sin(z + ph))], [1.2, .3], FO, base=.66) for z in (-18, -9, 9, 16)]
def moon(c, h, u, w): # a whirlpool, lifted out of the sea and held by the edge of it
    m = h + u * 7.6; ph = w['ph'] * 2.4; W_ = ramp('#0a1c48', '#14489c', '#2a86dc', '#80dcf0', '#d4fafa'); FO = ramp('#80dcf0', '#d8fafc', '#ffffff'); c.ball(m, 9.4, 9.4, W_[:3], base=.4)
    for z in range(4): A = ph + z * math.pi / 2; P = [m + np.array([math.cos(A + q * 2.5), math.sin(A + q * 2.5)]) * (1.4 + 8.8 * q) for q in np.linspace(0, 1, 13)]; c.tube(P, np.interp(range(13), [0, 7, 12], [.6, 2.1, 1.0]), W_[1:] if z % 2 else W_[2:], base=.56); e = P[-1]; g = A + 2.5; o = np.array([math.cos(g), math.sin(g)]); f_ = np.array([-math.sin(g), math.cos(g)]); c.poly([e - f_ * 3.4, e + o * 3.4 + f_ * 3.4, e + f_ * 1.6], FO, base=.68)
    for z in range(8): g = ph * 1.3 + z * math.pi / 4; o = np.array([math.cos(g), math.sin(g)]); f_ = np.array([-math.sin(g), math.cos(g)]); c.poly([m + o * 9 - f_ * 2, m + o * 12.6 + f_ * 3.2, m + o * 9.4 + f_ * 1.8], FO, base=.64)
    c.ball(m, 1.9, 1.9, ramp('#8df0ff', '#d4fcff', '#ffffff'), True)


def shard(c, a, ang, L, r, ram, glow=False):
    g = math.radians(ang); d = np.array([math.sin(g), -math.cos(g)]); n = np.array([-d[1], d[0]]); a = np.array(a, float)
    c.poly([a - n * r, a + d * L * .3 - n * r * 1.1, a + d * L, a + d * L * .25 + n * r * .2], ram, glow, base=.8, tilt=(0, 0)); c.poly([a + n * r, a + d * L * .3 + n * r, a + d * L, a + d * L * .25 + n * r * .1], ram, glow, base=.4, tilt=(0, 0))


def claws(c, h, u, k, r, L, ram, n=3, spread=1.5):
    v = np.array([u[1], -u[0]]); [c.tube([h + v * q * r * .6, h + v * q * r * spread * .7 + u * L * .5, h + v * q * r * .5 + u * L], [r * .42, r * .36, .2], ram) for q in np.linspace(-1, 1, n)]


# ---------------------------------------------------------------- foes: each kind has one shape, and each element grows its own things on it
EL = dict(fire=(ramp('#3a1218', '#74201c', '#b83c1e', '#e8742c'), ramp('#ffb648', '#ffe08a', '#fff6cc')), water=(ramp('#10284a', '#1c4a72', '#2f7c9c', '#66b8c4'), ramp('#7ff0f0', '#c8ffff', '#ffffff')), volt=(ramp('#3a2410', '#6c4418', '#b07a24', '#ecbc4c'), ramp('#ffe254', '#fff6a8', '#ffffff')), dark=(ramp('#180e2c', '#32205a', '#563890', '#8a68c8'), ramp('#c89cff', '#ecd8ff', '#ffffff')), grass=(ramp('#1e2a1a', '#38491f', '#5f702c', '#94a048'), ramp('#d8f088', '#f4ffc4', '#ffffff')),
          wind=(ramp('#3a3050', '#6e6284', '#a898ac', '#e4d4cc'), ramp('#fff0c0', '#fff8e0', '#ffffff')))
def grows(c, p, el, w, k=1., ang=-40):
    """What an element grows on whoever serves it: a little of it, at p."""
    m, g = EL[el]; ph = w['ph']; p = np.array(p, float)
    if el == 'fire': [strand(c, p + (x * k, 0), 180 - ang * .6 + a + 9 * math.sin(ph * 1.4 + x), 5, 2.1 * k, r * k, .3, r_, 14, ph + x, 10, r_ is g) for x, a, r, r_ in ((-2, 20, 2.6, m), (1.6, -6, 2.2, m), (-.4, 8, 1.4, g))]
    elif el == 'water': [c.poly([p + (x * k, 1), p + ((x - 3.4) * k, -h * k), p + ((x + .6) * k, -h * .55 * k), p + ((x + 2.6) * k, .6)], m, base=.7) for x, h in ((-3.4, 8), (0, 11), (3, 7))]; c.ball(p + (0, -1), 1.3 * k, 1.3 * k, g, True)
    elif el == 'volt': [c.poly([p + (x * k, 1), p + ((x - 2) * k, -4 * k), p + ((x + .4) * k, -4.6 * k), p + ((x - 1.6) * k, -h * k), p + ((x + 2.6) * k, -5.4 * k), p + ((x + 1.2) * k, -4.4 * k), p + ((x + 3) * k, .6)], VOLT[2:5], base=.62) for x, h in ((-3, 10), (1, 13))]; c.ball(p + (0, -1), 1.2 * k, 1.2 * k, g, True)
    elif el == 'dark': [wisp(c, p + (x * k, 0), -math.pi / 2 - .4, h * k, 2.7 * k, ph + x, DARK[1:4], .8) for x, h in ((-3, 12), (0, 15), (3, 11))]
    elif el == 'wind': [c.poly([p + ((x + 1.6) * k, 1), p + ((x - 3) * k, -h * .7 * k), p + ((x - 8) * k, -h * k), p + ((x - 5) * k, -h * .4 * k), p + ((x - 1.6) * k, 1)], ramp('#6e6284', '#a898ac', '#ece0d4', '#ffffff'), base=.6) for x, h in ((-3, 9), (.4, 11), (3.4, 9))]
    else: [strand(c, p + (x * k, 0), 180 + a, 4, 2.4 * k, 1.5 * k, .5, ramp('#2b1f1a', '#4e382a', '#74563c'), 8, x, 14) for x, a in ((-2, -24), (1, 8))]; c.cloud([(p[0] + x * k, p[1] - y * k, r * k) for x, y, r in ((-4, 8, 2.8), (0, 10.4, 3.2), (3.6, 8.4, 2.6))], m, .62)
tint = lambda r, m, k: np.clip(np.asarray(r) * (1 - k) + np.array([m[min(3, int(i * 4 / len(r)))] for i in range(len(r))]) * k, 0, 255)
RAG = RAG_ = ramp('#17141f', '#2a2534', '#423b4c', '#625868', '#8a7f8a'); BONE = ramp('#5c5044', '#948672', '#cdbf9e', '#f0e6cc'); HUSK = HUSK_ = ramp('#2a2430', '#473d48', '#6c5e64', '#988a86', '#c4b6a8')
def imp(c, b, w, el):
    """A husk: somebody the element went through and left. Lean, bent, bandaged, a bone mask with one long horn, and hooked blades where the hands were."""
    m, g = EL[el]; T = b.s['torso'] * b.k + 1.6; fa, na = b.order('hand'); ff, nf = b.order('foot'); blowing = w['cloth']; HUSK, RAG = tint(HUSK_, m, .42), tint(RAG_, m, .3)
    def arm(s):
        b.far(c, 'hand' + s); a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); L = np.hypot(*(h - e)); u = u if L > 2.4 else np.array([1., 0]); n = np.array([u[1], -u[0]]); c.tube([a, e], [2.2, 1.7], HUSK); c.tube([e, h], [1.8, 2.2], RAG[1:]); [c.tube([e + (h - e) * k - n * 1.9, e + (h - e) * (k + .1) + n * 1.9], [.5, .5], HUSK[2:]) for k in (.2, .5, .8)]
        d = turned(u, -16); k = np.array([d[1], -d[0]]); c.poly([h - d * 1.6 - k * 1.3, h + d * 7 - k * 2.6, h + d * 14.5 + k * .8, h + d * 17 + k * 6, h + d * 11.6 + k * 1.8, h + d * 6 + k * 1.2, h - d * 1.4 + k * 1.5], ramp('#3a3844', '#6c6a78', '#a4a4b0', '#dedee2'), base=.6); c.tube([h + d * 6 + k * 1.2, h + d * 11.6 + k * 1.8, h + d * 16.4 + k * 5.6], [.4, .6, .4], g, True); b.near(c)
    def legi(s): b.far(c, 'foot' + s); a, k, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; c.tube([a, a + (k - a) * .5, k], [3.1, 3.0, 2.1], RAG); c.tube([k, f], [2.0, 1.5], HUSK[:4]); [c.tube([k + (f - k) * q + (-1.8, 0), k + (f - k) * (q + .1) + (1.8, 0)], [.5, .5], RAG[2:]) for q in (.3, .6)]; shoe(c, b, s, HUSK[:4], 1.5, 4.6); b.near(c)
    arm(fa); legi(ff); grows(c, b.T(0, T * .82, -3.4), el, w, .95, -50); legi(nf)
    c.loft(*b.trunk([(-1.0, 3.6, 3.0, 0), (T * .3, 2.8, 2.5, .2), (T * .66, 4.4, 3.4, .4), (T * .94, 4.6, 2.8, 0), (T + .8, 2.2, 1.9, 0)]), HUSK); c.poly([b.T(-4, T * .98, 1.6), b.T(1, T, 2.6), b.T(3.4, T * .4, 3.2), b.T(2.6, 0, 2.8), b.T(-1, T * .3, 3.6)], RAG[1:], base=.56)
    for x, z in ((2, -1.8), (-2, 2.4)): o = b.T(x, .6, z); gq = math.radians(blowing * .5 + math.sin(w['ph'] + x) * 8); d = np.array([-math.sin(gq), math.cos(gq)]); q = np.array([d[1], -d[0]]); c.poly([o - q * 2.6, o + q * 2.6, o + d * 9 + q * 3.4, o + d * 7.6 + q * .8, o + d * 11 - q * .6, o + d * 8 - q * 3], m if z > 0 else RAG, base=.56)
    c.tube([b.T(-3, .8, 2), b.T(0, .4, 3.4), b.T(3, .8, 2)], [.8, .9, .8], RAG[2:])
    c.tube([b.J['neck'] - b.up * 1.6, b.H(0, 2, 0)], [1.8, 1.9], HUSK[:3]); c.poly([b.H(-4.6, 1, -1), b.H(-5.2, 7, -1), b.H(-2.6, 11, -.6), b.H(2.6, 11, -.6), b.H(5.2, 7, -1), b.H(4.6, 1, -1), b.H(0, -1.6, -4.4)], RAG, curve=True, base=.56) # a hood, and in it
    if b.sees('head', 0, 1) > -.2: c.poly([b.H(-3.6, 8.8, 3), b.H(0, 9.6, 4.6), b.H(3.6, 8.8, 3), b.H(3.4, 4.2, 4.2), b.H(1.4, -2.4, 6.8), b.H(-1.4, -2.4, 6.8), b.H(-3.4, 4.2, 4.2)], BONE, base=.66); c.tube([b.H(0, 8.6, 4.9), b.H(-.5, 4, 5.8), b.H(.3, .4, 6.8)], [.5, .45, .3], BONE[:2]); c.tube([b.H(-2.4, 5.4, 4.6), b.H(2.4, 5.4, 4.6)], [.55, .55], m[:2]) # no eyes in it: one groove, straight across
    c.tube([b.H(1.0, 9.0, 3.4), b.H(1.8, 13, 3.0), b.H(1.6, 17.4, .4), b.H(.8, 20.6, -3.4)], [1.7, 1.4, 1.0, .3], BONE, base=.6); arm(na)


def spitter(c, b, w, el):
    """An acolyte: a heavy robe to the ground, a hood with only light in it, and a pot of the element carried in both arms, which it empties over people."""
    m, g = EL[el]; T = b.s['torso'] * b.k + 1.6; q = 1 + w.get('swell', 0) * 1.5; ph = w['ph']; H = np.array(b.J['hips']); lo = max(b.J['footR'][1], b.J['footL'][1]) + 1.2; fx = [b.J['footR'][0], b.J['footL'][0]]; hi, bk = max(fx + [H[0] + 2]), min(fx + [H[0] - 2]); sway = w['cloth'] * .05; robe = tint(ramp('#1a1622', '#332c3e', '#52485a', '#7a6c7c'), m, .55); C = b.T(0, T * .42, 13.5) + (0, 1); fl = lambda k, a=1.: math.sin(ph + k) * a
    for s in 'LR': shoe(c, b, s, HUSK[:3], 1.6, 4.4)
    c.poly([b.T(-4, 1, -2), b.T(4, 1, 2), (hi + 4.4, (H[1] + lo) / 2), (hi + 5.4 + fl(0), lo - 2.4), ((hi + bk) / 2 + 2, lo - 1.2 + fl(1, .6)), (bk - 3 - sway, lo - .6), (bk - 7 - sway * 2 + fl(2), lo - 2.6), (bk - 4 - sway, (H[1] + lo) / 2)], robe, curve=True, base=.54); [c.tube([b.T(x, 1, 1), ((hi + bk) / 2 + x * 1.7 - sway, lo - 3)], [.4, .6], robe[:2]) for x in (-2.6, .4, 3)]
    c.poly([b.T(-2, 1.5, 2.6), b.T(2.2, 1.5, 2.6), (hi + 3.4 + fl(0), lo - 6), (hi + .6, lo - 3.6 + fl(1)), (hi - 2, lo - 6.4)], m, base=.54) # a strip of its colour down the front
    grows(c, b.T(0, T * .95, -4), el, w, .8, -50)
    c.loft(*b.trunk([(-1.0, 5.0, 4.2, 0), (T * .4, 5.2, 4.4, .2), (T * .8, 5.6, 4.0, 0), (T + 1, 3.0, 2.6, 0)]), robe); c.poly([b.T(-7, T * .74, 0), b.T(-5, T + 1.6, -1), b.T(0, T + 2.6, 0), b.T(5, T + 1.6, -1), b.T(7, T * .74, 0), b.T(0, T * .56, 4)], RAG[1:], curve=True, base=.6)
    c.poly([b.H(-5, 0, -1), b.H(-5.8, 6, -1.4), b.H(-3.4, 11.4, -1.6), b.H(0, 14.6, -4.4), b.H(3.4, 11.4, -.6), b.H(5.8, 6, 0), b.H(5, 0, 0), b.H(0, -2, -4)], RAG[1:], curve=True, base=.6)
    if b.sees('head', 0, 1) > -.2: c.poly([b.H(-3.4, 8.4, 3.2), b.H(0, 9.8, 4), b.H(3.4, 8.4, 3.2), b.H(3.0, 1.6, 4), b.H(0, -.6, 4.6), b.H(-3.0, 1.6, 4)], ramp('#050409', '#0a0812', '#12101c'), curve=True); c.ball(b.H(0, 4.2, 4.6), 1.5, 2.2, g, True)
    c.ball(C, 7.4 * q, 7.0 * q, HUSK, base=.52); c.tube([C + (-6.6 * q, 1.6), C + (0, 3.4 * q), C + (6.6 * q, 1.4)], [.8, 1.0, .8], m); [c.tube([C + (x * q, -1 * q), C + (x * .7 * q, 2 * q), C + ((x + 1) * q, 4.6 * q)], [.5, .7, .4], g, True) for x in (-3.6, 1.6)]
    c.tube([C + (-4.4 * q, -6.2 * q), C + (4.8 * q, -6.2 * q)], [1.7, 1.7], HUSK[1:], base=.6); grows(c, C + (.4, -6.6 * q), el, w, .62 * q, 0)
    for s in b.order('hand'): a = b.J['arm' + s]; h = C + ((-1.6, 6.6 * q) if s == 'R' else (3.4, 6.4 * q)); e = (a + h) / 2 + (-3.4, 2.4); c.tube([a, e, h - (1.6, 0)], [2.8, 2.9, 2.2], robe, base=.6); c.tube([h - (1.6, .2), h + (1.6, 0)], [1.5, 1.3], HUSK[1:])


def brute(c, b, w, el):
    """A boulder that got up. One arm is far too big."""
    m, g = EL[el]; st = tint(ramp('#1c1b25', '#34333f', '#54535e', '#807f86'), m, .2); T = b.s['torso'] * b.k + 3; tuft = lambda p, L: (shard(c, p, -30, L, 2.2, g, True), shard(c, p + (2.6, 0), 8, L * .8, 2.0, g, True)) if el == 'fire' else ([c.tube([p + (x, 1), p + (x * 1.6, -L * .6), p + (x * 1.2 + 1, -L)], [1.5, 1.3, 1.0], m, base=.7) for x in (-2.6, 0, 2.6)]) if el == 'water' else c.cloud([(p[0] + x, p[1] - y, r) for x, y, r in ((-3.6, 1, 3), (0, 3, 3.6), (3.4, 1, 2.8))], m, .62)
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


def reaver(c, b, w, el):
    """The one worth being afraid of: a suit of black plate with nobody in it. A cleaver as long as its leg in one hand, its own element burning in the other, and it knows how to use both."""
    m, g = EL[el]; st = ramp('#08070c', '#13121a', '#22202c', '#383642', '#5e5c6a'); red = ramp('#3a0e18', '#6c1a26', '#a42e34', '#d8584a'); T = b.s['torso'] * b.k + 2; hot = m[1:]; blow = w['cloth']
    for k, (x, n, r) in enumerate(((3, 9, 3.4), (0, 11, 3.8), (-3, 9, 3.2))): strand(c, b.T(x, T * .98, -3), 20 + blow * .8 + k * 7, n, 2.7, r, .8, red, 18, w['ph'] + k, 10)
    def arm(s):
        b.far(c, 'hand' + s); a, e, h = b.J['arm' + s], b.J['fore' + s], b.J['hand' + s]; u = b.unit(h - e); L = np.hypot(*(h - e)); u = u if L > 3 else np.array([1., 0]); n = np.array([u[1], -u[0]])
        if s == 'R': # the cleaver: straight back, hooked end, and the edge is lit
            d = turned(u, -18); k = np.array([d[1], -d[0]]); q = lambda t, z: h + d * (3 + 34 * t) + k * z; c.tube([h - d * 6, h + d * 3], [1.3, 1.3], red); c.poly([q(0, -1.6), q(.5, -2.4), q(.92, -3.4), q(1.02, -1), q(1.06, 5.6), q(.86, 3.8), q(.4, 4.4), q(.06, 3.4)], st, base=.6); c.tube([q(.08, 3.4), q(.4, 4.3), q(.84, 3.8), q(1.05, 5.4)], [.6, .9, .9, .5], g, True)
        c.tube([a, e], [2.8, 2.4], st[:4]); c.tube([e, h], [2.6, 3.0], st); c.tube([e + u * 1 - n * 2.6, e + u * 1 + n * 2.6], [.7, .7], red[1:]); c.ball(h, 2.4, 2.3, st, base=.6)
        if s == 'L': o = h + u * 3.4 + (0, -4.4); [c.ball(o + (2.4 * math.sin(w['ph'] * 2 + z * 2.1), -z * 2.6), 4.0 - z * 1.0, 4.2 - z * 1.0, hot if z == 0 else g, z > 0) for z in range(3)]; c.ball(o, 2.4, 2.6, g, True)
        b.near(c)
    arm('L')
    for s in b.order('foot'): b.far(c, 'foot' + s); a, k, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; c.tube([a, k], [3.2, 2.5], st[:4]); c.tube([k, f], [2.6, 2.0], st); c.poly([k + (-3, 1), k + (0, -4.4), k + (4.4, -.6), k + (2, 3.4)], st[1:], base=.62); shoe(c, b, s, st, 1.9, 5.4); b.near(c)
    c.loft([b.T(0, -1.6, 0), b.T(0, T * .3, .2), b.T(0, T * .62, .4), b.T(0, T * .92, 0)], [b.wide('torso', 4.6, 3.8), b.wide('torso', 3.6, 3.2), b.wide('torso', 6.4, 4.6), b.wide('torso', 6.6, 4.0)], st); c.poly([b.T(-4.4, T * .92, 3), b.T(4.4, T * .92, 3), b.T(3.0, T * .5, 4.6), b.T(0, T * .36, 4.8), b.T(-3.0, T * .5, 4.6)], st[1:], base=.6); c.tube([b.T(0, T * .86, 4.6), b.T(0, T * .46, 5.0)], [1.3, .5], g, True); [strand(c, b.T(x, .2, 2.6), blow * .4 - w['front'] * .3, 5, 2.4, 2.4, 1.2, red, 10, w['ph'] + x) for x in (-2, 2)]
    # a helm like a beak, and what is in there instead of a face
    c.poly([b.H(-4.8, 1, -2), b.H(-5.0, 8, -1), b.H(-2.4, 12, .4), b.H(2.4, 12, .4), b.H(5.0, 8, -1), b.H(4.8, 1, -2), b.H(1.6, -1.6, 5.4), b.H(-1.6, -1.6, 5.4)], st, base=.6); c.poly([b.H(-3.6, 8.4, 3), b.H(0, 9.6, 5), b.H(3.6, 8.4, 3), b.H(1.2, 1.2, 7.4), b.H(-1.2, 1.2, 7.4)], st[1:], base=.66); c.tube([b.H(-2.0, 7.0, 5.0), b.H(-.4, 3.0, 6.8)], [.8, .5], g, True)
    for s_ in (1, -1): c.dim = .76 if b.sees('head', s_, 0) < 0 else 1.; c.tube([b.H(s_ * 3.6, 10, -.6), b.H(s_ * 7.6, 12.6, -2.4), b.H(s_ * 9.0, 18, -2.0), b.H(s_ * 6.6, 23, .6)], [2.2, 2.0, 1.4, .4], red, base=.6); c.dim = 1.
    for s in 'LR': q = b.J['arm' + s]; c.poly([q + (-5.4, 3), q + (-6, -2.6), q + (-1, -5.8), q + (4.8, -3), q + (4.8, 3)], st[1:], base=.6); c.tube([q + (-5.4, 3), q + (0, 3.8), q + (4.8, 3)], [.6, .7, .6], red[2:])
    arm('R')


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
    elif el == 'volt': [bolt(c, zig(H + (x, y + 1), H + (x - 4, y - L), 4, 2.4, np.random.default_rng(int(x * 7 + w['ph'] * 5) + 60)), 1.3) for x, y, L in ((-7, -6, 11), (-2, -10, 14), (4, -10, 12))]
    elif el == 'dark': [wisp(c, H + (x, y), -math.pi / 2 - .3, L, 3.2, w['ph'] + x, DARK[1:4], .8) for x, y, L in ((-8, -5, 13), (-3, -9, 16), (2, -10, 15), (6, -8, 12))]
    elif el == 'wind': [c.poly([H + (x + 1.6, y + 1), H + (x - 1, y - 7), H + (x - 6, y - L), H + (x - 5, y - 4), H + (x - 2, y + 1)], ramp('#6e6284', '#a898ac', '#ece0d4', '#ffffff'), base=.58) for x, y, L in ((-7, -6, 11), (-3, -10, 13), (1, -12, 12), (5, -12, 9))]
    else: [(c.tube([H + (x, y), H + (x - .4, y - h_)], [1.1, .9], belly), c.poly([H + (x - r_, y - h_ + 1), H + (x - r_ * .6, y - h_ - 2.4), H + (x + r_ * .6, y - h_ - 2.4), H + (x + r_, y - h_ + 1)], ramp('#8c3a40', '#bc6050', '#e09a78'), curve=True, base=.66)) for x, y, h_, r_ in ((-8, -6, 4, 3.4), (-2, -11, 6, 4.4), (3.4, -12, 3, 2.8))]
    c.tube([H + (8, 1), H + (10, 5), (H[0] + 9 + (6 if hop else 0), k - 1 if not hop else H[1] + 7)], [2.4, 1.8, 1.3], m); hind(2, m)


def shell(c, b, w, el):
    """A bulwark: as tall as any of them, in plate, behind a door of a shield. Nothing gets through the front of it; come from behind, or from above."""
    m, g = EL[el]; st = ramp('#14131c', '#282632', '#454250', '#6e6a78', '#a09ca6'); T = b.s['torso'] * b.k + 2; ff, nf = b.order('foot'); C = b.T(0, T * .2, 15.5) + (0, 4); lean = (b.tup[0] * 9)
    def leg_(s): b.far(c, 'foot' + s); a, k, f = b.J['leg' + s], b.J['shin' + s], b.J['foot' + s]; c.tube([a, a + (k - a) * .5, k], [4.0, 3.8, 2.8], RAG); c.tube([k, f], [2.8, 2.4], st); c.poly([k + (-3, 1.4), k + (-.4, -4), k + (4.2, -1.6), k + (2.6, 3.6)], st[1:], base=.62); shoe(c, b, s, st, 2.3, 5.4); b.near(c)
    a, e = b.J['armR'], b.J['foreR']; h = b.J['handR']; b.far(c, 'handR'); u = b.unit(h - e); d = turned(u, -26); n = np.array([d[1], -d[0]])
    leg_(ff); leg_(nf); c.loft(*b.trunk([(-1.6, 5.6, 4.4, 0), (T * .32, 4.6, 3.8, .2), (T * .66, 6.8, 4.8, .4), (T * .94, 7.0, 4.2, 0), (T + 1, 3.0, 2.6, 0)]), st); [c.tube([b.T(-4.4, T * y, 2.6), b.T(0, T * (y - .05), 4.8), b.T(4.4, T * y, 2.6)], [.6, .7, .6], st[3:]) for y in (.3, .52)]
    for x, z in ((3, -2), (-3, 1)): o = b.T(x, .6, z); gq = math.radians(w['cloth'] * .3 + math.sin(w['ph'] + x) * 6); q = np.array([-math.sin(gq), math.cos(gq)]); v = np.array([q[1], -q[0]]); c.poly([o - v * 3, o + v * 3, o + q * 14 + v * 3.6, o + q * 12 , o + q * 14.6 - v * 3.4], m, base=.54)
    grows(c, b.T(-2, T * .98, -4), el, w, 1.05, -50)
    c.tube([a, e], [3.2, 2.7], RAG[1:]); c.tube([e, h], [2.8, 2.8], st); c.tube([h - d * 6, h + d * 13], [1.1, 1.1], ramp('#2e2220', '#54403a', '#7c6250')); q = h + d * 14; c.poly([q - n * 3 - d * 3, q - n * 5.4, q - n * 3 + d * 4, q + n * 3 + d * 4, q + n * 5.4, q + n * 3 - d * 3], st[1:], base=.6); c.tube([q - n * 2.4 + d * .5, q + n * 2.4 + d * .5], [.8, .8], g, True); b.near(c) # a short mace
    for s_ in 'LR': q = b.J['arm' + s_]; c.poly([q + (-6, 3), q + (-6.4, -2.8), q + (-1, -6.4), q + (5.2, -3.4), q + (5.6, 3), q + (0, 4.4)], st[1:], curve=True, base=.6); c.tube([q + (-5.8, 3), q + (0, 4.2), q + (5.4, 3)], [.6, .8, .6], m[1:])
    c.tube([b.J['neck'] - b.up * 1.6, b.H(0, 2, 0)], [2.4, 2.4], st[:3]); c.poly([b.H(-5, 0, -2), b.H(-5.4, 8, -1), b.H(-3.6, 12, 0), b.H(3.6, 12, 0), b.H(5.4, 8, -1), b.H(5, 0, -2), b.H(3.4, -1, 4.4), b.H(-3.4, -1, 4.4)], st, base=.62) # a bucket of a helm
    if b.sees('head', 0, 1) > -.2: c.tube([b.H(-3.6, 6.4, 3.8), b.H(0, 6.6, 5.4), b.H(3.6, 6.4, 3.8)], [.55, .75, .55], g, True); c.tube([b.H(0, 6, 5.5), b.H(0, 0, 5.4)], [.5, .4], st[:2]); c.tube([b.H(0, 12.4, 1), b.H(0, 13.6, -4)], [1.2, .8], m[1:])
    pl = {'fire': st[1:], 'water': ramp('#14304c', '#235878', '#3f8aa4', '#86c6cc'), 'grass': ramp('#2b1f1a', '#4a3528', '#6e543c', '#98785a'), 'wind': ramp('#4c4460', '#7c7290', '#b0a4b0', '#e4d8d0'), 'volt': COPPER[:4], 'dark': DARK[:4]}[el]; P = lambda x, y: C + np.array([x + lean * (-y / 24), y]); edge = [P(-5.4, -20), P(1, -23), P(5.6, -20), P(6.8, -6), P(6.0, 10), P(1, 18), P(-4.6, 11), P(-6, -5)]
    c.poly([q_ + (1.6, .6) for q_ in edge], st[:3], base=.4); c.poly(edge, pl, base=.58); c.tube(edge + edge[:1], [1.0] * 9, st[2:], base=.6); [c.ball(P(x, y), .9, .9, st[3:]) for x, y in ((-3.6, -17), (3.8, -17), (-3.4, 8), (4.2, 7.4))]
    c.poly([P(-2.6, -8), P(.6, -14), P(3.6, -8), P(.8, 2)], st[1:], base=.6); c.ball(P(.6, -7), 1.9, 2.8, g, True) # and set in it, what it serves
    if el == 'fire': [c.tube([P(*q_) for q_ in Q], [.7, .7, .3], g, True) for Q in (((-4, 2), (-1, 6), (-2, 11)), ((4.4, -1), (2, 5), (3.6, 9)))]
    elif el == 'grass': c.cloud([(*P(x, y), r_) for x, y, r_ in ((-4, 9, 2.4), (-1, 12, 2.6), (3, 10, 2.2), (-4.6, -17, 2.2), (-1, -20, 2.4))], m, .6)


# ---------------------------------------------------------------- filming
HA = dict(px=36, fat=1.24, torso=.45, sh=.2, upper=.27, fore=.29, hip=.1, thigh=.39, shin=.4, foot=.06, head=.16, hs=1.0, lift=.85)   # broad, heavy
HM = dict(px=33.5, fat=1.1, torso=.47, sh=.15, upper=.29, fore=.29, hip=.08, thigh=.455, shin=.465, foot=.05, head=.16, hs=.9, lift=1.0)    # upright, easy
HK = dict(px=32, torso=.46, sh=.145, upper=.27, fore=.29, hip=.07, thigh=.45, shin=.47, foot=.05, head=.16, hs=.84, lift=1.05)    # long, light
HL = dict(px=31.5, fat=1.14, torso=.5, sh=.21, upper=.29, fore=.31, hip=.1, thigh=.42, shin=.43, foot=.06, head=.16, hs=.92, lift=.9)    # tall, square in the shoulder
HJ = dict(px=33, fat=1.24, torso=.46, sh=.18, upper=.27, fore=.28, hip=.075, thigh=.43, shin=.45, foot=.05, head=.16, hs=.96, lift=1.0)    # quick
HW = dict(px=33.5, fat=1.24, torso=.5, sh=.2, upper=.31, fore=.33, hip=.08, thigh=.47, shin=.48, foot=.05, head=.15, hs=.84, lift=1.0)    # tall, stooped
HERO_MOVES = lambda own: {'idle': 12, 'run': 16, 'sprint': 12, 'air': 11, 'roll': 12, 'skid': 6, 'land': 6, 'dash': 6, 'hurt': 5, 'guard': 7, 'fall': 10, 'victory': 12, 'transform': 22, **own}
CAST = dict(
    ashka=(ashka, HA, 'ashka', (150, 130), HERO_MOVES(dict(air1=11, air2=14, air3=13, air4=16, punch1=11, punch2=11, upper=12, knee=11, backfist=13, kick=15, axe=16, dive=8, blast=15, comet=13, fly=10, hover=12, turn=9))), maren=(maren, HM, 'maren', (190, 140), HERO_MOVES(dict(air1=12, air2=15, air3=12, air4=16, whip1=12, whip2=12, lance=12, twirl=16, crash=16, spin=16, dive=8, raise_=16, carve=10, turn=10))),
    linden=(linden, HL, 'linden', (176, 150), HERO_MOVES(dict(air1=11, air2=15, air3=13, air4=16, cast1=11, sweep=12, whirl=16, slam=16, dive=8, plant=16, perch=10, glide=10, turn=10))),
    kestrel=(kestrel, HK, 'kestrel', (176, 140), HERO_MOVES(dict(air1=11, air2=14, air3=12, air4=16, fan1=11, fan2=11, gyre=16, loft=13, gale=16, dive=8, raise_=14, soar=10, turn=10))),)
CAST['juno'] = (juno, HJ, 'juno', (176, 140), HERO_MOVES(dict(air1=11, air2=14, air3=12, air4=16, kick=15, upper=12, bat1=11, bat2=11, bat3=14, bat4=16, spin=16, dive=8, raise_=14, comet=13, fly=12, hover=12, turn=9)))
CAST['morrow'] = (morrow, HW, 'morrow', (196, 156), HERO_MOVES(dict(air1=12, air2=14, air3=13, air4=16, whip1=12, whip2=12, lance=12, sweep=12, twirl=16, crash=16, upper=12, spin=16, dive=8, raise_=14, blast=15, hover=12, turn=9)))
IMP = dict(px=25, torso=.44, sh=.16, upper=.3, fore=.32, hip=.08, thigh=.36, shin=.37, foot=.06, head=.16, hs=.8); SPIT = dict(px=25, torso=.46, sh=.2, upper=.24, fore=.26, hip=.1, thigh=.3, shin=.32, foot=.06, head=.16, hs=.86); BULW = dict(px=31, torso=.48, sh=.22, upper=.28, fore=.29, hip=.11, thigh=.42, shin=.42, foot=.07, head=.17, hs=.94)
BRUTE = dict(px=30, fat=1.12, torso=.6, sh=.3, upper=.44, fore=.46, hip=.13, thigh=.38, shin=.38, foot=.12, head=.3, view=38, neck=.12); WARD = dict(px=62, torso=.5, sh=.24, upper=.4, fore=.42, hip=.09, thigh=.44, shin=.44, foot=.06, head=.18, view=34, neck=.06, hs=.84, line=0)
for e in EL:
    f = lambda fn, e=e: (lambda c, b, w: fn(c, b, w, e))
    CAST['imp_' + e] = (f(imp), IMP, 'imp', (120, 92), dict(idle=8, run=12, windup=9, claw=9, hurt=3, stunned=6, fall=6)); CAST['spitter_' + e] = (f(spitter), SPIT, 'imp', (110, 92), dict(idle=8, run=12, spit=14, hurt=3, stunned=6, fall=6))
    CAST['brute_' + e] = (f(brute), BRUTE, 'titan', (150, 120), dict(idle=8, run=12, smash=18, hurt=3, stunned=6, fall=7)); CAST['warden_' + e] = (f(warden), WARD, 'titan', (270, 220), dict(idle=8, run=10, smash=14, swipeR=11, swipeL=11, roar=11, stunned=6, fall=9))


REAV = dict(px=34, fat=1.24, torso=.5, sh=.2, upper=.3, fore=.31, hip=.09, thigh=.46, shin=.46, foot=.06, head=.17, hs=.9, lift=1.0, view=38)
for e in EL: CAST['reaver_' + e] = ((lambda e: lambda c, b, w: reaver(c, b, w, e))(e), REAV, 'titan', (230, 170), dict(idle=10, run=12, swipeR=12, smash=15, roar=11, spit=12, hurt=4, stunned=6, fall=9))
for e in EL: CAST['keeper_' + e] = ((lambda e: lambda c, b, w: keeper(c, b, w, e))(e), {**BRUTE, 'px': 38}, 'titan', (210, 170), dict(idle=8, run=12, smash=18, roar=11, hurt=3, stunned=6, fall=7))
SMALL = dict(px=22, torso=.5, sh=.2, upper=.2, fore=.2, hip=.12, thigh=.2, shin=.2, foot=.05, head=.1)
for e in EL:
    f = lambda fn, e=e: (lambda c, b, w: fn(c, b, w, e))
    CAST['moth_' + e] = (f(moth), SMALL, 'imp', (90, 72), dict(idle=8, run=8, dive=6, hurt=3, stunned=6, fall=6)); CAST['drifter_' + e] = (f(drifter), SMALL, 'imp', (76, 84), dict(idle=10, run=10, spit=12, hurt=3, stunned=6, fall=6))
    CAST['toad_' + e] = (f(toad), SMALL, 'imp', (90, 64), dict(idle=8, run=10, leap=9, hurt=3, stunned=6, fall=6)); CAST['shell_' + e] = (f(shell), BULW, 'titan', (150, 110), dict(idle=8, run=12, bash=13, hurt=3, stunned=6, fall=6))


CAST['linden'][4].update(lash=13, thorns=14)
# ---- and with the other two things each of them can carry: <hero>_2 and <hero>_3. Whatever is left out here is taken from the plain sheet's list
MORE = {'juno_2': dict(draw=14, draw2=14, volley=16, sweep=12, loft=13), 'juno_3': dict(lance=12, sweep=12, loft=13, thorns=14, gale=16), 'morrow_2': dict(gale=16, fan1=11, gyre=16, loft=13), 'morrow_3': dict(gyre=16, axe=16), 'ashka_2': dict(whip1=12, whip2=12, twirl=16, spin=16, crash=16), 'ashka_3': dict(fan1=11, fan2=11, gyre=16, sweep=13, crash=16, gale=16, loft=13), 'maren_2': dict(loft=13, sweep=13, thorns=14), 'maren_3': dict(fan1=11, fan2=11, gyre=16, loft=13), 'linden_2': dict(crash=16, upper=12), 'linden_3': dict(gale=16, whip1=12, upper=12), 'kestrel_2': {}, 'kestrel_3': dict(lance=12, twirl=16, sweep=13)}
OWNED = {'ashka_2': 'cin1 cin2 cin3', 'ashka_3': 'wng1 wng2 wng3', 'maren_2': 'tri1 tri2', 'maren_3': 'mae1 mae2', 'linden_2': 'stu1 stu2 stu3', 'linden_3': 'ros1 ros2 ros3', 'kestrel_2': 'fnn1 fnn2 fnn3', 'kestrel_3': 'ndl1 ndl2', 'juno_3': 'sky1 sky2 aim hurl', 'morrow_2': 'scy1 scy2 scy3', 'morrow_3': 'lan1 lan2'}
for h_, q in OWNED.items(): MORE[h_].update({m: 12 for m in q.split()}, **{'air_' + m: 11 for m in q.split()[:2] + ([] if h_ != 'juno_3' else ['aim', 'hurl'])}) # and the first two again with nothing under their feet
MORE['juno_2'].update(air_draw=11, air_draw2=11, air_volley=13) # with the bow he never strikes anybody in the air: he shoots them
for h_ in MORE: fn, sp, st_, sz, mv = CAST[h_[:-2]]; CAST[h_] = ((lambda fn, k: lambda c, b, w: fn(c, b, {**w, 'arms': k}))(fn, int(h_[-1]) - 1), sp, st_, (sz[0] + 50, sz[1] + 40), {**mv, **MORE[h_]})  # these two he can do any day
# ---- the same four with nothing held back: no larger, only more so. Their own moves, and some they have only then
POWER = {'ashka': dict(flurry=14, wheel=15, burst=14, meteor=17), 'maren': dict(ribbon=14, rain=15, serpent=15, undertow=17), 'linden': dict(waltz=17, oak=17), 'kestrel': {}, 'juno': dict(flurry=14, wheel=15, burst=14, meteor=17), 'morrow': dict(ribbon=14, waltz=17, undertow=17, serpent=15)}
for h_ in POWER:
    fn, sp, st_, sz, mv = CAST[h_]; CAST[h_ + '_x'] = ((lambda fn: lambda c, b, w: fn(c, b, {**w, 'power': 1}))(fn), sp, st_, (sz[0] + 64, sz[1] + 52), {**mv, **POWER[h_], 'roar': 14})

STILL = ('idle', 'run', 'sprint', 'air', 'roll', 'land', 'hurt', 'guard', 'fall', 'victory', 'transform', 'fly', 'hover', 'carve', 'perch', 'glide', 'soar', 'stunned', 'windup')
# which blows each of those has (Hero._loosed, and the arts): nothing is painted that is never seen
LOOSED = {'ashka_2': 'whip1 whip2 twirl backfist air1 air2 burst meteor wheel blast comet dive upper'.split(), 'ashka_3': 'fan1 fan2 gyre sweep air1 air2 burst meteor wheel blast comet dive upper'.split(), 'juno_2': 'draw draw2 sweep air1 air2 burst meteor wheel raise comet dive spin air4'.split(), 'juno_3': 'lance sweep thorns air1 air2 burst meteor wheel raise comet dive spin air4'.split(), 'kestrel_2': 'fan1 fan2 gyre air1 air2 loft gale raise dive air4'.split(), 'kestrel_3': 'lance sweep twirl gyre air1 air2 loft gale fan2 raise dive fan1 air4'.split(), 'linden_2': 'sweep whirl slam upper air1 air2 oak lash air4 plant cast1 dive thorns'.split(), 'linden_3': 'sweep whip1 whirl gale air1 air2 slam oak lash air4 plant cast1 dive thorns'.split(), 'maren_2': 'lance sweep twirl air1 air2 serpent undertow ribbon raise whip2 dive spin air4 crash'.split(), 'maren_3': 'fan1 fan2 gyre air1 air2 serpent undertow ribbon raise whip2 dive spin air4 crash lance'.split(), 'morrow_2': 'fan1 gyre sweep air1 air2 lance undertow waltz air4 blast whip2 dive crash spin raise'.split(), 'morrow_3': 'whip1 whip2 sweep gyre air1 air2 lance undertow waltz air4 blast dive crash spin raise'.split()}
MORE_ = 4 # pictures more for every blow, now that there is something to see between its keys
QUIET = ('idle', 'run', 'sprint', 'air', 'roll', 'land', 'hurt', 'guard', 'fall', 'victory', 'transform', 'fly', 'hover', 'carve', 'perch', 'glide', 'soar', 'skid', 'dash', 'turn', 'dive')
for h_ in MORE: # and each of them again, with that weapon in their hands
    fn, sp, st_, sz, mv = CAST[h_[:-2]]; own = {**mv, **MORE[h_], **POWER[h_[:-2]], 'roar': 14}; own.pop('transform'); own['victory'] = 6; own['idle'] = 8; own['run'] = 12; own = {k: v for k, v in own.items() if k.rstrip('_') in STILL or k.rstrip('_') in ('skid', 'dash', 'turn', 'dive', 'roar') or k.rstrip('_') in LOOSED[h_] or k in OWNED.get(h_, '').split() or k[:4] == 'air_'}
    CAST[h_ + '_x'] = ((lambda fn, k: lambda c, b, w: fn(c, b, {**w, 'power': 1, 'arms': k}))(fn, int(h_[-1]) - 1), sp, st_, (sz[0] + 90, sz[1] + 64), own)


# How each of them runs. far: how long the stride is, lift: how high the heel comes, lean, arm: how far they swing, back: how far behind them they are carried,
# bend: the elbow, wide: held out from the body, up: how much air there is under them, hold: 1 swings like a pendulum, less snaps from one stride to the next.
GAIT = {'ashka': dict(far=60, lift=96, lean=28, twist=30, arm=66, back=0, bend=92, wide=14, up=.10, hold=.8), 'maren': dict(far=54, lift=78, lean=17, twist=20, arm=34, back=16, bend=42, wide=22, up=.12, hold=.9), 'linden': dict(far=46, lift=66, lean=15, twist=14, arm=26, back=0, bend=58, wide=14, up=.05, hold=1., staff=1),
        'kestrel': dict(far=64, lift=88, lean=36, twist=16, arm=12, back=46, bend=18, wide=36, up=.09, hold=.8), 'juno': dict(far=70, lift=104, lean=32, twist=30, arm=62, back=8, bend=78, wide=16, up=.15, hold=.65), 'morrow': dict(far=40, lift=46, lean=24, twist=12, arm=16, back=26, bend=22, wide=20, up=.03, hold=1.)}
FLAT = {'ashka': dict(far=60, lift=104, lean=42, twist=24, arm=12, back=54, bend=16, wide=26, up=.17, hold=.62, mid=-6, late=2.6), 'juno': dict(far=74, lift=96, lean=24, twist=34, arm=70, back=2, bend=40, wide=20, up=.20, hold=.34, mid=-10, late=5.0, trail=-6)} # flat out
def gait(g, ph):
    s, c = math.sin(ph), math.cos(ph); z = math.copysign(abs(s) ** g['hold'], s); q = lambda v: max(0, v) ** g.get('late', 1.25); F = g['far']; A = g['arm']; M = g.get('mid', -12)
    # the leg that is behind has pushed off and trails, almost straight; the one coming through is folded under them
    p = dict(legR=(M - F * z, 0, -3), legL=(M + F * z, 0, 3), shinR=(8 + g['lift'] * q(math.cos(ph + .30)) + g.get('trail', 14) * max(0, -s), 0, 0), shinL=(8 + g['lift'] * q(-math.cos(ph + .30)) + g.get('trail', 14) * max(0, s), 0, 0),
             armR=(g['back'] + A * z, 0, -g['wide']), armL=(g['back'] - A * z, 0, g['wide']), foreR=(-g['bend'] + 16 * z, 0, 0), foreL=(-g['bend'] - 16 * z, 0, 0), torso=(g['lean'] + 3 * abs(s), g['twist'] * z, 0), hips=(0, -g['twist'] * .6 * z, 3 * z), head=(-g['lean'] * .72, -g['twist'] * .4 * z, 0), root=(0, -.05 + g['up'] * (abs(s) ** .8 - .35), 0))
    if g.get('staff'): p['armR'] = (-26 + 12 * z, 0, -40); p['foreR'] = (-58, 0, 0)
    return p


for h_ in CAST:
    if h_.split('_')[0] in ('ashka', 'maren', 'linden', 'kestrel', 'juno', 'morrow'): CAST[h_] = (*CAST[h_][:4], {k: v + (0 if k.rstrip('_') in QUIET else MORE_) for k, v in CAST[h_][4].items()})


def lerp(a, b, k): return tuple(p + (q - p) * k for p, q in zip(a, b))
def base(stance, n, i, kind, floaty):
    st = {**clips.STANCE['idle'], **clips.STANCE[stance]}
    for q, f in (('torso', 1.0), ('hips', 1.0)):
        if q in st: st[q] = (st[q][0], st[q][1] * f, st[q][2])
    if stance == 'titan': st.update(legR=(-26, 0, -4), shinR=(26, 0, 0), legL=(20, 0, 4), shinL=(14, 0, 0), armR=(-24, 0, -16), armL=(-46, 0, 20), foreR=(-34, 0, 0), foreL=(-50, 0, 0))
    if stance == 'imp': st.update(legL=(18, 0, 6))
    ph = 2 * math.pi * i / n; s, c = math.sin(ph), math.cos(ph)
    if kind == 'run':
        if stance in GAIT: return gait(GAIT[stance], ph), ph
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
    if who in FLAT: return gait(FLAT[who], ph), {**w, 'cloth': 90 if who != 'juno' else 112, 'hair': 84}
    if who == 'ashka':
        q = lambda v: max(0, v) ** 1.2; return dict(torso=(52, 22 * s, 0), hips=(0, -12 * s, 0), head=(-44, -12 * s, 0), legR=(-14 - 66 * s, 0, 0), legL=(-14 + 66 * s, 0, 0), shinR=(10 + 104 * q(math.cos(ph + .4)), 0, 0), shinL=(10 + 104 * q(-math.cos(ph + .4)), 0, 0),
            armR=(16 + 5 * s, 0, -16), armL=(20 - 5 * s, 0, 16), foreR=(-6, 0, 0), foreL=(-6, 0, 0), root=(0, abs(math.cos(ph + .3)) * .1 - .12, .1)), w
    if who == 'morrow': # he does not run; the ground is taken away behind him
        return dict(hips=(0, -16, 0), torso=(46 + 5 * s, 16, 0), head=(-36 - 3 * s, 0, 0), legR=(6 - 6 * c, 0, -4), shinR=(30 + 9 * c, 0, 0), legL=(34 + 6 * c, 0, 6), shinL=(26 + 9 * s, 0, 0), armR=(48 + 9 * s, 0, -34), foreR=(-14 + 6 * c, 0, 0), armL=(66 + 10 * c, 0, 16), foreL=(-10, 0, 0), root=(0, .04 + .05 * s, .04)), {**w, 'cloth': 84, 'hair': 66}
    if who == 'maren':
        return dict(hips=(0, -40, 0), torso=(26 + 9 * s, 14, 6 * c), head=(-20 - 5 * s, 22, 0), legR=(-54 - 8 * s, 0, -14), shinR=(92 + 12 * s, 0, 0), legL=(30 + 6 * c, 0, 20), shinL=(58 + 12 * s, 0, 0), armR=(-98 + 16 * s, 0, -26), foreR=(-10 + 12 * c, 0, 0), armL=(64 + 16 * c, 0, 48), foreL=(-18 + 8 * s, 0, 0), root=(0, -.26 - .05 * s, 0)), {**w, 'cloth': 74, 'hair': 58}
    if who == 'kestrel': # skating on it, side on, one leg trailing, both fans held back like wings
        z = math.copysign(abs(s) ** .6, s); return dict(hips=(0, -14 * z, 6 * z), torso=(46 + 4 * c, 12 * z, -5 * z), head=(-38, 0, 0), legR=(-16 - 54 * z, 0, -6), shinR=(36 + 40 * max(0, z) + 10 * c, 0, 0), legL=(-16 + 54 * z, 0, 6), shinL=(36 + 40 * max(0, -z) - 10 * c, 0, 0), armR=(56 + 12 * s, 0, -46), armL=(56 - 12 * s, 0, 46), foreR=(-6, 0, 0), foreL=(-6, 0, 0), root=(0, -.12 + .06 * abs(c), .04)), {**w, 'cloth': 88, 'hair': 74}
    return dict(hips=(0, -22, 0), torso=(34 + 8 * s, 8, 5 * c), head=(-28 - 5 * s, 0, 0), legR=(-66 - 8 * s, 0, -8), shinR=(84 + 14 * s, 0, 0), legL=(28 + 5 * c, 0, 12), shinL=(56 + 12 * s, 0, 0), armR=(-70 + 8 * s, 0, -10), foreR=(-22, 0, 0), armL=(66 + 16 * c, 0, 44), foreL=(-18, 0, 0), root=(0, -.28 - .045 * s, 0)), {**w, 'cloth': 70, 'hair': 54, 'staff': 64}


def aloft(who, move, n, i):
    if who == 'juno' and move == 'fly': return sprint(who, n, i) # he runs, and there does not have to be anything there
    if move == 'soar': ph = 2 * math.pi * i / n; s, c = math.sin(ph), math.cos(ph); return dict(tumble=1, hips=(62, 0, 0), torso=(8 + 2 * s, 0, 0), head=(-58, 0, 0), armR=(6 + 5 * s, 0, -84), armL=(6 + 5 * s, 0, 84), foreR=(-8, 0, 0), foreL=(-8, 0, 0), legR=(6 + 4 * s, 0, -4), shinR=(14, 0, 0), legL=(2 - 4 * s, 0, 4), shinL=(26 + 5 * c, 0, 0), root=(0, .06 + .03 * s, 0)), dict(ph=ph, cloth=92, hair=80, front=-30)
    """How each of them stays up: Ashka lies along her own fire, or stands on it; Maren carves up the face of her wave; Linden kneels on his root, or hangs under his hat."""
    ph = 2 * math.pi * i / n; s, c = math.sin(ph), math.cos(ph); w = dict(ph=ph, cloth=84, hair=66, front=44)
    if who == 'juno' and move == 'hover': return dict(hips=(0, -24, 0), torso=(8 + 3 * s, 14, 3 * c), head=(-10, 10, 0), legR=(-58 - 5 * s, 0, -8), shinR=(82 + 6 * s, 0, 0), legL=(6 + 3 * c, 0, 6), shinL=(12 + 5 * s, 0, 0), armR=(-22 + 7 * s, 0, -52), foreR=(-34 + 6 * c, 0, 0), armL=(34 + 7 * c, 0, 56), foreL=(-26, 0, 0), root=(0, .06 + .04 * s, 0)), {**w, 'cloth': 36 + 12 * s, 'hair': 28 + 10 * s, 'front': 12} # one foot on a spark, the other already going somewhere
    if move == 'fly': return dict(tumble=1, hips=(58, 0, 0), torso=(14 + 2 * s, 0, 0), head=(-62, 0, 0), armR=(18 + 4 * s, 0, -18), armL=(18 - 4 * s, 0, 18), foreR=(-4, 0, 0), foreL=(-4, 0, 0), legR=(4 + 7 * s, 0, -3), shinR=(16 + 6 * c, 0, 0), legL=(4 - 7 * s, 0, 3), shinL=(16 - 6 * c, 0, 0), root=(0, .1 + .02 * s, .1)), {**w, 'cloth': 92, 'hair': 74, 'front': -40}
    if move == 'hover': return dict(hips=(4, 0, 0), torso=(6 + 3 * s, 0, 0), head=(-6, 0, 0), armR=(26 + 4 * c, 0, -36), armL=(20 - 4 * c, 0, 36), foreR=(-8, 0, 0), foreL=(-8, 0, 0), legR=(-34 + 5 * s, 0, 0), shinR=(58 + 6 * c, 0, 0), legL=(8 - 4 * s, 0, 0), shinL=(28 + 5 * c, 0, 0), root=(0, .08 + .03 * s, 0)), {**w, 'cloth': 30 + 14 * s, 'hair': 34 + 12 * s, 'front': 20}
    if move == 'carve': return dict(hips=(0, -34, 0), torso=(-8 + 3 * s, 10, 0), head=(-4, 20, 0), legR=(-62 - 4 * c, 0, -10), shinR=(60 + 6 * c, 0, 0), legL=(10 + 3 * c, 0, 16), shinL=(56 + 6 * c, 0, 0), armR=(-126 + 9 * s, 0, -30), foreR=(-10, 0, 0), armL=(30 + 8 * c, 0, 60), foreL=(-10, 0, 0), root=(0, -.16 + .025 * s, 0)), {**w, 'cloth': 62, 'hair': 48}
    if move == 'perch': return dict(torso=(14 + 2 * s, 0, 0), head=(-10, 0, 0), legR=(-84, 0, -4), shinR=(100, 0, 0), legL=(-10, 0, 6), shinL=(82, 0, 0), armR=(-34, 0, -46), foreR=(-46, 0, 0), armL=(-52, 0, 8), foreL=(-20, 0, 0), root=(0, -.32 + .012 * s, 0)), {**w, 'cloth': 14 + 6 * s, 'hair': 10, 'front': 10, 'staff': -22}
    return dict(torso=(4 + 5 * s, 0, 0), head=(-8, 0, 0), armR=(-172, 0, -20), armL=(-172, 0, 20), foreR=(-6, 0, 0), foreL=(-6, 0, 0), legR=(-16 + 12 * s, 0, 0), shinR=(26, 0, 0), legL=(8 + 12 * s, 0, 0), shinL=(30, 0, 0), root=(0, 0, 0)), {**w, 'cloth': 40 + 16 * s, 'hair': 50, 'front': 10, 'staff': 84}  # glide


SPINS = ('spin', 'backfist', 'twirl', 'whirl', 'air2'); STAFF = dict(stu1=(-70, 98, 66), stu2=(-76, 116, 92), stu3=(118, 24, 44), ros1=(-50, 94, 58), ros2=(40, 92, 64), ros3=(112, 58, 40), whip1=(-50, 104, 60), upper=(118, 14, 40), gale=(-70, 110, 62), crash=(-76, 118, 84), sweep=(-30, 96, 60), whirl=(80, 92, 60), slam=(-60, 104, 80), turn=(4, 0, 50), lash=(-40, 96, 60), thorns=(0, 6, 8), waltz=(90, 90, 20), oak=(0, 4, 6)); SPINS = (*SPINS, 'ribbon', 'waltz', 'wheel', 'gyre')
# where the lantern is: (how far through, degrees round from hanging straight down, forward being up, chain let out)
_over, _under, _round = [(0, -60, 9), (.24, -140, 13), (.36, -205, 24), (.46, -292, 37), (.6, -330, 31), (1, -372, 11)], [(0, 20, 10), (.24, -80, 16), (.40, 30, 34), (.5, 105, 37), (.64, 140, 26), (1, 20, 11)], [(0, 0, 11), (.2, -60, 18), (.7, 640, 35), (1, 724, 11)]
SWING = dict(lan1=[(0, -70, 12), (.2, -40, 16), (.40, 96, 40), (.55, 150, 36), (1, 8, 11)], lan2=[(0, -150, 14), (.24, -230, 24), (.44, -290, 42), (.6, -330, 34), (1, -366, 11)], whip1=_over, whip2=_under, sweep=_under, air1=_over, air2=_under, axe=[(0, -30, 10), (.28, -170, 20), (.36, -190, 24), (.45, -300, 40), (.7, -312, 34), (1, -364, 11)], upper=[(0, -20, 10), (.26, -70, 16), (.42, 130, 36), (.6, 196, 34), (1, 356, 11)], gyre=_round, spin=_round, twirl=_round, waltz=_round, air3=_round, crash=[(0, -160, 14), (.34, -190, 26), (.44, -310, 40), (1, -362, 11)], air4=[(0, -120, 14), (.36, -190, 26), (.48, -318, 40), (1, -362, 11)],
             lance=[(0, -40, 9), (.3, -80, 11), (.42, 88, 44), (.6, 84, 40), (1, 6, 11)], raise_=[(0, 0, 11), (.45, 176, 22), (1, 180, 14)], blast=[(0, 0, 11), (.3, -80, 14), (.42, 92, 42), (1, 6, 11)], ribbon=_round, serpent=[(0, -40, 9), (.36, -90, 14), (.46, 92, 46), (.7, 86, 40), (1, 4, 11)], undertow=[(0, 0, 11), (.4, 178, 34), (.52, 30, 40), (1, 0, 11)])
def swung(move, t):
    move = move[4:] if move[:4] == 'air_' else move
    K = SWING.get(move.rstrip('_') if move.rstrip('_') in SWING else 'raise_' if move.startswith('raise') else move)
    if not K: return None
    for (a, x, l), (b, y, k) in zip(K, K[1:]):
        if t <= b: e = (t - a) / max(1e-6, b - a); e = e * e * (3 - 2 * e); return x + (y - x) * e, l + (k - l) * e
    return K[-1][1:]
SPEC = dict(ashka=HA, maren=HM, linden=HL, kestrel=HK, juno=HJ, morrow=HW)
def pose(stance, move, i, n, floaty):
    p, w = pose_(stance, move, i, n, floaty); p = footed(stance, move, i, n, SPEC[stance], p) if stance in SPEC and move not in ('idle', 'run') else p; q = swung(move, i / max(1, n - 1)) if stance == 'morrow' else None; return (p, {**w, 'lan': q} if q else w)
PLAIN = ('air', 'roll', 'skid', 'land', 'dash', 'dive', 'turn_ashka', 'turn_maren', 'turn_linden', 'turn_kestrel', 'turn_juno', 'turn_morrow', 'hurt', 'guard', 'stunned', 'fall', 'victory', 'transform', 'windup')
def keyed(K, t, soft=False):
    """The pose at t, straight from one key to the next."""
    j = max([q for q in range(len(K)) if K[q][0] <= t + 1e-6]); a = K[j]; b = K[min(j + 1, len(K) - 1)]; e = 0 if b[0] <= a[0] else (t - a[0]) / (b[0] - a[0]); e = e if soft else 1 - (1 - e) ** 2.4
    return {q: lerp(a[1].get(q, b[1].get(q)), b[1].get(q, a[1].get(q)), e) for q in set(a[1]) | set(b[1])}
# A blow starts in the ground: the hips go first, then the trunk, then the arm, and the hand last. How much earlier than the hand each of them is, as a share of the move
LEAD = dict(hips=.055, root=.05, legR=.045, legL=.045, shinR=.045, shinL=.045, torso=.03, head=-.02, armR=0., armL=0., foreR=-.018, foreL=-.018)
LOOSE = dict(torso=.09, head=.12, armR=.13, armL=.13, foreR=.2, foreL=.2, hips=.04, root=.0)    # how far each goes past where it was sent, before it comes back
def blow(K, t, st, move, name):
    """An attack. Between the keys of its clip: it gathers, goes, runs a little past the end, and settles into how they stand. On the ground the feet are placed, not swung (stand)."""
    T_ = [k[0] for k in K]; hit = 1; full = []; have = dict(st)
    for _, q in K: have = {**have, **q}; full.append(have)
    parts = [q for q in full[-1] if q != 'tumble']; ends = name[:3] != 'air' and name != 'aim' and max(abs(full[-1].get('hips', (0, 0, 0))[1]), 0) < 90
    def at(q, u):
        u = min(1., max(0., u)); j = max(k for k in range(len(T_)) if T_[k] <= u + 1e-6); d3 = (0, 0, 0)
        if j == len(T_) - 1: v = full[-1].get(q, d3)
        else:
            e = (u - T_[j]) / (T_[j + 1] - T_[j]); e = e ** 1.35 * (1 + .35 * (1 - e)) if j == 0 else e * e * (3 - 2 * e); v = lerp(full[j].get(q, d3), full[j + 1].get(q, d3), min(1., e))
        if j >= 1 and q in LOOSE and move not in SPINS: # past it, and back
            x = (u - T_[1]) / .30; v = tuple(p + (b - a) * LOOSE[q] * math.sin(min(1, x) * math.pi) * math.exp(-1.1 * x) for p, a, b in zip(v, full[0].get(q, d3), full[1].get(q, d3))) if x < 1 else v
        if u < .1: v = lerp(st.get(q, d3), v, .62 + .38 * u / .1) if move not in SPINS else v # out of how they stood
        if ends and u > .74 and q != 'hips': g = (u - .74) / .26; v = lerp(v, st.get(q, d3), .8 * g * g * (3 - 2 * g))
        return v
    p = {q: at(q, t + LEAD.get(q, 0) * (1 - t)) for q in parts}
    if move not in SPINS:
        for q in ('torso', 'hips'):
            if q in p: p[q] = (p[q][0], p[q][1] * .92, p[q][2])
    if name[:3] == 'air': # nothing under them: the legs trail whatever the body does, and never stop
        for s_, o in (('R', 0.), ('L', 1.9)): k = 7 * math.sin(t * 7.4 + o); p['leg' + s_] = (p['leg' + s_][0] + k, *p['leg' + s_][1:]); p['shin' + s_] = (max(2, p['shin' + s_][0] + 11 * math.sin(t * 7.4 + o - .8)), *p['shin' + s_][1:])
        return p
    if move in SPINS or move in ('axe', 'wheel', 'comet', 'dive', 'upper', 'crash') or any(k.get('tumble') for k in full): return p
    return p
def stand(p, K, t, st, spec):
    """Feet on the ground. Where each foot is at each key is worked out from the clip; in between it stays where it is, or takes a step: up, over and down, the leading foot first.
    Then the hips go as low as those feet need, and the legs are bent to reach them."""
    th, sh, fo = spec['thigh'], spec['shin'], spec['foot']; have = dict(st); F = []
    def legs(q): b = Body(spec, {**q}, 0, 0); return b
    for _, q in K: have = {**have, **q}; b = legs(have); F.append({s_: b.P['foot' + s_].copy() for s_ in 'RL'})
    lo = [min(f['R'][1], f['L'][1]) for f in F]
    for f, l in zip(F, lo): # whoever is meant to be standing, stands
        for s_ in 'RL': h = f[s_][1] - l; f[s_][1] = fo if h < .12 else fo + h
    b0 = legs(st); H0 = {s_: b0.P['foot' + s_].copy() for s_ in 'RL'}; m = min(H0['R'][1], H0['L'][1])
    for s_ in 'RL': H0[s_][1] = fo
    T_ = [k[0] for k in K]; seq = [(0., F[0])] + list(zip(T_[1:-1], F[1:-1])) + [(1., H0 if K is not clips.ALL['aim']['keys'] else F[-1])]; j = max(k for k in range(len(seq)) if seq[k][0] <= t + 1e-6); a = seq[j]; e = seq[min(j + 1, len(seq) - 1)]; u = 0 if e[0] <= a[0] else (t - a[0]) / (e[0] - a[0]); D = {s_: float(np.hypot(e[1][s_][0] - a[1][s_][0], e[1][s_][2] - a[1][s_][2])) for s_ in 'RL'}; fwd = max('RL', key=lambda s_: e[1][s_][2] - a[1][s_][2]); goal = {}
    for s_ in 'RL':
        w0, w1 = ((0., .8) if s_ == fwd else (.24, 1.)) if j == 0 else ((.3, .8) if s_ == fwd else (.45, 1.)); v = min(1., max(0., (u - w0) / (w1 - w0))); v = v * v * (3 - 2 * v); q = a[1][s_] + (e[1][s_] - a[1][s_]) * v; q = q.copy()
        if D[s_] > .05: q[1] += math.sin(v * math.pi) * min(.13, D[s_] * .3) # a step has to leave the ground
        goal[s_] = q
    p = dict(p); r = list(p.get('root', (0, 0, 0)))
    for _ in range(2):
        b = legs({**p, 'root': tuple(r)}); need = 0.
        for s_ in 'RL': j_ = b.P['leg' + s_]; d = goal[s_] - j_; reach = (th + sh) * .985; flat = math.hypot(d[0], d[2]); top = math.sqrt(max(.01, reach ** 2 - min(flat, reach * .9) ** 2)); need = max(need, -d[1] - top)
        if need > 0: r[1] -= need / spec.get('lift', 1)
    p['root'] = tuple(r); b = legs(p)
    for s_ in 'RL':
        d = b.R['hips'].T @ (goal[s_] - b.P['leg' + s_]); side = max(-32., min(32., math.degrees(math.atan2(d[0], max(.05, -d[1]))))); yz = math.hypot(d[1], d[0]); L = min((th + sh) * .999, max(abs(th - sh) + .04, math.hypot(yz, d[2])))
        kn = math.acos(max(-1, min(1, (th * th + sh * sh - L * L) / (2 * th * sh)))); al = math.acos(max(-1, min(1, (th * th + L * L - sh * sh) / (2 * th * L)))); p['leg' + s_] = (math.degrees(-math.atan2(d[2], yz) - al), 0, side); p['shin' + s_] = (math.degrees(math.pi - kn), 0, 0)
    return p
FREE = ('sky2', 'axe', 'wheel', 'comet', 'dive', 'upper', 'crash', 'kick', 'knee', 'flurry', 'rain', 'raise', 'smash', 'bash', 'leap')
def footed(stance, move, i, n, spec, p):
    """The same pose with its feet on the ground, if that is where they are."""
    m = move.rstrip('_'); K = clips.ALL[m]['keys'] if m in clips.ALL else None
    if K is None or m in PLAIN or m in SPINS or m in FREE or m[:3] == 'air' or p.get('tumble') or stance in ('titan', 'imp'): return p
    if any(abs(k[1].get('hips', (0, 0, 0))[1]) > 80 for k in K): return p
    return stand(p, K, i / max(1, n - 1), base(stance, 8, 0, 'idle', False)[0], spec)


def pose_(stance, move, i, n, floaty):
    if move[:4] == 'air_': # a blow that belongs on the ground, made in the air: the same from the hips up, and the legs drawn up, trailing
        p, w = pose_(stance, move[4:], i, n, floaty); t = i / max(1, n - 1); g = 1 - .5 * math.sin(math.pi * min(1, t * 1.2)); a = 7 * math.sin(t * 7); p = {**p, 'legR': (-62 * g + a, 0, -6), 'shinR': (84 * g + a, 0, 0), 'legL': (-10 + 24 * (1 - g) - a, 0, 6), 'shinL': (62 * g + a, 0, 0)}; r = p.get('root', (0, 0, 0)); p['root'] = (0, .14 + r[1] * .3, r[2]); return p, {**w, 'cloth': w['cloth'] + 24}
    p, w = pose__(stance, move, i, n, floaty); return p, ({**w, 'point': (1, .07 if move == 'aim' else .07 + .16 * min(1, i / max(1, n - 1) / .3))} if move in ('aim', 'hurl') else w) # it points at whoever it is for, whatever the arm is doing
def pose__(stance, move, i, n, floaty):
    """The pose, and how hair and cloth are blown, for frame i of n."""
    if move in ('idle', 'run'):
        p, ph = base(stance, n, i, move, floaty); r = move == 'run'; return p, dict(ph=ph, cloth=58 if r else 6, hair=36 if r else 0, front=26 if r else 0, staff=32 if stance == 'linden' else 8)
    st, _ = base(stance, 8, 0, 'idle', floaty)
    if move == 'sprint': return sprint(stance, n, i)
    if move in ('fly', 'hover', 'carve', 'perch', 'glide', 'soar'): return aloft(stance, move, n, i)
    clip = move + '_' + stance if move in ('turn', 'air1', 'air2', 'air3', 'air4') else move
    name = clip.rstrip('_'); K = clips.ALL[name]['keys']; t = i / max(1, n - 1)
    if name in PLAIN: p = {**st, **keyed(K, t, soft=move in ('air', 'roll', 'turn'))}
    else: p = blow(K, t, st, move, name)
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


BIG = 1.32
class Tall(Canvas):
    """The heroes: everything they are made of, said in the old size and painted a little larger. Not a stretched picture: it is worked out again."""
    def _grid(self, x0, y0, x1, y1): f = FINE * BIG; x0, y0, x1, y1 = (int(np.floor(v * f)) - 1 for v in (x0, y0, x1 + 1 / f * 3, y1 + 1 / f * 3)); H_, W_ = self.a.shape; x0, y0, x1, y1 = max(x0, -W_), max(y0, -H_), min(x1, 2 * W_), min(y1, 2 * H_); x1, y1 = max(x1, x0 + 1), max(y1, y0 + 1); yy, xx = np.mgrid[y0:y1, x0:x1]; return (xx + .5) / f, (yy + .5) / f, x0, y0
# how large each kind of foe is painted: small things stay small, whoever is dangerous stands as tall as a hero
STATURE = dict(imp=1.32, spitter=1.32, moth=1.5, drifter=1.5, toad=1.6, shell=1.32, brute=1.36, reaver=1.18, keeper=1.12, warden=1.)
def size_(who):
    w, h = CAST[who][3]; q = STATURE.get(who.split('_')[0]); return (math.ceil(w * q), math.ceil(h * q), w * .44 * q, (h - 6) * q) if q else (w, h, w * .44, h - 6) if who in ('antler', 'lure', 'kiln', 'roc') else (math.ceil(w * BIG), math.ceil(h * BIG), w * .44 * BIG, (h - 6) * BIG)
FOES_ = ('imp', 'spitter', 'brute', 'moth', 'drifter', 'toad', 'shell', 'warden', 'keeper', 'reaver')
class Beastly(Fine):
    """The fine brush for everything that is not a hero: it knows by a colour what a thing is made of, and lifts it out of the dark a little."""
    LIFT = 1.24 ; Z = 1.
    def _grid(self, x0, y0, x1, y1): f = FINE * self.Z; x0, y0, x1, y1 = (int(np.floor(v * f)) - 1 for v in (x0, y0, x1 + 1 / f * 3, y1 + 1 / f * 3)); H_, W_ = self.a.shape; x0, y0, x1, y1 = max(x0, -W_), max(y0, -H_), min(x1, 2 * W_), min(y1, 2 * H_); x1, y1 = max(x1, x0 + 1), max(y1, y0 + 1); yy, xx = np.mgrid[y0:y1, x0:x1]; return (xx + .5) / f, (yy + .5) / f, x0, y0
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
    draw, size, *_ = CAST[who]; c = Beastly(*size_(who)[:2]) if who.split('_')[0] in FOES_ else Tall(*size_(who)[:2]); c.Z = STATURE.get(who.split('_')[0], 1.); c.thin, c.wide, c.reach = size.get('thin', (1, 1, 1)); c.fat = size.get('fat', 1.); draw(c, Body(size, p, w * x, h - foot), wind); c.finish(); out = c.image(), c.glow_image(); c.c = c.a = c.id = c.glow = c.C = c.A = c.G = None; return out # let go of at once: a painter's little functions hold on to the canvas, and it is large


def smear(im, before): # before: the same figure on the way here, oldest first. Only its colours, torn into strips, and only where it is not any more
    out = np.zeros((im.height, im.width, 4), np.uint8); H, W = out.shape[:2]; y, x = np.mgrid[0:H, 0:W]; r = np.random.default_rng(7).random((96, 8))
    for k, q in enumerate(before): a = np.array(q); lum = a[..., :3].astype(int).sum(-1); torn = r[(y // 2) % 96, k % 8] > .55 - .5 * (k + 1) / len(before); m = (a[..., 3] > 0) & (lum > 150) & torn; b = np.clip(a[..., :3] * 1.1 + 14, 0, 255); out[m, :3] = b[m]; out[m, 3] = 255
    s = Image.fromarray(out); s.alpha_composite(im); return s
def went(who, stance, mv, i, n): # how far the quickest hand or foot goes to get to picture i
    size = CAST[who][1]; Q = [pose(stance, mv, q, n, False) for q in (max(0, i - 1), i)]; a, b = (Body(size, q[0], 0, 0) for q in Q)
    if who.startswith('morrow_3') and 'lan' in Q[1][1]: A_, B_ = ([l * math.sin(math.radians(g)), l * math.cos(math.radians(g))] for g, l in (Q[0][1]['lan'], Q[1][1]['lan'])); return 99 if math.hypot(A_[0] - B_[0], A_[1] - B_[1]) > 6 else 0
    return max(float(np.hypot(*(a.J[j] - b.J[j]))) for j in ('handR', 'handL', 'footR', 'footL'))
def shot(who, stance, mv, i, n, w, h):
    a, b = paint(who, *pose(stance, mv, i, n, False), w, h)
    if who.split('_')[0] not in HEROES_ or mv.rstrip('_') in STILL or i == 0 or went(who, stance, mv, i, n) < 10: return a, b
    S_ = [paint(who, *pose(stance, mv, max(0, i - k), n, False), w, h) for k in (.75, .5, .25)]; return smear(a, [q[0] for q in S_]), smear(b, [q[1] for q in S_])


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


NEAR = 1.5 ; HEROES_ = ('ashka', 'maren', 'linden', 'kestrel', 'juno', 'morrow')
def rough(im): # where one shade meets the next of the same thing, they bite into each other: no clean line survives inside the outline
    a = np.array(im).astype(int); H, W = a.shape[:2]; o = a.copy(); y, x = np.mgrid[0:H, 0:W]; r = np.random.default_rng(5).random((64, 64))[y % 64, x % 64]; solid = a[..., 3] > 0
    for dy, dx, turn, keep in ((0, 1, 0, .6), (1, 0, 1, .6)):
        n = np.roll(a, (-dy, -dx), (0, 1)); d = np.abs(n[..., :3] - a[..., :3]).sum(-1); m = solid & (n[..., 3] > 0) & (d > 0) & (d < 125) & ((x + y) % 2 == turn) & (r < keep); o[m] = n[m]
    return Image.fromarray(o.astype(np.uint8))
def film_near(who):
    """<hero>_big: the same hero for the screens, a little larger than in the game and shown at twice the size, so that every pixel of them can be seen. Standing with each of their three
    weapons, running, and what they do when it goes well or badly."""
    global BIG; old = BIG; BIG = NEAR; h = who[:-4]; A, B, info = [], [], {}
    for name, sheet, mv, cnt, all_ in (('idle', h, 'idle', 10, 10), ('idle1', h + '_2', 'idle', 10, 10), ('idle2', h + '_3', 'idle', 10, 10), ('sprint', h, 'sprint', 10, 10), ('victory', h, 'victory', 6, 6), ('fall', h, 'fall', 2, 10)):
        info[name] = [len(A), cnt]; _, size, stance, (w, hh), _m = CAST[sheet]
        for i in range(cnt):
            a, b = paint(sheet, *pose(stance, mv, all_ - cnt + i, all_, False), w, hh); a = rough(a); ox, oy = (round(q) for q in size_(sheet)[2:]); X = Image.new('RGBA', (900, 760)); Y = X.copy(); X.paste(a, (400 - ox, 700 - oy)); Y.paste(b, (400 - ox, 700 - oy)); A.append(X); B.append(Y)
    a, fa = pack(A, 400, 700); b, fb = pack(B, 400, 700); a.save(f'{OUT}/{who}.png', optimize=True); b.save(f'{OUT}/{who}_glow.png', optimize=True); BIG = old; return dict(moves=info, art=ART, lit=fa, shine=fb)
def film(who):
    if who.endswith('_big'): return film_near(who)
    _, size, stance, (w, h), moves = CAST[who]; A, B, info = [], [], {}
    for mv, cnt in moves.items():
        info[mv.rstrip('_')] = [len(A), cnt]
        for i in range(cnt): a, b = shot(who, stance, mv, i, cnt, w, h); A.append(a); B.append(b)
    ax, ay = (round(q) for q in size_(who)[2:]); a, fa = pack(A, ax, ay); b, fb = pack(B, ax, ay)
    a.save(f'{OUT}/{who}.png', optimize=True); b.save(f'{OUT}/{who}_glow.png', optimize=True); return dict(moves=info, art=ART, lit=fa, shine=fb)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); want = sys.argv[1:] or [*CAST, *(h + '_big' for h in HEROES_)]; path = f'{OUT}/sprites.json'
    import fcntl
    from concurrent.futures import ProcessPoolExecutor
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.sprites.lock'), 'w') as hold_: # one build at a time: two at once leave sheets and index out of step
        fcntl.flock(hold_, fcntl.LOCK_EX); info = json.load(open(path)) if os.path.exists(path) else {}
        with ProcessPoolExecutor(4) as ex:
            from concurrent.futures import as_completed
            for q in as_completed(J := {ex.submit(film, who): who for who in want}): info = json.load(open(path)) if os.path.exists(path) else {}; info[J[q]] = q.result(); json.dump(info, open(path, 'w'), separators=(',', ':')); print(J[q], flush=True) # written down as each is done
    print(len(want), 'sheets', sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT)) // 1024, 'KB')
