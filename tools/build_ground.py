"""
Paints the ground of the whole world as one piece, so a stone is never cut where the land steps up
or down: assets/ground/<n>.png, one for each 512 pixels, and ground.json with how high each begins.
Needs tools/heights.json (tools/heights.gd). Usage: python tools/build_ground.py
"""
import json, math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from build_scenery import LANDS, fern, branch, Layer, puff
from pixels import HASH, fbm, ramp, rgb

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/../assets/ground'; D = json.load(open(HERE + '/heights.json')); WIDE = 512; PAD = 704
TOP, DEEP = 0, 560   # rows painted: the highest ground stands at 40 (the walls of the world), the lowest at 380
X0 = D['x0'] - PAD; N = len(D['heights']) * D['col'] + PAD * 2


def main():
    os.makedirs(OUT, exist_ok=True); r = np.random.default_rng(12); xs = np.arange(N); i = (xs - PAD) // D['col']; hs = np.array(D['heights']); h = np.where((i >= 0) & (i < len(hs) - 1), hs[np.clip(i, 0, len(hs) - 1)], 40).astype(int)
    names = [g[2] for g in D['regions']]; borders = [g[0] - X0 for g in D['regions'][1:]]
    # how much of each land there is at x: one runs out into the next
    jag = fbm(N, 1, 40, 1, 3, 3)[0] * 90 - 45; land = np.searchsorted(borders, xs + jag)
    H = DEEP - TOP; yy, xx = np.mgrid[0:H, 0:N]; dep = yy - h[None]; near = dep.copy().astype(float)
    # how far every pixel is from open air, sideways too: the face of a step is masonry all the way down
    for q in range(1, 34): near = np.minimum(near, np.minimum(np.where(np.roll(dep, q, 1) < 0, q, 99), np.where(np.roll(dep, -q, 1) < 0, q, 99)))
    # stones: rows of cobbles, laid in the world and not along its edge
    SX, SY = 25, 14; P = [((a + (b % 2) * .5) * SX + r.uniform(-4, 4), b * SY + r.uniform(-2.4, 2.4), r.uniform(.86, 1.18)) for b in range(-1, H // SY + 2) for a in range(-1, N // SX + 2)]; cols = N // SX + 3
    d1 = np.full((H, N), 9e9); d2 = d1.copy(); who = np.zeros((H, N), int); PA = np.array(P)
    for k, (px, py, z) in enumerate(P):
        cx = int(np.clip(px, 0, N - 1))
        if py < h[max(0, cx - 40):cx + 40].min() - 20 or py > h[max(0, cx - 40):cx + 40].max() + 60: continue
        x0, x1, y0, y1 = max(0, int(px - 34)), min(N, int(px + 35)), max(0, int(py - 22)), min(H, int(py + 23)); X, Y = xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]; d = np.hypot((X - px) / SX, (Y - py) / SY) / z; a, b_ = d1[y0:y1, x0:x1], d2[y0:y1, x0:x1]; n = d < a; b_[:] = np.where(n, a, np.minimum(b_, d)); who[y0:y1, x0:x1][n] = k; a[:] = np.where(n, d, a)
    px, py = PA[who, 0], PA[who, 1]; gap = d2 - d1 < .13
    # a whole stone is either part of the paving or it is not: judged by its middle
    cx = np.clip(PA[:, 0], 0, N - 1).astype(int); cy = np.clip(PA[:, 1], 0, H - 1).astype(int); keep = (near[cy, cx] < 31 + 7 * np.sin(PA[:, 0] / 41) + r.uniform(-3, 3, len(PA))); stone = keep[who] & (dep >= 0) & (d1 < 2)
    whose = land[cx][who]; C = np.zeros((H, N, 3)); A = dep >= 0; g = HASH[(yy // 2) % 256, (xx // 2) % 256]; n = fbm(N, H, 26, 14, 9)
    for j, name in enumerate(names):
        L = LANDS[name]; st, moss, earth = L['stone'], L['moss'], L['earth']; here = np.broadcast_to(land[None] == j, (H, N)) & A; e = np.clip(.62 - dep / 150 + (n - .5) * .5 + (g - .5) * .22, 0, .99); C[here] = earth[(e[here] * len(earth)).astype(int)]
        m = stone & (whose == j); tone = np.clip(.60 - (yy - py) / SY * .62 - (xx - px) / SX * .24 - np.clip(near, 0, 60) / 95 + (g - .5) * .2, 0, .99); C[m] = st[(tone[m] * len(st)).astype(int)]; C[m & gap] = earth[0]
    # the edge of the paving, and light along the brow and down the lit side of every step
    edge = stone & ~(np.roll(stone, -1, 0) & np.roll(stone, 1, 1) & np.roll(stone, -1, 1)) & (near > 4) & (np.array(names)[land] != 'sky')[None]; C[edge] *= .45
    left = A & (np.roll(dep, 1, 1) < 0) & (dep > 1); right = A & (np.roll(dep, -1, 1) < 0) & (dep > 1); C[left & stone] = C[left & stone] * .7 + 34; C[right & stone] *= .6
    deep = np.clip((dep - 60) / 70, 0, 1)[..., None]; base = np.array([rgb(q) for q in ({'gloam': '#0a090f', 'hollow': '#060814', 'cinder': '#0d080d', 'spire': '#08060f', 'sky': '#d8ccd4'}[k] for k in names)])[land]; C = C * (1 - deep) + base[None] * deep
    sky = np.flatnonzero(land == names.index('sky')); a0, b0 = sky[0], sky[-1] + 1; cl = LANDS['sky']['cloud_']; cloud = Layer(b0 - a0, H); cloud.c[:] = cl[2] # the islands stand on cloud, not on earth
    for y in range(290, H + 60, 44): # banks of it, each in front of the one above
        for x in np.arange(-60, b0 - a0 + 60, 118): puff(cloud, r, x + r.uniform(-44, 44), y + 60 + r.uniform(-10, 10), r.uniform(170, 260), r.uniform(56, 84), cl * (1.0 - .00035 * (y - 290)))
    q = (dep[:, a0:b0] > 5 + 5 * np.sin(np.arange(b0 - a0) / 9.)[None]) & ~stone[:, a0:b0]; C[:, a0:b0][q] = cloud.c[q]
    # old stones and roots far down
    for _ in range(420):
        x = int(r.uniform(20, N - 20)); y = h[x] + r.uniform(62, 112)
        if names[land[x]] == 'sky': continue
        rx, ry = r.uniform(5, 15), r.uniform(3, 7); Y, X = np.mgrid[int(y - ry):int(y + ry) + 1, int(x - rx):int(x + rx) + 1]; k = (X >= 0) & (X < N) & (Y < H) & (((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2 <= 1); X, Y = X[k], Y[k]; L = LANDS[names[land[x]]]; ok = near[Y, X] > 40; C[Y[ok], X[ok]] = ((L['earth'][-1] * .7 + L['stone'][1] * .4) * (.95 - (Y[ok] - y) / ry * .22)[:, None]) * .8
    big = Layer(N, H); big.c, big.a = C, A
    for _ in range(330):
        x = int(r.uniform(60, N - 60)); y = h[x] + 46 + r.uniform(0, 26)
        if names[land[x]] != 'sky' and near[int(y), x] > 38 and h[x - 50:x + 50].max() - h[x - 50:x + 50].min() < 20: branch(big, r, (x, y), r.uniform(130, 230), int(r.integers(3, 8)), 1.3, LANDS[names[land[x]]]['root'], 26, .3)
    # moss: hangs over the top, and down the face of a step where there is one
    hang = fbm(N, 1, 17, 1, 5, 3)[0]
    for x in range(N):
        moss = LANDS[names[land[x]]]['moss']; brow = max(h[max(0, x - 1)], h[min(N - 1, x + 1)]) - h[x] > 6; d = int(max(0, (hang[x] - .42) * 34)) + (4 if brow else 0); ys = np.arange(d + 1); k = .85 - ys / (d + 2) * .75 + (HASH[(ys * 2) % 256, (x * 3) % 256] - .5) * .4; big.c[h[x] - 1 + ys, x] = moss[np.clip(k * len(moss), 0, len(moss) - 1).astype(int)]; big.a[h[x] - 1 + ys, x] = True
    for x0 in np.flatnonzero(np.abs(np.diff(h)) > 6): # and grows where the foot of a step stays damp
        x = x0 if h[x0] > h[x0 + 1] else x0 + 1; [fern(big, r, x + r.uniform(-5, 5), max(h[x], h[max(0, x - 1)] if h[x0] > h[x0 + 1] else h[x]), r.uniform(5, 10), LANDS[names[land[x]]]['moss'], 5, .8) for _ in range(2)]
    for x in range(N):
        L = LANDS[names[land[x]]]
        if r.random() < L.get('tuft', 150) / 1280: fern(big, r, x, h[x], r.uniform(4, 13), L['moss'], 5, .8)
    info = {}; a0 = X0 // WIDE; size = 0
    for k in range(a0, (X0 + N) // WIDE + 1):
        x0 = max(0, k * WIDE - X0); x1 = min(N, (k + 1) * WIDE - X0)
        if x1 <= x0: continue
        y0 = max(0, h[x0:x1].min() - 26); y1 = min(H, h[x0:x1].max() + 134) if land[x0] != names.index('sky') else H; q = np.dstack([np.clip(big.c[y0:y1, x0:x1], 0, 255), big.a[y0:y1, x0:x1] * 255]).astype('u1'); im = Image.fromarray(q, 'RGBA').quantize(128, method=Image.Quantize.FASTOCTREE); f = f'{OUT}/{k - a0}.png'; im.save(f, optimize=True); size += os.path.getsize(f); info[k] = [k - a0, int(x0 + X0), int(y0), int(x1 - x0), int(y1 - y0)]
    json.dump({'chunks': info, 'heights': D['heights']}, open(OUT + '/ground.json', 'w'), separators=(',', ':')); print(len(info), 'pieces', size // 1024, 'KB')


main()
