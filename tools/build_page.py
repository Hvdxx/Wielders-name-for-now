"""
Turns the browser build into a page that can be hosted where one file may not pass 32 MB: the
engine is squeezed and unpacked by the page itself, and the game comes in two halves that the page puts together. Usage: python tools/build_page.py (after the Web export)
"""
import base64, gzip, os, re, shutil
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build'); W, P = R + '/web', R + '/page'; os.makedirs(P, exist_ok=True)
for f in ('index.js', 'index.pck', 'index.audio.worklet.js', 'index.audio.position.worklet.js'): shutil.copy(f'{W}/{f}', f'{P}/{f}')
PART = 26 << 20; game = open(f'{W}/index.pck', 'rb').read(); parts = [game[i:i + PART] for i in range(0, len(game), PART)]; NAMES = ['index.pck'] + [f'part{i}.pck' for i in range(2, len(parts) + 1)]; [open(f'{P}/{n}', 'wb').write(b) for n, b in zip(NAMES, parts)]
for n in (0, 1): shutil.copy(f'{R}/../assets/scenery/load_{n}.png', f'{P}/load_{n}.png')
ICONS = base64.b64encode(open(f'{R}/../assets/scenery/signs.png', 'rb').read()).decode(); raw = open(W + '/index.wasm', 'rb').read(); open(P + '/engine.bin', 'wb').write(gzip.compress(raw, 9, mtime=0)); page = open(W + '/index.html').read(); cfg = re.search(r'const GODOT_CONFIG = (.*?);\n', page).group(1)
open(P + '/index.html', 'w').write(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>Wielders</title>
<meta name="claude:search" content="A side-view pixel art action roguelite. Choose a hero of fire, water, grass or wind, roam a dark open world in both directions, level up, grow a skill tree, earn the other three heroes, combine elements into reactions, let your element all the way out and face a boss. Plays with keys, a controller or touch.">
<style>
html,body{{margin:0;height:100%;background:#0b1013;overflow:hidden;touch-action:none;-webkit-user-select:none;user-select:none}}
canvas{{display:block;position:absolute;inset:0;outline:0}}
#load{{position:absolute;inset:0;background:#0b1013}}#load canvas{{image-rendering:pixelated;margin:auto;width:min(100vw,177.78vh);height:min(100vh,56.25vw)}}
#load p{{position:absolute;left:0;right:0;bottom:12px;margin:0;color:#f0e6d2;font:15px/1.4 ui-monospace,Menlo,Consolas,monospace;text-align:center;padding:0 24px}}
</style></head><body><canvas id="canvas" tabindex="0"></canvas><div id="load" role="status" aria-label="Loading Wielders"><canvas id="art" width="640" height="360"></canvas><p></p></div>
<script src="index.js"></script><script>
{{
const load = document.getElementById('load'), say = load.querySelector('p'), real = window.fetch.bind(window), SIZE = {len(raw)};
// the picture: a different one from last time, every time
let last = null, at = 0; try {{ last = localStorage.getItem('wielders.loading'); at = +localStorage.getItem('wielders.loadingAt'); }} catch (e) {{}}
const pick = last === '0' ? 1 : last === '1' ? 0 : Math.floor(Math.random() * 2); try {{ localStorage.setItem('wielders.loading', pick); localStorage.setItem('wielders.loadingAt', Date.now()); }} catch (e) {{}}
const g = document.getElementById('art').getContext('2d'), art = new Image(), SIGNS = new Image(), COL = [0, 1, 2, 6], AT = [.16, .42, .68, .94]; SIGNS.src = 'data:image/png;base64,{ICONS}'; let goal = 0, k = 0, on = true, t0 = performance.now(); art.src = 'load_' + pick + '.png'; g.imageSmoothingEnabled = false;
// the bar is a root that grows across the dark and wakes the four signs as it reaches them
const draw = (t) => {{ if (!on) return; k += (goal - k) * .06; const f = Math.floor((t - t0) / 143) % 4; if (art.complete && art.naturalWidth) g.drawImage(art, f % 2 * 640, (f >> 1) * 360, 640, 360, 0, 0, 640, 360);
for (let x = 0; x < 260 * k; x++) {{ const y = 334 + Math.round(Math.sin(x * .09) * 3 + Math.sin(x * .031) * 2); g.fillStyle = '#5e4532'; g.fillRect(190 + x, y, 1, 3); g.fillStyle = '#a88a5e'; g.fillRect(190 + x, y, 1, 1); if (x % 23 === 11) {{ g.fillStyle = '#7f8a44'; g.fillRect(190 + x, y - 4, 2, 4); }} }}
if (SIGNS.complete && SIGNS.naturalWidth) AT.forEach((a, i) => g.drawImage(SIGNS, COL[i] * 28, k >= a ? 28 : 112, 17, 17, Math.round(190 + a * 260) - 9, 309, 17, 17)); requestAnimationFrame(draw); }}; requestAnimationFrame(draw);
// the engine arrives squeezed: hand it over unpacked when it is asked for
window.fetch = (u, o) => String(u.url || u).includes('index.wasm') ? real('engine.bin').then((r) => {{ if (!r.ok) throw new Error('engine ' + r.status); return new Response(r.body.pipeThrough(new DecompressionStream('gzip')), {{ headers: {{ 'Content-Type': 'application/wasm' }} }}); }}) : String(u.url || u).includes('index.pck') ? halves() : real(u, o);
// the game in as many pieces as it was cut into, all asked for at once and handed over in order, as if it were one
const halves = async () => {{ const all = {NAMES!r}.map((n) => real(n)); const step = new TransformStream(); (async () => {{ const w = step.writable; try {{ for (const q of all) {{ const r = await q; if (!r.ok) throw new Error('game ' + r.status); await r.body.pipeTo(w, {{ preventClose: true }}); }} await w.close(); }} catch (e) {{ w.abort(e); }} }})(); return new Response(step.readable, {{ headers: {{ 'Content-Type': 'application/octet-stream', 'Content-Length': '{len(game)}' }} }}); }};
const cfg = {cfg}; cfg.canvas = document.getElementById('canvas'); cfg.serviceWorker = undefined;
new Engine(cfg).startGame({{ onProgress: (now, all) => {{ goal = Math.min(.97, now / (all || SIZE)); }} }}).then(() => {{ goal = 1; setTimeout(() => {{ on = false; load.remove(); cfg.canvas.focus(); }}, 350); }}, (e) => {{ say.textContent = 'The game could not start here: ' + (e && e.message || e); }});
}}
</script></body></html>""")
print({f: os.path.getsize(f'{P}/{f}') // 1024 for f in sorted(os.listdir(P))}, 'KB')
