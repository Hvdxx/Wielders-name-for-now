"""Makes every sound and both music loops from scratch (numpy only). Usage: python tools/build_audio.py"""
import numpy as np, os, wave
R = 22050; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'audio'); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)
T = lambda d: np.arange(int(R * d)) / R
def save(n, x, vol=.85):
    x = np.asarray(x, float); x = x / (np.abs(x).max() + 1e-9) * vol
    if not n.startswith(('music', 'rush')): x[-200:] *= np.linspace(1, 0, 200)
    with wave.open(f'{OUT}/{n}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.tanh(x * 1.1) * 30000).astype('<i2').tobytes())
def env(d, a=.004, k=8): t = T(d); return np.minimum(1, t / a) * np.exp(-k * t)
def noise(d): return rng.uniform(-1, 1, int(R * d))
def band(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R); f *= 1 / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4); return np.fft.irfft(f, len(x))
def sweep(d, a, b, k=1.0): t = T(d); f = a + (b - a) * (t / d) ** k; return np.sin(2 * np.pi * np.cumsum(f) / R)
def mix(*xs):
    n = max(len(x) for x in xs); o = np.zeros(n)
    for x in xs: o[:len(x)] += x
    return o
def at(x, s): return np.concatenate([np.zeros(int(R * s)), x])
def verb(x, d=.5, w=.3): ir = noise(d) * np.exp(-6 * T(d) / d); y = np.convolve(x, ir)[:len(x) + len(ir) // 2]; y /= np.abs(y).max() + 1e-9; return mix(x, y * w * np.abs(x).max())
bell = lambda f, d, k=6: sum(np.sin(2 * np.pi * f * r * T(d)) * a for r, a in ((1, 1), (2.76, .5), (5.4, .25))) * env(d, .002, k)

save('punch', mix(sweep(.16, 190, 55) * env(.16, .002, 18), band(noise(.07), 700, 3500) * env(.07, .001, 45) * .7))
save('whoosh', band(noise(.24), 500, 2600) * np.sin(np.pi * T(.24) / .24) ** 2, .5)
save('fire', mix(band(noise(.55), 120, 1500) * env(.55, .03, 6) * 1.2, band(noise(.55) * (rng.random(int(R * .55)) > .985), 900, 6000) * env(.55, .01, 5) * 5))
save('splash', mix(band(noise(.45), 500, 4200) * env(.45, .01, 9), *[at(sweep(.09, 380 + 260 * i, 900 + 240 * i) * env(.09, .004, 26) * .5, .05 * i) for i in range(4)]))
save('leaf', mix(*[at(band(noise(.06), 2200, 8000) * env(.06, .003, 40) * (1 - i * .12), .035 * i) for i in range(5)], sweep(.12, 520, 300) * env(.12, .002, 28) * .5), .6)
save('roots', mix(band(noise(.6), 60, 420) * env(.6, .02, 5) * 2, *[at(band(noise(.05), 500, 2600) * env(.05, .001, 50), s) for s in (.03, .1, .16, .27, .34)]))
save('steam', verb(mix(band(noise(.8), 1600, 9000) * env(.8, .015, 4.4), sweep(.3, 120, 45) * env(.3, .002, 9)), .5, .2))
save('wildfire', verb(mix(band(noise(.9), 90, 1300) * env(.9, .05, 3.6) * 1.4, sweep(.5, 90, 260) * env(.5, .05, 5) * .6, band(noise(.9) * (rng.random(int(R * .9)) > .98), 900, 6000) * env(.9, .01, 3) * 4), .4, .2))
save('bloom', verb(mix(*[at(bell(f, .7, 5) * .5, .06 * i) for i, f in enumerate((392, 494, 587, 784))], band(noise(.4), 100, 700) * env(.4, .02, 7)), .6, .3))
save('freeze', verb(mix(*[at(bell(f, .5, 9) * .5, .025 * i) for i, f in enumerate((2093, 1760, 2637, 1568, 2349))], band(noise(.4), 3000, 9000) * env(.4, .08, 9) * .6), .5, .35))
save('shatter', verb(mix(*[at(bell(rng.uniform(1500, 4200), .3, 16) * .5, rng.uniform(0, .16)) for _ in range(12)], band(noise(.2), 1500, 9000) * env(.2, .001, 18), sweep(.2, 160, 50) * env(.2, .002, 15)), .4, .25))
save('thunder', verb(mix(band(noise(.12), 1500, 9000) * env(.12, .0005, 26) * 1.3, band(noise(1.2), 30, 260) * env(1.2, .01, 3.2) * 2.6), .7, .3))
save('crystal', verb(mix(bell(880, .5, 8), bell(1318, .5, 9) * .6, band(noise(.1), 300, 2400) * env(.1, .001, 28)), .4, .25))
save('hurt', mix(sweep(.22, 330, 120) * env(.22, .003, 12), band(noise(.12), 300, 1800) * env(.12, .002, 25) * .8))
save('foehit', mix(sweep(.1, 260, 90) * env(.1, .001, 26), band(noise(.06), 900, 5000) * env(.06, .001, 50) * .8), .7)
save('foedie', mix(sweep(.35, 420, 60) * env(.35, .003, 8), band(noise(.3), 300, 2400) * env(.3, .005, 10) * .7))
save('dash', band(noise(.22), 300, 1800) * np.sin(np.pi * np.sqrt(T(.22) / .22)) ** 2, .5)
def loop(x, n=.25): k = int(R * n); y = x[:-k].copy(); r = np.linspace(0, 1, k); y[:k] = y[:k] * np.sqrt(r) + x[-k:] * np.sqrt(1 - r); return y  # its end runs into its beginning
w = lambda d, f, a: 1 + a * np.sin(2 * np.pi * f * T(d))
save('rush_fire', loop(mix(band(noise(2.25), 90, 900) * w(2.25, 11, .35), band(noise(2.25) * (rng.random(int(R * 2.25)) > .99), 900, 6000) * 4)), .7)
save('rush_water', loop(mix(band(noise(2.25), 350, 2600) * w(2.25, 3, .4), band(noise(2.25), 60, 260) * .8)), .6)
save('rush_grass', loop(mix(band(noise(2.25), 50, 300) * w(2.25, 9, .5) * 1.6, *[at(band(noise(.05), 500, 3000) * env(.05, .001, 50) * .8, s) for s in rng.uniform(0, 2.1, 22)])), .7)
save('swap', mix(bell(660, .25, 14), at(bell(990, .3, 12), .06), band(noise(.18), 700, 4000) * env(.18, .02, 14) * .5), .6)
save('ready', verb(mix(*[at(bell(f, .6, 6), .08 * i) for i, f in enumerate((523, 659, 784, 1046))]), .5, .3), .6)
save('transform', verb(mix(sweep(1.3, 55, 420, 2.2) * np.minimum(1, T(1.3) / 1.0) * .8, band(noise(1.3), 200, 3000) * (T(1.3) / 1.3) ** 2, at(mix(sweep(.7, 130, 30) * env(.7, .002, 4.5) * 2, band(noise(.6), 60, 3000) * env(.6, .001, 6) * 1.4), 1.25)), .8, .3))
t = T(1.1); save('roar', verb(band(np.sign(np.sin(2 * np.pi * np.cumsum(95 - 40 * t + 9 * np.sin(2 * np.pi * 27 * t)) / R)) + noise(1.1) * .6, 60, 1100) * np.minimum(1, t / .08) * np.exp(-2.4 * np.maximum(0, t - .5)), .7, .3))
save('slam', verb(mix(sweep(.6, 110, 28) * env(.6, .002, 6) * 1.6, band(noise(.5), 40, 900) * env(.5, .002, 8)), .5, .2))
save('warn', bell(740, .16, 20), .4)
save('gate', mix(band(noise(.9), 50, 500) * env(.9, .05, 3) * 1.6, *[at(band(noise(.05), 400, 2200) * env(.05, .001, 50), s) for s in np.linspace(.05, .6, 8)]))
save('card', mix(bell(587, .3, 11), at(bell(880, .35, 9), .07)), .5); save('pick', verb(mix(bell(784, .5, 7), at(bell(1174, .6, 6), .08), at(bell(1568, .6, 6), .16)), .5, .3), .6)
save('select', bell(620, .1, 30), .35)
save('win', verb(mix(*[at(mix(bell(f, 1.0, 4), bell(f / 2, 1.0, 4)), .16 * i) for i, f in enumerate((392, 523, 659, 784, 1046))]), .9, .35), .7)
save('lose', verb(mix(*[at(bell(f, 1.0, 4), .24 * i) for i, f in enumerate((440, 349, 294, 220))]), .9, .35), .6)

# ---- music: a small band of kalimba, bass, hand drums and pad, in D dorian
N = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(f, d, k=5): t = T(d); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-18 * t) + .2 * np.sin(2 * np.pi * f * 2 * t)) * env(d, .003, k)
def low(f, d): t = T(d); return np.tanh(1.6 * np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t)) * env(d, .008, 3.2)
def pad(f, d): t = T(d); return sum(np.sin(2 * np.pi * f * q * t + p) for q, p in ((1, 0), (1.004, 1), (2.002, 2))) * np.sin(np.pi * t / d) ** .6 / 3
drum = lambda a, b, d, k: sweep(d, a, b, .4) * env(d, .001, k)
def song(name, bpm, chords, lead, hits, boss):
    beat = 60 / bpm; L = int(R * beat * 4 * len(chords)); o = np.zeros(L + R * 4)
    def put(x, s, v): i = int(R * s); o[i:i + len(x)] += x * v
    r = np.random.default_rng(3)
    for b, ch in enumerate(chords):
        s0 = b * 4 * beat
        for n in ch: put(pad(N(n), beat * 4.3), s0, .085 if not boss else .07)
        for q in ((0, 1.5, 3) if not boss else (0, .5, 1, 1.5, 2, 2.5, 3, 3.5)): put(low(N(ch[0] - 24), beat * (1.3 if not boss else .45)), s0 + q * beat, .34)
        for e in range(8):
            n = lead[(b * 8 + e) % len(lead)]
            if n: put(pluck(N(n), .9), s0 + e * beat / 2, .24 + .07 * (e % 4 == 0)); put(pluck(N(n), .7), s0 + (e + .75) * beat / 2, .07)
        for e, h in enumerate(hits * 2 if len(hits) == 8 else hits):
            s = s0 + e * beat / 4
            if h == 'B': put(drum(130, 45, .3, 11), s, .75)
            if h == 'b': put(drum(210, 95, .18, 17), s, .42)
            if h == 's': put(band(noise(.13), 900, 6000) * env(.13, .001, 24), s, .32)
            if h in 'Bbs.': put(band(noise(.035), 5000, 10000) * env(.035, .001, 80), s, .09 + .05 * r.random())
    o[:R * 4] += o[L:L + R * 4]; save(name, o[:L], .8) # the tail wraps round, so the loop has no seam
D, F, A, C5, G = 62, 65, 69, 72, 67
song('music_field', 96, [(62, 69, 72, 77), (60, 67, 72, 76), (65, 69, 72, 79), (67, 71, 74, 79)] * 2,
     [74, 0, 77, 81, 0, 79, 77, 0, 76, 0, 79, 84, 0, 79, 76, 0, 77, 0, 81, 84, 0, 86, 84, 81, 79, 0, 83, 86, 0, 83, 79, 74, 86, 0, 84, 81, 0, 77, 79, 0, 84, 0, 79, 76, 0, 79, 72, 0, 81, 0, 77, 72, 74, 0, 77, 0, 74, 0, 71, 74, 79, 0, 0, 0], 'B..bs..b.Bb.s.bb', False)
song('music_boss', 138, [(62, 69, 74, 77), (62, 69, 74, 77), (58, 65, 70, 74), (60, 67, 72, 76), (62, 69, 74, 77), (65, 69, 72, 77), (58, 65, 70, 74), (57, 64, 69, 73)],
     [74, 74, 77, 74, 81, 0, 79, 77, 74, 74, 77, 74, 84, 82, 81, 77, 70, 74, 77, 82, 0, 81, 77, 74, 72, 76, 79, 84, 0, 82, 79, 76], 'B.bsB.bbsB.bs.bb', True)
# ---- wind, made last so that everything above keeps the noise it always had
save('rush_wind', loop(mix(band(noise(2.25), 300, 1500) * w(2.25, 2, .45), band(noise(2.25), 1600, 5200) * w(2.25, 3, .6) * .5)), .6)
save('gust', mix(band(noise(.4), 250, 1500) * np.sin(np.pi * T(.4) / .4) ** 1.4, band(noise(.4), 2200, 6500) * np.sin(np.pi * T(.4) / .4) ** 3 * .6), .7)
save('gale', verb(mix(band(noise(1.3), 90, 900) * np.sin(np.pi * T(1.3) / 1.3) ** 1.2 * 1.5, band(noise(1.3), 1200, 4200) * np.sin(np.pi * T(1.3) / 1.3) ** 2 * w(1.3, 7, .5) * .7), .5, .25), .8)
save('screech', verb(band(np.sign(np.sin(2 * np.pi * np.cumsum(1500 - 700 * T(.5) + 60 * np.sin(2 * np.pi * 42 * T(.5))) / R)) + noise(.5) * .4, 800, 4200) * env(.5, .02, 6), .5, .3), .45)
# ---- the great finds
save('hum', loop(mix(*[np.sin(2 * np.pi * f * T(2.25) + p) * w(2.25, k, .5) * a for f, p, k, a in ((392, 0, 1, .5), (588, 1, 2, .34), (784, 2, 3, .22), (1176, .5, 2, .12))])), .5)
save('crack', mix(band(noise(.22), 2200, 9000) * env(.22, .001, 26), band(noise(.12), 500, 1800) * env(.12, .001, 34) * .7, np.sin(2 * np.pi * 2350 * T(.22)) * env(.22, .001, 22) * .4), .6)
def ring_(n, s, k=5): return mix(*[np.sin(2 * np.pi * N(n) * m * T(s)) * env(s, .002, k * (1 + i * .6)) * (.6 / (i + 1)) for i, m in enumerate((1, 2.01, 3.0, 4.2))])
def late(x, s): return np.concatenate([np.zeros(int(R * s)), x])
save('treasure', verb(mix(band(noise(.5), 3000, 11000) * env(.5, .001, 9) * .5, *[late(ring_(n, 1.5, 3.2), .10 + i * .085) for i, n in enumerate((67, 72, 76, 79, 84, 88))], *[late(pad(N(n), 1.5) * .35, .62) for n in (60, 64, 67, 72)]), .7, .3), .85)
print(sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT)) // 1024, 'KB', len(os.listdir(OUT)), 'sounds')
# ---- lightning and the dark
buzz = lambda d, f: np.sign(np.sin(2 * np.pi * f * T(d) + 2 * np.sin(2 * np.pi * 31 * T(d))))
save('rush_volt', loop(mix(band(buzz(2.25, 118) * .5, 200, 3800) * w(2.25, 9, .5), band(noise(2.25) * (rng.random(int(R * 2.25)) > .988), 1500, 9000) * 5)), .5)
save('rush_dark', loop(mix(band(noise(2.25), 40, 260) * w(2.25, 2, .5) * 1.6, np.sin(2 * np.pi * 58 * T(2.25) + 1.6 * np.sin(2 * np.pi * 2 / 2.25 * T(2.25))) * .5)), .7)
save('zap', mix(band(buzz(.22, 210), 500, 7000) * env(.22, .001, 16) * .8, band(noise(.12), 2000, 11000) * env(.12, .0005, 34)), .6)
save('gloom', verb(mix(sweep(.5, 170, 46) * env(.5, .03, 6), band(noise(.6)[::-1], 80, 900) * (T(.6) / .6) ** 2 * .8), .6, .35), .75)
save('nightfall', verb(mix(sweep(1.5, 200, 28, .5) * env(1.5, .05, 2.2) * 1.2, band(noise(1.4), 40, 300) * env(1.4, .1, 2.4) * 1.8, bell(98, 1.6, 2) * .5), 1.0, .4), .9)
