class_name Foe
extends Node2D
## An enemy. It never just stands there: it circles, closes in, and only two may attack at once.
## The boss is one too, with more moves, and it changes element as it weakens.

var game: Game
var kind := "imp"
var elem := "fire"
var cfg := {}
var spr := PixelSprite.new()
var hp := 1.0
var top := 1.0
var vel := Vector2.ZERO
var ground := true
var state := "in"        ## in, move, wind, strike, hurt, held, dead
var t := 0.0
var rest := 0.6
var mark := ""           ## what the last element left on it
var mark_t := 0.0
var held := 0.0          ## rooted or stunned for this long
var calm := 0.0          ## no new reaction for a moment after one
var act := ""
var hit := false
var goal := 0.0
var goal_t := 0.0
var phase := 0
var dead_t := 0.0
var bar := 0.0
var level := 1
var trial := false      ## belongs to the shrine's trial
var nap := false        ## far from the camera: waits, unseen, costing nothing
var burn_t := 0.0
var ev := []             ## what is still to come of a scripted attack: [how far through, what happens]
var poise := 0.0         ## a great one's balance: hit it enough and it breaks
var broken := false
var tell := {}           ## what it is about to do, while it is about to do it
var told := 0.0          ## how long since it said so
var last_ := ""           ## the mark on it when the last blow fell
var answered := -9.0     ## when an attack of its own was last turned on it
var then_ := ""          ## what it has already decided to follow it with
var born := 0.0          ## when it first stood here
const HOLD := 3.0        ## how long it stays open then
var mid: Vector2: get = _mid
func _mid() -> Vector2: return position + Vector2(0, -cfg.h * 0.5)

func setup(g: Game, k: String, e: String, x: float, lv := 1) -> void:
	born = g.clock
	game = g; kind = k; elem = e; level = lv; cfg = Kit.FOES[k]; top = cfg.hp * (1 + (lv - 1) * (Kit.GROW if not cfg.has("boss") else 0.17)) * (Kit.TOUGH if not cfg.has("boss") else Kit.GREAT); hp = top; position = Vector2(x, game.world.ground(x) - cfg.get("fly", 0.0)); add_child(spr); spr.setup("%s_%s" % [k, e]); spr.face = 1 if game.hero.position.x > x else -1; t = 0
	spr.modulate.a = 0; game.glow.burst(mid, e, 22, 120, 30, 3, 0.6); game.glow.ring(mid, 30, e, 0.4)

## Worse than the others, worth three of them, and edged in gold so that you know. k: how much more it can take.
var bold := false
var mob := false        ## one of a great many
var name_ := ""          ## what it is called, if you have come for it
## One of many: less of it, and less in it. k: Horde.MOB or Horde.MOB_OUT.
func thin(k: Dictionary) -> Foe: mob = true; cfg = cfg.duplicate(); top *= k.hp; hp = top; cfg.dmg *= k.dmg; cfg.speed *= k.speed; cfg.rest = [cfg.rest[0] * 1.2, cfg.rest[1] * 1.6]; cfg.xp = maxi(1, int(round(cfg.xp * k.xp))); return self
func embolden(k := 2.2) -> void: bold = true; top *= k; hp = top; cfg = cfg.duplicate(); cfg.dmg *= 1.2

func tick(dt: float) -> void:
	nap = absf(position.x - game.hero.position.x) > 620 and state == "move" and not cfg.has("boss"); visible = not nap
	if nap: return
	t += dt; rest -= dt; calm -= dt; goal_t -= dt; bar -= dt; var h := game.hero; var d := h.position.x - position.x
	if mark != "":
		mark_t -= dt
		if mark == "burning":
			burn_t -= dt
			if burn_t <= 0: burn_t = 0.5; game.scratch(self, 2.0 * (1 + game.mods.burn), "fire")
			if randf() < dt * 22: game.glow.jet(mid + Vector2(randf_range(-9, 9), randf_range(-8, 12)), Vector2(0, -1), "fire", 1, 60, 0.4, -60)
		elif mark == "wet" and randf() < dt * 12: game.glow.jet(mid + Vector2(randf_range(-10, 10), -4), Vector2(0, 1), "water", 1, 20, 0.2, 260)
		elif mark == "rooted" and randf() < dt * 9: game.glow.burst(mid + Vector2(randf_range(-10, 10), 8), "grass", 1, 22, 10, 2, 0.5, 20)
		elif mark == "swept" and randf() < dt * 14: var sa := t * 9; game.glow.bits.append([mid.x + cos(sa) * 16, mid.y + sin(sa) * 8, -sin(sa) * 130, cos(sa) * 40, 0.3, 0.3, 3.0, "wind", 0.0, 0.0])
		elif mark == "shocked" and randf() < dt * 7: var sa := mid + Vector2(randf_range(-12, 12), randf_range(-16, 14)); game.glow.bolt(sa, sa + Vector2(randf_range(-14, 14), randf_range(-14, 14)), "volt", 0.1)
		elif mark == "cursed" and randf() < dt * 14: game.glow.bits.append([mid.x + randf_range(-11, 11), mid.y + randf_range(-12, 14), randf_range(-8, 8), randf_range(-40, -16), 0.7, 0.7, randf_range(2, 4), "dark", -10.0, 1.0])
		if mark_t <= 0: mark = ""
	told += dt; var due := coming(); if due < 0 and state != "dead" and held <= 0 and not cfg.has("boss") and (state == "wind" or state == "strike" and (ev.size() > 0 if act == "script" else not hit)): due = 0.5 # small ones say so too
	if state == "dead": spr.rim(Color(0, 0, 0, 0))
	elif due >= 0: spr.rim(Tells.RED.lerp(Color("ffd0a0") if Elements.answers(game.hero.kin, elem) == "" else Elements.color(game.hero.kin, 3), 0.5 + 0.5 * sin(game.clock * 26))) # it has made up its mind
	elif bold: spr.rim(Color("ffd24a") if fmod(t, 1.0) < 0.5 else Color("ffeeb0"))
	else: spr.rim(Color(1, 0.96, 0.86, clampf(bar * 1.5, 0, 0.9)))
	if state == "dead":
		dead_t += dt; spr.modulate.a = clampf(1.6 - dead_t * 1.6, 0, 1); _fall(dt); spr.tick(dt); return
	poise = maxf(0, poise - dt * 2.2)
	if held > 0:
		held -= dt; vel.x = move_toward(vel.x, 0, dt * 600); _fall(dt); spr.tick(dt)
		if held <= 0: broken = false; spr.tint = Color(0, 0, 0, 0); _go("move"); rest = 0.4
		return
	match state:
		"in": spr.modulate.a = minf(1, t * 3); if t > 0.5: _go("move")
		"move": _move(dt, d)
		"wind":
			vel.x = move_toward(vel.x, 0, dt * 400)
			if t >= cfg.wind: _go("strike"); spr.play("claw", 0.32); vel.x = spr.face * 190; hit = false
		"strike": _strike(dt)
		"hurt": vel.x = move_toward(vel.x, 0, dt * 460); if t > 0.28: _go("move")
	_fall(dt); spr.tick(dt)

## An attack written as a list: play a move, and let things happen on the way through it.
func perform(move: String, secs: float, events: Array) -> void: act = "script"; hit = false; ev = events; _go("strike"); spr.play(move, secs * (0.88 if phase > 0 else 1.0), false)
func _perform() -> void:
	while ev.size() and (spr.t >= ev[0][0] or spr.done): var q: Array = ev.pop_front(); q[1].call(); if state != "strike": return
	if spr.done and ev.is_empty(): rest = randf_range(cfg.rest[0], cfg.rest[1]) * (0.7 if phase > 0 else 1.0); _go("move")
func warn_(key := "") -> void: game.sfx.hit("warn", -4); tell = Tells.of(key); told = 0.0
## 0..1: how close what it is winding up to is to landing. Below 0: nothing is coming.
func coming() -> float:
	if tell.is_empty() or held > 0 or state == "dead": return -1.0
	if state != "strike": return -1.0
	var k := spr.t; return clampf(k / tell.at, 0, 1) if k < tell.at else 1.0 if tell.has("till") and k < tell.till else -1.0

# ---- shapes on the floor, for anyone who can call them up. There is always somewhere to stand.
## Every other stretch of ground, then the ones between, then the first again.
func pat_vents(dmg: float, move: String) -> void:
	var on := func(odd: int) -> void: for i in 7: var x: float = game.left + 30 + i * 100 + odd * 50; if x < game.right: game.warn_at(x, 25, 0.62, elem, dmg)
	perform(move, 2.2, [[0.12, func(): game.sfx.hit("roar", 1); on.call(0)], [0.4, func(): on.call(1)], [0.68, func(): on.call(0); if phase > 1: game.wave(position, elem, dmg)]])
## It closes in on you from both sides: get out before it meets.
func pat_closing(dmg: float, move: String) -> void: var x: float = game.hero.position.x; perform(move, 1.7, [[0.2, func(): game.sfx.hit("roots" if Elements.FAMILY.get(elem, "") == "grass" else "roar", 2); for i in 4: for s in [-1, 1]: game.warn_at(x + s * (190 - i * 54), 27, 0.5 + i * 0.24, elem, dmg)]])
## All of it, but for one gap.
func pat_gap(dmg: float, move: String, times := 2) -> void:
	var row := func(n: int) -> void:
		var hole: float = clampf(game.hero.position.x + (150 if n % 2 else -150) * (1 if game.hero.position.x < (game.left + game.right) / 2 else -1), game.left + 60, game.right - 60); game.gap = [hole, 1.0]
		var x: float = game.left + 20
		while x < game.right:
			if absf(x - hole) > 52: game.warn_at(x, 20, 0.95, elem, dmg)
			x += 38
	var list := []; for n in times: list.append([0.12 + n * 0.46, row.bind(n)])
	perform(move, 1.7 * times, list)

## In the middle of an attack that has not landed, and open to being answered.
func coming_at_you() -> bool:
	if held > 0 or game.clock - answered < (5.0 if cfg.has("boss") else 1.2) or signf(game.hero.position.x - position.x) != spr.face: return false
	if cfg.has("boss"): return state == "strike" and coming() >= 0
	return state == "wind" or state == "strike" and (ev.size() > 0 if act == "script" else not hit)
func _go(s: String) -> void: state = s; t = 0; if s != "strike": ev = []

func _fall(dt: float) -> void:
	if cfg.has("fly") and held <= 0 and state != "dead": _hover(dt); return
	vel.y += 980 * dt; var y0 := position.y; var x1 := position.x + vel.x * dt; position.x = clampf(game.slide(position, vel.x * dt, 8), game.left + 12, game.right - 12); position.y += vel.y * dt; var was := ground; ground = false
	if absf(position.x - x1) > 0.01 and was and state == "move": vel.y = -330 # a step too high to walk: hop
	var f := game.floor_at(position.x, y0, false)
	if vel.y >= 0 and (position.y >= f or was and f - y0 < 18): position.y = f; vel.y = 0; ground = true

## Staying up: they sink and rise as they go, and keep their distance from the ground whatever it does.
func _hover(dt: float) -> void:
	ground = false
	if not (state == "strike" and act == "dive"):
		var want = float(game.world.ground(position.x)) - cfg.fly + sin(t * 2.6 + float(get_instance_id() % 7)) * 9
		if kind == "moth" and game.hero.aloft: want = clampf(game.hero.position.y - 6, want - 90, want + 40) # it comes up after you
		vel.y = move_toward(vel.y, clampf((want - position.y) * 3, -150, 150), dt * 520)
	position.x = clampf(position.x + vel.x * dt, game.left + 12, game.right - 12); position.y = minf(position.y + vel.y * dt, game.world.ground(position.x) - 2)

## The front of a shell takes nearly everything. Not from behind, not from above, and not a reaction.
func blocks(from: Vector2) -> bool: return cfg.has("guard") and held <= 0 and state not in ["dead", "hurt"] and signf(from.x - position.x) == spr.face and from.y > position.y - 86

func _move_new(dt: float, d: float, may: bool) -> void:
	var a := absf(d)
	match kind:
		"moth":
			if goal_t <= 0: goal_t = randf_range(0.5, 1.0); goal = randf_range(70, 150) * (1 if randf() < 0.5 else -1)
			vel.x = move_toward(vel.x, clampf((game.hero.position.x + goal - position.x) * 3, -cfg.speed, cfg.speed), dt * 420); spr.play("run", 0.42, true, false)
			if may and a < cfg.reach: _attack(a)
		"drifter":
			vel.x = move_toward(vel.x, clampf(d * 1.4, -cfg.speed, cfg.speed), dt * 130); spr.play("run", 1.3, true, false)
			if may and a < cfg.reach: _attack(a)
		"toad":
			if ground:
				vel.x = move_toward(vel.x, 0, dt * 900); spr.play("idle", 1.0, true, false)
				if may and a < cfg.reach: _attack(a)
				elif goal_t <= 0: goal_t = randf_range(0.7, 1.3); vel = Vector2(signf(d) * cfg.speed * (1.7 if a > 110 else -1.2), -190); ground = false
			else: spr.play("run", 0.6, true, false)
		"shell":
			vel.x = move_toward(vel.x, signf(d) * cfg.speed if a > cfg.reach * 0.6 else 0.0, dt * 300)
			if absf(vel.x) > 6: spr.play("run", 0.8, true, false)
			else: spr.play("idle", 1.2, true, false)
			if may and a < cfg.reach: _attack(a)

func _move(dt: float, d: float) -> void:
	var a := absf(d); var h := game.hero; spr.face = 1 if d > 0 else -1; var near: float = cfg.reach * 0.8 if kind != "reaver" else 96.0
	var may: bool = rest <= 0 and game.may_attack(self) and h.state != "down"
	if kind in ["moth", "drifter", "toad", "shell"]:
		if kind == "shell" and goal_t > 0 and signf(d) != spr.face: spr.face = -spr.face # slow to turn: that is your chance
		elif kind == "shell": goal_t = 0.75
		_move_new(dt, d, may); return
	if may and a < cfg.reach and ground and (absf(h.position.y - position.y) < 60 or kind in ["spitter", "reaver"] or cfg.has("boss")): return _attack(a)
	# somewhere new to be: closer when it may attack, circling just out of reach when it may not
	if goal_t <= 0: goal_t = randf_range(0.5, 1.1); goal = (near if may and kind != "spitter" else randf_range(130, 200) if kind == "spitter" else randf_range(near + 24, near + 90)) * (-signf(d) if randf() < 0.88 or cfg.has("heavy") else signf(d))
	var to := h.position.x + (goal if not may or kind == "spitter" else -signf(d) * near * 0.8) - position.x; var v: float = cfg.speed * (1.0 if may else 0.75) * (1.0 + phase * 0.14)
	vel.x = move_toward(vel.x, signf(to) * v if absf(to) > 6 else 0.0, dt * 500)
	if absf(to) <= 6: goal_t = minf(goal_t, 0.12)
	if kind == "imp" and ground and h.position.y < position.y - 34 and a < 110 and randf() < dt * 2.4: vel.y = -390
	spr.play("run", 0.6 * cfg.speed / maxf(24, absf(vel.x)) if absf(vel.x) > 8 else 0.9, true, false) if absf(vel.x) > 8 else spr.play("idle", 0.9, true, false)

func d_() -> float: return game.hero.position.x - position.x
func _attack(a: float) -> void:
	hit = false; if not cfg.has("boss"): game.sfx.hit("warn", -6 if not mob else -14); if not cfg.has("boss") and not mob: game.glow.number(position + Vector2(0, -cfg.h - 8), "!", Elements.color(elem, 2), 16)
	match kind:
		"reaver": # near: it swings, twice. further off: it throws what it has in its other hand, or comes at you
			var f := spr.face; var dm: float = cfg.dmg * (1 + (level - 1) * 0.085); var cut := func(reach: float, k: float): game.sfx.hit("whoosh", 1, 0.7); game.glow.stroke("over" if k > 1 else "under", position + Vector2(spr.face * 10, -34), spr.face, elem, 0.8, 0.3); _bite(Rect2(position.x + (-6.0 if spr.face > 0 else -reach), position.y - 76, reach + 6, 80), dm * k)
			var throw_ := func(): var to := (game.hero.mid - mid).normalized(); spr.face = 1 if to.x > 0 else -1; game.sfx.hit("fire" if elem == "fire" else "splash" if elem == "water" else "leaf" if elem == "grass" else "gust", -2, 0.8); game.shoot({"p": mid + Vector2(spr.face * 22, -6), "v": to * 265, "elem": elem, "dmg": dm * 0.8, "mine": false, "r": 9, "life": 2.4})
			if a < 88: perform("swipeR", 1.05, [[0.42, func(): vel.x = f * 130; cut.call(84.0, 1.0)], [0.98, func(): perform("smash", 0.85, [[0.58, func(): vel.x = f * 150; game.shake(5); cut.call(92.0, 1.25)]])]])
			elif a < 150 and randf() < 0.45: perform("smash", 1.05, [[0.34, func(): vel = Vector2(clampf(d_() * 1.7, -330, 330), -210); ground = false], [0.62, func(): game.shake(6); game.sfx.hit("slam", -3); cut.call(92.0, 1.2)]])
			else: perform("spit", 1.35, [[0.46, throw_], [0.62, throw_], [0.78, throw_]] if level > 3 else [[0.5, throw_], [0.72, throw_]])
		"imp": _go("wind"); spr.play("windup", cfg.wind)
		"spitter": act = "spit"; _go("strike"); spr.play("spit", 0.95)
		"moth": act = "dive"; _go("strike"); spr.play("dive", 1.0); vel = Vector2(-spr.face * 60, -70)
		"drifter": act = "drop"; _go("strike"); spr.play("spit", 1.1)
		"toad": act = "hop"; _go("strike"); spr.play("leap", 1.0)
		"shell": act = "bash"; _go("strike"); spr.play("bash", 0.95)
		"brute": act = "smash"; _go("strike"); spr.play("smash", 1.15)
		"keeper":
			var opts := ["smash", "smash", "leap"] if a < 110 else ["leap", "vents", "closing"]
			if phase > 0: opts.append("vents")
			opts.erase(act); act = opts[randi() % opts.size()]; warn_(act); var dk: float = cfg.dmg * (1 + (level - 1) * 0.085) * 0.8
			if act in ["vents", "closing"]: call("pat_" + act, dk, "roar"); return
			_go("strike"); spr.play("smash", (1.2 if act == "leap" else 1.05) - 0.12 * phase); if act == "leap": vel = Vector2(clampf((game.hero.position.x - position.x) * 1.15, -300, 300), -400)
		"warden" when then_ != "": act = then_; then_ = ""; warn_(act); _go("strike"); spr.play("smash", 0.95 if act == "smash" else 1.1); if act == "leap": vel = Vector2(clampf((game.hero.position.x - position.x) * 1.15, -300, 300), -430)
		"warden":
			var opts := ["swipeR", "smash", "orbs"] if a < 96 else ["orbs", "leap", "smash"]
			if phase > 0: opts.append_array(["rain", "vents", "closing"])
			if phase > 1: opts.append("gap")
			opts.erase(act); act = opts[randi() % opts.size()]; warn_(act)
			if act in ["vents", "closing", "gap"]: var dd: float = cfg.dmg * (1 + (level - 1) * 0.085) * 0.8; call("pat_" + act, dd, "roar"); return
			_go("strike"); var q: float = 1.0 - phase * 0.1; spr.play({"orbs": "roar", "leap": "smash", "rain": "roar"}.get(act, act), {"swipeR": 0.85, "smash": 1.15, "orbs": 1.1, "leap": 1.2, "rain": 1.2}[act] * q)
			if act == "leap": vel = Vector2(clampf((game.hero.position.x - position.x) * 1.15, -300, 300), -430)

## Attacks land on the picture: `at` is how far through the move the blow comes.
func _strike(_dt: float) -> void:
	var f := spr.face; var g := game.glow; var h := game.hero; var k := spr.t; var dmg: float = cfg.dmg * (1 + (level - 1) * 0.085)
	if kind in ["moth", "drifter", "toad", "shell"]: _strike_new(k, dmg); return
	if act == "script": _perform(); return
	if kind == "imp": vel.x = move_toward(vel.x, 0, 8)
	elif kind == "reaver": vel.x = move_toward(vel.x, 0, 9)
	elif act != "leap" or ground and k > 0.5: vel.x = move_toward(vel.x, 0, 14)
	var at: float = {"spit": 0.7, "smash": 0.6, "swipeR": 0.42, "orbs": 0.42, "rain": 0.42, "leap": 0.6}.get(act, 0.25) if kind != "imp" else 0.25
	if not hit and k >= at:
		hit = true
		match act if kind != "imp" else "claw":
			"claw": g.slash(position + Vector2(f * 12, -26), 34, -1.4 if f > 0 else PI + 1.4, 0.8 if f > 0 else PI - 0.8, elem, 10, 0.2); game.sfx.hit("whoosh", -8, 1.4); _bite(Rect2(position.x + (0 if f > 0 else -54), position.y - 58, 54, 62), dmg)
			"spit": game.sfx.hit("splash" if elem == "water" else "leaf" if elem == "grass" else "gust" if elem == "wind" else Sfx.VOICE.get(elem, "fire"), -8); var to := (h.mid - mid); var T := clampf(absf(to.x) / 190, 0.4, 1.3); game.shoot({"p": mid + Vector2(f * 12, 0), "v": Vector2(to.x / T, to.y / T - 170 * T), "g": 340.0, "elem": elem, "dmg": dmg, "mine": false, "r": 6, "life": 3.0}); g.jet(mid + Vector2(f * 12, 0), Vector2(f, -0.4), elem, 8, 110)
			"smash": game.shake(8 if cfg.has("boss") else 5); game.sfx.hit("slam", -3); var R := 104 if cfg.has("boss") else 62; var x := position.x + f * R * 0.45; g.ring(Vector2(x, position.y), R * 0.7, elem, 0.4, 0.25); for i in range(-2, 3): g.spikes(Vector2(x + i * R * 0.24, position.y), elem, (40 if cfg.has("boss") else 24) - absi(i) * 6, 0.6)
			"swipeR": g.sweep({"fire": "claws", "water": "koi", "grass": "frond"}[elem], position + Vector2(f * 30, -50), f, elem, 1.25, 0.36); game.sfx.hit("whoosh", 0, 0.6); _bite(Rect2(position.x + (0 if f > 0 else -112), position.y - 112, 112, 116), dmg)
			"orbs":
				game.sfx.hit("roar", -4)
				for i in 5 + phase * 2: var a := -PI * (0.12 + 0.76 * i / (4 + phase * 2)); game.shoot({"p": position + Vector2(0, -86), "v": Vector2(cos(a), sin(a)) * 200, "g": 230.0, "elem": elem, "dmg": dmg * 0.7, "mine": false, "r": 7, "life": 4.0})
			"rain":
				game.sfx.hit("roar", -4)
				for i in 7: var x := h.position.x + (i - 3) * 62 + randf_range(-12, 12); game.warn_at(x, 26, 0.75 + i * 0.05, elem, dmg * 0.8)
			"leap": game.shake(11); game.sfx.hit("slam"); g.ring(position, 120, elem, 0.5, 0.25); game.wave(position, elem, dmg * 0.8)
		if act == "smash" and kind != "imp": var R2 := 108 if cfg.has("boss") else 78; _bite(Rect2(position.x + (-14 if f > 0 else -R2), position.y - 70, R2 + 14, 76), dmg * 1.2); if cfg.has("boss") and phase > 0: game.wave(position, elem, dmg * 0.7)
	if spr.done:
		rest = randf_range(cfg.rest[0], cfg.rest[1]) * (1 - phase * 0.12)
		if kind == "warden" and act in ["swipeR", "smash", "orbs"] and randf() < 0.3 + phase * 0.2: then_ = {"swipeR": "smash", "smash": "leap", "orbs": "leap"}[act]; rest = 0.1 # and without a breath, the next
		_go("move")

func _strike_new(k: float, dmg: float) -> void:
	var f := spr.face; var g := game.glow; var h := game.hero
	match act:
		"dive": # hangs back a moment, then straight at you, and up again
			if k < 0.34: vel = vel.move_toward(Vector2(-f * 40, -50), 12)
			elif not hit: hit = true; vel = (h.mid - mid).normalized() * 350; spr.face = 1 if vel.x > 0 else -1; game.sfx.hit("whoosh", -4, 1.5)
			elif k < 0.8:
				if randf() < 0.5: g.jet(mid, -vel.normalized(), elem, 1, 80, 0.4)
				if act != "" and mid.distance_to(h.mid) < 30: _bite(Rect2(position.x - 20, position.y - 38, 40, 44), dmg)
				if position.y > game.world.ground(position.x) - 8: vel.y = -120
			else: vel = vel.move_toward(Vector2(f * 60, -150), 24)
		"drop":
			vel.x = move_toward(vel.x, 0, 4)
			if not hit and k > 0.66:
				hit = true; game.sfx.hit("splash" if elem == "water" else "leaf" if elem == "grass" else "gust" if elem == "wind" else Sfx.VOICE.get(elem, "fire"), -7)
				for i in 3: game.shoot({"p": mid + Vector2((i - 1) * 8, 12), "v": Vector2((i - 1) * 46 + clampf(h.position.x - position.x, -40, 40), 40), "g": 330.0 if elem != "grass" else 120.0, "elem": elem, "dmg": dmg, "mine": false, "r": 6, "life": 3.0})
		"hop":
			if k < 0.3: vel.x = move_toward(vel.x, 0, 20)
			elif not hit: hit = true; ground = false; vel = Vector2(clampf((h.position.x - position.x) * 1.35, -300, 300), -400); game.sfx.hit("whoosh", -3, 0.8)
			elif ground and k > 0.42 and act != "": act = ""; vel.x = 0; game.shake(4); game.sfx.hit("slam", -6); g.ring(position, 46, elem, 0.35, 0.25); g.burst(position, elem, 14, 140, 60); _bite(Rect2(position.x - 42, position.y - 44, 84, 50), dmg)
		"bash":
			if k > 0.48 and k < 0.8:
				vel.x = f * 330 * (1 - (k - 0.48) * 1.6); if not hit: _bash(dmg)
			else: vel.x = move_toward(vel.x, 0, 26)
	if spr.done and (ground or cfg.has("fly") or kind == "shell"): rest = randf_range(cfg.rest[0], cfg.rest[1]); _go("move")

func _bash(dmg: float) -> void:
	var box := Rect2(position.x + (0 if spr.face > 0 else -42), position.y - 76, 42, 78)
	if box.has_point(game.hero.mid) or box.intersects(Rect2(game.hero.position.x - 9, game.hero.position.y - game.hero.kit.tall, 18, game.hero.kit.tall)): hit = true; _bite(box, dmg); game.sfx.hit("punch", -4, 0.7)

func _bite(box: Rect2, dmg: float) -> void:
	if box.intersects(Rect2(game.hero.position.x - 9, game.hero.position.y - game.hero.kit.tall, 18, game.hero.kit.tall)): game.hero.hurt(dmg, position.x, elem)

func hold(secs: float) -> void:
	if cfg.has("boss"): secs *= 0.3
	held = maxf(held, secs * (1 + game.mods.hold)); if state in ["wind", "strike"]: act = ""
	_go("move"); reel()

## Take damage. Heavy blows and light foes flinch; big ones only shrug.
func take(dmg: float, push: float, heavy: bool, from_x: float) -> void:
	last_ = mark; hp -= dmg; bar = 2.5; spr.flash = 1; spr.squash = 0.1
	var dir := signf(position.x - from_x); if dir == 0: dir = 1
	if hp <= 0: return die(dir)
	if cfg.has("boss"):
		if not broken: poise += dmg / top * 100.0 * (1.5 if heavy else 1.0); if poise >= 15.0 + 4.0 * phase: _break()
		_turn(); vel.x += dir * push * 0.05; return
	if held <= 0 and (heavy or not cfg.has("heavy")) and not (cfg.has("heavy") and state == "strike"): _go("hurt"); spr.play("hurt", 0.28)
	vel.x = dir * push * (0.4 if cfg.has("heavy") else 1.0); if heavy and not cfg.has("heavy"): vel.y = -110

## Off its balance: it cannot act, and everything lands half as hard again.
func _break() -> void: poise = 0; broken = true; ev = []; act = ""; _go("move"); held = HOLD; reel(); vel = Vector2.ZERO; game.stop(0.16); game.shake(14); game.lens.shock(3); game.sfx.hit("slam", 2); game.sfx.hit("gate", 2, 1.4); game.glow.burst(mid, Color("ffe9a8"), 46, 280, 50, 5, 0.8)
func reel() -> void: spr.play("stunned", 0.9, true)

## The boss wears one element at a time, and changes when it is hurt enough.
func _turn() -> void:
	if kind == "keeper": # half gone: it stops being patient, and calls for help
		if phase == 0 and hp < top * 0.5: phase = 1; game.sfx.hit("roar", 2, 0.8); game.shake(12); game.lens.shock(3); game.hud.shout("IT WAKES", elem); for i in 4: game.later(i * 0.15, func(): game.spawn("imp", elem, position.x + (i - 1.5) * 90, level).thin(Horde.MOB))
		return
	var p := 0 if hp > top * 0.68 else 1 if hp > top * 0.34 else 2
	if p == phase: return
	phase = p; elem = Elements.BASE[(Elements.BASE.find(elem) + 1) % 3]; mark = ""; held = 0; spr.tint = Color(0, 0, 0, 0); var f := spr.face; spr.setup("warden_" + elem); spr.face = f; act = "orbs"; hit = false; _go("strike"); spr.play("roar", 1.3); game.shake(12); game.sfx.hit("transform", -4, 1.4); game.flash(0.3, Elements.color(elem, 2)); game.glow.pillar(position, elem, 0.8, 50); game.title_text("THE WARDEN WEARS " + {"fire": "FIRE", "water": "WATER", "grass": "THE GREEN"}[elem], elem)

func die(dir: float) -> void:
	state = "dead"; held = 0; spr.tint = Color(0, 0, 0, 0); mark = ""; spr.play("fall", 0.55); vel = Vector2(dir * 130, -130); game.sfx.hit("foedie"); game.glow.burst(mid, elem, 30, 190, 40, 4, 0.8); game.glow.ring(mid, 34, elem, 0.4); game.slain(self)
