"""
Paints the two loading pictures: assets/scenery/load_0.png (three friends at a night fire) and
load_1.png (one small traveller, and what waits for them). Each is four frames, two by two.
"""
import math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import clips
from pixels import Canvas, auto, ramp, rgb
from build_sprites import CAST, Body, paint
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'scenery')
scene = lambda n, x: Image.open(f'{O}/{n}.png').convert('RGBA').crop((x, 0, x + 640, Image.open(f'{O}/{n}.png').height))
SIT = dict(legR=(-96, 0, 0), legL=(-88, 0, 6), shinR=(104, 0, 0), shinL=(92, 0, 0), torso=(14, 0, 0), head=(-6, 0, 0), armR=(-46, 0, -8), armL=(-40, 0, 10), foreR=(-40, 0, 0), foreL=(-46, 0, 0), root=(0, -.62, 0))


def person(who, pose, wind, flip=False, w=140, h=150):
    z = CAST[who][1]; pose = {**pose, 'root': (0, -(z['thigh'] + z['shin']) * .66 / z.get('lift', 1), 0)} if pose.get('root') == SIT['root'] else pose; im, g = paint(who, pose, wind, w, h, 10, .45); im.alpha_composite(g); return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


def shade(im, light, amb, col):
    """Light a whole picture from given points: (x, y, radius)."""
    a = np.asarray(im).astype(float).copy(); H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; k = np.zeros((H, W))
    for x, y, r in light: k = np.maximum(k, np.clip(1 - np.hypot((xx - x) / r, (yy - y) / (r * .72)), 0, 1))
    k = np.floor(k * 12) / 12; a[..., :3] = np.clip(a[..., :3] * (np.array(amb) + k[..., None] * np.array(col)), 0, 255); return Image.fromarray(a.astype('u1'), 'RGBA')


def fire(c, x, y, f, z=1.0):
    r = ramp('#8a2a1c', '#d1481f', '#f59a36', '#ffe9a0')
    for i, (dx, h, w) in enumerate(((-7, 15, 4), (6, 17, 4), (0, 27, 6), (-3, 20, 4), (3, 13, 3))):
        s = math.sin(f * math.pi / 2 + i * 1.7); H = (h + s * 4) * z; 
        for q, col in ((1, r[1]), (.66, r[2]), (.34, r[3])): c.poly([(x + (dx - w * q) * z, y), (x + (dx + s * 2) * z, y - H * q), (x + (dx + w * q) * z, y)], np.array([col] * 3))


def friends(f):
    im = Image.new('RGBA', (640, 360))
    for n, x in (('gloam_sky', 0), ('gloam_far', 300), ('gloam_mid', 120), ('gloam_near', 520)): im.alpha_composite(scene(n, x))
    im.alpha_composite(scene('gloam_ground', 200).crop((0, 0, 640, 86)), (0, 274)); b = math.sin(f * math.pi / 2); w = lambda p: dict(ph=p + f * .8, cloth=8, hair=3 * b, front=30, staff=10)
    im.alpha_composite(person('ashka', {**SIT, 'armR': (-78, 0, -6), 'foreR': (-20 + b * 4, 0, 0), 'head': (-12, 0, 0)}, w(0)), (186, 158)); im.alpha_composite(person('maren', {**SIT, 'torso': (20 + b, 0, 0)}, w(1), True), (318, 158)); im.alpha_composite(person('linden', {**SIT, 'torso': (4, 0, 0), 'armR': (-30, 0, -10), 'foreR': (-64, 0, 0)}, w(2), True), (384, 158))
    im = shade(im, [(318, 288, 250 + 10 * b)], (.2, .24, .36), (1.25, .92, .62)); c = Canvas(640, 360)
    for x, rad in ((302, 5), (312, 4), (326, 5), (336, 4)): c.ball((x, 298), rad, rad * .7, auto('#5a4a48'))
    c.limb((304, 297), (334, 292), 2, 2, auto('#6a4630')); c.limb((306, 292), (332, 298), 2, 2, auto('#5a3a2a')); fire(c, 319, 296, f, 1.25); r = np.random.default_rng(2)
    for i in range(26): t = (r.random() + f / 4) % 1; c.dot(319 + r.normal() * 26 * (.3 + t) + math.sin(t * 9 + i) * 5, 280 - t * 210, rgb('#ffd27a') if t < .5 else rgb('#d1481f'))
    c.finish(rim=0, under=0, fold=0); im.alpha_composite(c.image()); return im


def waiting(f):
    im = Image.new('RGBA', (640, 360))
    for n, x in (('spire_sky', 200), ('spire_far', 640)): im.alpha_composite(scene(n, x))
    a = np.asarray(im).astype(float).copy(); yy, xx = np.mgrid[0:360, 0:640]; d = np.hypot(xx - 420, yy - 118); a[d < 66, :3] = [232, 214, 196]; m = (d >= 66) & (d < 150); g = np.floor(np.clip(1 - (d[m] - 66) / 84, 0, 1) * 6) / 6; a[m, :3] += (np.array([190, 150, 160]) - a[m, :3] * .4) * g[:, None] * .45; im = Image.fromarray(np.clip(a, 0, 255).astype('u1'), 'RGBA')
    b = math.sin(f * math.pi / 2); st = {**clips.STANCE['idle'], 'legR': (-14, 0, -4), 'legL': (12, 0, 4), 'armR': (-12, 0, -16), 'armL': (-20, 0, 16), 'head': (18, 0, 0), 'torso': (14 + b, 0, 0)}
    draw, size, *_ = CAST['warden_fire']; big = {**size, 'px': 118}; c = Canvas(460, 360); c.thin = c.wide = c.reach = 1; draw(c, Body(big, st, 230, 372), dict(ph=1 + f * .3, cloth=10, hair=0, front=0)); c.finish(); G = c.G.copy(); v = np.asarray(c.image()).astype(float).copy(); body = v[..., 3] > 0; v[..., :3] = v[..., :3] * .1 + np.array([30, 22, 48]); fog = np.clip((np.arange(360) - 150) / 230, 0, 1)[:, None, None]; v[..., :3] = v[..., :3] * (1 - fog * .75) + np.array([74, 54, 92]) * fog * .75; v[G, :3] = np.array([255, 196 + 20 * b, 110]); im.alpha_composite(Image.fromarray(np.clip(v, 0, 255).astype('u1'), 'RGBA').transpose(Image.FLIP_LEFT_RIGHT), (190, 2))
    mid = np.asarray(scene('spire_near', 90)).astype(float).copy(); mid[..., :3] *= .5; im.alpha_composite(Image.fromarray(mid.astype('u1'), 'RGBA')); g = np.asarray(scene('spire_ground', 300)).astype(float).copy(); g[..., :3] *= .62; g = Image.fromarray(g.astype('u1'), 'RGBA')
    im.paste(Image.new('RGBA', (640, 60), (10, 7, 18, 255)), (0, 318)); im.alpha_composite(g.crop((0, 0, 640, 70)), (0, 292))
    for i in range(20): im.alpha_composite(g.crop((i * 16, 0, i * 16 + 16, 150)), (i * 16, 250 - 26 + max(0, i - 9) ** 2 // 2 + (8 if i > 12 else 0)))
    im.alpha_composite(person('maren', {**clips.STANCE['idle'], 'head': (-14, 0, 0)}, dict(ph=f * 1.57, cloth=48 + 8 * b, hair=44 + 8 * b, front=6)), (60, 108)); return im


if __name__ == '__main__':
    for n, fn in enumerate((friends, waiting)):
        S = Image.new('RGB', (1280, 720)); [S.paste(fn(f).convert('RGB'), ((f % 2) * 640, (f // 2) * 360)) for f in range(4)]; S.quantize(256, kmeans=4, dither=0).save(f'{O}/load_{n}.png', optimize=True); print(n, os.path.getsize(f'{O}/load_{n}.png') // 1024, 'KB')
