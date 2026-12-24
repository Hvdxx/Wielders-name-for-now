class_name Game
extends Node2D
## The whole run: four lands, the fights in them, what blows do to foes, and the camera.
## Launch options (after --): bot = plays itself, god, land=2, shots=DIR (saves a picture a second),
## fast = no fades. Used to test the game without a person at the keys.

const FLOOR := 300.0
const LONG := 2100.0
var hero: Hero
var foes: Array[Foe] = []
var lit := Fx.new()
var glow := Fx.new()
var sfx := Sfx.new()
var hud: Hud
var touch := Touch.new()
var input := {"x": 0.0}
var mode := "title"      ## title, play, cards, travel, lost, won, paused
var land := 0
var fight := -1          ## which fight of this land is on, -1 between fights
var fought := 0
var waves := []
var left := 0.0
var right := LONG
var ledges := []         ## [x, y, width]
var shots := []
var patches := []
var warns := []
var rollers := []
var todo := []
var mods := {}
var picks := []
var cards := []
var cam := Vector2.ZERO
var quake := 0.0
var freeze := 0.0
var slow := 1.0
var veil := 0.0          ## black fade, 0..1
var white := 0.0
var white_c := Color.WHITE
var layers := []
var tint := CanvasModulate.new()
var lamp := PointLight2D.new()
var form_light := PointLight2D.new()
var back := Node2D.new()
var world := Node2D.new()
var front := Node2D.new()
var god := false
var bot := false
var opts := {}
var clock := 0.0
var stats := {"hurt": 0.0, "kills": 0, "reactions": 0, "time": 0.0, "best": ""}
var tips := {}
var shot_n := 0
var bot_t := 0.0

func _ready() -> void:
	randomize()
	for a in OS.get_cmdline_user_args(): var q := a.split("="); opts[q[0]] = q[1] if q.size() > 1 else "1"
	god = opts.has("god"); bot = opts.has("bot"); _keys(); if opts.has("seed"): seed(int(opts.seed))
	add_child(sfx); add_child(back); add_child(world); add_child(tint)
	lit.game = self; glow.game = self; var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; glow.material = m
	for l in [lamp, form_light]: l.texture = _soft(); l.texture_scale = 2.6; l.energy = 0.55; l.blend_mode = Light2D.BLEND_MODE_ADD; world.add_child(l)
	form_light.energy = 0; world.add_child(lit); world.add_child(glow); lit.z_index = 5; glow.z_index = 6; add_child(front); front.z_index = 20
	var c := CanvasLayer.new(); add_child(c); hud = Hud.new(); hud.game = self; c.add_child(hud); touch.game = self; c.add_child(touch)
	_new_run(); load_land(int(opts.get("land", "0"))); mode = "title"; sfx.music("field")
	if bot or opts.has("play"): begin()

func _keys() -> void:
	var K := {"left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT], "down": [KEY_S, KEY_DOWN], "up": [KEY_W, KEY_UP], "jump": [KEY_SPACE, KEY_W, KEY_UP], "attack": [KEY_J], "skill": [KEY_K], "dash": [KEY_L, KEY_SHIFT], "form": [KEY_R, KEY_I], "hero1": [KEY_1], "hero2": [KEY_2], "hero3": [KEY_3], "next": [KEY_E], "prev": [KEY_Q], "ok": [KEY_ENTER, KEY_SPACE, KEY_J], "pause": [KEY_ESCAPE, KEY_P]}
	var B := {"jump": JOY_BUTTON_A, "attack": JOY_BUTTON_X, "skill": JOY_BUTTON_Y, "dash": JOY_BUTTON_B, "next": JOY_BUTTON_RIGHT_SHOULDER, "prev": JOY_BUTTON_LEFT_SHOULDER, "left": JOY_BUTTON_DPAD_LEFT, "right": JOY_BUTTON_DPAD_RIGHT, "down": JOY_BUTTON_DPAD_DOWN, "ok": JOY_BUTTON_A, "pause": JOY_BUTTON_START}
	for a in K:
		InputMap.add_action(a, 0.4)
		for k in K[a]: var e := InputEventKey.new(); e.physical_keycode = k; InputMap.action_add_event(a, e)
		if B.has(a): var j := InputEventJoypadButton.new(); j.button_index = B[a]; InputMap.action_add_event(a, j)
	for q in [["left", JOY_AXIS_LEFT_X, -1.0], ["right", JOY_AXIS_LEFT_X, 1.0], ["down", JOY_AXIS_LEFT_Y, 1.0], ["form", JOY_AXIS_TRIGGER_RIGHT, 1.0]]: var e := InputEventJoypadMotion.new(); e.axis = q[1]; e.axis_value = q[2]; InputMap.action_add_event(q[0], e)
	for q in [["attack", MOUSE_BUTTON_LEFT], ["ok", MOUSE_BUTTON_LEFT], ["skill", MOUSE_BUTTON_RIGHT]]: var e := InputEventMouseButton.new(); e.button_index = q[1]; InputMap.action_add_event(q[0], e)

func _soft() -> ImageTexture: # a round light that falls off in steps, to suit the pixels
	var im := Image.create(128, 128, false, Image.FORMAT_RGBA8)
	for y in 128: for x in 128: var d := Vector2(x - 63.5, y - 63.5).length() / 64.0; var v := floorf(pow(maxf(0, 1 - d), 1.6) * 14) / 14; im.set_pixel(x, y, Color(v, v, v, 1))
	return ImageTexture.create_from_image(im)

func _new_run() -> void:
	mods = {"dmg": 0.0, "react": 0.0, "wide": 0.0, "surge": 0.0, "form": 0.0, "dash": 0.0, "skill": 0.0, "swap": 0.0, "leech": 0.0, "burn": 0.0, "hold": 0.0}; picks = []; stats = {"hurt": 0.0, "kills": 0, "reactions": 0, "time": 0.0, "best": ""}
	if hero: hero.queue_free()
	hero = Hero.new(); world.add_child(hero); hero.setup(self)

func begin() -> void: mode = "play"; sfx.hit("ready"); hud.banner(Kit.LANDS[land].name, "", Kit.LANDS[land].elem)

# ------------------------------------------------------------------ the land
func load_land(n: int) -> void:
	land = n; var L: Dictionary = Kit.LANDS[n]; fight = -1; fought = 0; waves = []; shots = []; patches = []; warns = []; rollers = []; todo = []; left = 0; right = LONG if n < 3 else 760.0
	for f in foes: f.queue_free()
	foes.clear(); lit.bits = []; lit.shapes = []; glow.bits = []; glow.shapes = []
	for q in back.get_children() + front.get_children(): q.queue_free()
	layers = []
	for l in [["sky", 0.0, 0], ["far", 0.16, -14], ["mid", 0.36, -8], ["near", 0.62, -4]]: _layer(back, L.id, l[0], l[1], l[2])
	_layer(back, L.id, "ground", 1.0, int(FLOOR) - 26); _layer(front, L.id, "fore", 1.5, 292); front.modulate = Color(1, 1, 1, 0.92); tint.color = L.light; lamp.color = Color("ffe6c0"); ledges = []; var r := RandomNumberGenerator.new(); r.seed = n * 7 + 3
	var x := 250.0
	while x < right - 200:
		ledges.append([x, FLOOR - r.randi_range(60, 74), 128.0])
		if r.randf() < 0.6: ledges.append([x + r.randi_range(110, 150), FLOOR - r.randi_range(122, 140), 128.0])
		x += r.randi_range(300, 420)
	for q in ledges:
		var s := Sprite2D.new(); s.texture = load("res://assets/scenery/%s_slab.png" % L.id); s.centered = false; s.position = Vector2(q[0] - 2, q[1] - 17); back.add_child(s)
	hero.position = Vector2(90, FLOOR); hero.vel = Vector2.ZERO; hero.spr.face = 1; cam = Vector2.ZERO; _camera(0, true)

func _layer(to: Node2D, id: String, part: String, speed: float, y: int) -> void:
	var s := Sprite2D.new(); s.texture = load("res://assets/scenery/%s_%s.png" % [id, part]); s.centered = false; s.region_enabled = true; s.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	s.region_rect = Rect2(0, 0, 680, s.texture.get_height()); s.position.y = y; to.add_child(s); layers.append([s, speed, y])

## The height to stand on at x, for someone whose feet were at y.
func floor_at(x: float, y: float, through := false) -> float:
	var best := FLOOR
	if not through: for l in ledges: if x > l[0] and x < l[0] + l[2] and y <= l[1] + 2 and l[1] < best: best = l[1]
	return best

func _camera(dt: float, snap := false) -> void:
	var lo := left; var hi := maxf(left, right - 640); var to := Vector2(clampf(hero.position.x - 320 + hero.spr.face * 34, lo, hi), minf(0, (hero.position.y - FLOOR) * 0.22 + (0 if hero.position.y > FLOOR - 90 else 0)))
	cam = to if snap else cam.lerp(to, 1 - exp(-5.0 * dt)); quake = maxf(0, quake - dt * (14 + quake * 5)); var o := Vector2(randf_range(-quake, quake), randf_range(-quake, quake) * 0.7); var c := (cam + o).round()
	world.position = -c; back.position = Vector2(-c.x, -c.y); front.position = Vector2(-c.x, -c.y)
	for l in layers: l[0].position.x = c.x - 20; l[0].region_rect.position.x = roundf((c.x - 20) * l[1]) if l[1] != 0 else 0.0; l[0].position.y = l[2] + (roundf(c.y * (1 - l[1])) if l[1] < 1 else 0.0)

# ------------------------------------------------------------------ time
func _process(real: float) -> void:
	real = minf(real, 1 / 20.0); clock += real; _read(); if bot: _bot(real)
	veil = move_toward(veil, 1.0 if mode == "travel" else 0.0, real * (2.6 if not opts.has("fast") else 99)); white = maxf(0, white - real * 2.2); hud.tick(real)
	if opts.has("shots") and mode != "title": if fmod(clock, 1.0) < real: _shot()
	match mode:
		"title": if input.get("ok", false): begin()
		"paused": if input.get("pause", false): mode = "play"
		"cards": _choose()
		"travel": if veil >= 1: load_land(land + 1); mode = "play"; hud.banner(Kit.LANDS[land].name, "", Kit.LANDS[land].elem); sfx.music("boss" if land == 3 else "field")
		"lost", "won": if clock > hud.end_at + 1.5 and input.get("ok", false): _new_run(); load_land(0); sfx.music("field"); begin()
		"play": if input.get("pause", false): mode = "paused"; return
	if mode in ["title", "cards", "paused", "travel"]: hero.spr.tick(real if mode != "paused" else 0.0); lit.tick(real); glow.tick(real); _camera(real); _lights(real); _drift(real); return
	freeze -= real; var dt := real * slow * (0.04 if freeze > 0 else 1.0); slow = move_toward(slow, 1.0, real * 1.4); stats.time += dt if mode == "play" else 0.0
	for q in todo.duplicate(): q[0] -= dt; if q[0] <= 0: todo.erase(q); q[1].call()
	hero.tick(dt)
	for f in foes.duplicate(): f.tick(dt); if f.state == "dead" and f.dead_t > 1.1: foes.erase(f); f.queue_free()
	_shots(dt); _patches(dt); _rollers(dt); lit.tick(dt); glow.tick(dt); _camera(real); _lights(real); _drift(real); if mode == "play": _fights()
	for k in ["jump", "attack", "skill", "dash", "form", "hero1", "hero2", "hero3", "next", "prev"]: input[k] = false

func _read() -> void:
	if bot: return
	input.x = Input.get_axis("left", "right"); input.x = signf(input.x) if absf(input.x) > 0.3 else 0.0; input.down = Input.is_action_pressed("down"); input.hold_jump = Input.is_action_pressed("jump")
	for k in ["jump", "attack", "skill", "dash", "form", "hero1", "hero2", "hero3", "next", "prev", "ok", "pause"]: input[k] = Input.is_action_just_pressed(k)
	touch.merge(input); touch.queue_redraw()

func _lights(dt: float) -> void:
	lamp.position = hero.mid + Vector2(0, -10); lamp.energy = 0.5 + 0.04 * sin(clock * 5); form_light.position = hero.mid; form_light.color = Elements.color(hero.elem, 2); form_light.texture_scale = 3.6
	form_light.energy = move_toward(form_light.energy, 1.0 if hero.form > 0 else 0.5 if hero.state == "attack" else 0.0, dt * 5)

## What hangs in the air of each land: fireflies, bubbles, embers, ash.
func _drift(dt: float) -> void:
	if randf() > dt * 16: return
	var p := Vector2(cam.x + randf_range(0, 640), cam.y + randf_range(60, 330)); var id: String = Kit.LANDS[land].id
	match id:
		"gloam": glow.bits.append([p.x, p.y, randf_range(-14, 14), randf_range(-10, 4), 2.6, 2.6, 1.6, "grass", 0.0, 0.0])
		"hollow": glow.bits.append([p.x, 320.0, randf_range(-5, 5), randf_range(-46, -20), 4.0, 4.0, 2.0, "water", 0.0, 0.0])
		"cinder": glow.bits.append([p.x + 60, p.y, randf_range(-60, -20), randf_range(-34, -8), 2.6, 2.6, 2.0, "fire", 0.0, 0.0])
		"spire": glow.bits.append([p.x, p.y - 60, randf_range(-20, -6), randf_range(6, 22), 3.4, 3.4, 1.6, "storm", 0.0, 0.0])

func shake(a: float) -> void: quake = maxf(quake, a * 0.6)
func stop(s: float) -> void: freeze = maxf(freeze, s)
func flash(a: float, c: Color) -> void: white = maxf(white, a); white_c = c
func later(s: float, f: Callable) -> void: todo.append([s, f])
func title_text(s: String, e: String) -> void: hud.shout(s, e)
func tip(k: String) -> void: tips[k] = true

# ------------------------------------------------------------------ blows
func strike(box: Rect2, dmg: float, e: String, push: float, heavy: bool, from_x: float, extra := "") -> void:
	var n := 0
	for f in foes.duplicate():
		if f.state in ["dead", "in"] or not box.intersects(Rect2(f.position.x - f.cfg.h * 0.26, f.position.y - f.cfg.h, f.cfg.h * 0.52, f.cfg.h)): continue
		n += 1; hurt(f, dmg, e, push, heavy, from_x)
		if extra == "hold" and f.state != "dead": f.hold(1.8)
	if n: stop(0.075 if heavy else 0.04); shake(6 if heavy else 2.5); sfx.hit("punch" if heavy else "foehit", 0 if heavy else -3)
	for p in patches.duplicate(): if box.has_point(p.p + Vector2(0, -4)): _touch(p, e)

## One blow on one foe: the triangle, then whatever its mark makes of this element.
func hurt(f: Foe, dmg: float, e: String, push: float, heavy: bool, from_x: float, chained := false) -> void:
	if f.state == "dead": return
	var m := Elements.matchup(e, f.elem); var d := dmg * m * randf_range(0.92, 1.08); if f.frozen: d *= 1.3
	var r := Elements.reaction(f.mark, e) if not chained and f.calm <= 0 else ""; var c := Elements.color(e, 2)
	glow.number(f.mid + Vector2(0, -f.cfg.h * 0.5), str(int(ceil(d))) + ("!" if m > 1 else ""), c if m >= 1 else Color("8f8c98"), 16 if m > 1 or heavy else 12); glow.burst(f.mid, e, 9 if not heavy else 18, 150 if not heavy else 230, 20, 3, 0.4)
	if not chained: hero.surge = minf(100, hero.surge + d * 0.13 * (1 + mods.surge)) if hero.form <= 0 else 0.0
	if r != "": f.mark = ""; f.calm = 1.1
	elif f.mark == "" or f.mark == Elements.MARK[e]: if Elements.MARK[e] != "": f.mark = Elements.MARK[e]; f.mark_t = Elements.MARK_TIME[f.mark]
	f.take(d, push, heavy, from_x); if r != "": react(r, f.mid, dmg, f)

## Two elements meet at p. `on` is the foe it happened to, if any.
func react(r: String, p: Vector2, dmg: float, on: Foe = null) -> void:
	var R: Dictionary = Elements.REACTION[r]; var rad: float = R.radius * (1 + mods.wide); var power: float = maxf(12, dmg) * R.dmg * (1 + mods.react); stats.reactions += 1; stats[r] = stats.get(r, 0) + 1; sfx.hit({"chain": "thunder", "harvest": "crystal"}.get(r, r), 1); shake(7); stop(0.09)
	glow.number(p + Vector2(0, -34), R.title, R.color, 16); glow.ring(p, rad, R.color, 0.5); hero.surge = minf(100, hero.surge + 5 * (1 + mods.surge)) if hero.form <= 0 else 0.0; tip("react")
	if R.has("heal") or mods.leech > 0: var me: Dictionary = hero.team[hero.now]; var v: float = R.get("heal", 0.0) + mods.leech; me.hp = minf(me.max, me.hp + v); glow.number(hero.mid + Vector2(0, -20), "+%d" % int(v), Color("b9e08a"), 12)
	match r:
		"steam": for i in 34: var a := randf() * TAU; var v := randf_range(30, 150); lit.bits.append([p.x, p.y, cos(a) * v, sin(a) * v - 30, 0.9, 0.9, randf_range(4, 9), Color("dfe8ea"), -40.0, 2.5])
		"wildfire": glow.burst(p, "fire", 60, 260, 60, 5, 0.8, -30); patch(Vector2(p.x, floor_at(p.x, p.y)), "burning", 46)
		"bloom": for i in 9: glow.spikes(Vector2(p.x + (i - 4) * rad / 4.5, floor_at(p.x, p.y)), "grass", randf_range(26, 52), 1.3)
		"freeze": glow.burst(p, "cold", 36, 170, 20, 4, 0.7, 60)
		"shatter": glow.burst(p, "cold", 60, 300, 60, 5, 0.8)
		"harvest": glow.burst(p, "diamond", 40, 240, 80, 4, 0.8)
	for f in foes.duplicate():
		if f.state in ["dead", "in"] or f.mid.distance_to(p) > rad + f.cfg.h * 0.3: continue
		if r == "chain" and f != on: glow.bolt(p, f.mid)
		if R.get("spread", "") == "frozen": f.freeze(Elements.MARK_TIME.frozen)
		elif R.has("spread"): f.mark = R.spread; f.mark_t = 4.0
		if R.has("stun"): f.hold(R.stun)
		if R.has("hold"): f.hold(R.hold); f.mark = "rooted"; f.mark_t = 2.5
		if r == "shatter": f.frozen = false; f.held = 0; f.mark = ""
		f.calm = 1.1; hurt(f, power if f == on or r != "chain" else power * 0.8, {"steam": "water", "wildfire": "fire", "bloom": "grass", "freeze": "cold", "chain": "storm", "harvest": "diamond", "shatter": "diamond"}[r], 90, true, p.x, true)

func scratch(f: Foe, d: float, e: String) -> void:
	f.hp -= d; f.bar = 2; glow.number(f.mid + Vector2(0, -f.cfg.h * 0.4), str(int(ceil(d))), Elements.color(e, 2), 12); if f.hp <= 0: f.die(1)

func slain(_f: Foe) -> void: stats.kills += 1; stop(0.08); shake(5); hero.surge = minf(100, hero.surge + 4) if hero.form <= 0 else 0.0
func may_attack(f: Foe) -> bool: return mode == "play" and foes.filter(func(q): return q != f and q.state in ["wind", "strike"]).size() < (2 if land < 2 else 3)

# ------------------------------------------------------------------ things in the air and on the ground
func shoot(s: Dictionary) -> void: s.trail = 0.0; shots.append(s)
func _shots(dt: float) -> void:
	for s in shots.duplicate():
		s.life -= dt; s.v.y += s.get("g", 0.0) * dt; s.p += s.v * dt; s.trail -= dt
		if s.trail <= 0: s.trail = 0.025; glow.jet(s.p, -s.v.normalized(), s.elem, 1, 40, 0.5, 0)
		var gone: bool = s.life <= 0 or s.p.y > floor_at(s.p.x, s.p.y - 12) and s.p.y > FLOOR - 1
		if s.mine:
			for f in foes: if f.state not in ["dead", "in"] and absf(f.position.x - s.p.x) < f.cfg.h * 0.26 + s.r and s.p.y > f.position.y - f.cfg.h and s.p.y < f.position.y + 6: strike(Rect2(s.p.x - 12, s.p.y - 10, 24, 20), s.dmg, s.elem, s.push, false, s.p.x - s.v.x); gone = true; break
		elif Rect2(hero.position.x - 9, hero.position.y - 48, 18, 48).has_point(s.p): hero.hurt(s.dmg, s.p.x - s.v.x, s.elem); gone = hero.state != "dash"
		if gone: shots.erase(s); glow.burst(s.p, s.elem, 10, 110, 20, 3, 0.35)

func patch(p: Vector2, kind: String, r: float) -> void:
	for q in patches.duplicate(): if absf(q.p.x - p.x) < (q.r + r) * 0.7 and absf(q.p.y - p.y) < 14 and q.kind != kind: _touch(q, {"burning": "fire", "wet": "water", "rooted": "grass"}[kind]); if kind != "burning" or q.kind == "wet": return
	patches.append({"p": p, "kind": kind, "r": r, "t": 5.0, "tick": 0.0}); if patches.size() > 10: patches.pop_front()

## An element reaches a patch of ground: grass takes fire, fire meets water.
func _touch(p: Dictionary, e: String) -> void:
	var r := Elements.reaction(p.kind, e); if r == "" or not patches.has(p): return
	patches.erase(p); react(r, p.p + Vector2(0, -12), 10.0)

func _patches(dt: float) -> void:
	for p in patches.duplicate():
		p.t -= dt; p.tick -= dt; if p.t <= 0: patches.erase(p); continue
		if p.kind == "burning":
			if randf() < dt * 40: glow.jet(p.p + Vector2(randf_range(-p.r, p.r), 0), Vector2(0, -1), "fire", 1, 90, 0.3, -60)
		elif randf() < dt * 6: glow.burst(p.p + Vector2(randf_range(-p.r, p.r), -2), "water" if p.kind == "wet" else "grass", 1, 16, 16, 2, 0.6, 20)
		if p.tick > 0: continue
		p.tick = 0.5
		for f in foes: if f.state not in ["dead", "in"] and absf(f.position.x - p.p.x) < p.r and absf(f.position.y - p.p.y) < 14:
			if p.kind == "burning": scratch(f, 3.0 * (1 + mods.burn), "fire")
			if f.state != "dead" and f.mark == "": f.mark = p.kind; f.mark_t = 2.5

func warn_at(x: float, r: float, secs: float, e: String, dmg: float) -> void: warns.append({"x": x, "r": r, "t": secs, "len": secs, "elem": e, "dmg": dmg})
func wave(p: Vector2, e: String, dmg: float) -> void: for s in [-1, 1]: rollers.append({"x": p.x + s * 40.0, "v": s * 230.0, "t": 1.6, "elem": e, "dmg": dmg, "n": 0.0, "hit": false})
func _rollers(dt: float) -> void:
	for w in warns.duplicate():
		w.t -= dt; if w.t > 0: continue
		warns.erase(w); glow.pillar(Vector2(w.x, FLOOR), w.elem, 0.45, w.r); glow.burst(Vector2(w.x, FLOOR), w.elem, 16, 160, 60); shake(3); sfx.hit("fire" if w.elem == "fire" else "splash" if w.elem == "water" else "roots", -4)
		if absf(hero.position.x - w.x) < w.r: hero.hurt(w.dmg, w.x, w.elem)
	for w in rollers.duplicate():
		w.t -= dt; w.x += w.v * dt; w.n -= dt; if w.t <= 0 or w.x < left or w.x > right: rollers.erase(w); continue
		if w.n <= 0: w.n = 0.05; glow.spikes(Vector2(w.x, FLOOR), w.elem, 28, 0.35, 8); glow.jet(Vector2(w.x, FLOOR), Vector2(0, -1), w.elem, 3, 90)
		if not w.hit and absf(hero.position.x - w.x) < 14 and hero.position.y > FLOOR - 22: w.hit = true; hero.hurt(w.dmg, w.x, w.elem)

# ------------------------------------------------------------------ becoming the element
func begin_change(h: Hero) -> void:
	slow = 0.35; sfx.hit("transform", 2); hud.lore(h.kit); var e: String = Elements.EVOLVED[h.kit.elem]
	for i in 26: later(i * 0.028, func(): var a := randf() * TAU; var d := randf_range(60, 130); var p := h.mid + Vector2(cos(a), sin(a) * 0.7) * d; glow.bits.append([p.x, p.y, -cos(a) * d * 2.4, -sin(a) * d * 1.7, 0.42, 0.42, 3.0, h.kit.elem if i < 14 else e, 0.0, 0.0]))
func end_change(h: Hero) -> void:
	flash(0.85, Elements.color(h.elem, 3)); shake(16); glow.pillar(h.position, h.elem, 0.9, 60); glow.ring(h.mid, 190, h.elem, 0.7); glow.burst(h.mid, h.elem, 80, 330, 60, 5, 1.0); sfx.hit("roar", 2); strike(Rect2(h.position.x - 150, h.position.y - 130, 300, 140), 22, h.elem, 340, true, h.position.x); hud.shout(h.kit.form, h.elem)

# ------------------------------------------------------------------ fights
func _fights() -> void:
	var F: Array = Kit.LANDS[land].fights; var spots := [430.0, 1050.0, 1670.0] if F.size() > 1 else [260.0]
	if fight < 0:
		if fought < F.size() and hero.position.x > spots[fought]:
			fight = fought; waves = F[fight].duplicate(true); left = clampf(hero.position.x - 330, 0, right - 640); right = left + 640 if F.size() > 1 else right; if land == 3: sfx.hit("roar"); hud.banner("THE WARDEN", "It kept the balance, until it began to wear it", "fire")
		elif fought >= F.size() and land < 3 and hero.position.x > LONG - 60: _deal()
		return
	if foes.any(func(f): return f.state != "dead"): return
	if waves.is_empty():
		fight = -1; fought += 1; left = 0; right = LONG if land < 3 else right
		if land == 3: win()
		else: sfx.hit("ready"); hud.go = 3.0
		return
	var w: Array = waves.pop_front(); var L: Dictionary = Kit.LANDS[land]; var i := 0
	for s in w:
		var q: PackedStringArray = s.split(":"); var e: String = L.elem if L.elem != "" else "fire"; if q[1] == "o": e = Elements.BASE.filter(func(b): return b != L.elem).pick_random()
		var x := clampf(hero.position.x + (1 if i % 2 == 0 else -1) * randf_range(150, 250), left + 40, right - 40); if absf(x - hero.position.x) < 90: x = clampf(hero.position.x - (x - hero.position.x) * 3 - 120, left + 40, right - 40)
		var f := Foe.new(); world.add_child(f); f.setup(self, q[0], e, x); f.rest = 0.7 + i * 0.5; foes.append(f); i += 1

func _deal() -> void:
	mode = "cards"; sfx.hit("card"); var pool := Kit.UPGRADES.duplicate(); pool.shuffle(); cards = pool.slice(0, 3); hud.pick = 1; hud.dealt = clock
func _choose() -> void:
	if clock < hud.dealt + 0.45: return
	if input.get("x", 0.0) != 0 and clock > hud.moved + 0.2: hud.pick = clampi(hud.pick + int(input.x), 0, 2); hud.moved = clock; sfx.hit("select")
	if not bot and not touch.on: var m := get_viewport().get_mouse_position(); for i in 3: if hud.card_box(i).has_point(m) and Input.get_last_mouse_velocity().length() > 5: hud.pick = i
	for i in 3: if input.get("hero%d" % (i + 1), false): hud.pick = i; take_card(i); return
	if input.get("ok", false): take_card(hud.pick)
func take_card(i: int) -> void:
	var c: Dictionary = cards[i]; picks.append(c.name); sfx.hit("pick")
	if c.k == "hp":
		for m in hero.team: m.max += c.v; m.hp += c.v
	else: mods[c.k] += c.v
	for m in hero.team: # a rest on the road: the fallen stand, everyone recovers
		m.hp = minf(m.max, (m.hp if not m.down else 0.0) + m.max * 0.4); m.down = false
	hero.form = minf(hero.form, 0.01); mode = "travel"

func lose() -> void: mode = "lost"; hud.end_at = clock; slow = 0.3; sfx.hit("lose"); sfx.music("")
func win() -> void: mode = "won"; hud.end_at = clock; slow = 0.25; sfx.hit("win"); sfx.music(""); hero.surge = 0; if hero.form <= 0: hero.spr.play("victory", 1.2)

# ------------------------------------------------------------------ testing
func _shot() -> void:
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%03d.png" % [opts.shots, shot_n]); shot_n += 1
	if shot_n >= int(opts.get("max", "20")): get_tree().quit()

## Plays the game roughly like a person: closes in, swaps for the triangle, uses everything.
func _bot(dt: float) -> void:
	for k in ["jump", "attack", "skill", "dash", "form", "ok", "next", "hero1", "hero2", "hero3", "pause"]: input[k] = false
	input.x = 0.0; input.hold_jump = true; bot_t -= dt
	if mode in ["cards"]: input.ok = clock > hud.dealt + 1.2; return
	if mode in ["lost", "won"]:
		if clock > hud.end_at + (3.0 if opts.has("shots") else 0.3): print("BOT %s land=%d time=%.0f kills=%d reactions=%d %s picks=%s" % [mode, land, stats.time, stats.kills, stats.reactions, JSON.stringify(stats), picks]); get_tree().quit()
		return
	if mode != "play" or hero.state in ["down", "change"]: return
	var live := foes.filter(func(f): return f.state not in ["dead", "in"])
	if live.is_empty():
		input.x = 1.0
		if bot_t <= 0 and hero.position.x > 100: bot_t = 2.0; input.jump = true
	else:
		live.sort_custom(func(a, b): return absf(a.position.x - hero.position.x) < absf(b.position.x - hero.position.x)); var f: Foe = live[0]; var d := f.position.x - hero.position.x; var reach := 40.0 if hero.id == "ashka" else 70.0 if hero.id == "maren" else 170.0; if hero.form > 0: reach = 80
		if absf(d) > reach: input.x = signf(d)
		elif signf(d) != hero.spr.face: input.x = signf(d)
		else: input.attack = randf() < 0.3
		if hero.surge >= 100: input.form = true
		if absf(d) < 110 and randf() < dt * 0.8: input.skill = true
		if live.any(func(q): return q.state in ["wind", "strike"] and absf(q.position.x - hero.position.x) < 90) and randf() < dt * 3.0: input.dash = true; input.x = -signf(d)
		if bot_t <= 0: bot_t = 1.6; var want := Kit.ORDER.find(Kit.ORDER.filter(func(h): return Elements.matchup(Kit.HEROES[h].elem, f.elem) > 1)[0]) if randf() < 0.6 else randi() % 3; input["hero%d" % (want + 1)] = true
