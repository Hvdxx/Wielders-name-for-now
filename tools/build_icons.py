#!/usr/bin/env python3
"""Every small sign in the game, painted with the fine brush, one row for each element in its own colours.
assets/type/icons_big.png (28 x 28) and icons_small.png (15 x 15): what gifts do, what doors lead to, and moves. Names in icons.json.
assets/type/emblems.png (52 x 52): two for each hero, the skill and the great art, a matched pair in the same setting.
Each sign is one bold shape, the same on both sides unless it is going somewhere.  Usage: python tools/build_icons.py"""
import json, math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from pixels import ramp
from fine import Fine, more
from bolts import VOLT, SPARK, DARK, GLOAM, SAGE, zig
from build_calls import bend
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'type'); sin, cos, pi = math.sin, math.cos, math.pi
ELEM = {'fire': (more(ramp('#5c1210', '#a82c14', '#e85c1c', '#ff9c34', '#ffd878')), ramp('#ffc84a', '#fff0b0', '#ffffff')), 'water': (more(ramp('#0c2458', '#1a4ea0', '#2f86d8', '#6cc8f0', '#c8f6fc')), ramp('#8cf0ff', '#e0ffff', '#ffffff')),
        'grass': (more(ramp('#26321c', '#46562a', '#76843a', '#aab25c', '#e4e8a0')), ramp('#f8b8c8', '#ffe8ec', '#ffffff')), 'wind': (more(ramp('#274850', '#46787e', '#7eb0ae', '#bfe2d8', '#f4fffa')), ramp('#d8fff0', '#ffffff', '#ffffff')),
        'volt': (more(ramp('#5a3406', '#a8680c', '#eaa412', '#ffd62c', '#fff69c')), ramp('#fff48a', '#ffffff', '#ffffff')), 'dark': (more(ramp('#1c0e38', '#3c1f70', '#6b3cb4', '#a470ec', '#dcbcff')), ramp('#e0b8ff', '#ffffff', '#ffffff'))}
class K:
    def __init__(k, n, e): k.n, k.e = n, e; k.c = Fine(n, n); k.r = n / 2 - 2.0; k.R, k.L = ELEM[e]; k.o = n / 2; k.t = max(1., n / 28)
    def f(k, p): return (k.o + p[0] * k.r, k.o + p[1] * k.r)
    def poly(k, P, a=1, b=5, base=.6, g=False, **q): k.c.poly([k.f(p) for p in P], k.L if g else k.R[a:b], g, **({} if g else dict(base=base)), **q)
    def mir(k, P, a=1, b=5, base=.6, g=False, **q): k.poly(P, a, b, base, g, **q); k.poly([(-x, y) for x, y in P], a, b, base, g, **q)
    def tube(k, P, w, a=1, b=5, base=.6, g=False): w = np.atleast_1d(np.array(w, float)); w = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(w)), w) * k.r; k.c.tube([k.f(p) for p in P], np.maximum(w, .45), k.L if g else k.R[a:b], g, base)
    def mtube(k, P, w, a=1, b=5, base=.6, g=False): k.tube(P, w, a, b, base, g); k.tube([(-x, y) for x, y in P], w, a, b, base, g)
    def ball(k, x, y, r, a=1, b=5, base=.6, g=False): k.c.ball(k.f((x, y)), r * k.r, r * k.r, k.L if g else k.R[a:b], g, base=base)
    def ring(k, x, y, r, w, a0=0, a1=2 * pi, sq=1., n=28, **q): k.tube([(x + cos(t) * r, y + sin(t) * r * sq) for t in np.linspace(a0, a1, n)], w, **q)
    def star(k, n, r0, r1, rot=-pi / 2, x=0, y=0, **q): k.poly([(x + cos(rot + i * pi / n) * (r1 if i % 2 else r0), y + sin(rot + i * pi / n) * (r1 if i % 2 else r0)) for i in range(2 * n)], **q)
    def flame(k, x, y, h, w, **q): k.poly([(x, y - h), (x + w * .55, y - h * .5), (x + w, y - h * .16), (x + w * .72, y + h * .08), (x, y + h * .16), (x - w * .72, y + h * .08), (x - w, y - h * .2), (x - w * .3, y - h * .42)], **q)
    def drop(k, x, y, h, w, **q): k.poly([(x, y - h), (x + w * .5, y - h * .36), (x + w, y + h * .16), (x + w * .66, y + h * .56), (x, y + h * .72), (x - w * .66, y + h * .56), (x - w, y + h * .16), (x - w * .5, y - h * .36)], curve=False, **q)
    def leaf(k, x, y, th, l, w, **q): d = np.array([sin(th), -cos(th)]); m = np.array([-d[1], d[0]]); p = np.array([x, y]); k.poly([tuple(v) for v in (p, p + d * l * .32 + m * w, p + d * l * .7 + m * w * .7, p + d * l, p + d * l * .7 - m * w * .7, p + d * l * .32 - m * w)], **q)
    def heart(k, x, y, s, **q): k.poly([(x + s * u, y + s * v) for u, v in ((0, .95), (-.62, .34), (-.95, -.18), (-.82, -.62), (-.44, -.78), (0, -.42), (.44, -.78), (.82, -.62), (.95, -.18), (.62, .34))], **q)
    def arrow(k, x, y, th, l, w, **q): d = np.array([cos(th), sin(th)]); m = np.array([-d[1], d[0]]); p = np.array([x, y]); k.poly([tuple(v) for v in (p + d * l, p + m * w, p + m * w * .42, p - d * l * .9 + m * w * .42, p - d * l * .9 - m * w * .42, p - m * w * .42, p - m * w)], **q)
    def bolt(k, x, y, s, **q): k.poly([(x + s * u, y + s * v) for u, v in ((.22, -1), (-.56, .14), (-.06, .12), (-.30, 1), (.58, -.20), (.08, -.18), (.52, -1))], **q)
    def skull(k, x, y, s): k.poly([(x + s * u, y + s * v) for u, v in ((-.62, -.72), (0, -.98), (.62, -.72), (.84, -.12), (.62, .36), (.40, .42), (.36, .86), (-.36, .86), (-.40, .42), (-.62, .36), (-.84, -.12))], base=.64); [k.c.ball(k.f((x + d * s * .36, y - s * .02)), s * .25 * k.r, s * .27 * k.r, k.R[:1].repeat(2, 0) * .45) for d in (-1, 1)]; k.c.poly([k.f((x + s * u, y + s * v)) for u, v in ((0, .16), (.13, .42), (-.13, .42))], k.R[:1].repeat(2, 0) * .45); [k.c.tube([k.f((x + d * s * .13, y + s * .58)), k.f((x + d * s * .13, y + s * .84))], [.5 * k.t] * 2, k.R[:1].repeat(2, 0) * .45) for d in (-1, 1)]

I = {}
def ic(fn): I[fn.__name__.rstrip('_')] = fn; return fn
# ---- what gifts do
@ic
def marked(k): k.ring(0, 0, .82, .15, a=0, b=4); [k.poly([(cos(a) * 1.02, sin(a) * 1.02), (cos(a + .24) * .5, sin(a + .24) * .5), (cos(a - .24) * .5, sin(a - .24) * .5)], a=2) for a in (0, pi / 2, pi, -pi / 2)]; k.ball(0, 0, .26, g=True)
@ic
def fever(k): k.flame(0, .72, 1.6, .86, a=0, b=4); k.flame(0, .72, 1.02, .52, a=2); k.flame(0, .74, .56, .26, g=True)
@ic
def flashpoint(k): k.star(8, 1.02, .46, a=1); k.star(8, .62, .34, rot=-pi / 2 + pi / 8, a=3); k.ball(0, 0, .24, g=True)
@ic
def spread(k): k.flame(0, -.02, .94, .42, a=2); [k.flame(s * .62, .72, .82, .36, a=1) for s in (-1, 1)]; k.flame(0, -.04, .42, .18, g=True); k.mtube([(.16, .28), (.42, .24)], .07, a=3); k.ball(0, .56, .11, a=3)
@ic
def cauterize(k): k.heart(0, .08, .98, a=1); k.flame(0, .44, .86, .34, g=True)
@ic
def great(k): k.star(5, 1.04, .46, a=2); k.star(5, .58, .26, g=True)
@ic
def patch(k): k.poly([(-1, .62), (-.6, .44), (0, .38), (.6, .44), (1, .62), (.6, .82), (0, .9), (-.6, .82)], a=0, b=3); [k.flame(x, .58, h, .24, a=2) for x, h in ((-.6, .7), (.6, .7), (0, 1.2))]; k.flame(0, .56, .5, .13, g=True)
@ic
def burst(k): [k.poly([(cos(a) * 1.04, sin(a) * 1.04), (cos(a + .32) * .46, sin(a + .32) * .46), (cos(a - .32) * .46, sin(a - .32) * .46)], a=2 if i % 2 else 1) for i, a in enumerate(np.arange(8) * pi / 4)]; k.ball(0, 0, .40, a=0, b=3); k.ball(0, 0, .22, g=True)
@ic
def dash(k): k.poly([(1.0, 0), (.1, -.8), (.1, -.34), (-.3, -.34), (-.3, .34), (.1, .34), (.1, .8)], a=2); [k.tube([(-.98 + abs(y) * .4, y), (-.46, y)], .12, a=1, b=4) for y in (-.5, 0, .5)]
@ic
def echo(k): k.poly([(-.98, -.9), (-.3, -.62), (.0, 0), (-.3, .62), (-.98, .9), (-.62, 0)], a=0, b=4); k.poly([(-.16, -.9), (.62, -.62), (1.0, 0), (.62, .62), (-.16, .9), (.26, 0)], a=2)
@ic
def quick(k): k.poly([(-.66, -.98), (.66, -.98), (.56, -.7), (.12, 0), (.56, .7), (.66, .98), (-.66, .98), (-.56, .7), (-.12, 0), (-.56, -.7)], a=1); k.poly([(-.34, -.62), (.34, -.62), (0, -.12)], g=True); k.poly([(-.42, .8), (.42, .8), (0, .34)], g=True)
@ic
def soaked(k): k.poly([(-.92, -.8), (0, -1), (.92, -.8), (.84, .12), (.46, .68), (0, 1), (-.46, .68), (-.84, .12)], a=0, b=4); k.drop(0, .04, .72, .42, a=3); k.drop(0, .2, .34, .18, g=True)
@ic
def fifth(k): k.poly([(-1, .82), (-.82, .1), (-.4, -.5), (.16, -.76), (.66, -.62), (.94, -.2), (.8, .14), (.62, -.12), (.3, -.24), (.02, .02), (.02, .4), (.36, .66), (1, .82)], a=1, curve=True); k.tube([(-.6, .3), (-.24, -.26), (.24, -.5), (.6, -.4)], [.04, .1, .1, .03], g=True)
@ic
def current(k): [k.tube(bend([(-1, y + .16), (-.36, y - .2), (.26, y + .16), (.98, y - .14)], 5), [.06, .2, .2, .05], a=a_) for y, a_ in ((-.52, 2), (.06, 1), (.64, 2))]
@ic
def pressure(k): [k.arrow(cos(a) * .52, sin(a) * .52, a + pi, .34, .3, a=2) for a in (0, pi / 2, pi, -pi / 2)]; [k.arrow(cos(a) * .82, sin(a) * .82, a + pi, .24, .22, a=1, b=4) for a in (pi / 4, 3 * pi / 4, -pi / 4, -3 * pi / 4)]; k.ball(0, 0, .16, g=True)
@ic
def ebb(k): k.ring(0, 0, .74, .2, a0=.5, a1=2 * pi - .3, a=1); k.poly([(1.0, .02), (.36, .02), (.72, .56)], a=3); k.heart(0, .02, .34, g=True)
@ic
def pull(k): [k.tube([(cos(a + t * 2.2) * (1.0 - t * .84), sin(a + t * 2.2) * (1.0 - t * .84)) for t in np.linspace(0, 1, 14)], [.05, .22, .1], a=1 + i % 2) for i, a in enumerate(np.arange(4) * pi / 2)]; k.ball(0, 0, .2, g=True)
@ic
def leech(k): k.heart(0, -.16, .84, a=1); k.poly([(-.1, .16), (-.1, -.12), (-.36, -.12), (-.36, -.34), (-.1, -.34), (-.1, -.6), (.12, -.6), (.12, -.34), (.38, -.34), (.38, -.12), (.12, -.12), (.12, .16)], g=True); k.drop(0, .86, .24, .13, a=3)
@ic
def squeeze(k): k.ball(0, 0, .42, a=0, b=3); [k.tube(bend([(s * .16, 1), (s * .82, .5), (s * .3, 0), (-s * .56, -.34), (-s * .2, -.96)], 5), [.2, .18, .14, .05], a=1 if s > 0 else 2) for s in (-1, 1)]
@ic
def flowers(k): [k.ball(cos(a) * .46, sin(a) * .46 - .14, .32, a=2) for a in np.arange(5) * 2 * pi / 5 - pi / 2]; k.ball(0, -.14, .25, g=True); k.leaf(.02, .98, .9, .7, .2, a=1, b=4); k.leaf(-.02, .98, -.9, .7, .2, a=1, b=4)
@ic
def thorns(k): k.star(10, 1.04, .56, a=1); k.ball(0, 0, .5, a=0, b=3); k.star(5, .4, .16, g=True)
@ic
def standing(k): k.poly([(-1, .72), (1, .72), (.78, 1), (-.78, 1)], a=0, b=4); k.poly([(0, -1), (.44, -.5), (.3, .62), (-.3, .62), (-.44, -.5)], a=2); k.mtube([(.3, .36), (.62, .5), (.9, .66)], [.14, .05], a=1); k.poly([(0, -.7), (.14, -.38), (0, .34), (-.14, -.38)], g=True)
@ic
def bark(k): k.poly([(-.88, -.82), (0, -1), (.88, -.82), (.8, .16), (.44, .7), (0, 1), (-.44, .7), (-.8, .16)], a=0, b=4); k.leaf(0, .7, 0, 1.38, .42, a=2); k.tube([(0, .56), (0, -.52)], [.08, .03], g=True)
@ic
def aloft(k): k.mir([(0, .3), (.5, -.36), (1.04, -.62), (.96, -.2), (.74, .04), (.84, .06), (.58, .32), (.66, .36), (.3, .6), (0, .7)], a=1); k.poly([(0, -.76), (.2, -.14), (0, .82), (-.2, -.14)], g=True)
@ic
def momentum(k): [k.poly([(x - .3, -.8), (x + .06, -.8), (x + .52, 0), (x + .06, .8), (x - .3, .8), (x + .14, 0)], a=a_, b=b_) for x, a_, b_ in ((-.62, 0, 3), (-.06, 1, 4), (.5, 2, 5))]
@ic
def freefall(k): k.arrow(0, .08, pi / 2, .92, .62, a=2); k.mtube([(.72, -.94), (.72, -.2)], [.03, .12], a=1, b=4); k.mtube([(.98, -.6), (.98, .06)], [.03, .08], a=0, b=3)
@ic
def crit(k): k.star(4, 1.06, .26, a=2); k.star(4, .62, .22, rot=-pi / 4, a=1); k.ball(0, 0, .2, g=True)
@ic
def speed(k): k.poly([(.98, -.5), (.2, -.98), (.28, -.62), (-.96, -.62), (-.6, -.36), (.28, -.36), (.2, 0)], a=2); k.poly([(.62, .5), (-.12, .04), (-.06, .38), (-.98, .38), (-.7, .64), (-.06, .64), (-.12, .96)], a=1)
@ic
def lift(k): k.arrow(0, -.28, -pi / 2, .72, .6, a=2); [k.ring(0, .56 + i * .2, .56 - i * .12, .1, a0=.2, a1=pi - .2, sq=.42, a=1) for i in range(2)]
@ic
def arcs(k): k.ball(-.72, .56, .26, a=1); k.ball(.76, .62, .26, a=1); k.ball(0, -.72, .3, a=1); k.tube([(-.72, .5), (-.3, .2), (-.38, -.1), (0, -.66)], .1, g=True); k.tube([(0, -.66), (.4, -.14), (.26, .14), (.76, .56)], .1, g=True)
@ic
def static(k): k.bolt(0, 0, 1.04, a=2); k.bolt(-.02, -.02, .52, g=True)
@ic
def seize(k): k.ring(0, 0, .8, .16, a=1); k.poly([(-.44, -.5), (-.12, -.5), (-.12, .5), (-.44, .5)], g=True); k.poly([(.12, -.5), (.44, -.5), (.44, .5), (.12, .5)], g=True)
@ic
def drain(k): k.drop(0, .1, 1.08, .72, a=1); k.tube([(-.34, .3), (-.2, .56), (.06, .64)], [.05, .11, .05], g=True)
@ic
def pact(k): k.skull(0, -.1, .84); k.mtube([(.98, .5), (.5, .72), (.0, .98)], [.06, .13, .1], a=2)
@ic
def reap(k): k.tube([(-.72, 1), (-.02, .1), (.44, -.62)], .1, a=0, b=3); k.poly([(.56, -.82), (.1, -1), (-.52, -.84), (-1, -.3), (-.46, -.5), (.06, -.46), (.42, -.4)], a=2); k.tube([(-.86, -.36), (-.42, -.6), (.06, -.62)], [.02, .07, .03], g=True)
@ic
def shades(k): k.poly([(.42, -.7), (.7, -.42), (.68, -.1), (.98, .3), (.96, 1), (.0, 1), (.04, .3), (.18, -.1), (.16, -.42)], a=0, b=3); k.poly([(-.3, -1), (.06, -.7), (.04, -.3), (.38, .12), (.36, 1), (-.96, 1), (-.98, .12), (-.64, -.3), (-.66, -.7)], a=1); k.poly([(-.3, .1), (-.12, .4), (-.3, .8), (-.48, .4)], g=True)
@ic
def again(k): k.star(8, .74, .42, y=.42, a=1); k.poly([(0, -1.04), (.62, -.34), (.24, -.34), (.24, .26), (-.24, .26), (-.24, -.34), (-.62, -.34)], a=3); k.ball(0, .5, .16, g=True)
@ic
def aerial(k): k.mir([(.1, .2), (.42, -.42), (1.04, -.7), (.92, -.26), (.72, .02), (.5, .28)], a=1); k.arrow(0, .06, -pi / 2, .86, .42, a=3); k.ring(0, .9, .56, .08, sq=.2, a=0, b=3)
@ic
def wings(k): k.mir([(.02, .3), (.3, -.6), (1.04, -1.0), (1.0, -.6), (.8, -.3), (.9, -.2), (.64, .1), (.7, .2), (.3, .56)], a=2); k.poly([(0, -.3), (.16, .2), (0, .96), (-.16, .2)], g=True)
@ic
def candle(k): k.poly([(-.3, -.06), (.3, -.06), (.3, .92), (-.3, .92)], a=3); k.flame(0, -.14, .8, .3, a=2); k.flame(0, -.16, .42, .15, g=True); k.poly([(-.66, .92), (.66, .92), (.5, 1.02), (-.5, 1.02)], a=0, b=3); k.tube([(-.3, .1), (-.4, .34)], [.12, .08], a=3)
@ic
def tide(k): k.ball(0, 0, .96, a=0, b=3); k.poly([(-.9, .06), (-.45, -.14), (0, .06), (.45, .26), (.9, .06), (.66, .68), (0, .94), (-.66, .68)], curve=False, a=2); k.tube(bend([(-.86, .02), (-.45, -.18), (0, .02), (.45, .22), (.86, .02)], 4), .09, g=True); k.ball(.3, -.5, .17, g=True)
@ic
def heartwood(k): k.ball(0, 0, 1.0, a=0, b=4); k.ball(0, 0, .8, a=2, base=.66); k.ring(0, 0, .58, .06, a=0, b=2); k.heart(0, .04, .40, g=True)
@ic
def paper(k): k.poly([(-.98, -.1), (1.0, -.86), (.24, .92), (-.06, .3)], a=2); k.poly([(-.06, .3), (1.0, -.86), (-.3, .1), (-.26, .72)], a=0, b=3); k.tube([(-1, .5), (-.6, .36)], .06, g=True); k.tube([(-.8, .84), (-.44, .66)], .06, g=True)
@ic
def overdraw(k): k.poly([(-.62, -.72), (.62, -.72), (.62, .98), (-.62, .98)], a=0, b=4); k.poly([(-.26, -1.0), (.26, -1.0), (.26, -.72), (-.26, -.72)], a=2); k.poly([(-.44, -.54), (.44, -.54), (.44, .8), (-.44, .8)], a=0, b=2); k.bolt(0, .12, .62, g=True)
# ---- doors
@ic
def gift(k): k.poly([(0, -1.02), (.78, -.3), (0, 1.02), (-.78, -.3)], a=1); k.poly([(0, -1.02), (.3, -.3), (0, 1.02), (-.3, -.3)], a=3); k.poly([(-.78, -.3), (.78, -.3), (.62, -.16), (-.62, -.16)], a=0, b=3); k.star(4, .34, .1, y=-.36, g=True)
@ic
def art(k): k.poly([(-.74, -.94), (.74, -.94), (.74, .94), (-.74, .94)], a=0, b=4); k.poly([(-.56, -.76), (.56, -.76), (.56, .76), (-.56, .76)], a=2); k.star(4, .52, .16, g=True); k.mtube([(.74, -.94), (.74, .94)], .09, a=3)
@ic
def hard(k): k.skull(0, 0, 1.0)
@ic
def fire(k): k.mtube([(.86, .98), (-.6, .54)], .13, a=0, b=3); k.flame(0, .52, 1.5, .62, a=2); k.flame(0, .5, .78, .3, g=True)
@ic
def shrine(k): k.poly([(-1.02, -.6), (0, -1.02), (1.02, -.6), (.84, -.36), (-.84, -.36)], a=2); k.mir([(.42, -.36), (.74, -.36), (.7, .66), (.46, .66)], a=1); k.poly([(-.96, .66), (.96, .66), (1.02, .96), (-1.02, .96)], a=2); k.poly([(0, -.24), (.24, .16), (0, .6), (-.24, .16)], g=True)
@ic
def proving(k): k.poly([(0, -1.04), (.2, -.74), (.18, .26), (-.18, .26), (-.2, -.74)], a=3); k.poly([(-.6, .22), (.6, .22), (.52, .44), (-.52, .44)], a=1); k.tube([(0, .44), (0, .82)], .1, a=0, b=3); k.ball(0, .92, .13, a=2); k.mtube([(.78, .1), (.98, -.36), (.7, -.8)], [.03, .12, .03], a=1)
@ic
def duel(k): [k.poly([(s * .98, -1), (s * .94, -.6), (-s * .32, .54), (-s * .56, .34)], a=2 if s > 0 else 3) for s in (-1, 1)]; [k.tube([(s * .72, .22), (s * .26, .78)], .1, a=1) for s in (-1, 1)]; [k.tube([(s * .5, .52), (s * .88, .96)], .12, a=0, b=3) for s in (-1, 1)]
@ic
def boss(k): k.poly([(-1, -.62), (-.52, -.06), (0, -.98), (.52, -.06), (1, -.62), (.82, .5), (-.82, .5)], a=2); k.poly([(-.82, .58), (.82, .58), (.82, .9), (-.82, .9)], a=1); [k.ball(x, .74, .1, g=True) for x in (-.46, 0, .46)]; [k.ball(x, y, .13, g=True) for x, y in ((-1, -.68), (0, -.98), (1, -.68))]
@ic
def cross(k): k.tube([(0, 1), (0, .3), (-.3, -.1), (-.72, -.5)], .15, a=2); k.tube([(0, .3), (.3, -.1), (.72, -.5)], .15, a=1); [k.arrow(s * .74, -.54, -pi / 2 + s * .78, .44, .36, a=3) for s in (-1, 1)]
# ---- moves
@ic
def root(k): k.star(4, 1.02, .5, a=1); k.star(4, .66, .36, rot=-pi / 4, a=3); k.ball(0, 0, .24, g=True)
def slashes(k, n):
    for i in range(n): x = (i - (n - 1) / 2) * (1.5 / n); k.poly([(x + .54, -.98), (x + .2, .12), (x - .54, .98), (x - .16, -.12)], a=1 + (i % 2), b=5)
@ic
def str4(k): slashes(k, 2)
@ic
def str5(k): slashes(k, 3)
@ic
def str6(k): slashes(k, 3); k.tube([(-.98, -.6), (0, .02), (.98, .6)], [.03, .15, .03], g=True)
@ic
def leap(k): [k.poly([(0, y - .5), (.74, y + .16), (.74, y + .46), (0, y - .12), (-.74, y + .46), (-.74, y + .16)], a=a_, b=b_) for y, a_, b_ in ((.42, 1, 4), (-.34, 2, 5))]; k.ring(0, .88, .5, .07, sq=.2, a=0, b=3)
@ic
def dive(k): k.arrow(0, -.06, pi / 2, .86, .58, a=2); k.poly([(-1, .78), (-.34, .6), (0, .86), (.34, .6), (1, .78), (.6, 1), (-.6, 1)], a=1)
@ic
def soar(k): k.mir([(.02, .5), (.34, -.4), (1.02, -.96), (1.0, -.5), (.84, -.2), (.92, -.14), (.66, .2), (.72, .28), (.36, .6)], a=1); k.poly([(0, -.4), (.24, .34), (0, 1), (-.24, .34)], a=3)
@ic
def deep(k): [k.poly([(x - .22, .6), (x, .6 - h), (x + .22, .6)], a=2) for x, h in ((-.7, .8), (.7, .8), (0, 1.5))]; k.poly([(-1, .6), (1, .6), (.7, .92), (-.7, .92)], a=0, b=3)
@ic
def high(k): [k.poly([(x - .16, y - .62), (x + .16, y - .62), (x + .1, y + .1), (x, y + .62), (x - .1, y + .1)], a=2) for x, y in ((-.64, -.2), (.64, -.2), (0, .34))]
@ic
def ally(k): k.mir([(0, .1), (.44, -.5), (1.02, -.36), (.72, -.08), (.8, .06), (.42, .28)], a=1); k.ball(0, -.38, .24, a=3); k.poly([(-.26, -.1), (.26, -.1), (.16, .56), (0, .98), (-.16, .56)], a=2); k.ball(0, .16, .12, g=True)
@ic
def rush(k): k.poly([(1.02, -.04), (.3, -.72), (.34, -.3), (-.4, -.5), (-1, -.2), (-.4, -.1), (-1, .28), (-.3, .26), (-.8, .74), (.34, .4), (.3, .72)], a=2); k.ball(.4, -.02, .16, g=True)
@ic
def ward(k): k.ring(0, 0, .84, .11, a=1); [k.ball(cos(a) * .84, sin(a) * .84, .22, a=3) for a in np.arange(6) * pi / 3 + pi / 6]; k.poly([(0, -.44), (.36, 0), (0, .44), (-.36, 0)], g=True)
@ic
def edge(k): k.poly([(.9, -1), (.36, .12), (-.98, .98), (-.3, -.1)], a=1); k.star(4, .52, .14, x=.42, y=.42, g=True)
@ic
def form(k): k.mir([(.06, 1), (.5, .74), (.86, .1), (.72, -.56), (.52, -.16), (.44, -.98), (.1, -.36)], a=1); k.poly([(0, -.9), (.26, -.1), (.2, .5), (0, .92), (-.2, .5), (-.26, -.1)], g=True)

# ---- the pairs. The setting first, then what is in it
def setting(k, big): # a coin of the element: rim, bed, four studs, and a second rim for the greater of the two
    k.ball(0, 0, 1.0, a=0, b=4, base=.62); k.ball(0, 0, .88, a=2, base=.66); k.c.ball(k.f((0, 0)), .80 * k.r, .80 * k.r, np.vstack([k.R[0] * .28, k.R[0] * .5, k.R[0] * .8]), base=.52)
    if big: [k.poly([(cos(a) * 1.10, sin(a) * 1.10), (cos(a + .2) * .84, sin(a + .2) * .84), (cos(a - .2) * .84, sin(a - .2) * .84)], a=3) for a in np.arange(8) * pi / 4]
    else: [k.ball(cos(a) * .94, sin(a) * .94, .10, a=3) for a in np.arange(4) * pi / 2]
def e_fire(k, g):
    if not g: [k.flame(x, .44, h, w, a=1) for x, h, w in ((-.46, .5, .2), (-.08, .76, .26), (.38, 1.06, .32))]; [k.flame(x, .44, h * .5, w * .5, g=True) for x, h, w in ((-.46, .5, .2), (-.08, .76, .26), (.38, 1.06, .32))]; k.tube([(-.66, .52), (.64, .52)], [.03, .1], a=3)
    else: k.poly([(.70, -.02), (.2, -.42), (-.1, -.2), (-.74, -.46), (-.34, -.08), (-.78, .06), (-.3, .14), (-.68, .48), (-.06, .26), (.2, .40)], a=2); k.poly([(.62, 0), (.2, -.24), (-.4, -.1), (-.1, .02), (-.36, .18), (.2, .24)], g=True); k.tube([(-.4, -.58), (.44, -.52)], [.02, .06], a=3); k.tube([(-.4, .62), (.44, .56)], [.02, .06], a=3)
def wave(k, x, y, s, **q): k.poly([(x + s * u, y + s * v) for u, v in ((-1, .7), (-.8, .04), (-.36, -.5), (.16, -.74), (.66, -.6), (.92, -.2), (.78, .1), (.6, -.14), (.3, -.24), (.04, .0), (.06, .36), (.36, .58), (.98, .7))], curve=True, **q)
def e_water(k, g):
    if not g: [k.poly([(x - .17, .56), (x - .13, y), (x, y - .26), (x + .13, y), (x + .17, .56)], a=a_) for x, y, a_ in ((-.44, -.02, 1), (.44, -.02, 1), (0, -.34, 2))]; [k.ball(x, y - .22, .09, g=True) for x, y in ((-.44, -.02), (.44, -.02), (0, -.34))]; k.tube(bend([(-.66, .54), (-.2, .4), (.2, .6), (.66, .46)], 4), .12, a=3)
    else: wave(k, -.02, .06, .70, a=2); k.tube(bend([(-.52, .3), (-.24, -.16), (.12, -.3), (.40, -.22)], 4), [.03, .08, .03], g=True); [k.ball(x, y, .07, g=True) for x, y in ((.62, .24), (.5, .42), (.66, -.44))]
def e_grass(k, g):
    if not g: [k.tube(bend([(x0, .66), (x0 * 1.5, .2), (x1, -.12), (x2, -.5)], 4), [.15, .11, .03], a=a_) for x0, x1, x2, a_ in ((-.34, -.52, -.12, 1), (.34, .52, .12, 1), (0, .16, -.02, 2))]; [k.leaf(x, y, a, .36, .13, a=3) for x, y, a in ((-.5, .02, -.9), (.5, .02, .9), (0, -.34, 0))]
    else: k.tube([(cos(t) * (.60 - .05 * t), sin(t) * (.60 - .05 * t)) for t in np.linspace(.3, 6.3, 30)], [.05, .11, .09], a=1); [k.leaf(cos(t) * .5, sin(t) * .5, t + pi / 2 + .5, .34, .12, a=3) for t in (.4, 1.9, 3.4, 4.9)]; k.poly([(0, -.3), (.2, .06), (0, .32), (-.2, .06)], g=True)
def e_wind(k, g):
    if not g: [k.poly([(s * .08, -.56), (s * .5, -.36), (s * .70, 0), (s * .5, .36), (s * .08, .56), (s * .36, 0)], a=2) for s in (-1, 1)]; [k.tube([(s * .04, y), (s * .28, y * .6)], [.03, .07], g=True) for s in (-1, 1) for y in (-.26, .26)]
    else: [k.poly([(cos(a) * .72, sin(a) * .72), (cos(a + pi / 2) * .085, sin(a + pi / 2) * .085), (-cos(a) * .72, -sin(a) * .72), (cos(a - pi / 2) * .085, sin(a - pi / 2) * .085)], a=2 + i % 2, g=i == 1) for i, a in enumerate((-.9, -.32, .3, .86, 1.5))]
def e_volt(k, g):
    if not g: P = [(-.56, .34), (.02, -.42), (.56, .30)]; k.tube([P[0], (-.36, .0), (-.2, .06), P[1]], .08, g=True); k.tube([P[1], (.18, -.1), (.36, -.08), P[2]], .08, g=True); [k.ball(*p, .17, a=2) for p in P]; [k.ball(*p, .08, g=True) for p in P]
    else: k.bolt(.04, -.16, .62, a=2); k.bolt(.03, -.18, .34, g=True); k.mtube([(.02, .62), (.26, .5), (.28, .18)], .07, a=3); k.tube([(0, .74), (0, .56)], .08, a=3); k.mtube([(.4, .6), (.64, .42)], [.05, .02], g=True)
def e_dark(k, g):
    if not g: k.poly([(-.24, .7), (.26, .7), (.34, .2), (-.32, .2)], a=1); [k.tube([(x * .7, .24), (x, -.18), (x * 1.18 + .02, -.18 - h)], [.11, .09, .02], a=2) for x, h in ((-.3, .3), (-.1, .44), (.1, .42), (.3, .28))]; k.tube([(.32, .34), (.54, .1), (.62, -.12)], [.1, .08, .02], a=2); k.ball(0, .3, .10, g=True)
    else: k.ball(0, -.06, .54, a=3); k.c.ball(k.f((.12, -.12)), .47 * k.r, .47 * k.r, np.vstack([k.R[0] * .2, k.R[0] * .45])); k.ring(0, -.06, .50, .05, a0=1.9, a1=4.3, g=True); [k.tube([(x * 1.1, .70), (x, .42), (x * .8, .42 - h)], [.09, .07, .02], a=2) for x, h in ((-.44, .2), (-.22, .3), (0, .34), (.22, .3), (.44, .2))]

def picture(n, e, fn): k = K(n, e); fn(k); k.c.finish(.3, .28, .5); im = k.c.image(); im.alpha_composite(k.c.glow_image()); return im
if __name__ == '__main__':
    E = list(ELEM); names = list(I)
    for n, name in ((28, 'icons_big'), (15, 'icons_small'), (46, 'icons_huge')):
        A = Image.new('RGBA', (n * len(names), n * len(E)))
        for j, e in enumerate(E): [A.paste(picture(n, e, I[q]), (i * n, j * n)) for i, q in enumerate(names)]
        A.save(f'{OUT}/{name}.png', optimize=True)
    json.dump({q: i for i, q in enumerate(names)}, open(f'{OUT}/icons.json', 'w')); M = Image.new('RGBA', (104, 52 * len(E)))
    for j, e in enumerate(E): [M.paste(picture(52, e, lambda k, g=g: (setattr(k, 'r', 22.), setting(k, g), globals()['e_' + e](k, g))), (g * 52, j * 52)) for g in (0, 1)]
    M.save(f'{OUT}/emblems.png', optimize=True); print(len(names), 'signs')
