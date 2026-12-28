class_name Lens
extends CanvasLayer
## Bends the finished picture, the way film effects do: shockwaves, hot air, moving water, and
## colours that split for an instant on the biggest hits. It shifts whole pixels, so the picture
## stays crisp, and it costs nothing while nothing is happening.
##   lens.wave(p, 120, 5)            a ring that pushes outward (a negative push pulls in)
##   lens.warp(p, size, 2, "heat")   this frame only: call it every frame for as long as it lasts
const WAVES := 4
const WARPS := 6
const CODE := "shader_type canvas_item; render_mode unshaded;
uniform sampler2D screen : hint_screen_texture, filter_nearest, repeat_disable;
uniform vec4 waves[4]; uniform vec4 warps[6]; uniform vec2 kinds[6]; uniform float split = 0.0; uniform float now = 0.0;
const vec2 SIZE = vec2(640.0, 360.0);
void fragment() {
	vec2 g = SCREEN_UV * SIZE; vec2 d = vec2(0.0); float s = split;
	for (int i = 0; i < 4; i++) {
		if (waves[i].w == 0.0) continue;
		vec2 v = g - waves[i].xy; float L = max(length(v), 0.01); float k = 1.0 - abs(L - waves[i].z) / 16.0;
		if (k > 0.0) { d -= v / L * waves[i].w * k; s += abs(waves[i].w) * k * 0.16; }
	}
	for (int i = 0; i < 6; i++) {
		if (kinds[i].x == 0.0) continue;
		vec2 q = (g - warps[i].xy) / warps[i].zw; float f = clamp((1.0 - dot(q, q)) * 1.6, 0.0, 1.0) * kinds[i].x;
		if (f <= 0.0) continue;
		if (kinds[i].y < 0.5) d.x += f * (sin(g.y * 0.33 + now * 10.0) + 0.5 * sin(g.y * 0.71 + now * 17.0));
		else { d.y += f * sin(g.x * 0.21 - now * 7.0); d.x += f * 0.6 * sin(g.y * 0.3 + now * 5.0); }
	}
	vec2 u = (g + round(d)) / SIZE; vec2 o = vec2(round(s), 0.0) / SIZE;
	COLOR = vec4(texture(screen, u + o).r, texture(screen, u).g, texture(screen, u - o).b, 1.0);
}"
var game: Game
var pane := ColorRect.new()
var rings := []        ## {p, r, push, t, len}
var warps := []        ## [p, size, strength, kind], for this frame
var split := 0.0

func _ready() -> void:
	layer = 1; pane.set_anchors_preset(Control.PRESET_FULL_RECT); pane.mouse_filter = Control.MOUSE_FILTER_IGNORE; var sh := Shader.new(); sh.code = CODE; pane.material = ShaderMaterial.new(); pane.material.shader = sh; pane.visible = false; add_child(pane)

static func usable(on: bool, lag: float) -> bool: return on and lag < 2.0
func on() -> bool: return Lens.usable(Save.options.lens, game.lag)
func wave(p: Vector2, r: float, push: float, secs := 0.5) -> void:
	if not on(): return
	rings.append({"p": p, "r": r, "push": push, "t": 0.0, "len": secs}); if rings.size() > WAVES: rings.pop_front()
func warp(p: Vector2, size: Vector2, strength: float, kind: String) -> void: if on() and warps.size() < WARPS: warps.append([p, size, strength, 0.0 if kind == "heat" else 1.0])
func shock(a: float) -> void: if on(): split = maxf(split, a * (1.0 - 0.8 * game.tense)) # colours pull apart

func tick(dt: float) -> void:
	split = move_toward(split, 0, dt * 14)
	for r in rings: r.t += dt / r.len
	rings = rings.filter(func(r): return r.t < 1)
	var off := game.stage.position; var W := []; var P := []; var K := []
	for i in WAVES:
		if i >= rings.size(): W.append(Vector4.ZERO); continue
		var r: Dictionary = rings[i]; var k: float = 1 - pow(1 - r.t, 2.2); var p: Vector2 = r.p + off; W.append(Vector4(p.x, p.y, r.r * (k if r.push > 0 else 1 - k), r.push * (1 - r.t)))
	for i in WARPS:
		if i >= warps.size(): P.append(Vector4(0, 0, 1, 1)); K.append(Vector2.ZERO); continue
		var q: Array = warps[i]; P.append(Vector4(q[0].x + off.x, q[0].y + off.y, q[1].x, q[1].y)); K.append(Vector2(q[2], q[3]))
	pane.visible = rings.size() > 0 or warps.size() > 0 or split > 0.3
	if pane.visible: var m: ShaderMaterial = pane.material; m.set_shader_parameter("waves", W); m.set_shader_parameter("warps", P); m.set_shader_parameter("kinds", K); m.set_shader_parameter("split", split); m.set_shader_parameter("now", game.clock)
	warps.clear()
