class_name Lumen
extends Node2D
## Light that has a direction, and shadows. Only in the test build, or with the option `light` (see Dev.here): everywhere else none of this exists.
## Nothing is painted for it. The shape of a picture is worked out from its own outline as it is drawn, so whatever is added to the game is lit as well.
##   on           is it here at all
##   C            what of it is switched on, and how strong (the Light page of Dev)
## What it does: bodies and ground catch light on the side it comes from, in hard steps; the land and the ledges stop light; everybody throws a
## shadow along the ground, away from the strongest light; whatever burns or shines lights what is round it; and wet ground gives a broken picture back.

static var on := false
static var C := {"all": true, "shape": true, "cast": true, "floor": true, "wet": true, "moon": true, "glow": 1.0, "dark": 1.0}

const SPARE := 9               ## lights that go to whatever shines most just now
const CASTING := 3             ## and how many of those throw shadows
const SUNK := 15.0             ## how far under the surface the land begins to stop light
const ACTOR := 2               ## the layer of what has a shape: people and ground
const BEHIND := 4              ## and of what is too far off for any lamp
## For each land: the colour of the sky's own light, how strong, how much darker everything else is, and how wet the ground lies without rain.
const SKY := {
	"gloam": [Color("a8c4e8"), 0.62, 0.65, 0.0], "hollow": [Color("7ab4f0"), 0.58, 0.68, 0.55], "cinder": [Color("ffb080"), 0.58, 0.68, 0.0],
	"spire": [Color("c0a4f4"), 0.62, 0.67, 0.0], "sky": [Color("ffe8c0"), 0.42, 0.84, 0.0],
}
## Half of it is for finding the way a surface faces: outward near the outline, and up or down where the painting gets lighter or darker.
const FACING := "
uniform float shape = 1.0;
#define SEE(q) ((any(lessThan(q, box.xy)) || any(greaterThan(q, box.zw))) ? 0.0 : texture(TEXTURE, q).a)
#define PALE(q) dot(texture(TEXTURE, q).rgb, vec3(0.35, 0.45, 0.2))
"
static func facing(deep: float, relief: float) -> String: return "
	if (shape > 0.0) {
		vec2 s = TEXTURE_PIXEL_SIZE; vec2 u = (floor(UV / s) + 0.5) * s; vec4 box = vec4(REGION_RECT.xy, REGION_RECT.xy + REGION_RECT.zw); vec2 n = vec2(0.0);
		for (int i = 0; i < 8; i++) { float a = float(i) * 0.7854; vec2 d = vec2(cos(a), sin(a)) * s; n += d / s * ((1.0 - SEE(u + d * 2.0)) + (1.0 - SEE(u + d * %.1f)) * 0.7); }
		vec2 l = vec2(PALE(u + vec2(s.x, 0.0)) - PALE(u - vec2(s.x, 0.0)), PALE(u + vec2(0.0, s.y)) - PALE(u - vec2(0.0, s.y)));
		NORMAL = mix(vec3(0.0, 0.0, 1.0), normalize(vec3(n * 0.42 - l * %.1f, 0.8)), shape);
	}
" % [deep, relief]
## And this is how it catches the light: four steps, never a smooth slope.
const CATCH := "
void light() {
	float k = dot(NORMAL, LIGHT_DIRECTION) * 0.5 + 0.5; k = floor(k * 5.0 + 0.3) / 5.0;
	float hard = mix(1.0, LIGHT_POSITION.z > 200.0 ? max(0.0, k * 3.0 - 1.3) : 0.1 + k * k * 2.5, shape);
	float leaf = clamp((COLOR.g - COLOR.r) * 12.0 + 0.5, 0.0, 1.0) * clamp((COLOR.g - COLOR.b) * 5.0, 0.0, 1.0) * shape; // nothing here is ever bright green
	LIGHT = vec4(LIGHT_COLOR.rgb * mix(COLOR.rgb, COLOR.rgb * vec3(0.52, 0.36, 0.55), leaf) * LIGHT_ENERGY * hard, LIGHT_COLOR.a);
}
"
static var body_: Shader
static func body() -> Shader: # what PixelSprite draws people with, and a shape besides
	if body_ == null: body_ = Shader.new(); body_.code = PixelSprite.SHADER.replace("shader_type canvas_item;", "shader_type canvas_item;" + FACING).trim_suffix("}") + facing(5.0, 1.1) + "}" + CATCH
	return body_
static var land_: ShaderMaterial
static func land() -> ShaderMaterial: # the ground, the ledges and what stands about
	if land_ == null: land_ = ShaderMaterial.new(); land_.shader = Shader.new(); land_.shader.code = "shader_type canvas_item;" + FACING + "void fragment() {" + facing(4.0, 2.2) + "}" + CATCH
	return land_
static func lit() -> bool: return on and C.all

var game: Game
## The sky's light is a lamp a long way off with a plain picture held in front of it: a DirectionalLight2D falls on everything, whatever it is told.
var moon := PointLight2D.new()
var key := PointLight2D.new()          ## for the heroes on the screens
var spare: Array[PointLight2D] = []
var dyke := LightOccluder2D.new()      ## the land, as light sees it
var slabs := []                        ## and the ledges
var at_ := -99999
var was_hall: Hall = null     ## the shrine that has been given a shape
var plain_hall: Material
var was := {}
var fine_ := 1.0
var glims := {}                        ## what shines on each landmark: "land n" -> [colour, where, how strong] or []
var casters := []                      ## who throws a shadow this frame: [sprite, where their feet are, floor]
var shining := []                      ## this frame: {p, c, r, e, who}
var soak := 0.0
var lean := 0.3

func begin(g: Game) -> Lumen:
	game = g; z_index = 1; material = PixelSprite.plain_; g.stage.add_child(self)
	for l in [moon, key]: l.range_item_cull_mask = ACTOR; l.blend_mode = Light2D.BLEND_MODE_ADD; l.texture = _plain_(); l.texture_scale = 120.0; add_child(l)
	key.range_layer_min = 2; key.range_layer_max = 2; key.energy = 0.0; key.top_level = true
	for i in SPARE: var l := PointLight2D.new(); l.texture = Game.soft; l.blend_mode = Light2D.BLEND_MODE_ADD; l.enabled = false; add_child(l); spare.append(l)
	dyke.occluder = OccluderPolygon2D.new(); add_child(dyke)
	for k in World.LANDS.size(): for n in 5: glims["%d %d" % [k, n]] = _glim(g.world.tex.decor_glow.get_image(), Rect2i(n * 132, k * 88, 132, 88))
	_dress(); return self

## The colour of what shines on a landmark, and where on it that is.
static func _glim(im: Image, r: Rect2i) -> Array:
	if im.is_compressed(): im.decompress()
	var c := Color(0, 0, 0); var p := Vector2.ZERO; var n := 0.0
	for y in range(r.position.y, r.end.y): for x in range(r.position.x, r.end.x): var q := im.get_pixel(x, y); if q.a > 0.3: c += q; p += Vector2(x - r.position.x, y - r.position.y); n += 1
	return [] if n < 3 else [Color(c.r / n, c.g / n, c.b / n), p / n, clampf(0.35 + n / 160.0, 0.4, 0.9)]

## Everything as it should be for what is switched on, and as it was when it is not.
func _dress() -> void:
	was = C.duplicate(); var k := 1.0 if C.all and C.shape else 0.0; land().set_shader_parameter("shape", k)
	for l in game.fires: l.texture_scale = 3.0
	for l in [game.lamp, game.form_light, game.blaze_] + game.fires: l.height = 30.0 * game.fine if C.all else 0.0; l.shadow_enabled = C.all and C.cast; l.shadow_color = Color(0, 0, 0, 0.82); l.shadow_filter = Light2D.SHADOW_FILTER_NONE
	for i in SPARE: spare[i].height = 26.0 * game.fine; spare[i].shadow_enabled = C.cast and i < CASTING; spare[i].shadow_color = Color(0, 0, 0, 0.8); if not C.all: spare[i].enabled = false
	if not C.all: # and the far off things as they were
		for q in game.skies: for l in game.skies[q]: l[0].light_mask = 1; if l[0].has_meta("up"): l[0].get_meta("up").light_mask = 1
		if game.hall != null and was_hall == game.hall: game.hall.material = plain_hall
		was_hall = null
	moon.enabled = C.all and C.moon; key.enabled = C.all and C.moon; dyke.visible = C.all and C.cast; at_ = -99999; _bodies(game, k)
func _bodies(n: Node, k: float) -> void:
	if n is PixelSprite: dress(n, k)
	for c in n.get_children(): _bodies(c, k)
static func dress(s: PixelSprite, k := -1.0) -> void: s.body.light_mask = 1 | ACTOR; s.body.material.set_shader_parameter("shape", k if k >= 0 else 1.0 if C.all and C.shape else 0.0)

## Once a frame, after everything has moved.
func tick(dt: float) -> void:
	if C != was or fine_ != game.fine: fine_ = game.fine; _dress()
	visible = C.all; if not C.all: return
	_sky(dt); _gather(); _place(); _block(); casters = _who(); queue_redraw()

func _sky(dt: float) -> void:
	var land_at: String = game.world.region(game.cam.x + 320).land; var S: Array = SKY[land_at]; var in_ := game.hall != null; var w := game.weather
	var night := smoothstep(0.0, 1.0, clampf(cos(game.day * TAU) * 1.6 - 0.3, 0, 1)); var dark := lerpf(1.0, S[2] if not in_ else 0.66, C.dark)
	var a := game.sun.color.a; game.sun.color *= Color(dark, dark, lerpf(dark, 1.0, 0.12)); game.sun.color.a = a
	var hue: Color = S[0].lerp(Color("88a8ec"), night * 0.6) if land_at != "sky" else S[0]; var e: float = S[1] * (0.7 if in_ else 1.0) * (1.0 - 0.55 * game.dim_)
	if w.kind in ["rain", "gale", "bloom"]: e *= 1.0 - 0.3 * w.k
	if w.kind == "eclipse": e *= 1.0 - 0.7 * w.k
	if w.kind == "storm": e = e * (1.0 - 0.45 * w.k) + w.flash * 1.5; hue = hue.lerp(Color("f4f0ff"), w.flash)
	moon.color = moon.color.lerp(hue, 1 - exp(-3 * dt)); moon.energy = e * C.glow; lean = lerpf(lean, _lean(), 1 - exp(-2 * dt)); _hang_(moon, game.cam, Vector2(lean * 800, -460))
	key.color = Color("fff0dc"); key.energy = 0.34 * C.glow; _hang_(key, Vector2.ZERO, Vector2(-520 + game.lean.x * 1500, -380))
	soak = move_toward(soak, 0.0 if in_ else maxf(S[3], w.k if w.kind in ["rain", "storm"] else 0.0), dt * 0.3)
	for l in [game.lamp, game.form_light, game.blaze_]: l.energy *= C.glow * 1.1
	for l in game.fires: l.energy *= C.glow * 1.5; l.texture_scale = 4.4
	for k in game.skies: for l in game.skies[k]: if l[0].texture.resource_path.get_file().get_slice("_", 1) in ["sky.png", "far.png", "mid.png"]: l[0].light_mask = BEHIND; if l[0].has_meta("up"): l[0].get_meta("up").light_mask = BEHIND
	if game.hall != null and was_hall != game.hall: was_hall = game.hall; plain_hall = was_hall.material; was_hall.material = land(); was_hall.light_mask = 1 | ACTOR
func _hang_(l: PointLight2D, o: Vector2, from: Vector2) -> void: l.position = o + Vector2(320, 180) + from; l.offset = -from / l.texture_scale; l.height = 420.0 * game.fine
static func _plain_() -> ImageTexture: var im := Image.create(8, 8, false, Image.FORMAT_RGBA8); im.fill(Color.WHITE); return ImageTexture.create_from_image(im)
## Which way the sky's light leans: from the left in the morning, from the right at night.
func _lean() -> float: return clampf(sin(game.day * TAU), -0.8, 0.8) if absf(sin(game.day * TAU)) > 0.25 else 0.25 * signf(sin(game.day * TAU) + 0.001)

func _hue(e, i := 1) -> Color: return e if e is Color else Elements.color(e, i)
func shine(p: Vector2, c: Color, r: float, e: float, who = null) -> void: if e > 0.03 and absf(p.x - game.cam.x - 320) < 320 + r and absf(p.y - game.cam.y - 180) < 200 + r: shining.append({"p": p, "c": c, "r": r, "e": e, "who": who})

## Everything that gives light just now.
func _gather() -> void:
	shining = []; var t := game.clock; var W: World = game.world
	for s in game.shots: shine(s.p, _hue(s.elem), 74 + float(s.get("r", 10)), 0.75)
	for s in game.glow.shapes + game.grove.shapes:
		var k: float = (1 - s.t) * (0.55 if s.get("elem") is String and Fx.bright(s.elem) else 1.0); if not s.has("elem"): continue
		match s.kind:
			"slash": var a: float = lerpf(s.a0, s.a1, minf(1, s.t * 2)); shine(s.p + Vector2(cos(a), sin(a) * 0.8) * s.r * 0.8, _hue(s.elem), s.r * 2.4, k * 0.8)
			"ring": shine(s.p, _hue(s.elem), s.r * 1.8 + 30, k * 0.55)
			"pillar": shine(s.p - Vector2(0, 50), _hue(s.elem), 120 + s.w * 2, k * 1.0)
			"hit": shine(s.p, _hue(s.elem), s.r * 3.2, k * 0.8)
			"bolt": shine(s.pts[-1] - Vector2(0, 8), _hue(s.elem, 2), 190, k * 1.5)
			"beam": shine((s.p + s.q) / 2, _hue(s.elem), 150, k)
			"great", "sweep": shine(s.p, _hue(s.elem), 130 * float(s.get("z", 1.0)), k * 0.7)
	for s in game.calls: shine(s.position - Vector2(0, 20), _hue(s.elem), 110, 0.5 * clampf((Call.LIFE[s.kind] - s.t) * 2, 0, 1), s)
	for p in game.patches: if p.kind in ["burning", "shocked"]: shine(p.p - Vector2(0, 10), _hue(Game.of_(p.kind)), p.r * 2.2, 0.5 * minf(1, p.t) * (0.9 + 0.1 * sin(t * 15 + p.p.x)))
	for f in game.foes: if f.state != "dead" and not f.nap and f.spr.visible: shine(f.mid, _hue(f.elem), f.cfg.h * (1.9 if f.cfg.has("boss") else 1.3), (0.6 if f.cfg.has("boss") else 0.26) + (0.35 if f.state in ["wind", "strike"] else 0.0), f)
	if game.hall != null: _hall_lights(t); return
	for d in W.decor: if absf(d.x - game.cam.x - 320) < 440: var g: Array = glims["%d %d" % [d.land, d.n]]; if g.size(): shine(Vector2(d.x + (g[1].x - 66) * (-1 if d.flip else 1), W.ground(d.x) - 83 + g[1].y), g[0], 92, g[2] * (0.9 + 0.1 * sin(t * 3.1 + d.x)))
	if W.gates: for a in W.altars: shine(Vector2(a.x, W.ground(a.x) - 60), _hue(a.elem), 150, 0.8 + 0.06 * sin(t * 5 + a.x))
	for k in W.wild: if k.kind == "burning" and k.t > 0: shine(k.p - Vector2(0, 8), _hue("fire"), 84, 0.5)
	if game.trip != null:
		for g in game.trip.gates: if g.t > 0: shine(Vector2(g.x, W.ground(g.x) - 50), _hue(game.trip.e(), 2), 130, minf(1, g.t) * (1.0 if absf(game.hero.position.x - g.x) < 30 else 0.6))
		if game.trip.orb.size(): shine(game.trip.orb.p, _hue(game.trip.e(), 2), 140, minf(1, game.trip.orb.t * 2))
func _hall_lights(t: float) -> void:
	var h := game.hall; var o := h.position; shine(o + Vector2(330, 110), _hue(h.data.elem, 2), 260, 0.75 + 0.05 * sin(t * 1.6))
	if h.puz.kind in ["order", "flip"] and h.data.has("n") and not h.duel: for n in h.data.n: if h.puz.solved or (h.puz.state[n] == 1 if h.puz.kind == "flip" else h.flare[n] > 0.12): shine(o + Vector2(170 + n * 84, 240), _hue("fire"), 130, 0.8 + 0.1 * sin(t * 12 + n))
	if game.spoils.stone.size(): shine(game.spoils.stone.p, _hue(game.spoils.stone.e, 2), 130, 0.8)

## The strongest of them get a light each. One that has just lost its place goes dark before it moves.
func _place() -> void:
	shining.sort_custom(func(a, b): return a.e * a.r > b.e * b.r)
	if shining.size() > 12: shining.resize(12) # a shadow does not ask the rest
	for i in SPARE:
		var l := spare[i]; l.enabled = i < shining.size(); if not l.enabled: continue
		var s: Dictionary = shining[i]; l.position = s.p.round(); l.color = s.c; l.texture_scale = s.r / 64.0; l.energy = s.e * C.glow * (0.4 if game.world.region(s.p.x).land == "sky" and game.hall == null else 1.25)

## The land near the camera, and every ledge over it, in the way of light.
func _block() -> void:
	var W: World = game.world; var n := int(floorf(game.cam.x / 128.0)) + (100000 if game.hall != null else 0); if n == at_: return
	at_ = n; for s in slabs: s.queue_free()
	slabs = []; var P := PackedVector2Array(); var x := floorf((game.cam.x - 260) / World.COL) * World.COL; var end := x + 1300; var last := 1e9
	P.append(Vector2(x, 900))
	while x < end: # one corner at each step of the land, and nothing between
		var y := float(W.ground(x)) + SUNK
		if y != last:
			if last < 1e9: P.append(Vector2(x, last))
			P.append(Vector2(x, y)); last = y
		x += World.COL
	P.append(Vector2(end, last)); P.append(Vector2(end, 900)); dyke.occluder.polygon = P
	for l in W.ledges + W.extra: if l[0] > game.cam.x - 400 and l[0] < game.cam.x + 1040: var s := LightOccluder2D.new(); s.occluder = OccluderPolygon2D.new(); s.occluder.polygon = PackedVector2Array([Vector2(l[0] + 6, l[1] + 4), Vector2(l[0] + l[2] - 6, l[1] + 4), Vector2(l[0] + l[2] - 12, l[1] + 9), Vector2(l[0] + 12, l[1] + 9)]); s.visible = C.cast; add_child(s); slabs.append(s)

# ------------------------------------------------------------------ on the ground
func _who() -> Array:
	var L := []; var h := game.hero; if h.visible and h.spr.visible and h.unseen <= 0 and h.state != "dash": L.append([h.spr, h.position, h])
	for f in game.foes: if not f.nap and f.spr.visible and f.spr.modulate.a > 0.3: L.append([f.spr, f.position, f])
	for k in game.sleepers: L.append([game.sleepers[k], game.sleepers[k].position, null])
	return L

## Where the strongest light on somebody is, as [which way their shadow falls and how far, how dark]. Their own light does not count.
func thrown(p: Vector2, who) -> Vector2:
	var push := _lean() * -0.8; var deep := 0.48; var best := 0.16
	for s in shining:
		if s.who == who and who != null: continue
		var d: float = absf(p.x - s.p.x); var k: float = s.e * maxf(0, 1 - d / (s.r * 1.5)); if k > best: best = k; push = clampf((p.x - s.p.x) / maxf(20.0, p.y - s.p.y), -2.4, 2.4); deep = 0.5 + 0.2 * minf(1, k)
	if game.hall == null: for l in game.fires: if l.enabled: var d: float = absf(p.x - l.position.x); var k: float = l.energy * maxf(0, 1 - d / 230.0); if k > best: best = k; push = clampf((p.x - l.position.x) / 26.0, -2.6, 2.6); deep = 0.72
	if who != game.hero and game.hero.visible: var d := p.x - game.hero.position.x; var k: float = (game.lamp.energy + game.form_light.energy) * 0.7 * maxf(0, 1 - absf(d) / 170.0); if k > best: push = clampf(d / 34.0, -2.2, 2.2); deep = 0.56
	return Vector2(push, deep)

const ROWS := 14               ## how deep a shadow lies on the face of the ground
func _draw() -> void:
	if not C.all: return
	if C.wet and soak > 0.05: _puddles()
	if C.floor and game.hall == null: for d in game.world.decor: if absf(d.x - game.cam.x - 320) < 420: var t := thrown(Vector2(d.x, game.world.ground(d.x)), null); _lay(game.world.tex.decor, Rect2(d.n * 132, d.land * 88, 132, 84), Vector2(-66, -83), -1 if d.flip else 1, Vector2(d.x, game.world.ground(d.x)), t.x * 0.5, t.y * 0.45, 0.0)
	for q in casters:
		var s: PixelSprite = q[0]; var p: Vector2 = q[1]; var y := game.floor_at(p.x, p.y - 4); var up := maxf(0, y - p.y); if up > 190 or s.body.texture == null: continue
		if C.wet and soak > 0.05 and up < 60: _mirror(s, Vector2(p.x, y), up)
		if C.floor: var t := thrown(p, q[2]); _under(p.x, y, s.body.region_rect.size.x, up, s.modulate.a); _lay(s.body.texture, s.body.region_rect, s.body.offset, s.face, Vector2(p.x, y), t.x, minf(0.8, t.y * 1.25) * s.modulate.a * (1 - up / 200.0), up)

## Where they touch the ground it is darkest.
func _under(x: float, y: float, w: float, up: float, a: float) -> void:
	var k := (1 - up / 200.0); w = minf(w * 0.62, 70) * (0.5 + 0.5 * k)
	for i in 5: var v: float = w * [0.9, 1.0, 0.94, 0.8, 0.5][i]; draw_rect(Rect2(roundf(x - v / 2), y + i, roundf(v), 1), Color(0, 0, 0, 0.62 * k * k * a))
## Their own outline, laid down along the ground a row at a time, each piece at the height the land has there.
func _lay(tex: Texture2D, r: Rect2, off: Vector2, face: int, at: Vector2, push: float, a: float, up: float) -> void:
	var tall := r.size.y / ROWS; var foot := off.y + r.size.y; var x0 := off.x if face > 0 else -off.x - r.size.x
	var step := tall * push * 0.4; var from := at.x + x0 + minf(0, step * ROWS) - 16; var to := at.x + x0 + r.size.x + maxf(0, step * ROWS) + 16; var c0 := floori(from / World.COL); var Y := PackedFloat32Array(); var level := true
	for k in range(c0, floori(to / World.COL) + 2): var y_ := game.floor_at(k * World.COL + 8.0, at.y - 4); Y.append(y_); level = level and y_ == at.y
	for i in ROWS:
		var sy := r.end.y - (i + 1) * tall; var far := (i * tall - foot + up * 0.5) * push * 0.4; var c := Color(0, 0, 0, a * (1.0 - 0.5 * i / ROWS)); var x := 0.0
		if level: draw_texture_rect_region(tex, Rect2(roundf(at.x + x0 + far), at.y + i, r.size.x * face, 1), Rect2(r.position.x, sy, r.size.x, tall), c); continue # even ground: a row at a time
		while x < r.size.x:
			var wx := at.x + x0 + x + far; var w := minf(r.size.x - x, World.COL - fposmod(wx, World.COL)); w = maxf(w, 1.0); var y := Y[clampi(floori((wx + w / 2) / World.COL) - c0, 0, Y.size() - 1)]; x += w
			if absf(y - at.y) > 20: continue
			var sx := r.position.x + x - w if face > 0 else r.end.x - x; draw_texture_rect_region(tex, Rect2(roundf(wx), roundf(y) + i, w if face > 0 else -w, 1), Rect2(sx, sy, w, tall), c)

static func chance(x: float) -> float: return fposmod(sin(x * 12.9898) * 43758.5453, 1.0)
func pool_(x: float) -> float: return clampf((chance(floorf(x / 48.0) + 3.0) * 0.6 + 0.4 * sin(x * 0.045) + 0.1) * 1.8, 0, 1) * soak ## how wet it is just there
## Wet ground: a dull sheen on the low places, and a streak of every light near it.
func _puddles() -> void:
	var x := floorf(game.cam.x / 4) * 4 - 4; var t := game.clock; var S: Color = moon.color; var near_ := shining.slice(0, 8)
	if game.hall == null: for l in game.fires: if l.enabled: near_.append({"p": l.position, "c": l.color, "r": 120.0, "e": 0.9})
	while x < game.cam.x + 644:
		var k := pool_(x); if k > 0.3:
			var y := float(game.world.ground(x)); draw_rect(Rect2(x, y + 1, 4, 1), Color(S, 0.30 * k)); draw_rect(Rect2(x, y + 2, 4, 7), Color(S.darkened(0.55), 0.26 * k))
			for s in near_: var d: float = absf(s.p.x - x); var w: float = s.r * 0.22; if d < w and absf(s.p.y - y) < 150: var j := chance(floorf(x / 4) + floorf(t * 7)); if j > 0.35: draw_rect(Rect2(x, y + 2 + int(j * 5), 4, 1 + int(j * 2)), Color(s.c, (1 - d / w) * 0.75 * k * minf(1, s.e)))
		x += 4
## Somebody standing on it, upside down, in pieces.
func _mirror(s: PixelSprite, at: Vector2, up: float) -> void:
	var r := s.body.region_rect; var off := s.body.offset; var t := game.clock; var x0 := off.x if s.face > 0 else -off.x - r.size.x
	for i in 12:
		if chance(i * 3.1 + floorf(t * 5)) < 0.22: continue
		var sy := r.end.y - (i + 1) * r.size.y / 16.0 + up * 0.4; if sy < r.position.y or sy > r.end.y - 1: continue
		var jog := roundf(sin(t * 4 + i * 1.3) * 1.4); var x := 0.0
		while x < r.size.x:
			var wx := at.x + x0 + x; var w := minf(8, r.size.x - x); x += w; var k := pool_(wx); if k < 0.3: continue
			var y := game.floor_at(wx, at.y - 4); if absf(y - at.y) > 4: continue
			var sx := r.position.x + x - w if s.face > 0 else r.end.x - x; draw_texture_rect_region(s.body.texture, Rect2(roundf(wx + jog), y + 1 + i, w if s.face > 0 else -w, 1), Rect2(sx, sy, w, 2), Color(0.95, 1.0, 1.1, 0.5 * k * (1 - i / 14.0)))
