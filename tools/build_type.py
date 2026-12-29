"""
The lettering. One alphabet of plain strokes, grown five ways: roots, flames, water, vines and cut
stone. Writes to assets/type: runes_<way>.png with runes.json (headings), title.png (four frames),
logo_<land>.png for each land, and nodes.png (the shapes of the skill tree).
Usage: python tools/build_type.py [runes|title|logos|nodes ...]
"""
import json, math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from pixels import ramp
from bolts import VOLT, ARC, SPARK, SPARK_X, DARK, VOID, GLOAM, GLOAM_X, SAGE, zig, bolt
from fine import Fine
class Canvas(Fine):
    """The fine brush, with a grain for what each colour is made of; colours are left as they are."""
    def _as(self, ram, glow=False):
        ram = np.asarray(ram, float)
        if glow or len(ram) < 3: self.tex = None; return
        q = ram[len(ram) // 2]; hi, lo = q.max(), q.min(); sat = (hi - lo) / max(1, hi); r, g, b = q
        self.tex = 'stone' if sat < .24 else 'leaf' if g >= r and g > b else 'flesh' if b >= r else 'bark' if hi < 175 else None
    def tube(self, pts, radii, ram, glow=False, base=.52, light=None): self._as(ram, glow); self.tex = self.tex if np.max(radii) > 1.4 else None; super().tube(pts, radii, ram, glow, base)
    def limb(self, a, b, ra, rb, ram, glow=False, **q): q.pop('light', None); q.pop('bulge', None); self.tube([a, b], [ra, rb], ram, glow, **q)
    def ball(self, c, rx, ry, ram, glow=False, **q): self._as(ram, glow); self.tex = self.tex if max(rx, ry) > 1.6 else None; super().ball(c, rx, ry, ram, glow, **q)
    def poly(self, pts, ram, glow=False, **q): self._as(ram, glow); super().poly(pts, ram, glow, **q)
    def cloud(self, balls, ram, base=.5): r = np.random.default_rng(3); self.tex = 'moss'; Fine.cloud(self, [(x + a * q, y + b * q, q * z) for x, y, q in balls for a, b, z in [(r.uniform(-.7, .7), r.uniform(-.6, .6), r.uniform(.4, .66)) for _ in range(8)]], ram, base)
    def finish(self, *a, **k): super(Fine, self).finish(*a, **k)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'type')


def bend(P, n=9):  # a smooth line through a few points
    P = [np.array(p, float) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; o = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [P[-1]]
def line(P, n=8):
    o = []
    for a, b in zip(P, P[1:]): o += [np.array(a) + (np.array(b) - np.array(a)) * t for t in np.linspace(0, 1, n, endpoint=False)]
    return o + [np.array(P[-1], float)]
L, C = (lambda *p: line(p)), (lambda *p: bend(p))
# letters in a box 1 high; the first number is how wide
ABC = {
    'A': (.86, L((0, 1), (.43, 0), (.86, 1)), L((.17, .64), (.69, .64))), 'B': (.7, L((.05, 0), (.05, 1)), C((.05, .02), (.55, .06), (.58, .4), (.08, .48)), C((.08, .48), (.7, .55), (.66, .96), (.05, .98))), 'C': (.78, C((.74, .2), (.45, .0), (.05, .28), (.05, .72), (.45, 1.), (.76, .8))),
    'D': (.8, L((.05, 0), (.05, 1)), C((.05, .02), (.55, .06), (.78, .5), (.55, .94), (.05, .98))), 'E': (.68, L((.66, .02), (.05, 0), (.05, 1), (.68, .98)), L((.05, .48), (.52, .47))), 'F': (.66, L((.66, .02), (.05, 0), (.05, 1)), L((.05, .48), (.52, .47))),
    'G': (.82, C((.74, .18), (.45, .0), (.05, .28), (.05, .72), (.45, 1.), (.78, .82)), L((.78, .84), (.78, .54), (.5, .54))), 'H': (.78, L((.05, 0), (.05, 1)), L((.73, 0), (.73, 1)), L((.05, .5), (.73, .48))), 'I': (.22, L((.11, 0), (.11, 1))), 'J': (.56, C((.5, 0), (.5, .7), (.3, 1.), (.02, .8))),
    'K': (.74, L((.05, 0), (.05, 1)), L((.68, .0), (.08, .56)), L((.26, .42), (.74, 1))), 'L': (.62, L((.05, 0), (.05, 1), (.62, .98))), 'M': (1., L((.03, 1), (.1, 0), (.5, .68), (.9, 0), (.97, 1))), 'N': (.8, L((.05, 1), (.05, 0), (.75, 1), (.75, 0))), 'O': (.86, C((.43, 0), (.06, .25), (.06, .75), (.43, 1), (.8, .75), (.8, .25), (.43, 0))),
    'P': (.68, L((.05, 0), (.05, 1)), C((.05, .02), (.62, .06), (.62, .48), (.06, .56))), 'Q': (.88, C((.43, 0), (.06, .25), (.06, .75), (.43, 1), (.8, .75), (.8, .25), (.43, 0)), L((.52, .7), (.88, 1.06))), 'R': (.74, L((.05, 0), (.05, 1)), C((.05, .02), (.64, .06), (.62, .46), (.06, .54)), L((.32, .54), (.74, 1))),
    'S': (.68, C((.62, .15), (.36, .0), (.05, .22), (.3, .47), (.62, .7), (.4, 1.), (.04, .85))), 'T': (.78, L((0, .02), (.78, 0)), L((.39, 0), (.39, 1))), 'U': (.78, C((.05, 0), (.05, .66), (.38, 1.), (.73, .66), (.73, 0))), 'V': (.8, L((0, 0), (.4, 1), (.8, 0))), 'W': (1.14, L((0, 0), (.26, 1), (.57, .3), (.88, 1), (1.14, 0))),
    'X': (.78, L((0, 0), (.78, 1)), L((.78, 0), (0, 1))), 'Y': (.78, L((0, 0), (.39, .5), (.78, 0)), L((.39, .5), (.39, 1))), 'Z': (.72, L((.02, .02), (.7, .0), (.02, 1), (.72, .98))),
    '0': (.7, C((.35, 0), (.05, .3), (.05, .7), (.35, 1), (.65, .7), (.65, .3), (.35, 0))), '1': (.36, L((.02, .2), (.24, 0), (.24, 1))), '2': (.66, C((.05, .2), (.35, 0), (.6, .25), (.35, .62), (.03, .98)), L((.03, .98), (.66, .98))), '3': (.64, C((.05, .1), (.42, .0), (.56, .28), (.25, .47)), C((.25, .47), (.64, .6), (.5, .98), (.03, .9))), '4': (.7, L((.5, 1), (.5, 0), (.02, .68), (.7, .68))),
    '5': (.64, L((.6, .02), (.1, .02), (.07, .45)), C((.07, .45), (.55, .4), (.62, .8), (.3, 1.), (.03, .88))), '6': (.66, C((.55, .03), (.2, .25), (.04, .65), (.3, 1.), (.62, .75), (.4, .5), (.08, .66))), '7': (.62, L((.02, .02), (.62, .02), (.24, 1))), '8': (.66, C((.33, .47), (.07, .24), (.33, 0), (.59, .24), (.33, .47), (.03, .74), (.33, 1), (.63, .74), (.33, .47))), '9': (.66, C((.58, .34), (.3, .5), (.05, .26), (.33, 0), (.6, .3), (.5, .75), (.2, 1.))),
    '!': (.2, L((.1, 0), (.1, .66)), L((.1, .93), (.1, .97))), '?': (.6, C((.04, .2), (.32, 0), (.56, .24), (.3, .48), (.29, .68)), L((.29, .93), (.29, .97))), '-': (.46, L((.04, .52), (.42, .52))), "'": (.16, L((.08, 0), (.08, .2))), ',': (.18, L((.1, .92), (.06, 1.12))), '.': (.18, L((.09, .94), (.09, .97))), '+': (.6, L((.3, .24), (.3, .8)), L((.02, .52), (.58, .52))),
}
BARK, PALE, LEAF = ramp('#241a18', '#3e2c24', '#604636', '#8a6a4e', '#b8946a'), ramp('#4a3828', '#7a5e40', '#ac8a5e', '#dcc090'), ramp('#2c3a20', '#4c5c28', '#76803a', '#a4a452', '#d4cc7c')
RED, GOLD, HOT = ramp('#7c1a16', '#b82c16', '#e4561c', '#f88c2a'), ramp('#f07a24', '#ff9a2e', '#ffc04a'), ramp('#ffc04a', '#ffe08a', '#fff6cc')
SEA, FOAM = ramp('#142f56', '#1f5688', '#2f7cae', '#58a8cc', '#9ad6e2'), ramp('#9ad6e2', '#d4f4f8', '#ffffff')
STONE, INLAY = ramp('#231c34', '#3c3250', '#5e5270', '#8c7e98', '#c4b4c4'), ramp('#8a6028', '#d8a848', '#fff0b0')
COAL, LAVA = ramp('#120b10', '#22161a', '#3a2626', '#5c3e36', '#86604c'), ramp('#e8702a', '#ffb84a', '#fff0b0')
def leaf(c, p, ang, l, r, ram=LEAF): g = math.radians(ang); d = np.array([math.sin(g), -math.cos(g)]); n = np.array([-d[1], d[0]]); p = np.array(p, float); c.poly([p, p + d * l * .3 + n * r, p + d * l * .72 + n * r * .7, p + d * l, p + d * l * .72 - n * r * .7, p + d * l * .3 - n * r], ram, curve=True, base=.62)
def bloom(c, p, r, ram): p = np.array(p, float); [c.ball(p + np.array([math.cos(a), math.sin(a)]) * r * .8, r * .62, r * .62, ram, base=.66) for a in np.arange(5) * 1.2566 + .3]; c.ball(p, r * .5, r * .5, HOT, base=.7)


WIND = ramp('#5c5074', '#9488a4', '#d0c0c0', '#fbeed2', '#ffffff')
def draw(c, ch, x, y, h, way, th=None, ph=0., seed=0):
    """One letter, `h` high, its left top at (x, y). Returns how wide it came out."""
    if ch == ' ': return h * .36
    w, *S = ABC[ch]; r = np.random.default_rng(ord(ch) * 7 + seed); th = th or h * .085; S = [[np.array([x, y]) + p * h for p in s] for s in S]; big = h > 34
    if way == 'root':
        for s in S:
            n = len(s); s = [p + np.array([math.sin(i * 1.1 + r.uniform(0, 1)), math.cos(i * .9)]) * h * .012 for i, p in enumerate(s)]; R = [th * (.86 + .34 * math.sin(math.pi * i / (n - 1) + .4)) * (1 + .16 * math.sin(i * 2.1)) for i in range(n)]; R[0] *= .8; R[-1] *= .62; c.tube(s, R, BARK if big else BARK[1:] * 1.12, base=.56 if big else .66)
            c.tube([p + np.array([-.25, -.2]) * th for p in s[1:-1]], [max(.3, q * .22) for q in R[1:-1]], PALE, base=.7)
            e, d = s[-1], s[-1] - s[-3]; d = d / (np.hypot(*d) or 1); down = d[1] > .3
            if down: [c.tube(bend([e - d * th, e + np.array([k * th * 1.1, th * .9]), e + np.array([k * th * 2.6, th * (1.5 + .5 * abs(k))])], 4), [th * .5] * 5 + [th * .32, .4, .3, .3][:4] if False else np.linspace(th * .55, .3, 9), BARK) for k in (-1, .2, 1.1)]
            for _ in range(2 if big else 1): i = int(r.integers(2, n - 2)); q = r.choice([-1, 1]); a, b_ = s[i], s[i] + np.array([q * th * 1.9, -th * r.uniform(.6, 1.8)]); c.tube([a, (a + b_) / 2 + (0, .4), b_], [th * .42, th * .3, .3], BARK); leaf(c, b_, q * r.uniform(30, 80), th * 1.7, th * .55)
        c.cloud([(S[0][0][0] + q * th * .8, S[0][0][1] - th * .5 + abs(q) * .4, th * .55) for q in (-1, 0, 1)], LEAF, .62) if big else None
    elif way in ('fire', 'coal'):
        pts = [p for s in S for p in s]
        for i, p in enumerate(pts): # tongues rise off it everywhere, higher where it is higher
            if i % 2 and not big: continue
            k = .5 + .5 * math.sin(i * 2.3 + ph + p[0] * .3); l = h * (.10 + .20 * k) * (1.25 if way == 'fire' else .7); a = math.sin(i * 1.7 + ph) * th * .9; c.tube([p + (0, th * .3), p + (a * .3, -l * .5), p + (a, -l)], [th * .95, th * .55, .25], RED[1:] if way == 'fire' else RED, True)
        if way == 'fire':
            for s in S: c.tube(s, [th * 1.1] * len(s), RED[1:], base=.7); c.tube([p + (0, -.05 * th) for p in s], [th * .78] * len(s), GOLD, True); c.tube([p + (0, .1 * th) for p in s], [max(.45, th * (.36 + .1 * math.sin(i + ph)))for i in range(len(s))], HOT, True)
        else:
            for s in S: c.tube(s, [th * (1.12 + .14 * math.sin(i * 2.4)) for i in range(len(s))], COAL, base=.56); q = s[1:-1]; c.tube([p + (math.sin(i * 2.6) * th * .4, .1) for i, p in enumerate(q)], [max(.4, th * .24)] * len(q), LAVA, True)
    elif way == 'water':
        for s in S:
            n = len(s); s = [p + np.array([math.sin(p[1] * .5 / th + ph) * th * .22, 0]) for p in s]; R = [th * (1.02 + .16 * math.sin(i * .9 + ph)) for i in range(n)]; c.tube(s, [q + .5 for q in R], SEA[:3], base=.4); c.tube(s, R, SEA, base=.62); c.tube([p + np.array([-.36, -.3]) * th for p in s[:-1]], [max(.35, th * .22)] * (n - 1), FOAM, True)
            e = s[-1]; k = (.5 + .5 * math.sin(ph + e[0])); c.tube([e, e + (0, th * 1.6 + k * th)], [th * .7, .4], SEA, base=.66); c.ball(e + (0, th * (3 + 1.4 * k)), th * .34, th * .46, SEA, base=.8)
        for _ in range(3 if big else 1): p = S[int(r.integers(len(S)))][int(r.integers(4))]; c.ball(p + (r.uniform(-2, 2) * th, -th * r.uniform(1.6, 2.8)), th * .36, th * .36, FOAM, base=.6)
    elif way == 'grass':
        for s in S:
            n = len(s); c.tube(s, [th * (.72 if big else 1.05)] * n, LEAF[:4] if big else LEAF[1:], base=.5 if big else .62); c.tube([p + (-.2 * th, -.2 * th) for p in s], [max(.3, th * .2)] * n, LEAF[2:], base=.7)
            for i in range(0, n, 2 if big else 5): q = -1 if i % (4 if big else 10) else 1; d = s[min(n - 1, i + 1)] - s[max(0, i - 1)]; a = math.degrees(math.atan2(d[0], -d[1])); leaf(c, s[i], a + q * 52 + math.sin(ph + i) * 9, th * ((2.1 if big else 1.5) + .4 * math.sin(i)), th * .62)
        for i in range(2 if big else 1): s = S[i % len(S)]; bloom(c, s[int(r.integers(1, len(s) - 1))] + (0, -.3 * th), th * (1.05 if big else .9), ramp('#c86a88', '#f0a8bc', '#ffe0e4') if (ord(ch) + i) % 2 else ramp('#d8c8a0', '#fff6dc'))
    elif way == 'wind': # one stroke of a brush, and the air it moved
        for k, s in enumerate(S):
            n = len(s); c.tube(s, [th * (1.0 + .3 * math.sin(math.pi * i / (n - 1))) for i in range(n)], WIND, base=.6); c.tube([p + np.array([-.25, -.3]) * th for p in s[1:-1]], [max(.3, th * .24)] * (n - 2), WIND[3:], base=.8)
            for i in ((1, n // 2) if k == 0 else (n - 2,)): e = s[i]; l = th * (3.4 + .8 * math.sin(i + ph)); c.tube(bend([e, e + np.array([-l * .5, -th * .5]), e + np.array([-l, th * (.2 + .3 * math.sin(ph + i))])], 4), np.linspace(th * .5, .25, 9), WIND[2:], base=.66)
    elif way in ('volt', 'arc'): # it does not bend, and it does not hold still
        V, L_ = (VOLT, SPARK) if way == 'volt' else (ARC, SPARK_X); q_ = np.random.default_rng(int(ph * 10) + ord(ch))
        for s in S:
            k = max(2, len(s) // 4); P = [s[0]] + [s[i] + q_.uniform(-1, 1, 2) * th * (.55 if len(s) < 14 else .35) for i in range(k, len(s) - 1, k)] + [s[-1]]; c.tube(P, [th * 1.25] * len(P), V[:3], base=.5); c.tube(P, [th * .9] * len(P), V[2:5], base=.72); c.tube(P, [max(.4, th * .42)] * len(P), L_, True)
        for _ in range(3 if big else 1): p = S[int(q_.integers(len(S)))]; p = p[int(q_.integers(1, len(p) - 1))]; g = q_.uniform(0, 6.28); bolt(c, zig(p, p + np.array([math.cos(g), math.sin(g)]) * th * 3.4, 3, th * .6, q_), th * .22, V, L_)
    elif way in ('dark', 'void'): # a gap in the page, with something behind it
        D_, L_ = (DARK, GLOAM) if way == 'dark' else (VOID, GLOAM_X)
        for s in S:
            n = len(s); [c.tube([p, p + (math.sin(i + ph) * th * .7, -th * 1.6), p + (math.sin(i * 1.7 + ph) * th * 1.8, -th * (2.6 + math.sin(i * 2.1 + ph)))], [th * .8, th * .5, .25], D_[1:4], base=.5) for i, p in enumerate(s) if i % (3 if big else 4) == 1]
            c.tube(s, [th * 1.22] * n, np.clip(D_[3:] * 1.25 + 14, 0, 255), base=.7); c.tube([p + (.12 * th, .1 * th) for p in s], [th * .74] * n, D_[1:3], base=.45); c.tube([p + (-.5 * th, -.5 * th) for p in s[1:-1]], [max(.3, th * .18)] * (n - 2), L_, True)
    else: # cut stone, inlaid
        for s in S:
            s = [s[0], *s[4:-1:4], s[-1]] if len(s) > 12 else [s[0], s[-1]]
            for a, b in zip(s, s[1:]): d = (b - a) / (np.hypot(*(b - a)) or 1); n = np.array([-d[1], d[0]]); a, b = a - d * th * .5, b + d * th * .5; c.poly([a - n * th, a + n * th, b + n * th, b - n * th], STONE, base=.58)
            for a, b in zip(s, s[1:]): c.tube([a, b], [max(.4, th * .26)] * 2, INLAY, True)
            for e in (s[0], s[-1]): c.poly([e + (-th * 1.5, 0), e + (0, -th * 1.3), e + (th * 1.5, 0), e + (0, th * 1.3)], STONE, base=.7)
    return w * h
def wide(s, h, gap): return sum((ABC[q][0] * h if q != ' ' else h * .36) + gap for q in s) - gap
def word(c, s, x, y, h, way, gap=None, al=0., **k):
    gap = h * .26 if gap is None else gap; x -= wide(s, h, gap) * al
    for i, q in enumerate(s): x += draw(c, q, x, y + (k.get('jig', 0) * math.sin(i * 2.1)), h, way if isinstance(way, str) else way[i % len(way)], k.get('th'), k.get('ph', 0) + i, i) + gap
def flat(c, lit=True):
    c.finish(); a = c.image(); a.alpha_composite(c.glow_image()); return a
def edge(im, col=(12, 8, 18), n=1, al=255): # a dark line all round, so it reads on anything
    q = np.pad(np.asarray(im), ((n, n), (n, n), (0, 0)))
    for _ in range(n):
        a = q[..., 3] > 0; g = a.copy()
        for d in ((0, 1), (0, -1), (1, 0), (-1, 0)): g |= np.roll(a, d, (0, 1))
        q[g & ~a] = (*col, al)
    return Image.fromarray(q[n:-n, n:-n])


def powered(way): # the same letters in the colours of what an element becomes
    global RED, GOLD, HOT, SEA, FOAM, LEAF
    if way == 'azure': RED, GOLD, HOT = ramp('#1a1c78', '#2c3cc8', '#3f6cff', '#7cb0ff'), ramp('#5c94ff', '#7cb0ff', '#a4d0ff'), ramp('#c0e0ff', '#f0f8ff', '#ffffff'); return 'fire'
    if way == 'abyss': SEA, FOAM = ramp('#06142c', '#0c3450', '#157088', '#2fb0b8', '#8cf0ec'), ramp('#a4f8f4', '#e8ffff', '#ffffff'); return 'water'
    if way == 'gale': WIND[:] = ramp('#24424c', '#4e8890', '#8cc4c0', '#d0f0e8', '#ffffff'); return 'wind'
    if way == 'elder': LEAF = ramp('#6a3048', '#a85070', '#dc88a4', '#f8c0cc', '#fff0f0'); return 'grass'
    return way
def runes():
    info = {'high': 18, 'cell': [36, 44], 'at': [8, 16], 'order': ''.join(ABC), 'wide': {k: round(v[0] * 18, 1) for k, v in ABC.items()}}
    for way in ('root', 'fire', 'water', 'grass', 'stone', 'azure', 'abyss', 'elder', 'wind', 'gale', 'volt', 'arc', 'dark', 'void'):
        kind = powered(way)
        A = Image.new('RGBA', (36 * 12, 44 * 4))
        for i, ch in enumerate(ABC): c = Canvas(36, 44); draw(c, ch, 8, 16, 18, kind, 1.7); A.paste(edge(flat(c)), (i % 12 * 36, i // 12 * 44))
        A.save(f'{OUT}/runes_{way}.png', optimize=True)
    json.dump(info, open(f'{OUT}/runes.json', 'w'))
def title():
    A = Image.new('RGBA', (400, 116 * 4)); 
    for f in range(4): c = Canvas(400, 116); word(c, 'WIELDERS', 18, 36, 54, ('root', 'fire', 'water', 'grass', 'wind', 'volt', 'dark', 'grass'), 9, th=4.6, ph=f * math.pi / 2); A.paste(edge(flat(c), n=2), (0, f * 116))
    A.save(f'{OUT}/title.png', optimize=True)


# ---- a sign for every land: what it is, and its name grown out of it
def moon(c, x, y, r, ram): c.ball((x, y), r, r, ram, base=.62); [c.ball((x + a * r, y + b * r), q * r, q * r * .8, ram[:2], base=.6) for a, b, q in ((-.3, -.2, .2), (.35, .3, .26), (.1, -.5, .12))]
def gloam():
    c = Canvas(300, 150); moon(c, 150, 48, 36, ramp('#4c6a68', '#6e8f86', '#9cb8a4', '#c8d8bc'))
    for s in (-1, 1): # two old trees lean together over it
        X = lambda *p: [(150 + s * a, b) for a, b in p]; c.tube(X((86, 112), (78, 84), (64, 54), (42, 30), (18, 18)), [9, 7, 5.4, 3.6, 1.4], BARK); c.tube(X((70, 62), (86, 44), (104, 38)), [3.6, 2.4, .8], BARK); c.tube(X((52, 38), (50, 20), (36, 8)), [2.8, 1.8, .6], BARK); c.tube(X((86, 112), (102, 118), (122, 116)), [6, 3.6, .8], BARK); c.tube(X((84, 110), (70, 118), (58, 117)), [5, 3, .8], BARK)
        c.cloud([(150 + s * a, b, q) for a, b, q in ((104, 36, 8), (92, 28, 10), (76, 20, 10), (58, 12, 9), (40, 7, 8), (112, 46, 6))], LEAF[:4] * .8, .52); [c.tube(X((a, b), (a + 1, b + l * .5), (a - 1, b + l)), [.9, .7, .3], LEAF[:3]) for a, b, l in ((60, 48, 16), (72, 60, 12), (44, 30, 14), (96, 42, 18))]
        for a, h_, r_ in ((104, 9, 7), (116, 5, 4.6)): c.tube(X((a, 116), (a, 116 - h_)), [1.5, 1.2], PALE); c.poly(X((a - r_, 116 - h_), (a - r_ * .6, 111 - h_), (a, 109.4 - h_), (a + r_ * .6, 111 - h_), (a + r_, 116 - h_)), ramp('#5a2444', '#94406a', '#cc6c8c', '#f0a8b4'), curve=True, base=.66)
    t = Canvas(300, 150); word(t, 'THE', 150, 50, 13, 'root', al=.5, th=1.5); word(t, 'GLOAMWOOD', 150, 82, 29, 'root', 6, al=.5, th=2.7); return c, t
def hollow():
    c = Canvas(300, 150); B = ramp('#1f3e5c', '#386280', '#6694a6', '#a8ccc8'); c.ball((150, 60), 58, 50, ramp('#0a1a34', '#10284a', '#173a62')[:2], base=.5)
    for s in (-1, 1): # the ribs of something very large, and a drowned arch
        for i in range(4): X = 24 + i * 23; H = 74 - i * 13; c.tube(bend([(150 + s * X, 112), (150 + s * (X + 11), 112 - H * .55), (150 + s * (X + 1), 112 - H), (150 + s * (X - 13), 104 - H)], 5), np.linspace(3.8 - i * .4, .8, 16), B)
        [c.tube(bend([(150 + s * a, 116), (150 + s * (a + 4), 116 - l * .4), (150 + s * (a - 3), 116 - l * .75), (150 + s * (a + 3), 116 - l)], 4), np.linspace(1.6, .4, 13), ramp('#0e3a44', '#1c5c60', '#38887c', '#74c0a0')) for a, l in ((104, 40), (114, 26), (122, 34))]
    c.poly([(128, 34), (132, 14), (150, 6), (168, 14), (172, 34), (164, 44), (150, 48), (136, 44)], B, curve=True, base=.62); [c.ball((150 + s * 9, 29), 4.6, 5.4, ramp('#081224', '#0c1a30')) for s in (-1, 1)]; [c.ball((150 + s * 9, 30), 1.5, 1.7, ramp('#4fc8e0', '#a0f4ff', '#f0ffff'), True) for s in (-1, 1)]; [c.tube([(150 + a, 43), (150 + a, 49)], [1.2, .7], B) for a in (-9, -3, 3, 9)]
    for x, y, r_ in ((94, 30, 2.4), (204, 22, 3), (212, 34, 1.6), (86, 44, 1.6), (182, 10, 1.6)): c.ball((x, y), r_, r_, FOAM, base=.5); c.ball((x + .3, y + .3), r_ * .6, r_ * .6, SEA[:3], base=.5)
    t = Canvas(300, 150); word(t, 'THE DROWNED', 150, 58, 13, 'water', al=.5, th=1.5); word(t, 'HOLLOW', 150, 82, 30, 'water', 8, al=.5, th=3.1); return c, t
def cinder():
    c = Canvas(300, 150); c.ball((150, 54), 40, 40, ramp('#a83a20', '#e0602a'), True); c.ball((150, 54), 33, 33, ramp('#ffa040', '#ffa040'), True); c.ball((150, 54), 25, 25, ramp('#ffd880', '#ffd880'), True)
    c.poly([(66, 114), (100, 74), (122, 50), (134, 56), (148, 53), (166, 58), (178, 50), (198, 78), (236, 114)], COAL, base=.5); [c.tube(P, np.linspace(2, .7, len(P)), LAVA, True) for P in ([(146, 54), (142, 66), (148, 78), (138, 92), (140, 106)], [(160, 57), (166, 70), (162, 84), (176, 100)], [(130, 56), (118, 74), (108, 90)])]
    for i, (x, l) in enumerate(((140, 20), (150, 32), (160, 22))): c.tube([(x, 56), (x + math.sin(i * 2) * 4, 56 - l * .6), (x + 3, 50 - l)], [4.6, 3, .4], RED[1:], True); c.tube([(x, 56), (x, 56 - l * .5)], [2.4, .4], HOT, True)
    for s in (-1, 1): [c.poly([(150 + s * (a - 5), 116), (150 + s * (a - 2), 116 - h_ * .6), (150 + s * (a + t), 116 - h_), (150 + s * (a + 4), 116 - h_ * .5), (150 + s * (a + 7), 116)], COAL, base=.62) for a, h_, t in ((92, 44, 8), (106, 30, 10), (118, 18, 8))]
    [c.ball((x, y), q, q, LAVA, True) for x, y, q in ((112, 24, 1.3), (190, 18, 1.6), (98, 40, 1), (206, 40, 1.2), (176, 6, 1))]
    t = Canvas(300, 150); word(t, 'THE', 150, 60, 13, 'coal', al=.5, th=1.7); word(t, 'CINDER WASTE', 150, 86, 25, 'coal', 5.4, al=.5, th=2.6); return c, t
def spire():
    c = Canvas(300, 150); N = ramp('#1c1530', '#2c2442', '#483c60', '#766a8c', '#a89cb8')
    for s in (-1, 1):
        for a, w_, h_ in ((78, 7, 48), (50, 9, 70), (26, 9, 84)): c.poly([(150 + s * a - w_, 116), (150 + s * a - w_ * .8, 116 - h_), (150 + s * a + w_ * .8, 116 - h_), (150 + s * a + w_, 116)], N, base=.5); c.poly([(150 + s * a - w_ * 1.2, 116 - h_), (150 + s * a, 92 - h_), (150 + s * a + w_ * 1.2, 116 - h_)], N, base=.66); c.tube([(150 + s * a, 122 - h_), (150 + s * a, 127 - h_)], [1.2, 1.2], INLAY, True)
        c.tube(bend([(150 + s * 90, 112), (150 + s * 118, 84), (150 + s * 104, 50), (150 + s * 120, 30)], 6), np.linspace(3, .5, 19), N)
    c.poly([(134, 116), (137, 30), (150, 2), (163, 30), (166, 116)], N, base=.6) # and in the tallest, the heart
    K = [(150 + 1.15 * 16 * math.sin(a) ** 3, 40 - 1.05 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in np.linspace(0, 2 * math.pi, 40)[:-1]]; c.poly(K, ramp('#4a1a34', '#8c2c48', '#c84c58', '#f08c78'), base=.6); [c.tube(P, [1.1, .9, .5], INLAY, True) for P in ([(150, 27), (147, 38), (152, 54)], [(147, 38), (139, 34), (136, 28)], [(150, 44), (159, 38), (164, 30)])]
    t = Canvas(300, 150); word(t, 'THE', 150, 64, 13, 'stone', al=.5, th=1.5); word(t, 'HEARTSPIRE', 150, 86, 26, 'stone', 7, al=.5, th=2.3); return c, t
def heavens():
    c = Canvas(300, 150); t = Canvas(300, 150); CL = ramp('#a8a0c0', '#c8bcd0', '#e4d8dc', '#f8ecdf', '#fffaf0'); G = ramp('#8a6028', '#d8a848', '#fbe08c', '#fff6cc'); M = ramp('#6c6684', '#948c9c', '#bcb0b0', '#dcd0c0', '#f8ecd8')
    c.ball((150, 52), 34, 34, ramp('#f0b060', '#f8d08c', '#fff0c0'), base=.62); [c.poly([(150 + math.cos(a) * 37 - math.sin(a) * 2.4, 52 + math.sin(a) * 37 + math.cos(a) * 2.4), (150 + math.cos(a) * 50, 52 + math.sin(a) * 50), (150 + math.cos(a) * 37 + math.sin(a) * 2.4, 52 + math.sin(a) * 37 - math.cos(a) * 2.4)], G[1:]) for a in np.arange(9) * math.pi / 8 + math.pi]
    for s in (-1, 1): # two wings, opened round the sun
        for i in range(8): a = math.radians(-14 + i * 13); l = 92 - i * 7; p0 = np.array([150 + s * 26, 66.]); d = np.array([s * math.cos(a), -math.sin(a)]); n = np.array([-d[1], d[0]]); c.poly([p0 + n * 5, p0 + d * l * .6 + n * 7, p0 + d * l, p0 + d * l * .6 - n * 6, p0 - n * 5], CL[1:], curve=True, base=.72 if i % 2 else .56); c.poly([p0 + d * l * .86 + n * 3.4, p0 + d * l, p0 + d * l * .86 - n * 3], G)
        c.cloud([(150 + s * a, b, q) for a, b, q in ((50, 112, 13), (72, 108, 16), (94, 111, 14), (114, 115, 9), (30, 114, 10))], CL, .6)
    c.cloud([(150 + a, 114, q) for a, q in ((-14, 11), (4, 13), (20, 10))], CL, .6); word(t, 'THE', 150, 60, 13, 'stone', al=.5, th=1.5); word(t, 'HIGH AERIE', 150, 84, 27, 'stone', 7, al=.5, th=2.6); return c, t
def logos():
    for n, f in dict(gloam=gloam, hollow=hollow, cinder=cinder, spire=spire, sky=heavens).items(): c, t = f(); a = edge(flat(c), n=2); q = np.asarray(a).astype(float).copy(); q[78:, :, :3] *= .62; a = Image.fromarray(q.astype('u1')); a.alpha_composite(edge(flat(t), n=3)); a.save(f'{OUT}/logo_{n}.png', optimize=True)


# ---- the skill tree: what each thing you can learn looks like. Flames, drops, leaves; and what they open into
ICON = dict(root='..XX.XX..|.XXXXXXX.|.XXXXXXX.|.XXXXXXX.|..XXXXX..|...XXX...|....X....', hit1='......XX.|.....XXX.|X...XXX..|XX.XXX...|.XXXX....|..XXX....|.XX.XX...|XX...XX..', hit2='.........|.....X...|.....XX..|XXXXXXXX.|XXXXXXXXX|XXXXXXXX.|.....XX..|.....X...', hit3='..XXXXX..|.XXXXXXX.|.X.XXX.X.|.XXXXXXX.|..XX.XX..|..XXXXX..|..X.X.X..', art1='XXXXXXX..|.XXXXX...|..XXX....|...X.....|..XXX....|.XXXXX...|XXXXXXX..', art2='....X....|.X..X..X.|..X.X.X..|...XXX...|XXXXXXXXX|...XXX...|..X.X.X..|.X..X..X.|....X....', art3='.XXX.....|X...X....|X...XXX..|X...X..X.|.XXX...X.|...X...X.|....XXX..', call='....X....|...XXX...|..XXXXX..|.XX.X.XX.|....X....|..XXX.X..|....X....|..X.X....', form='....X....|....X....|...XXX...|XXXXXXXXX|.XXXXXXX.|..XXXXX..|..XXXXX..|.XX...XX.|.X.....X.', long='..XXXXX..|.X..X..X.|X...X...X|X...XX..X|X.......X|.X.....X.|..XXXXX..', deep='X.......X|X..XXX..X|XX..X..XX|.X..X..X.|.X.XXX.X.|..X.X.X..|XXXXXXXXX', high='XX.......|.XX......|..XXX....|...XXX.X.|....XXXX.|.....XXX.|....XXXX.', rush='....XX...|...XXX...|..XX..X..|.XXXXXXX.|XXXXXXXX.|.XXXXXXX.|..XX..X..|...XXX...|....XX...', ward='.XXXXXXX.|XX..X..XX|X...X...X|XXXXXXXXX|X...X...X|XX..X..XX|.XX.X.XX.|..XXXXX..|....X....', edge='X...X...X|.X..X..X.|..X.X.X..|...XXX...|XXXX.XXXX|...XXX...|..X.X.X..|.X..X..X.|X...X...X', str4='XX.....XX|.XX...XX.|..XX.XX..|XX.XXX.XX|.XX.X.XX.|..XX.XX..|...XXX...|....X....', str5='....X....|...XXX...|..XXXXX..|.XX.X.XX.|....X....|..XXXXX..|.XXXXXXX.|..XXXXX..', str6='.X.X.X.X.|.XXXXXXX.|..X.X.X..|.........|..X.X.X..|.XXXXXXX.|.XXXXXXX.|..XXXXX..', leap='....X....|...XXX...|..XXXXX..|....X....|...XXX...|..XXXXX..|.XXXXXXX.|...XXX...', dive='...XXX...|...XXX...|...XXX...|.XXXXXXX.|..XXXXX..|...XXX...|....X....|XX.XXX.XX', soar='X.......X|XX.....XX|XXX...XXX|XXXX.XXXX|.XXXXXXX.|..XXXXX..|...XXX...|....X....', ally='.X.....X.|.XX...XX.|.XXXXXXX.|XXXXXXXXX|..XXXXX..|...XXX...|...X.X...', great='X...X...X|.X..X..X.|..X.X.X..|...XXX...|XXXXXXXXX|...XXX...|..X.X.X..|.X..X..X.|X...X...X')
CELL = 46
def nodes():
    """Rows: fire, water, grass, then their greater forms. Columns: not yet, within reach, yours; small and large. Then the pictures, one a column."""
    A = Image.new('RGBA', (CELL * 6, CELL * 12))
    for j, e in enumerate(('fire', 'water', 'grass', 'azure', 'abyss', 'elder', 'wind', 'gale', 'volt', 'arc', 'dark', 'void')):
        for i in range(6):
            st, z = i % 3, 1.0 if i < 3 else 1.32; c = Canvas(CELL, CELL); X, Y = CELL / 2, CELL / 2 + 1; P = lambda *q: [(X + a * z, Y + b * z) for a, b in q]
            from crests import crest
            c = Fine(CELL, CELL); crest(c, e, X, Y, 15 * z * (.82 if e == 'elder' else 1)); c.finish(.2, .2, .5); im = c.image(); im.alpha_composite(c.glow_image()); q = np.asarray(im).astype(float).copy(); l = q[..., :3].mean(-1, keepdims=True); q[..., :3] = q[..., :3] if st == 2 else q[..., :3] * .52 + l * .06 + 8 if st == 1 else q[..., :3] * .2 + l * .16 + np.array([20, 17, 28]); A.paste(edge(Image.fromarray(q.clip(0, 255).astype('u1'))), (i * CELL, j * CELL)); continue
            A.paste(edge(flat(c)), (i * CELL, j * CELL))
    A.save(f'{OUT}/nodes.png', optimize=True); I = Image.new('RGBA', (11 * len(ICON), 11))
    for i, (k, s) in enumerate(ICON.items()): rows = s.split('|'); [I.putpixel((i * 11 + 1 + x, (11 - len(rows)) // 2 + y), (255, 255, 255, 255)) for y, row in enumerate(rows) for x, q in enumerate(row) if q == 'X']
    I.save(f'{OUT}/icons.png', optimize=True)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k in sys.argv[1:] or ('title', 'logos', 'nodes', 'runes'): globals()[k]()
    print(sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT) if f.endswith('.png')) // 1024, 'KB')
