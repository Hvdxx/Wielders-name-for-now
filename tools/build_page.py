"""
Turns the browser build into a page that can be hosted where one file may not pass 32 MB: the
engine is squeezed and unpacked by the page itself, and the game comes in two halves that the page puts together. Usage: python tools/build_page.py (after the Web export)
With `test` after it: the test build, from build/web-test into build/page-test. It is another page, and never goes where the game itself is.
"""
import base64, gzip, os, re, shutil, sys
TEST = "test" in sys.argv[1:]
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build'); W, P = R + ('/web-test' if TEST else '/web'), R + ('/page-test' if TEST else '/page'); os.makedirs(P, exist_ok=True)
for f in ('index.js', 'index.audio.worklet.js', 'index.audio.position.worklet.js'): shutil.copy(f'{W}/{f}', f'{P}/{f}')
PART = 26 << 20
def cut(name): # nothing may be larger than 32 MB
    game = open(f'{W}/{name}.pck', 'rb').read(); parts = [game[i:i + PART] for i in range(0, len(game), PART)]; names = [f'{name}.pck'] + [f'{name}{i}.pck' for i in range(2, len(parts) + 1)]; [open(f'{P}/{n}', 'wb').write(b) for n, b in zip(names, parts)]; return names, len(game)
for f in os.listdir(P): # what an earlier build left here
    if f.endswith(('.pck', '.import')) or f.startswith('load'): os.remove(f'{P}/{f}')
(MAIN, BIG), (REST, _) = cut('index'), cut('rest'); shutil.copy(f'{R}/../assets/scenery/load.png', f'{P}/load.png'); from PIL import Image; import io
logo = io.BytesIO(); Image.open(f'{R}/../assets/type/title.png').convert('RGBA').crop((0, 0, 400, 116)).quantize(128, method=2, dither=0).save(logo, 'PNG', optimize=True); LOGO = base64.b64encode(logo.getvalue()).decode()
raw = open(W + '/index.wasm', 'rb').read(); open(P + '/engine.bin', 'wb').write(gzip.compress(raw, 9, mtime=0)); page = open(W + '/index.html').read(); cfg = re.search(r'const GODOT_CONFIG = (.*?);\n', page).group(1)
open(P + '/index.html', 'w').write(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>{'Wielders Test Build' if TEST else 'Wielders'}</title>
<meta name="claude:search" content="{"The developer test build of Wielders, with cheats, a jump to any room, and new lighting being tried out. Press the DEV button. " if TEST else ""}A side-view pixel art action roguelite. Choose fire, water, earth, air, electricity or dark, fight through a dark world room by room, level up, grow a skill tree, earn the other three heroes, combine elements into reactions, let your element all the way out and face a boss. Plays with keys, a controller or touch.">
<style>
html,body{{margin:0;height:100%;background:#0b1013;overflow:hidden;touch-action:none;-webkit-user-select:none;user-select:none}}
canvas{{display:block;position:absolute;inset:0;outline:0}}
#load{{position:absolute;inset:0;background:#0b1013}}#load canvas{{image-rendering:pixelated;margin:auto;width:min(100vw,177.78vh);height:min(100vh,56.25vw)}}
#load p{{position:absolute;left:0;right:0;bottom:12px;margin:0;color:#f0e6d2;font:15px/1.4 ui-monospace,Menlo,Consolas,monospace;text-align:center;padding:0 24px}}
</style></head><body><canvas id="canvas" tabindex="0"></canvas><div id="load" role="status" aria-label="Loading Wielders"><canvas id="art" width="640" height="360"></canvas><p></p></div>
<script src="index.js"></script><script>
{{
const load = document.getElementById('load'), say = load.querySelector('p'), real = window.fetch.bind(window), SIZE = {len(raw)};
// six of them set out in the dark; each comes alight as the road reaches them
const g = document.getElementById('art').getContext('2d'), run = new Image(), logo = new Image(); g.imageSmoothingEnabled = false; run.src = 'load.png'; logo.src = 'data:image/png;base64,{LOGO}';
const HUE = ['#e8742c', '#3590ae', '#8f9a44', '#94ccc0', '#f0b41c', '#8a5ad8']; let goal = 0, k = 0, on = true, t0 = performance.now(), was = t0;
const dark = document.createElement('canvas'); dark.width = 992; dark.height = 624; let shade = false;
const draw = (t) => {{ if (!on) return; const dt = Math.min(.05, (t - was) / 1000); was = t; k += (goal - k) * Math.min(1, dt * 4); const s = (t - t0) / 1000;
g.fillStyle = '#0a0911'; g.fillRect(0, 0, 640, 360); for (let i = 0; i < 9; i++) {{ g.fillStyle = `rgba(52,44,78,${{.05 + i * .012}})`; g.fillRect(0, 200 + i * 9, 640, 90 - i * 9); }}
for (let l = 0; l < 2; l++) for (let i = 0; i < 9; i++) {{ const x = ((i * 97 - s * (18 + l * 34)) % 860 + 860) % 860 - 110, w = 16 + (i * 37 % 19) + l * 8; g.fillStyle = l ? '#0f0d18' : '#15131f'; g.fillRect(Math.round(x), 0, w, 282); g.fillRect(Math.round(x) - 6, 262, w + 12, 20); }}
if (logo.complete) g.drawImage(logo, 0, 0, 400, 116, 120, 38, 400, 116);
g.fillStyle = '#05040a'; g.fillRect(0, 281, 640, 79); g.fillStyle = '#2c2838'; g.fillRect(0, 281, 640, 1);
if (run.complete && run.naturalWidth) {{ if (!shade) {{ const d = dark.getContext('2d'); d.drawImage(run, 0, 0); d.globalCompositeOperation = 'source-in'; d.fillStyle = '#231f33'; d.fillRect(0, 0, 992, 624); shade = true; }}
for (let i = 0; i < 6; i++) {{ const lit = k > (i + .5) / 6.4, x = 78 + i * 97; if (lit) {{ const r = g.createRadialGradient(x, 250, 4, x, 250, 58); r.addColorStop(0, HUE[i] + '55'); r.addColorStop(1, HUE[i] + '00'); g.fillStyle = r; g.fillRect(x - 60, 190, 120, 92); }} g.drawImage(lit ? run : dark, (Math.floor(s * 13 + i * 3) % 8) * 124, i * 104, 124, 104, x - 66, 283 - 100, 124, 104); }} }}
g.fillStyle = '#1c1926'; g.fillRect(120, 316, 400, 4); const G = g.createLinearGradient(120, 0, 520, 0); HUE.forEach((c, i) => G.addColorStop(i / 5, c)); g.fillStyle = G; g.fillRect(120, 316, 400 * k, 4); g.fillStyle = '#fff'; g.fillRect(118 + 400 * k, 314, 2, 8);
requestAnimationFrame(draw); }}; requestAnimationFrame(draw);
// the engine arrives squeezed: hand it over unpacked when it is asked for
window.fetch = (u, o) => String(u.url || u).includes('index.wasm') ? real('engine.bin').then((r) => {{ if (!r.ok) throw new Error('engine ' + r.status); return new Response(r.body.pipeThrough(new DecompressionStream('gzip')), {{ headers: {{ 'Content-Type': 'application/wasm' }} }}); }}) : String(u.url || u).includes('index.pck') ? halves() : real(u, o);
// the game in as many pieces as it was cut into, all asked for at once and handed over in order, as if it were one
const halves = async () => {{ const all = {MAIN!r}.map((n) => real(n)); const step = new TransformStream(); (async () => {{ const w = step.writable; try {{ for (const q of all) {{ const r = await q; if (!r.ok) throw new Error('game ' + r.status); await r.body.pipeTo(w, {{ preventClose: true }}); }} await w.close(); }} catch (e) {{ w.abort(e); }} }})(); return new Response(step.readable, {{ headers: {{ 'Content-Type': 'application/octet-stream', 'Content-Length': '{BIG}' }} }}); }};
// and what is only wanted later comes while you are choosing (scripts/rest.gd looks for it)
const rest = async (again = 2) => {{ try {{ const all = await Promise.all({REST!r}.map(async (n) => {{ const r = await real(n); if (!r.ok) throw new Error(n); return new Uint8Array(await r.arrayBuffer()); }})); const one = new Uint8Array(all.reduce((a, b) => a + b.length, 0)); let at = 0; for (const b of all) {{ one.set(b, at); at += b.length; }} engine.copyToFS('/rest.pck', one.buffer); window.wieldersRest = 1; }} catch (e) {{ if (again) setTimeout(() => rest(again - 1), 4000); }} }};
const cfg = {cfg}; cfg.canvas = document.getElementById('canvas'); cfg.serviceWorker = undefined;
const engine = new Engine(cfg); engine.startGame({{ onProgress: (now, all) => {{ goal = Math.min(.97, now / (all || SIZE)); }} }}).then(() => {{ goal = 1; setTimeout(() => {{ on = false; load.remove(); cfg.canvas.focus(); }}, 250); rest(); }}, (e) => {{ say.textContent = 'The game could not start here: ' + (e && e.message || e); }});
}}
</script></body></html>""")
print({f: os.path.getsize(f'{P}/{f}') // 1024 for f in sorted(os.listdir(P))}, 'KB')
