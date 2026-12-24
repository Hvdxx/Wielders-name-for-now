"""
Turns the browser build into a page that can be hosted where one file may not pass 32 MB: the
engine is squeezed and unpacked by the page itself. Usage: python tools/build_page.py (after the Web export)
"""
import gzip, os, re, shutil
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build'); W, P = R + '/web', R + '/page'; os.makedirs(P, exist_ok=True)
for f in ('index.js', 'index.pck', 'index.audio.worklet.js', 'index.audio.position.worklet.js'): shutil.copy(f'{W}/{f}', f'{P}/{f}')
raw = open(W + '/index.wasm', 'rb').read(); open(P + '/engine.bin', 'wb').write(gzip.compress(raw, 9, mtime=0)); page = open(W + '/index.html').read(); cfg = re.search(r'const GODOT_CONFIG = (.*?);\n', page).group(1)
open(P + '/index.html', 'w').write(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>Wielders</title>
<meta name="claude:search" content="A side-view pixel art action roguelite. Swap between three heroes of fire, water and grass, combine their elements into reactions, turn into a giant elemental form, and fight through four dark lands to a boss. Plays with keys, a controller or touch.">
<style>
html,body{{margin:0;height:100%;background:#0b1013;overflow:hidden;touch-action:none;-webkit-user-select:none;user-select:none}}
canvas{{display:block;position:absolute;inset:0;outline:0}}
#load{{position:absolute;inset:0;display:grid;place-content:center;justify-items:center;gap:18px;background:#0b1013;color:#f0e6d2;font:16px/1.5 ui-monospace,Menlo,Consolas,monospace;text-align:center;padding:0 24px}}
#load b{{font-size:34px;letter-spacing:2px}}#bar{{width:min(320px,70vw);height:10px;background:#2a2230;border:2px solid #05070a}}#bar i{{display:block;height:100%;width:0;background:#d1481f;box-shadow:inset 0 3px #f59a36}}
</style></head><body><canvas id="canvas" tabindex="0"></canvas><div id="load" role="status"><b>WIELDERS</b><div id="bar"><i></i></div><span>Waking the elements</span></div>
<script src="index.js"></script><script>
{{
const load = document.getElementById('load'), fill = load.querySelector('i'), say = load.querySelector('span'), real = window.fetch.bind(window), SIZE = {len(raw)};
// the engine arrives squeezed: hand it over unpacked when it is asked for
window.fetch = (u, o) => String(u.url || u).includes('index.wasm') ? real('engine.bin').then((r) => {{ if (!r.ok) throw new Error('engine ' + r.status); return new Response(r.body.pipeThrough(new DecompressionStream('gzip')), {{ headers: {{ 'Content-Type': 'application/wasm' }} }}); }}) : real(u, o);
const cfg = {cfg}; cfg.canvas = document.getElementById('canvas'); cfg.serviceWorker = undefined;
new Engine(cfg).startGame({{ onProgress: (now, all) => {{ fill.style.width = Math.min(100, now / (all || SIZE) * 100) + '%'; }} }}).then(() => {{ load.remove(); cfg.canvas.focus(); }}, (e) => {{ say.textContent = 'The game could not start here: ' + (e && e.message || e); }});
}}
</script></body></html>""")
print({f: os.path.getsize(f'{P}/{f}') // 1024 for f in sorted(os.listdir(P))}, 'KB')
