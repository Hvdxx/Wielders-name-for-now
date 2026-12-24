class_name Hero
extends Node2D
## The three heroes as one player: whoever is out front, their moves, and what they become.

var game: Game
var spr := PixelSprite.new()
var team := []          ## {id, hp, max, cd, down} per hero
var now := 0
var vel := Vector2.ZERO
var ground := true
var jumps := 0
var state := "free"     ## free, attack, dash, hurt, change, down
var act := {}           ## the move being made
var act_t := 0.0
var landed := false
var chain := 0
var chain_t := 0.0
var dash_cd := 0.0
var swap_cd := 0.0
var safe := 0.0         ## seconds nothing can touch you
var surge := 0.0        ## 0..100: the giant form
var form := 0.0         ## seconds left as a giant
var drop := 0.0
var queued := ""
var queue_t := 0.0
var step_t := 0.0
var last_safe := Vector2.ZERO
var sprint := false     ## riding the element
var latch := false      ## sprinting by a double tap or a thumb, until you let go of the direction
var tap_x := 0.0
var tap_t := 0.0
var was_x := 0.0
var coyote := 0.0       ## a moment after an edge in which a jump still counts
var tumble := 0.0       ## the somersault of the second jump
var sink := 0.0         ## the picture eases up and down steps the body takes at once
var stride := 0.0
var melt := 0.0         ## 0..1: how far the body has turned into the element itself
var rush_t := 0.0
var ride: Ride: get = _ride
func _ride() -> Ride: return game.ride

var id: String: get = _id
func _id() -> String: return team[now].id
var kit: Dictionary: get = _kit
func _kit() -> Dictionary: return Kit.HEROES[team[now].id]
var elem: String: get = _elem
func _elem() -> String: return Elements.EVOLVED[kit.elem] if form > 0 else kit.elem
var mid: Vector2: get = _mid
func _mid() -> Vector2: return position + Vector2(0, -44 if form > 0 else -kit.tall * 0.5)

var auras := []
func setup(g: Game, who: String) -> void:
	game = g; add_child(spr); auras = Aura.pair(self, spr); join(who); spr.setup(id)

## Someone joins: at first you are alone, and the Braided Stone brings the other two.
func join(who: String) -> void: team.append({"id": who, "hp": 1.0, "max": 1.0, "cd": 0.0, "down": false})

func want(what: String) -> void: queued = what; queue_t = 0.22 # pressed a little early still counts

## Sprinting: keep the dash held, or tap a direction twice. It lasts as long as you keep going.
func _gait(dt: float, move: float) -> void:
	tap_t -= dt
	if move != 0 and was_x == 0:
		if tap_t > 0 and tap_x == move: latch = true
		tap_x = move; tap_t = 0.26
	if move == 0: latch = false
	elif game.input.get("dash", false) and game.touch.on: latch = true
	was_x = move
	var on: bool = move != 0 and (latch or game.input.get("hold_dash", false)) and state in ["free", "dash"]
	if on and not sprint and state == "free": _ignite()
	if state != "dash": sprint = on

func _ignite() -> void:
	ride.start(elem, 1 if game.input.x > 0 else -1); game.tip("sprint"); if form > 0: return
	melt = 1.0; _dust(12)
	game.lens.wave(mid, 70, 3, 0.3); game.sfx.hit({"fire": "wildfire", "water": "splash", "grass": "roots"}[elem], -7, 1.25); game.glow.ring(position + Vector2(0, -20), 30, elem, 0.3, 1.0); game.glow.jet(position + Vector2(0, -18), Vector2(-spr.face, -0.15), elem, 16, 230, 0.6)

func tick(dt: float) -> void:
	for m in team: m.cd = maxf(0, m.cd - dt)
	dash_cd -= dt; swap_cd -= dt; safe -= dt; chain_t -= dt; queue_t -= dt; drop -= dt
	if chain_t <= 0: chain = 0
	var inp: Dictionary = game.input; var move: float = inp.x
	for k in ["jump", "attack", "skill", "dash", "form"]:
		if inp.get(k, false): want(k)
	if state != "down" and state != "change":
		for i in team.size():
			if inp.get("hero%d" % (i + 1), false): swap(i)
		if inp.get("next", false): swap(_near(1))
		if inp.get("prev", false): swap(_near(-1))
	if form > 0:
		form -= dt
		if form <= 0 and state != "change": _shrink()
	var speed: float = Kit.TITAN.speed if form > 0 else kit.speed
	match state:
		"free":
			var top: float = speed if not sprint else Kit.TITAN.rush if form > 0 else kit.rush
			var turn := move != 0 and signf(vel.x) == -move and absf(vel.x) > speed * 1.05
			if turn and ground and form <= 0: _skid(move)
			else:
				vel.x = move_toward(vel.x, move * top, dt * (1500 if absf(vel.x) < speed or move == 0 else 1000) * (1.0 if ground else 0.7))
				if move != 0: spr.face = 1 if move > 0 else -1
			if queue_t > 0: _begin(queued)
		"attack":
			act_t += dt / act.len; vel.x = move_toward(vel.x, move * speed * 0.4 if act.get("step", 0) >= 0 else 0.0, dt * (520 if not act.has("rush") else 300))
			if queue_t > 0 and queued == "dash" and dash_cd <= 0 or queue_t > 0 and queued == "jump" and landed: state = "free"; _begin(queued)
			if state == "attack" and not ground: vel.y = minf(vel.y, 60)
			if state != "attack": pass
			elif not landed and act_t >= act.at: landed = true; _land()
			if state != "attack": pass
			elif act_t >= minf(0.96, act.at + 0.26) and queue_t > 0: state = "free"; _begin(queued)
			elif act_t >= 1: state = "free"
		"dash":
			act_t += dt / 0.2; vel = Vector2(spr.face * (410 - (410 - (kit.rush if sprint else speed)) * act_t), 0)
			if queue_t > 0 and queued == "attack" and act_t > 0.35: sprint = true; state = "free"; _begin(queued)
			elif queue_t > 0 and queued == "jump" and act_t > 0.35: state = "free"; _begin(queued)
			if int(act_t * 5) != int((act_t - dt / 0.2) * 5): game.glow.ghost(spr, elem)
			if state == "dash" and act_t >= 1: state = "free"
		"skid":
			act_t += dt / 0.17; vel.x = move_toward(vel.x, 0, dt * 2100)
			if randf() < dt * 60: game.lit.jet(position + Vector2(-spr.face * -10, -2), Vector2(-spr.face * -1, -0.7), Color("8a8878"), 1, 110)
			if queue_t > 0: state = "free"; _begin(queued)
			elif act_t >= 1: state = "free"; vel.x = move * speed; if move != 0: spr.face = 1 if move > 0 else -1
		"hurt":
			act_t += dt / 0.3; vel.x = move_toward(vel.x, 0, dt * 500)
			if act_t >= 1: state = "free"
		"change":
			act_t += dt; vel = Vector2.ZERO
			if act_t >= 1.15: _grow()
		"down": vel.x = move_toward(vel.x, 0, dt * 400)
	_gait(dt, move)
	if state != "dash" and state != "change": vel.y = minf(560, vel.y + (1020.0 if vel.y > 50 else 620.0 if vel.y > -60 and inp.get("hold_jump", false) else 980.0 if inp.get("hold_jump", false) or hopping else 1700.0) * dt) # a little float at the top
	_travel(dt); _show(dt, speed)

## The picture: which pose, how it sits on the ground, and what carries it.
func _show(dt: float, speed: float) -> void:
	var fast := sprint and state in ["free", "dash"] and form <= 0
	if fast and ride.elem != elem: ride.start(elem, spr.face)
	ride.step(position, fast and (state == "free" or act_t > 0.4), dt); game.sfx.rush(kit.elem if fast else "")
	melt = move_toward(melt, 1.0 if state == "dash" else 0.0, dt * (14.0 if state == "dash" else 5.0)); spr.tint = Color(Elements.color(elem, 2), melt * 0.92)
	for a in auras: a.tick(dt, elem, ground and absf(vel.x) < 12 and state == "free", state not in ["down", "change", "dash"] and not fast, 1.7 if form > 0 else 1.0, 100.0 if form > 0 else kit.tall)
	_air(fast)
	tumble -= dt; sink = lerpf(sink, 0.0, 1.0 - exp(-20.0 * dt)); spr.position.y = roundf(sink * 4) / 4 - ride.lift()
	if state == "free":
		var v := absf(vel.x)
		if form > 0: spr.play("run", 0.8 * speed / maxf(60, v), true, false) if v > 12 and ground else spr.play("idle", 1.1, true, false)
		elif not ground and tumble > 0: spr.play("roll", 0.4, false, false)
		elif sprint and (ground or elem != "fire" or absf(vel.y) < 120): spr.play("sprint", 0.44 * kit.rush / maxf(120, v) if elem == "fire" else 0.62, true, false)
		elif not ground: spr.hold("air", inverse_lerp(-330.0, 260.0, vel.y))
		elif v > 12: spr.play("run", 0.56 * speed / maxf(60, v), true, false)
		elif spr.move != "land" or spr.done: spr.play("idle", 1.1, true, false)
		if ground and v > 12: _steps(dt)
	if sprint and state == "free": _wake(dt)
	spr.tick(dt); spr.modulate.a = 0.55 if safe > 0 and state in ["free", "attack"] and form <= 0 and fmod(safe, 0.12) < 0.06 else 1.0

var hopping := false    ## going over a step by yourself, not a jump
## What this hero does to the air itself.
func _air(fast: bool) -> void:
	var L := game.lens; var f := spr.face
	if elem == "fire" and (fast or state == "attack"): L.warp(mid + Vector2(-f * 34 if fast else f * 24, -4), Vector2(74, 34) if fast else Vector2(40, 34), 1.7, "heat")
	elif elem == "water" and (fast or state == "attack"): L.warp(position + Vector2(-f * 24 if fast else f * 40, -14 if fast else -26), Vector2(80, 26) if fast else Vector2(56, 40), 1.8, "water")
	elif elem == "cold" and form > 0: L.warp(mid, Vector2(70, 70), 0.8, "water")

func _travel(dt: float) -> void:
	var y0 := position.y; var dx := vel.x * dt; var x := clampf(game.slide(position, dx, 7), game.left + 14, game.right - 14)
	if x == position.x and absf(dx) > 0.01 and (ground or state == "dash") and state in ["free", "dash", "attack"] and position.x > game.left + 15 and position.x < game.right - 15: # a step in the way: clear it without breaking stride
		var up: float = position.y - game.world.ground(position.x + signf(dx) * 12)
		if up > 0 and up <= 52: vel.y = -sqrt(2 * 980 * (up + 9)); ground = false; hopping = true; if state == "dash": state = "free"
	position.x = x; position.y += vel.y * dt; coyote -= dt
	var was := ground; ground = false; var f := game.floor_at(position.x, y0, drop > 0)
	if vel.y >= 0 and (position.y >= f or was and f - y0 < (34 if sprint else 18) and drop <= 0): # runs down small steps too
		if was: sink += y0 - f
		position.y = f; ground = true; jumps = 0; hopping = false; coyote = 0.1; last_safe = position; tumble = 0
		if not was and vel.y > 220:
			spr.squash = 0.12; game.lit.burst(position, Color("8a8878"), 6, 50, 10, 2, 0.3)
			if form <= 0 and state == "free" and absf(vel.x) < 40: spr.play("land", 0.2)
		if not was and form > 0 and vel.y > 200: game.shake(4); game.sfx.hit("slam", -8)
		vel.y = 0

func _steps(dt: float) -> void:
	step_t -= dt
	if step_t <= 0 and not sprint: step_t = 0.24 if form <= 0 else 0.36; game.lit.burst(position, Color("6b6a5e"), 2 if form <= 0 else 8, 26, 14, 2, 0.3); if form > 0: game.shake(1.6)

## What a sprint leaves behind: sparks, spray and seeds, and marked ground that reacts like any other.
func _wake(dt: float) -> void:
	var f := spr.face; var g := game.glow; stride += absf(vel.x) * dt; rush_t += dt
	if form > 0:
		if stride > 26: stride = 0; game.shake(1.5); g.spikes(position + Vector2(-f * 20, 0), elem, randf_range(18, 40), 0.5, 7) if elem != "storm" else g.bolt(position + Vector2(-f * 70, randf_range(-70, -10)), mid + Vector2(0, randf_range(-20, 20)), "storm", 0.2)
		if rush_t > 0.07: rush_t = 0; g.ghost(spr, elem)
		return
	match elem:
		"fire": if randf() < dt * 50: g.jet(position + Vector2(-f * 18, -28), Vector2(-f, -0.1), "fire", 1, 200, 0.4, -40)
		"water": if randf() < dt * 60: g.jet(position + Vector2(f * randf_range(-30, 18), -14), Vector2(-f * 0.7, -1), "water", 1, 130, 0.5, 420)
		"grass": if randf() < dt * 26: g.burst(position + Vector2(-f * randf_range(0, 60), -14), "grass", 1, 40, 30, 3, 0.9, 40)
	if rush_t > 0.09: rush_t = 0; g.ghost(spr, elem)
	if stride > 96 and ground: stride = 0; game.trail(position + Vector2(-f * 24, 0), Elements.MARK[elem])

## The ground kicked up behind a hard start, a leap or a landing.
func _dust(n: int) -> void:
	if not ground: return
	for i in n: var v := randf_range(20, 120); game.lit.bits.append([position.x - spr.face * randf_range(0, 10), position.y - 3, -spr.face * v, randf_range(-44, -4), 0.5, 0.5, randf_range(3, 8), Color("8f9088"), -20.0, 3.4])

func _skid(to: float) -> void: state = "skid"; act_t = 0; spr.face = 1 if to < 0 else -1; spr.play("skid", 0.17); sprint = false; game.sfx.hit("dash", -8, 0.7); game.glow.jet(position + Vector2(spr.face * 8, -4), Vector2(spr.face, -0.5), elem, 14, 190, 0.5)

func _begin(what: String) -> void:
	queue_t = 0
	match what:
		"jump":
			if game.input.get("down", false) and ground and position.y < game.world.ground(position.x) - 4: drop = 0.22; return
			if ground or coyote > 0 or jumps < 1:
				if not ground and coyote <= 0: jumps += 1; tumble = 0.4 if form <= 0 else 0.0; game.glow.ring(position, 20, elem, 0.25, 0.4); game.glow.jet(position, Vector2(0, 1), elem, 8, 140, 0.8)
				_dust(6); vel.y = -372; ground = false; hopping = false; coyote = 0; spr.squash = -0.14; game.sfx.hit("whoosh", -9, 1.2)
		"attack":
			if sprint and form <= 0: _do(kit.rush_hit.duplicate(), "attack"); sprint = false; game.sfx.hit("dash", -2); return
			var c: Array = Kit.TITAN.combo if form > 0 else kit.combo; _do(c[chain % c.size()].duplicate(), "attack"); chain += 1; chain_t = act.len + 0.45
		"skill":
			if team[now].cd > 0: return
			var s: Dictionary = (Kit.TITAN.skill if form > 0 else kit.skill).duplicate(); s.skill = true; team[now].cd = s.cd * (1 - minf(0.6, game.mods.skill)); _do(s, "attack")
		"dash":
			if dash_cd > 0: return
			if game.input.x != 0: spr.face = 1 if game.input.x > 0 else -1
			state = "dash"; act_t = 0; dash_cd = 0.55 / (1 + game.mods.dash); safe = maxf(safe, 0.26); game.sfx.hit("dash", -3)
			if form <= 0: spr.play("dash", 0.2)
			_dust(8); game.glow.jet(mid, Vector2(-spr.face, 0), elem, 14, 190, 0.35, 0)
		"form":
			if form > 0 or surge < 100: return
			if game.mods.can_form <= 0: hint_form(); return
			state = "change"; act_t = 0; sprint = false; safe = 2.4; surge = 0; spr.play("transform", 1.15); game.begin_change(self)

func hint_form() -> void: game.title_text("LEARN " + kit.form + " FIRST", Elements.EVOLVED[kit.elem])

func _do(a: Dictionary, s: String) -> void:
	act = a; state = s; act_t = 0; landed = false; spr.play(a.move, a.len); var go: float = a.get("step", 0) * (2.2 if ground else 1.4); vel.x = spr.face * (go if go < 0 else maxf(go, minf(absf(vel.x), 240) * 0.75)); game.sfx.hit("whoosh", -7, 0.8 if form > 0 else 1.0)

## The moment a move connects.
func _land() -> void:
	var f := spr.face; var e := elem; var dmg: float = act.dmg * (1 + game.mods.dmg) * game.might(); var g := game.glow; if act.get("skill", false): dmg *= 1 + game.mods.power
	if act.get("skill", false):
		if form > 0: _titan_skill(dmg)
		else: _skill(dmg)
		return
	if act.has("rush"): _rush(dmg); return
	if act.has("seeds"):
		game.sfx.hit("leaf")
		for i in act.seeds: game.shoot({"p": position + Vector2(f * 20, -25), "v": Vector2(f * 330, 0).rotated((i - (act.seeds - 1) / 2.0) * 0.16), "elem": e, "dmg": dmg, "mine": true, "r": 7, "push": act.push, "life": 0.9 * (1 + game.mods.reach)})
		g.jet(position + Vector2(f * 20, -26), Vector2(f, 0), e, 6, 90); return
	var big := form > 0; var r: float = act.reach * (1 + game.mods.reach); var c := position + Vector2(f * r * 0.12, -44 if big else -27)
	game.sfx.hit({"fire": "fire", "water": "splash", "cold": "freeze", "storm": "thunder", "diamond": "crystal"}.get(e, "leaf"), -6 if not act.get("heavy", false) else -2)
	match act.move:
		"punch1", "punch2": g.slash(c, r * 0.72, -0.9 * f if act.move == "punch1" else 0.8 * f, 0.7 * f if act.move == "punch1" else -0.8 * f, e, 15) if f > 0 else g.slash(c, r * 0.72, PI + (0.9 if act.move == "punch1" else -0.8), PI + (-0.7 if act.move == "punch1" else 0.8), e, 15); g.jet(c + Vector2(f * r * 0.5, 0), Vector2(f, -0.1), e, 9, 150)
		"kick": g.slash(c, r * 0.86, _a(1.5), _a(-1.3), e, 24, 0.3); g.jet(c + Vector2(f * r * 0.7, 0), Vector2(f, -0.3), e, 22, 230, 0.7)
		"whip1": g.slash(c, r * 0.86, _a(-2.2), _a(0.6), e, 12, 0.3); g.jet(c + Vector2(f * r * 0.8, 8), Vector2(f, -0.5), e, 10, 120, 0.8, 300)
		"whip2": g.slash(c, r * 0.86, _a(1.1), _a(-1.7), e, 12, 0.3); g.jet(c + Vector2(f * r * 0.7, -14), Vector2(f, -0.8), e, 10, 120, 0.8, 300)
		"spin": g.slash(c, r * 0.9, _a(-2.6), _a(3.2), e, 17, 0.38); g.burst(c, e, 22, 170, 30, 3, 0.5)
		"smash":
			game.shake(9); game.sfx.hit("slam"); g.ring(position + Vector2(f * 40, 0), r, e, 0.45, 0.25)
			for i in range(-3, 4): g.spikes(Vector2(position.x + f * 40 + i * 28, position.y), e, 52 - absi(i) * 9, 0.7, 10)
		_: g.slash(c, r * 0.8, _a(-1.7), _a(1.0), e, 30, 0.32) if act.move == "swipeR" else g.slash(c, r * 0.8, _a(1.2), _a(-1.6), e, 30, 0.32); g.jet(c + Vector2(f * r * 0.6, 0), Vector2(f, -0.2), e, 16, 220, 0.7)
	var box := Rect2(position.x - (r if act.get("both", false) else 14.0) if f > 0 else position.x - r, position.y - (112 if big else 66), r + (r if act.get("both", false) else 14.0), 124 if big else 82)
	game.strike(box, dmg, e, act.push, act.get("heavy", false), position.x)

## A blow thrown out of a sprint: everything that carried them goes on without them.
func _rush(dmg: float) -> void:
	var f := spr.face; var g := game.glow; game.shake(6); var c := position + Vector2(f * 34, -26); game.lens.wave(c, 90, 4, 0.35)
	match elem:
		"fire": game.sfx.hit("fire", 1); g.slash(c, 40, _a(1.3), _a(-1.4), "fire", 26, 0.32); g.jet(c, Vector2(f, -0.1), "fire", 34, 330, 0.45); g.ring(c, 46, "fire", 0.35)
		"water":
			game.sfx.hit("splash", 2)
			for i in 7: game.later(i * 0.03, func(): var x := position.x + f * (18 + i * 14); g.jet(Vector2(x, game.floor_at(x, position.y - 6)), Vector2(f * 0.5, -1), "water", 8, 230 - i * 14, 0.25, 420))
		"grass":
			game.sfx.hit("roots", 2)
			for i in 6: game.later(i * 0.03, func(): var x := position.x + f * (22 + i * 17); g.spikes(Vector2(x, game.floor_at(x, position.y - 6)), "grass", 26 + i * 7, 0.7))
	var r: float = act.reach * (1 + game.mods.reach); game.strike(Rect2(position.x - 14 if f > 0 else position.x - r, position.y - 70, r + 14, 82), dmg, elem, act.push, true, position.x)

func _a(x: float) -> float: return x if spr.face > 0 else PI - x

func _skill(dmg: float) -> void:
	var f := spr.face; var g := game.glow
	match id:
		"ashka": # a road of flame that runs along the ground and keeps burning
			game.sfx.hit("wildfire", -3); game.shake(4); game.lens.wave(position + Vector2(f * 30, -20), 110, 4, 0.4)
			for i in 14: game.later(i * 0.08, func(): for n in 3: game.heat.append([Vector2(position.x + f * (60 + n * 50), position.y - 34), 0.1]))
			for i in 6: game.later(i * 0.05, func():
				var p := Vector2(position.x + f * (34 + i * 30), game.floor_at(position.x + f * (34 + i * 30), position.y - 6)); g.jet(p, Vector2(0, -1), "fire", 16, 190, 0.5, -40); g.ring(p, 20, "fire", 0.3, 0.5); game.strike(Rect2(p.x - 19, p.y - 62, 38, 66), dmg, "fire", 110, true, position.x); if i % 2 == 1: game.patch(p, "burning", 34))
		"maren": # a wall of water bursts up round her and leaves the ground wet
			game.sfx.hit("splash", 2); game.sfx.hit("whoosh", 0, 0.7); game.shake(5); game.lens.wave(position + Vector2(0, -20), 170, 7, 0.65); game.later(0.12, func(): game.lens.wave(position + Vector2(0, -20), 130, 4, 0.5)); g.ring(position, 100, "water", 0.5, 0.3)
			for i in range(-4, 5): g.jet(position + Vector2(i * 20, 0), Vector2(i * 0.1, -1), "water", 9, 250 - absi(i) * 22, 0.2, 420)
			game.strike(Rect2(position.x - 98, position.y - 86, 196, 98), dmg, "water", 260, true, position.x); game.patch(position + Vector2(-46, 0), "wet", 48); game.patch(position + Vector2(46, 0), "wet", 48)
		"linden": # roots older than the wood take hold of everyone ahead
			game.sfx.hit("roots", 2); game.shake(4); game.lens.wave(position + Vector2(f * 80, 0), 120, 4, 0.5)
			for i in 34: var x := position.x + f * randf_range(0, 170); g.bits.append([x, position.y - randf_range(0, 20), f * randf_range(10, 60), randf_range(-90, -30), 1.4, 1.4, 3.0, "grass", 34.0, 1.2])
			for i in 7: game.later(i * 0.035, func(): var x := position.x + f * (26 + i * 21); g.spikes(Vector2(x, game.floor_at(x, position.y - 6)), "grass", 34 + 8 * (i % 3), 1.0); g.burst(Vector2(x, position.y), "grass", 4, 80, 50, 3))
			game.strike(Rect2(position.x + (10 if f > 0 else -176), position.y - 60, 166, 72), dmg, "grass", 20, true, position.x, "hold"); game.patch(position + Vector2(f * 60, 0), "rooted", 44); game.patch(position + Vector2(f * 130, 0), "rooted", 44)

func _titan_skill(dmg: float) -> void:
	var g := game.glow; game.shake(12); game.title_text(kit.power, elem); game.lens.shock(3); game.lens.wave(mid, 300 if elem != "cold" else 260, 9 if elem != "cold" else -8, 0.8); game.sfx.hit("roar", -2)
	match elem:
		"cold": # every bit of heat nearby comes home, and what is left stands frozen
			game.sfx.hit("freeze", 3)
			for i in 40: var a := randf() * TAU; var d := randf_range(80, 220); var p := mid + Vector2(cos(a), sin(a) * 0.6) * d; g.bits.append([p.x, p.y, -cos(a) * d * 2.6, -sin(a) * d * 1.6, 0.4, 0.4, 3.0, "fire", 0.0, 0.0])
			g.ring(mid, 230, "cold", 0.6); for foe in game.foes.duplicate(): if absf(foe.position.x - position.x) < 260: foe.freeze(3.0); game.hurt(foe, dmg * 0.6, "cold", 0, true, position.x)
		"storm":
			var n := 0
			for i in 9: game.later(i * 0.09, func():
				var t: Array = game.foes.filter(func(q): return absf(q.position.x - position.x) < 330); var p: Vector2 = t[i % t.size()].position if t.size() else position + Vector2(randf_range(-200, 200), 0)
				g.bolt(Vector2(p.x + randf_range(-40, 40), p.y - 330), p); g.burst(p, "storm", 14, 150); g.ring(p, 34, "storm", 0.3, 0.4); game.sfx.hit("thunder", -3); game.shake(5); game.flash(0.12, Elements.color("storm", 2))
				if t.size(): game.hurt(t[i % t.size()], dmg * 0.42, "storm", 60, true, p.x))
		"diamond":
			game.sfx.hit("crystal", 3); game.sfx.hit("slam")
			for i in range(1, 9): game.later(i * 0.05, func():
				for s in [-1, 1]: var x: float = position.x + s * (24 + i * 27); g.spikes(Vector2(x, game.floor_at(x, position.y - 6)), "diamond", 46 + 34 * randf(), 1.1, 11); g.burst(Vector2(x, position.y), "diamond", 5, 120, 80); game.strike(Rect2(x - 15, position.y - 96, 30, 104), dmg * 0.8, "diamond", 80, true, position.x))

func _grow() -> void:
	form = Kit.TITAN.time + game.mods.form; game.tips.form = true; state = "free"; spr.setup(kit.titan); spr.squash = -0.3; safe = 1.0; chain = 0; team[now].cd = 0; team[now].hp = minf(team[now].max, team[now].hp + team[now].max * 0.25); game.end_change(self)

func _shrink() -> void:
	form = 0; var f := spr.face; spr.setup(id); spr.face = f; state = "free"; safe = 1.2; game.glow.burst(mid, Elements.EVOLVED[kit.elem], 40, 190, 30, 4, 0.7); game.sfx.hit("swap", 0, 0.7)

func _near(d: int) -> int:
	for i in range(1, team.size()): var k := posmod(now + d * i, team.size()); if not team[k].down: return k
	return now

## Trade places. The one who arrives lands a blow of their element, so a swap is a combo.
func swap(i: int, forced := false) -> void:
	if i == now or i >= team.size() or team[i].down or form > 0 or (swap_cd > 0 and not forced): return
	game.glow.ghost(spr, elem); var f := spr.face; now = i; game.refresh(); spr.setup(id); spr.face = f; spr.squash = -0.2; state = "free"; swap_cd = 0.7; chain = 0; safe = maxf(safe, 0.25)
	game.sfx.hit("swap", -2); game.glow.ring(mid, 44, elem, 0.35); game.glow.burst(mid, elem, 24, 170, 20, 3, 0.5); game.tip("swap")
	if not forced: game.strike(Rect2(position.x - 48, position.y - 62, 96, 72), 8.0 * (1 + game.mods.dmg) * game.might(), elem, 90, false, position.x)

func hurt(dmg: float, from_x: float, e: String) -> void:
	if safe > 0 or state in ["down", "change", "dash"] or game.god: return
	var m := Elements.matchup(e, kit.elem); dmg *= m * (0.4 if form > 0 else 1.0); var me: Dictionary = team[now]; me.hp -= dmg; game.stats.hurt += dmg; safe = 0.7; spr.flash = 1; game.sfx.hit("hurt"); game.shake(5); game.stop(0.07); game.lit.number(mid + Vector2(0, -24), str(int(ceil(dmg))), Color("ff8a78"), 12); game.glow.burst(mid, e, 10, 130)
	if form <= 0: state = "hurt"; act_t = 0; sprint = false; latch = false; spr.play("hurt", 0.3); vel = Vector2(signf(position.x - from_x) * 170, -120)
	if me.hp > 0: return
	me.hp = 0; me.down = true
	if form > 0: form = 0; spr.setup(id)
	var k := _near(1)
	if k != now: game.title_text(kit.name + " IS DOWN", kit.elem); swap(k, true); safe = 1.6; surge = minf(100, surge + 25)
	else: state = "down"; spr.play("fall", 0.6); game.lose()
