class_name Hero
extends Node2D
## The heroes as one player: whoever is out front, their moves, and what they become.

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
var surge := 0.0        ## 0..100: how near they are to letting go
var form := 0.0         ## seconds left with nothing held back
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
var kin: String: get = _kin ## the element they were born to, whatever it has become
func _kin() -> String: return kit.elem
var mid: Vector2: get = _mid
func _mid() -> Vector2: return position + Vector2(0, -kit.tall * 0.5)
var way: Dictionary: get = _way
func _way() -> Dictionary: return Kit.FORM[id]
func _speed() -> float: return kit.speed * _blown() * (way.speed if form > 0 else 1.0) * (1 + game.mods.speed)
func _blown() -> float: return 1.0 + 0.16 * game.weather.k if kin == "wind" and game.weather.kind == "gale" else 1.0 # a gale at his back
func _pace() -> float: return kit.rush * _blown() * (way.rush if form > 0 else 1.0) * (1 + game.mods.speed)

var aloft := false      ## carried through the air by the element
var fuel := 1.0         ## Ashka only: how much heat she has left to fly on
var spent := false
var swell := 0.0        ## Maren only: how high her wave stands
var perch := 0.0        ## Linden only: where his root is holding him
var slack := 0.0        ## how long since Maren last pushed on
var turning := 0.0      ## coming about in mid-air
var lean := 0.0
var shield := 0.0      ## what Maren's bubble can still take
var edge_t := 0.0      ## a string's last blow gives something more, but not every instant
var auras := []
func setup(g: Game, who: String) -> void:
	game = g; add_child(spr); wall.texture = load("res://assets/sprites/guards.png"); wall.game = g; wall.foot = 104.0; wall.material = PixelSprite.plain_; wall.visible = false; wall.z_index = 1; add_child(wall); board.texture = load("res://assets/sprites/leaf.png"); board.region_enabled = true; board.centered = false; board.offset = Vector2(-66, -34); board.visible = false; add_child(board); board.z_index = 0; auras = Aura.pair(self, spr); join(who); arm = Arms.held(id, Save.run); spr.setup(look())

## Someone joins: at first you are alone, and the Braided Stone brings the other two.
func join(who: String) -> void: team.append({"id": who, "hp": 1.0, "max": 1.0, "cd": 0.0, "down": false, "arts": {"low": 0.0, "high": 0.0, "ally": 0.0, "rush": 0.0, "ward": 0.0, "great": 0.0}})

var zip := Zip.new()      ## what they are while they dash
var flung := false       ## the one dash you have in the air has been used
func want(what: String) -> void: queued = what; queue_t = 0.22 # pressed a little early still counts

## Sprinting: keep the dash held, or tap a direction twice. It lasts as long as you keep going,
## goes on through your attacks, and off the ground it becomes flight.
func _gait(dt: float, move: float) -> void:
	tap_t -= dt; slack = 0.0 if move != 0 else slack + dt
	if move != 0 and was_x == 0:
		if tap_t > 0 and tap_x == move: latch = true
		tap_x = move; tap_t = 0.26
	if move == 0 and not aloft: latch = false
	elif game.input.get("dash", false) and game.touch.on: latch = not (latch and aloft)
	was_x = move
	var carry: bool = not game.calm() and (latch or game.input.get("hold_dash", false)); var on := false
	if carry and state in ["free", "dash", "attack"] and not spent and not act_dive():
		on = move != 0 or not ground and (kin != "water" or aloft and (state == "attack" or slack < 0.4)) # her wave dies when she stops; fire and root do not
	if on and not sprint and state == "free": _ignite()
	if state != "dash": sprint = on
	if ground: spent = false; fuel = minf(1, fuel + dt * 1.8)
	var up: bool = game.input.get("hold_jump", false); var high := game.floor_at(position.x, position.y) - position.y; var was := aloft
	if not sprint or ground or state == "dash": aloft = false
	elif not aloft: aloft = game.mods.soar > 0 and not hopping and vel.y > -140 and (high > 26 or up)
	elif high < 20 and not up and vel.y >= 0: aloft = false
	if aloft and not was: swell = high; perch = position.y; tumble = 0
	if was and not aloft and not ground and kin == "water": game.glow.burst(position, elem, 26, 170, 60, 4, 0.7); game.sfx.hit("splash", -6)

## Linden comes down slowly, hanging under his hat.
func _drift_down(dt: float) -> void:
	vel.y = move_toward(vel.y, 74, dt * 1800)
	if randf() < dt * 14: game.glow.burst(mid + Vector2(0, -20), elem, 1, 30, -10, 3, 1.0, 20)

var way_x := 0.0        ## the way you last pressed, and for how much longer that still counts
var way_t := 0.0
## You pressed the other way in the middle of a string. Not struck yet: the blow comes round with you. Struck already: no need to finish it.
func _turn_blow(to: float) -> void:
	if not landed:
		if act_t > act.at * 0.85: return
		spr.face = 1 if to > 0 else -1; vel.x = absf(vel.x) * spr.face; aim = _mark(act.get("reach", 170) + 60)
	elif act_t > act.at + 0.06 and not act.has("art") and not act.has("skill"): state = "free"; spr.face = 1 if to > 0 else -1; if queue_t > 0: _begin(queued)
## Nobody ahead and somebody behind: a blow goes where it is needed.
func _seek(far: float) -> void:
	if _mark(far) != null: return
	spr.face = -spr.face; if _mark(far) == null: spr.face = -spr.face
func act_dive() -> bool: return state == "attack" and act.has("dive")

## How each of them stays up. Ashka: thrust in any direction, and it burns heat. Maren: the wave
## lifts her only while she keeps moving, and only as high as a wave can stand. Linden: his
## leaf stays at whatever height he likes for as long as he likes.
func _fly(dt: float, move: float) -> void:
	var up: bool = game.input.get("hold_jump", false); var down: bool = game.input.get("down", false); var busy := state == "attack"; var g := float(game.world.ground(position.x)); var f := spr.face
	match kin:
		"fire", "volt":
			vel.x = move_toward(vel.x, move * _pace() * (0.78 if busy else 1.0), dt * 1500); var want_y := -240.0 if up else 290.0 if down else sin(game.clock * 4.2) * 12
			if g - position.y > 178: want_y = maxf(want_y, 0)
			vel.y = move_toward(vel.y, want_y, dt * 1500); fuel -= dt / (5.5 + 2.5 * maxf(0, game.mods.leap - 1)) * (0.5 if game.has("wings") else 1.0) * (0.35 if busy else 1.0)
			if fuel <= 0: fuel = 0; spent = true; sprint = false; aloft = false; latch = false; game.lit.burst(position + Vector2(0, -20), Color("6b6a6e") if kin == "fire" else Elements.color(elem, 2), 22, 90, 20, 6, 0.9, -40); game.sfx.hit("steam", -8, 1.3)
		"water":
			var goal := 156.0 if up else 12.0 if down else 84.0
			if move == 0 and not busy: goal = 34
			swell = move_toward(swell, goal, dt * (250 if goal > swell else 280 if down else 120)); var base := 0.0; for i in 4: base += game.world.ground(position.x + f * (i * 40 - 30)) / 4.0
			var y := base - swell + sin(game.clock * 3.3) * 6; vel.y = lerpf(vel.y, clampf((y - position.y) * 7, -330, 350), 1 - exp(-13 * dt)); vel.x = move_toward(vel.x, (move if move != 0 else float(f)) * _pace() * (0.86 if busy else 1.0), dt * 1100)
		"grass":
			perch += (-215.0 if up else 270.0 if down else 0.0) * dt; perch = clampf(perch, g - 172, g - 16); vel.y = clampf((perch - position.y) * 10, -270, 300); vel.x = move_toward(vel.x, move * _pace() * 0.92 * (0.8 if busy else 1.0), dt * 1100)
		"wind", "dark": # he only pays for going up
			vel.x = move_toward(vel.x, move * _pace() * (0.86 if busy else 1.0), dt * 1700); var want_y := -262.0 if up else 340.0 if down else 26.0 + sin(game.clock * 3.0) * 16
			if g - position.y > 186: want_y = maxf(want_y, 0)
			vel.y = move_toward(vel.y, want_y, dt * 1600); if up: fuel -= dt / (4.4 + 2.0 * maxf(0, game.mods.leap - 1)) * (0.5 if game.has("wings") else 1.0) * (0.35 if busy else 1.0)
			else: fuel = minf(1, fuel + dt * 0.16)
			if fuel <= 0: fuel = 0; spent = true; sprint = false; aloft = false; latch = false; game.glow.burst(position + Vector2(0, -20), elem, 22, 90, 20, 5, 0.9, 40); game.sfx.hit("gust", -6, 0.7)
	if game.slide(position, signf(vel.x) * 10, 7) == position.x and absf(vel.x) > 20: vel.y = minf(vel.y, -240); perch = position.y - 14; swell = maxf(swell, 40) # up and over anything in the way

## Look the other way. In the air that is a move of its own.
func _look(d: float) -> void:
	var f := 1 if d > 0 else -1
	if f == spr.face: return
	spr.face = f
	if ground or tumble > 0: return
	turning = 0.3; var g := game.glow; ride.start(kin, f)
	match kin:
		"fire": g.jet(mid, Vector2(f * -1, 0.2), elem, 14, 240, 0.5); g.ring(mid, 22, elem, 0.22); game.sfx.hit("fire", -9, 1.5)
		"water":
			for i in 5: g.jet(position + Vector2(-f * i * 6, -4), Vector2(-f * 0.8, -0.9 + i * 0.1), elem, 5, 270 - i * 20, 0.22, 460) # a fan of spray off the turn
			game.sfx.hit("splash", -7, 1.3)
		"grass": g.burst(mid, elem, 14, 110, 20, 3, 0.8, 60); game.sfx.hit("leaf", -5)
		"wind": g.jet(mid, Vector2(-f, -0.1), elem, 12, 300, 0.4, 0); game.sfx.hit("gust", -8, 1.5)
		"volt": g.bolt(mid + Vector2(-f * 34, -10), mid + Vector2(f * 20, 6), elem, 0.16); game.sfx.hit("zap", -9, 1.6)
		"dark": g.ghost(spr, elem); g.burst(mid, elem, 10, 80, 30, 4, 0.6, -30); game.sfx.hit("gloom", -12, 1.7)

func _ignite() -> void:
	ride.start(kin, spr.face if game.input.x == 0 else 1 if game.input.x > 0 else -1); game.tip("sprint")
	melt = 1.0; _dust(12)
	game.lens.wave(mid, 70, 3, 0.3); game.sfx.hit({"fire": "wildfire", "grass": "roots"}.get(kin, Sfx.VOICE[kin]), -7, 1.25); game.glow.ring(position + Vector2(0, -20), 30, elem, 0.3, 1.0); game.glow.jet(position + Vector2(0, -18), Vector2(-spr.face, -0.15), elem, 16, 230, 0.6)

func tick(dt: float) -> void:
	if state != "attack": game.glow.loud = 1.0 if state == "change" else 0.6
	for m in team:
		m.cd = maxf(0, m.cd - dt); for a in m.arts: m.arts[a] = maxf(0, m.arts[a] - dt)
	still_t -= dt; spring_t -= dt; edge_t -= dt; turning -= dt; dash_cd -= dt; swap_cd -= dt; safe -= dt; chain_t -= dt; queue_t -= dt; drop -= dt
	if chain_t <= 0: chain = 0
	if locked > 0: # the art has them
		locked -= dt; unseen -= dt; safe = maxf(safe, 0.3); vel = Vector2.ZERO; ground = false; queue_t = 0; if locked <= 0: state = "free"; chain = 0
		_show(dt, _speed()); return
	var inp: Dictionary = game.input; var move: float = inp.x
	for k in ["jump", "attack", "skill", "dash", "form", "great", "ally"]:
		if inp.get(k, false): want(k)
	if state != "down" and state != "change":
		for i in team.size():
			if inp.get("hero%d" % (i + 1), false): swap(i)
		if game.trip != null: # alone, and with more than one thing to hit them with
			if state == "free" and form <= 0 and trying <= 0:
				if inp.get("next", false): game.rearm_next(1)
				elif inp.get("prev", false): game.rearm_next(-1)
				for n in 3: if inp.get("hero%d" % (n + 1), false): game.rearm(n)
		elif inp.get("next", false): swap(_near(1))
		if inp.get("prev", false): swap(_near(-1))
	if form > 0:
		form -= dt
		if form <= 0 and state != "change": _shrink()
	guard_wait -= dt; struck_t += dt; if guard_wait <= 0 and state != "guard": guard = minf(1, guard + dt * Kit.BLOCK.mend)
	if move != 0: way_t = 0.22; way_x = move
	else: way_t -= dt
	if inp.get("hold_guard", false) and guard > 0.12 and not game.calm() and (state in ["free", "skid"] or state == "attack" and not (act.has("art") or act.has("skill") or act.has("dive") or act.get("at", 0) > 1)): _raise()
	var speed := _speed()
	match state:
		"guard":
			guard_t += dt; vel.x = move_toward(vel.x, 0, dt * 1400); if vel.y > 60: vel.y = 60
			if move != 0: spr.face = 1 if move > 0 else -1
			if queue_t > 0 and queued == "dash": state = "free"; _begin(queued)
			elif not inp.get("hold_guard", false) and guard_t > 0.2: state = "free"; if queue_t > 0: _begin(queued)
		"free":
			var top: float = speed if not sprint else _pace()
			var turn := move != 0 and signf(vel.x) == -move and absf(vel.x) > speed * 1.05
			if turn and ground: _skid(move)
			else:
				if not aloft: vel.x = move_toward(vel.x, move * top, dt * (1500 if absf(vel.x) < speed or move == 0 else 1000) * (1.0 if ground else 0.7))
				if move != 0: _look(move)
			if queue_t > 0: _begin(queued)
		"attack":
			held_t = held_t + dt if inp.get("hold_attack", false) else 0.0
			if _throws() and held_t > 0.24 and landed and not (act.has("skill") or act.has("art") or act.has("dive") or act.has("charge")): state = "charge"; drawn = 0.0; held_t = 0.0; queue_t = 0; game.sfx.hit("zap", -6, 0.6)
			if state == "attack": act_t += dt / act.len * (1 + game.trip.much("paper") / 100 if game.trip != null else 1.0)
			if state == "attack" and move != 0 and signf(move) != spr.face and not act.has("dive"): _turn_blow(move)
			if state != "attack": pass
			elif act.has("dive"): _diving()
			elif not aloft and sprint: vel.x = move_toward(vel.x, move * _pace() * 0.8, dt * 700)
			elif not aloft: vel.x = move_toward(vel.x, move * speed * 0.4 if act.get("step", 0) >= 0 else 0.0, dt * (520 if not act.has("rush") else 300))
			if queue_t > 0 and queued == "dash" and dash_cd <= 0 or queue_t > 0 and queued == "jump" and landed: state = "free"; _begin(queued)
			if state == "attack" and not ground and not aloft and not act.has("dive"): vel.y = minf(vel.y, 22) # a blow holds you up
			if state != "attack": pass
			elif not landed and act_t >= act.at and not act.has("dive"): landed = true; _land()
			elif not landed and aim and not act.has("dive") and not ground: position.y += clampf(aim.mid.y - mid.y, -1, 1) * 80 * dt; perch = position.y if kin == "grass" else perch
			if state != "attack": pass
			elif act_t >= minf(0.96, act.at + 0.26) and queue_t > 0: state = "free"; _begin(queued)
			elif act_t >= 1 and not act.has("dive"): state = "free"
		"charge": # the spear held back over his shoulder, filling
			var was := drawn; drawn = minf(1.0, drawn + dt / DRAW); if move != 0: _look(move)
			vel.x = move_toward(vel.x, move * speed * 0.3 if ground else vel.x * 0.6, dt * 900); if not ground: vel.y = minf(vel.y, 46)
			spr.hold("aim" if ground else "air_aim", minf(1.0, drawn * 2.6)); if randf() < dt * 26 * drawn: var o := mid + Vector2(randf_range(-46, 46), randf_range(-44, 24)); game.glow.bits.append([o.x, o.y, (mid.x - o.x) * 3.4, (mid.y - 22 - o.y) * 3.4, 0.26, 0.26, 2.0, elem, 0.0, 0.0])
			if was < 1 and drawn >= 1: game.sfx.hit("ready", 0, 1.3); game.sfx.hit("zap", -3, 0.7); game.glow.ring(mid + Vector2(0, -20), 30, elem, 0.25); spr.flash = 0.5
			if queue_t > 0 and queued in ["dash", "jump"]: state = "free"; _begin(queued)
			elif not inp.get("hold_attack", false): _do({"move": "hurl" if ground else "air_hurl", "like": "hurl", "len": 0.42, "at": 0.3, "reach": 120, "dmg": 15.0, "push": 120, "step": 60, "charge": drawn, "heavy": drawn >= 1}, "attack")
		"dash":
			var Z: Dictionary = Zip.STEP[kin]; act_t += dt / float(Z.len); vel = Vector2(spr.face * lerpf(Z.v, _pace() if sprint else speed, clampf(act_t * act_t * act_t, 0, 1)), 0); zip.step()
			if queue_t > 0 and queued == "attack" and act_t > 0.35: sprint = true; state = "free"; _begin(queued)
			elif queue_t > 0 and queued == "jump" and act_t > 0.35: state = "free"; _begin(queued)
			if state == "dash" and act_t >= 1: state = "free"
			if state != "dash": zip.stop()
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
			var u := minf(1, act_t / CHANGE); spr.tint = Color(Elements.color(kit.elem if u < 0.34 else Elements.EVOLVED[kit.elem], 2), u * 0.9); game.gather(self, u, dt)
			if act_t >= CHANGE: _grow()
		"down": vel.x = move_toward(vel.x, 0, dt * 400)
	_gait(dt, move)
	if aloft: _fly(dt, move)
	elif act_dive(): pass
	elif kin == "grass" and state == "free" and not ground and vel.y > 0 and inp.get("hold_jump", false): _drift_down(dt)
	elif state != "dash" and state != "change": vel.y = minf(560, vel.y + (1020.0 if vel.y > 50 else 620.0 if vel.y > -60 and inp.get("hold_jump", false) else 980.0 if inp.get("hold_jump", false) or hopping else 1700.0) * dt) # a little float at the top
	for w in World.WINDS: if absf(position.x - w) < 26 and not act_dive() and state != "down" and position.y > game.world.ground(position.x) - 250: vel.y = move_toward(vel.y, -330, dt * 3000); jumps = 0; fuel = 1.0; ground = false; hopping = false
	_travel(dt); _show(dt, speed)

## Juno does not run so much as leave: up off one foot, a long way, and down on the other, with a bolt to push against each time. On the ground or not.
var bound := 0.0
var beat_ := 0.0
func _bound(dt: float) -> float:
	var going := kin == "volt" and sprint and state == "free" and spr.move == "sprint"; var u := absf(sin(spr.t * TAU)) if going else 0.0; bound = lerpf(bound, pow(u, 0.7) * (30.0 if ground else 15.0), 1 - exp(-26 * dt))
	if going and signf(sin(spr.t * TAU)) != signf(sin(beat_ * TAU)) and absf(beat_ - spr.t) > 0.001:
		var p := position + Vector2(spr.face * 4, 0); var g := game.glow; ride.plant = p; g.jet(p, Vector2(-spr.face * 0.6, -0.7), elem, 9, 230, 0.6, 300); g.bolt(p + Vector2(spr.face * 20, -34), p, elem, 0.2)
		for s in [-1, 1]: g.bolt(p, p + Vector2(s * randf_range(24, 44), -randf_range(0, 8)), elem, 0.22)
		game.sfx.hit("zap", -11, randf_range(0.8, 1.1)); if ground: game.shake(1.5)
	beat_ = spr.t if going else 0.0; return bound

## The picture: which pose, how it sits on the ground, and what carries it.
func _show(dt: float, speed: float) -> void:
	var fast := sprint and state in ["free", "dash", "attack"]
	if fast and ride.elem != kin: ride.start(kin, spr.face)
	ride.hue = elem
	ride.step(position, fast and locked <= 0 and (state != "dash" or act_t > 0.4), dt, aloft); game.sfx.rush(kit.elem if fast else "")
	melt = move_toward(melt, 1.0 if state == "dash" else 0.0, dt * (14.0 if state == "dash" else 5.0)); if state != "change": spr.tint = Color(Elements.color(elem, 2), melt * 0.92)
	for a in auras: a.tick(dt, elem, form > 0 or ground and absf(vel.x) < 12 and state == "free", state not in ["down", "change"] and (form > 0 or state != "dash" and not fast), 1.0, kit.tall, ground)
	game.meadow.tick(dt, position, 0.0 if kin != "grass" or not ground or fast or state in ["down", "change"] else 40.0 if form > 0 else 24.0 if absf(vel.x) < 12 and state == "free" else 0.0)
	_board(dt, fast)
	_air(fast)
	tumble -= dt; sink = lerpf(sink, 0.0, 1.0 - exp(-20.0 * dt)); spr.position.y = roundf(sink * 4) / 4 - ride.lift() - _bound(dt)
	var tilt := 0.0
	if aloft and state in ["free", "attack"]: tilt = clampf(atan2(vel.y, maxf(80, absf(vel.x))) * {"fire": 0.75, "water": 0.55, "grass": 0.2, "wind": 0.8, "volt": 0.22, "dark": 0.35}[kin], -0.7, 0.7) * spr.face * (1.0 if state == "free" else 0.4)
	lean = lerpf(lean, tilt, 1 - exp(-14 * dt)); spr.rotation = lean if absf(lean) > 0.02 else 0.0
	if state == "free":
		var v := absf(vel.x)
		if not ground and turning > 0: spr.play("turn", 0.3, false, false)
		elif aloft: spr.play({"fire": "fly" if v > 110 else "hover", "water": "carve" if vel.y < -40 else "sprint", "grass": "sprint" if v > 70 else "perch", "wind": "soar", "volt": "sprint" if v > 90 else "hover", "dark": "sprint" if v > 70 else "hover"}[kin], 0.6 if kin not in ["grass", "volt"] else 0.95 if kin == "volt" else 0.6 if v > 70 else 1.4, true, false)
		elif not ground and kin == "grass" and vel.y > 40 and game.input.get("hold_jump", false): spr.play("glide", 0.9, true, false)
		elif not ground and tumble > 0: spr.play("roll", 0.4, false, false)
		elif sprint and (ground or kin != "fire" or absf(vel.y) < 120): spr.play("sprint", {"fire": 0.46, "volt": 1.06, "water": 0.62, "wind": 0.5, "dark": 0.8}.get(kin, 0.62) * (_pace() / maxf(160, v) if ground else 1.0), true, false)
		elif not ground: spr.hold("air", inverse_lerp(-330.0, 260.0, vel.y))
		elif v > 12: spr.play("run", 0.56 * speed / maxf(60, v), true, false)
		elif spr.move != "land" or spr.done: spr.play("idle", 1.1, true, false)
		if ground and v > 12: _steps(dt)
	if sprint and state in ["free", "attack"]: _wake(dt)
	wall.visible = guarding() or struck_t < 0.16 and state == "free"; if wall.visible: wall.region_rect = Rect2((4 if struck_t < 0.09 else 0 if guard_t < 0.05 else 1 + int(guard_t * 11) % 3) * 96, WALLS.find(elem) * 112, 96, 112); wall.scale.x = spr.face; wall.offset = Vector2(-26, -104); wall.modulate = Color(1.3, 1.3, 1.3, 1) if struck_t < 0.09 or guard_t < 0.08 else Color(1, 1, 1, 0.86 if kin != "fire" else 0.74)
	spr.rim(Color(Elements.color(elem, 3), 0.95 * maxf(game.tense, game.busy))) # in a great fight you never lose sight of yourself
	if zip.on and state != "dash": zip.stop()
	spr.visible = (unseen <= 0 or locked <= 0) and (state != "dash" or act_t < 0.04 or act_t > 0.96); spr.tick(dt); spr.modulate.a = 0.55 if safe > 0 and locked <= 0 and state in ["free", "attack"] and fmod(safe, 0.12) < 0.06 else 1.0

## Holding your ground with your own element. guard: what is left of it, 0..1. guard_t: how long it has been up. struck_t: since something hit it.
var guard := 1.0
var guard_t := 0.0
var guard_wait := 0.0
var struck_t := 9.0
var wall := Strip.new()
var board := Sprite2D.new() ## Linden's leaf: under his feet when he rides it, over his head when he hangs from it
var board_k := 0.0
var hanging := false
const WALLS := ["fire", "water", "grass", "wind", "azure", "abyss", "elder", "gale", "volt", "arc", "dark", "void"]
func guarding() -> bool: return state == "guard"
func _raise() -> void:
	state = "guard"; guard_t = 0.0; act_t = 0; sprint = false; aloft = false; queue_t = 0; spr.play("guard", 0.24, false); game.sfx.hit(Sfx.VOICE[kin], -7, 1.5); game.tips.guard = true
	if game.input.x != 0: spr.face = 1 if game.input.x > 0 else -1
## Whether it stands between you and something at x.
func covers(x: float) -> bool: return guarding() and (signf(x - position.x) == spr.face or absf(x - position.x) < 24)
## A blow has come down on it. In time, and it goes back to whoever sent it.
func _blocked(dmg: float, from_x: float) -> void:
	var sharp := guard_t < Kit.BLOCK.perfect; struck_t = 0.0; guard_wait = Kit.BLOCK.wait; safe = 0.22; var f := spr.face; var g := game.glow; var at := mid + Vector2(f * 26, 0); game.stats.blocks = game.stats.get("blocks", 0) + 1
	if not sharp:
		guard -= Kit.BLOCK.cost * clampf(dmg / team[now].max * 6.0, 0.6, 1.8); team[now].hp = maxf(1, team[now].hp - dmg * Kit.BLOCK.chip); vel.x = -f * 90
		if guard <= 0: guard = 0; state = "hurt"; act_t = -Kit.BLOCK.broken / 0.3 + 1; spr.play("stunned", 0.9); game.tally.say(mid + Vector2(0, -40), "GUARD BROKEN", Color("ff8a78"), 16); game.sfx.hit("slam", 0, 1.3); return
	game.sfx.hit("gate", -2 if not sharp else 3, 1.9 if sharp else 1.5); game.stop(0.05 if not sharp else 0.12); game.shake(3 if not sharp else 8); g.burst(at, elem, 10 if not sharp else 30, 240, 30, 4, 0.5)
	if sharp: guard = 1.0; game.lens.wave(at, 130, 6, 0.4); game.blaze(at, elem, 1.6); game.tally.say(mid + Vector2(0, -44), "PERFECT", Elements.color(elem, 3), 18); game.stats.perfect = game.stats.get("perfect", 0) + 1; game._fill(8); g.impact(at, elem, f, true)
	var back: float = Kit.BLOCK.back[int(sharp)] * game.might() * (1 + game.mods.dmg); var far := 104.0 if sharp else 74.0; var box := Rect2(position.x - 10 if f > 0 else position.x - far, position.y - 84, far + 10, 92)
	match kin: # each gives it back in its own way
		"fire": g.stroke("under", mid + Vector2(f * 6, 0), f, elem, 0.8, 0.28); game.strike(box, back * 1.25, elem, 160 if sharp else 60, sharp, position.x); if sharp: game.patch(position + Vector2(f * 60, 0), "burning", 40)
		"water": g.stroke("over", mid + Vector2(f * 6, 0), f, elem, 0.85, 0.28); game.strike(box, back, elem, 380 if sharp else 180, sharp, position.x); if sharp: game.patch(position + Vector2(f * 60, 0), "wet", 46)
		"grass": game.strike(box, back, elem, 0, sharp, position.x, "hold" if sharp else ""); if sharp: for i in 4: g.spikes(Vector2(position.x + f * (30 + i * 20), game.floor_at(position.x + f * (30 + i * 20), position.y - 6)), elem, 30, 0.5, 7)
		"wind": g.stroke("rise", mid + Vector2(f * 6, 0), f, elem, 0.75, 0.28); game.strike(box, back, elem, 60, sharp, position.x); game.launch(360 if sharp else 150)
	match kin:
		"volt": g.stroke("over", mid + Vector2(f * 6, 0), f, elem, 0.8, 0.26); game.strike(box, back, elem, 90, sharp, position.x); if sharp: for q in game.struck.slice(0, 6): if is_instance_valid(q): g.bolt(at, q.mid, elem, 0.26)
		"dark": g.stroke("under", mid + Vector2(f * 6, 0), f, elem, 0.85, 0.28); game.strike(box, back * 0.9, elem, -120, sharp, position.x); if sharp and game.struck.size(): team[now].hp = minf(team[now].max, team[now].hp + team[now].max * 0.04)
	if game.trip != null: game.trip.blocked()
	if kin == "grass" and sharp: game.heal(0.05)
	if sharp: for q in game.struck: if is_instance_valid(q) and q.state != "dead": q.hold(1.1)
## Something thrown has reached it, and is yours now.
func turn_back(s: Dictionary) -> void:
	var ans := Elements.answers(kin, s.elem); if ans != "": s.was = ans
	var sharp := guard_t < Kit.BLOCK.perfect; struck_t = 0.0; guard_wait = Kit.BLOCK.wait; var f := spr.face; if not sharp: guard = maxf(0.05, guard - Kit.BLOCK.cost * 0.4)
	else: guard = 1.0; game.tally.say(mid + Vector2(0, -44), "PERFECT", Elements.color(elem, 3), 18); game.stats.perfect = game.stats.get("perfect", 0) + 1; game._fill(6)
	game.stats.turned = game.stats.get("turned", 0) + 1; game.sfx.hit("gate", 0, 2.0); game.stop(0.05); game.shake(4); game.glow.impact(s.p, elem, f, sharp); game.glow.burst(s.p, elem, 14, 240, 20, 4, 0.4)
	var to := Vector2(f, -0.04); var who: Foe = null; var d0 := 520.0; for q in game.foes: if not q.nap and q.state not in ["dead", "in"] and (q.position.x - position.x) * f > 10: var d := q.mid.distance_to(s.p) * (0.4 if q.kind in ["reaver", "spitter"] or q.cfg.has("boss") else 1.0); if d < d0: d0 = d; who = q
	if who != null: to = (who.mid - s.p).normalized()
	for k in ["g", "burns", "pod", "last"]: s.erase(k)
	s.mine = true; s.elem = elem; s.v = to * (640.0 if kin == "wind" else 470.0); s.dmg = Kit.BLOCK.back[int(sharp)] * 1.3 * game.might() * (1 + game.mods.dmg); s.r = 14; s.push = 140; s.life = 1.4; s.turned = kin; if s.has("was"): s.dmg *= Elements.TURNED * 0.7; s.answer = s.was
	match kin:
		"wind", "volt": s.pierce = {}
		"water": s.dmg *= 0.55; for a in [-0.2, 0.2]: var t := s.duplicate(); t.v = s.v.rotated(a); game.shoot(t)
var trying := 0          ## in a proving they hold what is not yet theirs
var arm := 0             ## which of their three weapons is in their hands (Arms)
var locked := 0.0        ## seconds in which a great art has them and you do not
var unseen := 0.0        ## and in which there is nothing of them to see
func look() -> String: return Arms.sheet(id, arm) + ("_x" if form > 0 else "")
## Another weapon, or another hero with theirs.
func take_up() -> void:
	arm = trying if trying > 0 else Arms.held(id, Save.run); if spr.who != look(): var f := spr.face; spr.setup(look()); spr.face = f
var hopping := false    ## going over a step by yourself, not a jump
func _board(dt: float, fast: bool) -> void:
	hanging = kin == "grass" and state == "free" and not ground and not aloft and vel.y > 40 and tumble <= 0 and game.input.get("hold_jump", false); var on := kin == "grass" and (fast or hanging) and locked <= 0
	board_k = move_toward(board_k, 1.0 if on else 0.0, dt * (7.0 if on else 5.0)); board.visible = board_k > 0.02 and kin == "grass"; if not board.visible: return
	board.region_rect = Rect2(int(game.clock * (13 if hanging else 9)) % 6 * 144, 64 if form > 0 else 0, 144, 64); var z := board_k * (2 - board_k); board.scale = Vector2(spr.face * z, z * (1.0 if not hanging else 0.9)); board.rotation = lean * 0.8 if not hanging else 0.07 * sin(game.clock * 2.6); board.z_index = 1 if not hanging else -1
	board.position = Vector2(-spr.face * 2, 1 - ride.lift() + 1.5 * sin(game.clock * 6)) if not hanging else Vector2(0, -kit.tall - 24)
## What this hero does to the air itself.
func _air(fast: bool) -> void:
	var L := game.lens; var f := spr.face
	if kin == "fire" and (fast or state == "attack"): L.warp(mid + Vector2(-f * 34 if fast else f * 24, -4), Vector2(74, 34) if fast else Vector2(40, 34), 1.7, "heat")
	elif kin == "water" and (fast or state == "attack"): L.warp(position + Vector2(-f * 24 if fast else f * 40, -14 if fast else -26), Vector2(80, 26) if fast else Vector2(56, 40), 1.8, "water")
	elif kin == "wind" and fast: L.warp(mid + Vector2(-f * 30, 0), Vector2(80, 30), 1.3, "heat")
	elif form > 0 and kin != "grass": L.warp(mid + Vector2(0, -10), Vector2(40, 60), 1.5, "heat" if kin == "fire" else "water")

func _travel(dt: float) -> void:
	var y0 := position.y; var dx := vel.x * dt; var x := clampf(game.slide(position, dx, 7), game.left + 14, game.right - 14)
	if x == position.x and absf(dx) > 0.01 and (ground or state == "dash") and state in ["free", "dash", "attack"] and position.x > game.left + 15 and position.x < game.right - 15: # a step in the way: clear it without breaking stride
		var up: float = position.y - game.world.ground(position.x + signf(dx) * 12)
		if up > 0 and up <= 52: vel.y = -sqrt(2 * 980 * (up + 9)); ground = false; hopping = true; if state == "dash": state = "free"
	position.x = x; position.y += vel.y * dt; coyote -= dt
	var was := ground; ground = false; var f := game.floor_at(position.x, y0, drop > 0)
	if vel.y >= 0 and (position.y >= f or was and f - y0 < (34 if sprint else 18) and drop <= 0): # runs down small steps too
		if was: sink += y0 - f
		position.y = f; ground = true; jumps = 0; flung = false; hopping = false; coyote = 0.1; last_safe = position; tumble = 0
		turning = 0
		if not was and vel.y > 220:
			spr.squash = 0.12; game.lit.burst(position, Color("8a8878"), 6, 50, 10, 2, 0.3)
			if state == "free" and absf(vel.x) < 40: spr.play("land", 0.2)
		vel.y = 0

func _steps(dt: float) -> void:
	step_t -= dt
	if step_t <= 0 and not sprint: step_t = 0.24; game.lit.burst(position, Color("6b6a5e"), 2, 26, 14, 2, 0.3)

## What a sprint leaves behind: sparks, spray and seeds, and marked ground that reacts like any other.
func _wake(dt: float) -> void:
	var f := spr.face; var g := game.glow; stride += absf(vel.x) * dt; rush_t += dt
	if form > 0 and stride > 40 and ground: # everywhere they run, the land keeps it
		stride = 0; var at := position + Vector2(-f * 24, 0); game.scar(at, elem, 24, 3.0)
		match kin:
			"fire": g.pillar(at, elem, 0.3, 6)
			"water": g.jet(at, Vector2(-f * 0.6, -1), elem, 10, 240, 0.3, 420)
			"wind", "volt", "dark": g.spikes(at, elem, 34, 0.4)
			_: g.tree(at, randf_range(16, 30), 0.9)
	match kin:
		"fire": if randf() < dt * 50: g.jet(position + Vector2(-f * 18, -28), Vector2(-f, -0.1), elem, 1, 200, 0.4, -40)
		"water": if randf() < dt * 60: g.jet(position + Vector2(f * randf_range(-30, 18), -14), Vector2(-f * 0.7, -1), elem, 1, 130, 0.5, 420)
		"grass": if randf() < dt * 26: g.burst(position + Vector2(-f * randf_range(0, 60), -14), elem, 1, 40, 30, 3, 0.9, 40)
		"wind": if randf() < dt * 46: g.bits.append([position.x - f * randf_range(0, 40), position.y - randf_range(4, 56), -f * randf_range(160, 330), randf_range(-12, 12), 0.45, 0.45, 3.0, elem, 0.0, 0.6])
		"volt": pass # a stroke at each footfall: see Ride
		"dark": if randf() < dt * 40: g.bits.append([position.x - f * randf_range(0, 50), position.y - randf_range(0, 50), -f * randf_range(10, 60), randf_range(-46, -10), 0.7, 0.7, randf_range(3, 6), elem, -20.0, 1.4])
	if rush_t > 0.09: rush_t = 0; g.ghost(spr, elem)
	if stride > 96 and ground: stride = 0; game.trail(position + Vector2(-f * 24, 0), Elements.MARK[elem])

## The ground kicked up behind a hard start, a leap or a landing.
func _dust(n: int) -> void:
	if not ground: return
	for i in n: var v := randf_range(20, 120); game.lit.bits.append([position.x - spr.face * randf_range(0, 10), position.y - 3, -spr.face * v, randf_range(-44, -4), 0.5, 0.5, randf_range(3, 8), Color("8f9088"), -20.0, 3.4])

func _skid(to: float) -> void: state = "skid"; act_t = 0; spr.face = 1 if to < 0 else -1; spr.play("skid", 0.17); sprint = false; game.sfx.hit("dash", -8, 0.7); game.glow.jet(position + Vector2(spr.face * 8, -4), Vector2(spr.face, -0.5), elem, 14, 190, 0.5)

## The jump you have in the air. It is not for height: everything you had already used, you have again.
func _again() -> void:
	jumps += 1; tumble = 0.4; flung = false; dash_cd = 0; chain = 0; team[now].cd = 0.0; team[now].arts.high = 0.0; fuel = 1.0; spent = false; var g := game.glow; g.ring(mid, 34, elem, 0.3); game.sfx.hit("ready", -9, 1.5); if game.trip != null: game.trip.again()
	match kin:
		"fire": g.jet(position, Vector2(0, 1), elem, 24, 300, 0.5, -30); g.burst(position, elem, 12, 160, 0, 4, 0.4, -20)
		"water": for s in [-1, 1]: g.jet(position, Vector2(s * 0.9, 0.3), elem, 12, 230, 0.4, 420)
		"grass": g.burst(position, elem, 20, 150, 10, 4, 0.9, 120)
		"wind": for i in 3: g.ring(position + Vector2(0, i * 7), 20 + i * 9, elem, 0.24 + i * 0.05, 0.3)
		"volt": g.bolt(position, position + Vector2(-spr.face * 10, 40), elem, 0.18)
		"dark": g.jet(position, Vector2(0, 1), elem, 14, 150, 0.9, -40); g.ghost(spr, elem)

func _begin(what: String) -> void:
	queue_t = 0
	if game.calm() and what in ["skill", "ally", "form", "great"]: return # it is a place for thinking
	match what:
		"jump":
			if game.input.get("down", false) and ground and position.y < game.world.ground(position.x) - 4: drop = 0.22; return
			if ground or coyote > 0 or jumps < int(game.mods.leap) and not game.calm():
				if not ground and coyote <= 0: _again()
				_dust(6); vel.y = -372; ground = false; hopping = false; coyote = 0; spr.squash = -0.14; game.sfx.hit("whoosh", -9, 1.2)
		"attack":
			if game.input.x != 0: _look(game.input.x)
			elif way_t > 0: _look(way_x)
			else: _seek(120.0)
			if game.mods.dive > 0 and (not ground and game.input.get("down", false) and not aloft or aloft and game.input.get("down", false) and game.world.ground(position.x) - position.y > 40): _do(Kit.DIVE.duplicate(), "attack"); vel = Vector2(spr.face * 90, -120); return
			if sprint and ground and chain == 0 and game.mods.dive > 0: _do(kit.rush_hit.duplicate(), "attack"); chain_t = act.len + 0.5; chain = 1; game.sfx.hit("dash", -2); return
			var c: Array = _loosed(ground) if form > 0 else string(ground); _do(c[chain % c.size()].duplicate(), "attack"); chain += 1; chain_t = act.len + 0.5
		"ally": _art("ward" if game.input.get("down", false) and game.mods.ward > 0 else "ally")
		"great":
			if game.mods.great <= 0: game.unlearned("great")
			elif ground or kin in ["fire", "volt", "dark"]: _art("great")
		"skill":
			if sprint and ground and game.mods.rush > 0 and team[now].arts.rush <= 0: _art("rush"); return
			if game.input.get("down", false) and ground and game.mods.low > 0: _art("low"); return
			if not ground and game.mods.high > 0 and team[now].arts.high <= 0: _art("high"); return
			if game.mods.art <= 0: game.unlearned("root"); return
			if team[now].cd > 0: return
			if game.trip != null: game.trip.drew()
			var s: Dictionary = (way.skill if form > 0 else kit.skill).duplicate(); s.skill = true; team[now].cd = s.cd * (1 - minf(0.6, game.mods.skill)) if not (game.trip != null and game.trip.has("overdraw")) else 0.0; _do(s, "attack")
		"dash":
			if dash_cd > 0 or not ground and flung and game.mods.soar <= 0: return
			flung = not ground
			if game.input.x != 0: spr.face = 1 if game.input.x > 0 else -1
			state = "dash"; act_t = 0; dash_cd = 0.55 / (1 + game.mods.dash); safe = maxf(safe, Zip.STEP[kin].len + 0.1); game.sfx.hit("dash", -4); game.sfx.hit(Sfx.VOICE[kin], -7, 1.3); vel.y = 0; zip.start()
			spr.play("dash", 0.2)
			if game.has("cinder"): _cinder(); game.later(0.2, _cinder)
			_dust(8)
		"form":
			if form > 0 or surge < 100: return
			if trying > 0: game.hud.note("Not here. This is about what is in your hands"); return
			if game.mods.can_form <= 0: hint_form(); return
			state = "change"; act_t = 0; sprint = false; safe = 3.4; surge = 0; spr.play("transform", CHANGE); game.begin_change(self)

## Cinder Step: a dash that burns at both ends.
func _cinder() -> void: game.glow.spikes(position, "fire", 40, 0.5); game.glow.ring(position, 34, "fire", 0.3, 0.4); game.sfx.hit("fire", -5, 1.2); if not game.calm(): game.strike(Rect2(position.x - 40, position.y - 54, 80, 60), 11 * game.might(), "fire", 60, false, position.x)
## Echo: what you did a moment ago, again, at half strength.
func _echo(what: Callable) -> void: var who := kin; if game.has("echo"): game.later(0.5, func(): if kin == who and state != "down" and not game.calm(): game.glow.ghost(spr, elem); game.glow.ring(mid, 34, elem, 0.3); what.call())

## With nothing held back. Their own weapon has blows it only knows then; another keeps its own string, harder, faster and further, and ends it with
## two of the great blows, made with whatever it is.
func _loosed(on_ground: bool) -> Array:
	if arm == 0: return way.combo if on_ground else way.air
	if not on_ground and Arms.ALL[id][arm].has("airs"): return Arms.air(id, arm).map(func(q): var b: Dictionary = q.duplicate(); b.len *= 0.82; b.dmg *= 1.45; return b)
	var own: Array = Arms.string(id, arm).slice(0, 4) if on_ground else Arms.air(id, arm).slice(0, 2); var last: Array = (way.combo if on_ground else way.air).slice(-2)
	return own.map(func(q): var b: Dictionary = q.duplicate(); b.len *= 0.82; b.dmg *= 1.45; b.reach *= 1.2; return b) + last
## As much of the string as has been learned: three blows on the ground and two in the air to begin with.
func string(on_ground: bool) -> Array: return Arms.string(id, arm).slice(0, 3 + int(game.mods.string)) if on_ground else Arms.air(id, arm).slice(0, 2 + int(minf(2, game.mods.string)))

func hint_form() -> void: game.title_text("LEARN " + kit.form + " FIRST", Elements.EVOLVED[kit.elem])

var aim: Foe = null     ## who the blow is meant for: it leans toward them a little
func _do(a: Dictionary, s: String) -> void:
	if not a.has("dive"): a.len *= 1.14 # long enough to see
	act = a; state = s; act_t = 0; landed = false; spr.play(a.move, a.len, false); spr.squash = 0.12 if s == "attack" else spr.squash; aim = _mark(a.get("reach", 170) + (150 if form > 0 and kin == "fire" else 60)); if form > 0 and kin == "fire" and aim and not a.has("skill") and not a.has("dive"): _blink()
	game.sfx.hit("whoosh", -7, (1.25 if form > 0 else 1.0) + 0.05 * (chain % 6))
	if aloft: vel.x += spr.face * 40; return
	var go: float = a.get("step", 0) * (2.2 if ground else 1.4)
	if aim and absf(aim.position.x - position.x) < 30: go *= 0.25 # already there: do not run through them
	vel.x = spr.face * (go if go < 0 else maxf(go, minf(absf(vel.x), 300) * 0.8))

## Burning blue she does not cross the ground between: she is there already.
func _blink() -> void:
	var to := aim.position.x - spr.face * 30.0; if absf(to - position.x) < 34 or (to - position.x) * spr.face < 0: return
	var a := mid; var steps := 5; for i in steps: position.x = lerpf(a.x, to, float(i) / steps); game.glow.ghost(spr, elem)
	position.x = clampf(to, game.left + 14, game.right - 14); position.y = minf(position.y, game.floor_at(position.x, minf(position.y, game.world.ground(position.x)))); game.glow.shapes.append({"kind": "beam", "p": a, "q": mid, "elem": elem, "t": 0.0, "len": 0.16}); game.sfx.hit("dash", -5, 1.6)

## An art from the skill tree.
func _art(which: String) -> void:
	if game.mods[which] <= 0: return
	var c: Dictionary = team[now].arts; if c[which] > 0: return
	var a: Dictionary = Kit.ARTS[id][which].duplicate(); a.art = which; c[which] = a.cd * (1 - minf(0.6, game.mods.skill)); _do(a, "attack"); game.hud.say_art(a.name, elem)
	if a.has("star"): safe = maxf(safe, 0.7); vel = Vector2(spr.face * 60, -260)

func _mark(far: float) -> Foe:
	var best: Foe = null; var d0 := far
	for f in game.foes:
		if f.nap or f.state in ["dead", "in"]: continue
		var d := (f.position.x - position.x) * spr.face; if d > -14 and d < d0 and absf(f.mid.y - mid.y) < 80: d0 = d; best = f
	return best

## Straight down, and the ground answers. Marks what it lands on.
func _diving() -> void:
	aloft = false; sprint = false; var g := game.glow
	if act_t < 0.22: vel.x = move_toward(vel.x, 0, 20); return
	if not ground:
		vel = Vector2(spr.face * (330 if act.has("star") else 70), 680); if act.has("star"): g.jet(mid, Vector2(-spr.face * 0.5, -1), elem, 6, 260, 0.5); g.ring(mid, 18, elem, 0.2)
		act_t = minf(act_t, 0.9); g.ghost(spr, elem); g.jet(mid, Vector2(0, -1), elem, 3, 200, 0.4); return
	var dmg: float = act.dmg * (1 + game.mods.dmg) * game.might(); state = "free"; vel = Vector2.ZERO; spr.play("land", 0.24); spr.squash = 0.2; game.shake(9); game.sfx.hit("slam"); game.sfx.hit(Sfx.VOICE[kin]); g.ring(position, act.reach, elem, 0.45, 0.25); game.lens.wave(position, 110, 5, 0.4)
	for i in range(-3, 4):
		if kin == "water": g.jet(position + Vector2(i * 16, 0), Vector2(i * 0.12, -1), elem, 6, 250 - absi(i) * 30, 0.2, 440)
		elif kin == "fire": g.jet(position + Vector2(i * 14, 0), Vector2(i * 0.3, -1), elem, 7, 210 - absi(i) * 26, 0.4, -40)
		else: g.spikes(position + Vector2(i * 18, 0), elem, 44 - absi(i) * 8, 0.7)
	game.strike(Rect2(position.x - act.reach, position.y - 50, act.reach * 2, 62), dmg, elem, 170, true, position.x); if game.struck.size(): game.impact(position + Vector2(0, -10), elem)
	game.launch(230); game.patch(position, Elements.MARK[elem], 40)
	if act.has("star") or form > 0: game.scar(position, elem, 70 if act.has("star") else 44, 6.0); g.pillar(position, elem, 0.5, 30); g.burst(position, elem, 50, 320, 120, 5, 0.8); game.shake(14); game.lens.shock(2)

## The moment a move connects.
## How loud this blow may be: see Fx.loud.
func volume() -> float: return 0.5 + 0.5 * act.charge if act.has("charge") else 1.0 if act.get("skill", false) or act.has("art") or act.has("call") else 0.85 if form > 0 and act.get("heavy", false) else 0.55 if form > 0 else 0.7 if act.get("heavy", false) else 0.35
func _land() -> void:
	game.glow.loud = volume()
	spr.squash = -0.16 if act.has("lift") or act.get("like", "") in ["flare", "rise", "updraft"] else 0.2 if act.get("heavy", false) else 0.13 # drawn in, then thrown out
	var back_ := game.glow
	var f := spr.face; var e := elem; var dmg: float = act.dmg * (1 + game.mods.dmg) * game.might(); var g := game.glow; if act.get("skill", false): dmg *= 1 + game.mods.power
	if act.get("skill", false):
		if form > 0: _power(dmg)
		else: _skill(dmg); _echo(_skill.bind(dmg * 0.5))
		return
	if act.has("art"): _cast(act.art, dmg * (1 + game.mods.power)); if act.art not in ["ally", "ward", "great"]: _echo(_cast.bind(act.art, dmg * 0.5 * (1 + game.mods.power)))
	if act.has("art"): return
	if act.has("rush"): _rush(dmg); return
	if act.has("call"): _call(dmg); return
	if act.has("seeds"):
		game.sfx.hit("leaf", 0, 1 + 0.06 * (chain % 6)); var at := position + Vector2(f * 20, -25 if ground or not aloft else -20); var way := Vector2(f, 0)
		if aim: way = Vector2(f, clampf((aim.mid.y - at.y) / maxf(30, absf(aim.mid.x - at.x)), -0.8, 0.8)).normalized()
		for i in act.seeds: game.shoot({"p": at, "v": way.rotated((i - (act.seeds - 1) / 2.0) * 0.16) * 350, "elem": e, "dmg": dmg, "mine": true, "r": 7, "push": act.push, "last": act.get("heavy", false) and not act.has("rush"), "life": 0.9 * (1 + game.mods.reach)})
		g.jet(at, way, e, 8, 110); g.ring(at, 12, e, 0.18)
		if not act.has("reach"): return
	var r: float = act.reach * (1 + game.mods.reach) ; var c := position + Vector2(f * r * 0.12, -27)
	game.sfx.hit({"fire": "fire", "water": "splash", "azure": "wildfire", "abyss": "splash", "elder": "roots", "wind": "gust", "gale": "gust", "volt": "zap", "arc": "zap", "dark": "gloom", "void": "gloom"}.get(e, "leaf"), -6 if not act.get("heavy", false) else -2)
	match act.get("like", act.move):
		"jab": # straight, then a hook from under it
			if act.move == "punch2": g.stroke("under", c + Vector2(-f * 8, 4), f, e, r / 116.0, 0.28)
			else: g.stroke("thrust", c + Vector2(-f * 4, -2), f, e, r / 118.0, 0.28)
			g.jet(c + Vector2(f * r * 0.6, 0), Vector2(f, -0.1), e, 5, 210, 0.4)
		"flare": g.stroke("rise", c + Vector2(0, 8), f, e, r / 100.0, 0.3); g.jet(c + Vector2(f * r * 0.5, 0), Vector2(f * 0.4, -1), e, 7, 260, 0.4, -50)
		"ringfire": g.stroke("turn", c + Vector2(-f * r * 0.12, 6), f, e, r / 122.0, 0.29)
		"rise": g.stroke("rise", c + Vector2(f * 2, 2), f, e, 0.86, 0.28, 0.0, Vector2(0, -30)); g.jet(c + Vector2(f * r * 0.4, -10), Vector2(f * 0.2, -1), e, 12, 290, 0.3, -30)
		"whip": # over, then back up from under
			var to_: float = clampf(((aim.mid.y if aim else c.y) - c.y) / r, -0.6, 0.4); if not _bends(): g.stroke("over" if not act.get("under", act.move not in ["whip1", "air1"]) else "under", c + Vector2(-f * r * 0.06, 0), f, e, r / 116.0, 0.28, to_ * f); g.burst(position + Vector2(f * r * 0.9, -24), e, 6, 130, 40, 3, 0.5, 420)
		"spear":
			if not _bends(): g.stroke("thrust", c + Vector2(-f * r * 0.02, -2), f, e, r / 118.0, 0.28)
			g.jet(c + Vector2(f * r * 0.86, 0), Vector2(f, 0), e, 8, 260, 0.4, 300)
		"whip2": g.stroke("over", c + Vector2(-f * r * 0.06, 0), f, e, r / 116.0, 0.3); game.later(0.06, func(): if g.loud > 0.5: g.stroke("under", position + Vector2(0, -27), f, e, r / 125.7, 0.3)); g.burst(position + Vector2(f * r * 0.9, -22), e, 9, 170, 40, 4, 0.5, 420)
		"axe": g.stroke("fall", c + Vector2(-f * 4, 0), f, e, r / 118.0, 0.31, 0.0, Vector2(0, 14)); g.jet(c + Vector2(f * r * 0.6, 20), Vector2(f * 0.6, 1), e, 12, 260, 0.4)
		"twirl": if not _bends(): g.stroke("turn", c + Vector2(-f * r * 0.12, 4), f, e, r / 122.0, 0.31); game.later(0.1, func(): if g.loud > 0.5: g.stroke("turn", position + Vector2(0, -34), -f, e, r / 143.2, 0.29)) # and round again
		"crash": # the wave she lifted comes down
			g.stroke("fall", c + Vector2(-f * 4, 0), f, e, r / 118.0, 0.33, 0.0, Vector2(f * 6, 12))
			game.shake(6)
			for i in 6: var x := c.x + f * (20 + i * r * 0.15); g.jet(Vector2(x, position.y), Vector2(f * 0.5, -1), e, 6, 220 - i * 16, 0.25, 420)
		"slam":
			game.shake(6); game.sfx.hit("roots"); g.stroke("fall", c + Vector2(-f * 6, 0), f, e, maxf(0.7, r / 118.0), 0.31)
			if ground:
				for i in 5: g.spikes(Vector2(position.x + f * (22 + i * 17), position.y), e, 46 - absi(i - 2) * 9, 0.6, 9)
		"lash": # a vine goes on where the staff stops
			g.vine(position + Vector2(f * 16, -30), position + Vector2(f * r, -22 + (clampf(aim.mid.y - position.y + 22, -50, 30) if aim else 0.0)), 0.34, e, 3.0 if form <= 0 else 5.0); g.stroke("thrust", c + Vector2(0, 2), f, e, r / 118.0, 0.28)
		"petals": g.stroke("over", c + Vector2(-f * 8, 0), f, e, r / 116.0, 0.29); for i in 8: var a := randf_range(-0.8, 0.6); g.bits.append([c.x + f * 40, c.y, f * cos(a) * randf_range(80, 260), sin(a) * 140, 0.8, 0.8, randf_range(3, 5), Color("f0a8bc"), 40.0, 3.0])
		"thorns": # brambles run out along the ground
			game.sfx.hit("roots", -4); for i in 7: game.later(i * 0.022, func(): var x := position.x + f * (18 + i * r / 7.4); g.spikes(Vector2(x, game.floor_at(x, position.y - 6)), e if form <= 0 else "grass", 22 + 13 * absf(sin(i * 1.7)), 0.55, 6); g.burst(Vector2(x, game.floor_at(x, position.y - 6)), e, 3, 60, 50, 3))
		"waltz": # leaves with edges, round and back
			g.stroke("turn", c + Vector2(-f * r * 0.12, 5), f, e, r / 122.0, 0.31); game.later(0.09, func(): if g.loud > 0.5: g.stroke("turn", position + Vector2(0, -36), -f, e, r / 137.9, 0.31))
			for i in 9: var a := randf() * TAU; g.bits.append([c.x + cos(a) * 30, c.y + sin(a) * 12, -sin(a) * f * 200, cos(a) * 80, 0.7, 0.7, 4.0, Color("f0a8bc"), 20.0, 2.0])
		"flurry": g.stroke("thrust", c + Vector2(-f * 4, -8), f, e, r / 118.0, 0.22); g.jet(c + Vector2(f * r * 0.5, 0), Vector2(f, 0), e, 6, 330, 0.5)
		"wheel": g.stroke("over", c + Vector2(-f * 4, 0), f, e, r / 116.0, 0.28); game.later(0.05, func(): if g.loud > 0.5: g.stroke("under", position + Vector2(0, -30), f, e, r / 116.0, 0.3)); g.jet(c, Vector2(f, -0.2), e, 8, 260, 0.9)
		"burst": game.shake(9); game.sfx.hit("fire", 1, 0.7); g.stroke("turn", c + Vector2(0, 8), f, e, r / 122.0, 0.31); g.stroke("rise", c + Vector2(-f * 34, 4), f, e, 1.0, 0.29, 0.0, Vector2(0, -26)); g.burst(c, e, 22, 340, 20, 5, 0.6); game.lens.wave(c, 150, 7, 0.45); for i in 10: var a := TAU * i / 10; g.jet(c, Vector2(cos(a), sin(a)), e, 4, 380, 0.1, 0)
		"meteor":
			game.shake(16); game.sfx.hit("slam", 3); game.sfx.hit("wildfire", 1); game.lens.shock(3); game.lens.wave(position, 260, 10, 0.7); back_.pillar(position + Vector2(f * 20, 0), e, 0.6, 40)
			for i in range(-4, 5): game.later(absi(i) * 0.035, func(): var x := position.x + i * 26; back_.pillar(Vector2(x, game.floor_at(x, position.y - 6)), e, 0.4, 12); g.jet(Vector2(x, position.y), Vector2(i * 0.15, -1), e, 8, 260, 0.4, -30))
		"ribbon": g.stroke("turn", c + Vector2(-f * r * 0.12, 6), f, e, r / 122.0, 0.29); game.later(0.07, func(): if g.loud > 0.5: g.stroke("under", position + Vector2(0, -30), f, e, r / 116.0, 0.28)); g.burst(c, e, 10, 220, 30, 3, 0.5)
		"rain": # what she lifted falls, pointed
			game.sfx.hit("splash", 0); for i in 9: game.later(i * 0.025, func(): var x := position.x + f * (20 + i * r / 9.0); var y := game.floor_at(x, position.y - 6); g.shapes.append({"kind": "beam", "p": Vector2(x - f * 26, y - 190), "q": Vector2(x, y), "elem": e, "t": 0.0, "len": 0.2}); g.jet(Vector2(x, y), Vector2(0, -1), e, 5, 200, 0.4, 420))
		"gust": # one stroke of a fan, over or under
			g.stroke("under" if act.get("under", act.move in ["fan2", "air3"]) else "over", c + Vector2(-f * 4, 0), f, e, r / 116.0, 0.26, 0.0, Vector2(f * 14, 0)); g.jet(c + Vector2(f * r * 0.6, 0), Vector2(f, 0.05), e, 4, 280, 0.3, 0)
		"hurl": _hurl(dmg * (1 + 2.4 * act.charge), act.charge); return
		"shot": _arrow(0.0, dmg)
		"shot3": for q in [-0.15, 0.0, 0.15]: _arrow(q, dmg * 0.7)
		"volley": # straight up, and then it is weather
			_arrow(-1.3, dmg * 0.4); game.sfx.hit("thunder", -3, 1.3); var x0 := aim.position.x if aim else position.x + f * 150
			for i in 7: game.later(0.22 + i * 0.05, func(): var x := x0 + (i * 3 % 7 - 3) * 27.0; var y := float(game.floor_at(x, game.cam.y)); g.bolt(Vector2(x - f * 40, y - 300), Vector2(x, y), e, 0.24); g.burst(Vector2(x, y - 4), e, 8, 180, 50, 3, 0.4); game.shake(3); game.strike(Rect2(x - 18, y - 90, 36, 94), dmg * 0.55, e, 30, false, position.x))
		"disc": g.stroke("thrust", c + Vector2(-f * 4, 0), f, e, r / 118.0, 0.24); _disc(0.0, dmg * 0.8)
		"discs": g.stroke("turn", c + Vector2(-f * r * 0.12, 5), f, e, r / 122.0, 0.3); for q in [0.0, PI] if not act.get("heavy", false) else [0.0, -0.35, PI, PI + 0.35]: _disc(q, dmg * 0.6)
		"blade": g.stroke("thrust", c + Vector2(-f * 2, 0), f, e, r / 118.0, 0.28); _blade(0.0, dmg * 0.5, 0.42)
		"blades": g.stroke("fall", c + Vector2(-f * 2, 0), f, e, minf(1.2, r / 118.0), 0.31); game.shake(6); game.sfx.hit("gust", 2, 0.7); for q in [-0.22, 0.0, 0.22]: _blade(q + (0.5 if not ground and not aloft else 0.0), dmg * 0.35, 0.5)
		"gyre": g.stroke("turn", c + Vector2(-f * r * 0.12, 5), f, e, r / 122.0, 0.28); game.later(0.08, func(): if g.loud > 0.5: g.stroke("turn", position + Vector2(0, -38), -f, e, r / 137.9, 0.28))
		"updraft": g.stroke("rise", c + Vector2(0, 2), f, e, 0.9, 0.3, 0.0, Vector2(0, -40)); g.jet(position + Vector2(f * 26, 0), Vector2(f * 0.1, -1), e, 9, 380, 0.25, 0); game.sfx.hit("gust", 0, 1.3)
		"tempest": # everything that is not tied down
			game.shake(15); game.sfx.hit("gale", 2); game.sfx.hit("slam", 1); game.lens.wave(c, 260, 9, 0.6); back_.sweep("cyclone", c + Vector2(-f * r * 0.12, 0), f, e, 1.7, 0.6); for i in [-3, -1, 1, 3]: game.later(absi(i) * 0.04, func(): var x: float = position.x + i * 40; back_.pillar(Vector2(x, game.floor_at(x, position.y - 6)), e, 0.42, 11))
			for q in [0.0, PI]: _blade(q, dmg * 0.3, 0.7)
		"undertow": # everything comes to her, and then goes up
			game.shake(14); game.sfx.hit("splash", 3, 0.6); game.sfx.hit("slam"); game.lens.wave(mid, 280, -9, 0.7)
			for foe in game.foes: if not foe.nap and foe.state != "dead" and absf(foe.position.x - position.x) < r + 60 and not foe.cfg.has("boss"): foe.position.x = lerpf(foe.position.x, position.x + signf(foe.position.x - position.x) * 40, 0.6)
			for i in range(-5, 6): g.jet(position + Vector2(i * 15, 0), Vector2(i * 0.06, -1), e, 9, 400 - absi(i) * 26, 0.14, 420)
			back_.pillar(position, e, 0.6, 40)
		"oak": # one tree, all at once
			game.shake(14); game.sfx.hit("roots", 3); game.sfx.hit("bloom", 2); game.lens.wave(position, 240, 8, 0.7); g.tree(position + Vector2(f * 34, 0), 150, 2.0); g.burst(position + Vector2(f * 34, -90), Color("f4b4c4"), 50, 200, 40, 4, 1.6, 30)
			for i in range(-4, 5): if i: game.later(absi(i) * 0.04, func(): var x := position.x + i * 32; g.tree(Vector2(x, game.floor_at(x, position.y - 6)), 40 + 16 * randf(), 1.3))
			var me: Dictionary = team[now]; me.hp = minf(me.max, me.hp + me.max * 0.05)
	var hi := 66.0 if ground else 92.0; var box := Rect2(position.x - (r if act.get("both", false) else 14.0) if f > 0 else position.x - r, position.y - hi, r + (r if act.get("both", false) else 14.0), hi + (16.0 if ground else 44.0))
	if form > 0: box = box.grow_individual(0, 16, 0, 0)
	game.strike(box, dmg, e, act.push, act.get("heavy", false), position.x)
	if act.get("heavy", false) and not act.has("lift") and game.struck.size(): game.impact(game.struck[0].mid, e)
	if arm > 0: _trait(r, dmg, c)
	if act.has("scar"): game.scar(position + Vector2(f * r * (0.0 if act.get("both", false) else 0.5), 0), e, act.scar, 9.0 if form > 0 else 4.0)
	if act.get("heavy", false): _edge(position + Vector2(f * r * 0.7, 0), dmg)
	for i in range(1, act.get("multi", 1)): # the rest of a flurry
		var a := act; game.later(i * 0.055, func(): if act == a and state == "attack": var c2 := position + Vector2(f * r * 0.12, -27); if a.like == "flurry": g.stroke("thrust", c2 + Vector2(-f * 4, [6, -16, -4][i % 3]), f, e, r / 118.0, 0.2, [0.12, -0.16, 0.0][i % 3] * f); game.strike(Rect2(position.x - (r if a.get("both", false) else 14.0) if f > 0 else position.x - r, position.y - hi, r + (r if a.get("both", false) else 14.0), hi + 16), dmg, e, a.push, false, position.x); if not ground: game.launch(70))
	if act.has("lift"): game.launch(act.lift)
	elif not ground: game.launch(70) # keep them up here with you

## The Skyspear gives more of itself: another one comes out of it, as large as he has given it time to be. off: aside, k: 0..1 how long it was held.
const DRAW := 0.85       ## seconds until it is as large as it gets
var drawn := 0.0
var held_t := 0.0
func _throws() -> bool: return arm > 0 and Arms.ALL[id][arm].does == "strike"
func _hurl(dmg: float, k: float, spare := []) -> void:
	var f := spr.face; var at := mid + Vector2(f * 30, -8 if ground else -16); var way_ := Vector2(f, 0.0 if ground else 0.42).normalized()
	if aim and is_instance_valid(aim): way_ = Vector2(f, clampf((aim.mid.y - at.y) / maxf(40, absf(aim.mid.x - at.x)), -0.7, 0.9)).normalized()
	var been := {}; for q in spare: been[q] = 1 # the point of the real one has had them already
	game.shoot({"p": at, "v": way_ * lerpf(680, 980, k), "elem": elem, "dmg": dmg, "mine": true, "r": 9.0 + 15 * k, "push": 50 + 160 * k, "life": lerpf(0.34, 0.75, k) * (1 + game.mods.reach), "pierce": been, "spear": k})
	game.sfx.hit("zap", -3 + 4 * k, 1.3 - 0.5 * k); if k > 0.5: game.sfx.hit("thunder", -5 + 5 * k, 1.4); game.shake(3 + 7 * k); game.lens.wave(at, 60 + 90 * k, 4, 0.35); vel.x -= f * 90 * k
## It has gone through somebody. A full one brings the sky down on them.
func passed(s: Dictionary, f: Foe) -> void:
	if s.get("spear", 0.0) < 1.0: return
	var p := f.position; game.later(0.09, func(): _sky(p, s.dmg * 0.4, 42))

## A blow thrown out of a sprint: everything that carried them goes on without them.
func _rush(dmg: float) -> void:
	var f := spr.face; var g := game.glow; game.shake(6); var c := position + Vector2(f * 34, -26); game.lens.wave(c, 90, 4, 0.35)
	match kin:
		"fire": game.sfx.hit("fire", 1); g.stroke("thrust", c + Vector2(-f * 30, 0), f, elem, 1.05, 0.3, 0.0, Vector2(f * 40, 0)); g.jet(c, Vector2(f, -0.1), elem, 14, 330, 0.45)
		"water":
			game.sfx.hit("splash", 2); g.stroke("under", c + Vector2(-f * 24, 0), f, elem, 1.0, 0.32, 0.0, Vector2(f * 30, 0))
			for i in 7: game.later(i * 0.03, func(): var x := position.x + f * (18 + i * 14); g.jet(Vector2(x, game.floor_at(x, position.y - 6)), Vector2(f * 0.5, -1), elem, 8, 230 - i * 14, 0.25, 420))
		"grass":
			game.sfx.hit("roots", 2); g.stroke("over", c + Vector2(-f * 24, 0), f, elem, 1.0, 0.32, 0.0, Vector2(f * 20, 0))
			for i in 6: game.later(i * 0.03, func(): var x := position.x + f * (22 + i * 17); g.spikes(Vector2(x, game.floor_at(x, position.y - 6)), elem, 26 + i * 7, 0.7))
		"wind": game.sfx.hit("gust", 2, 0.8); g.stroke("thrust", c + Vector2(-f * 26, 0), f, elem, 1.1, 0.3, 0.0, Vector2(f * 60, 0)); g.jet(c, Vector2(f, 0), elem, 10, 420, 0.4, 0); _blade(0.0, dmg * 0.4, 0.5)
		"volt": game.sfx.hit("thunder", -4, 1.5); g.stroke("thrust", c + Vector2(-f * 26, 0), f, elem, 1.1, 0.26, 0.0, Vector2(f * 40, 0)); g.bolt(c + Vector2(-f * 30, -4), c + Vector2(f * 80, 4), elem, 0.2)
		"dark": game.sfx.hit("gloom", 1, 0.8); g.stroke("under", c + Vector2(-f * 24, 0), f, elem, 1.05, 0.32, 0.0, Vector2(f * 30, 0)); for i in 4: game.later(i * 0.04, func(): var x := position.x + f * (24 + i * 24); g.spikes(Vector2(x, game.floor_at(x, position.y - 6)), elem, 40, 0.6))
	var r: float = act.reach * (1 + game.mods.reach); game.strike(Rect2(position.x - 14 if f > 0 else position.x - r, position.y - 70, r + 14, 82), dmg, elem, act.push, true, position.x)

## An edge of air that goes on by itself. off: how far from straight ahead.
func _blade(off: float, dmg: float, life: float) -> void:
	var f := spr.face; var way_ := Vector2(f, 0).rotated(off * f); if aim and off == 0.0: way_ = Vector2(f, clampf((aim.mid.y - mid.y) / maxf(40, absf(aim.mid.x - mid.x)), -0.7, 0.7)).normalized()
	game.shoot({"p": mid + way_ * 24 + Vector2(0, -4), "v": way_ * 470, "elem": elem, "dmg": dmg, "mine": true, "r": 11, "push": 90, "life": life * (1 + game.mods.reach)})

## A ring with an edge: out through everyone, and back to her hand.
## An arrow off the string: it does not stop for anybody.
func _arrow(off: float, dmg: float) -> void:
	var f := spr.face; var at := mid + Vector2(f * 26, -5 if ground else -18); var way := Vector2(f, 0.0 if ground else 0.3).normalized(); if aim and absf(off) < 0.5: way = Vector2(f, clampf((aim.mid.y - at.y) / maxf(40, absf(aim.mid.x - at.x)), -0.6, 0.6)).normalized()
	way = way.rotated(off * f); game.shoot({"p": at, "v": way * 720, "elem": elem, "dmg": dmg, "mine": true, "r": 9, "push": 40, "life": 0.42 * (1 + game.mods.reach), "pierce": {}, "arrow": true}); game.glow.jet(at, way, elem, 7, 300, 0.3, 0); game.glow.burst(at, elem, 6, 160, 0, 2, 0.25); vel.x -= f * 30; game.sfx.hit("zap", -2, 1.5)
func _disc(off: float, dmg: float) -> void:
	var way_ := Vector2(spr.face, 0).rotated(off * spr.face); if aim and off == 0.0: way_ = Vector2(spr.face, clampf((aim.mid.y - mid.y) / maxf(40, absf(aim.mid.x - mid.x)), -0.6, 0.6)).normalized()
	game.shoot({"p": mid + way_ * 20 + Vector2(0, -4), "v": way_ * 520, "elem": elem, "dmg": dmg, "mine": true, "r": 15, "push": 30, "life": 1.3, "disc": true, "age": 0.0, "cut": {}})

## What the weapon in their hands does that the others do not. r: how far this blow reached, c: the middle of it.
func _trait(r: float, dmg: float, c: Vector2) -> void:
	var f := spr.face; var g := game.glow; var heavy: bool = act.get("heavy", false); var hits := game.struck.duplicate()
	match Arms.ALL[id][arm].does:
		"burn": if heavy: for i in [0.45, 0.85]: var x: float = position.x + f * r * i; game.patch(Vector2(x, game.floor_at(x, position.y - 6)), "burning", 26)
		"reel": for q in hits: if is_instance_valid(q) and not q.cfg.has("heavy") and not q.cfg.has("boss"): q.vel.x = clampf((position.x + signf(q.position.x - position.x) * 40 - q.position.x) * 4.5, -430, 430)
		"spout": if heavy: for i in 5: game.later(0.03 + i * 0.045, func(): var x := position.x + f * (r + i * 34); var y := game.floor_at(x, position.y - 6); g.pillar(Vector2(x, y), elem, 0.34, 9); g.jet(Vector2(x, y), Vector2(f * 0.3, -1), elem, 6, 260, 0.3, 420); game.strike(Rect2(x - 20, y - 74, 40, 78), dmg * 0.5, elem, 90, false, position.x))
		"quake": if heavy and ground: game.shake(10); game.lens.wave(position + Vector2(f * r * 0.5, 0), 220, 6, 0.45); for q in game.foes: if not q.nap and q.state not in ["dead", "in"] and not q.cfg.has("boss") and q.ground and absf(q.position.x - position.x - f * r * 0.5) < 190: q.vel.y = -250 if not q.cfg.has("heavy") else -120; q.ground = false; q.hold(0.7)
		"reap": if hits.size(): var me: Dictionary = team[now]; me.hp = minf(me.max, me.hp + minf(6, hits.size()) * 0.7); for q in hits.slice(0, 5): if is_instance_valid(q): g.bits.append([q.mid.x, q.mid.y, (mid.x - q.mid.x) * 2.2, (mid.y - q.mid.y) * 2.2, 0.45, 0.45, 4.0, "grass", 0.0, 0.0])
		"gusts": if act.get("like", "") == "gust": _blade(0.0, dmg * 0.45, 0.42)
		"arrows": if act.like == "rise": _arrow(0.0 if ground else 0.35, dmg * 0.6) # and one more from anywhere
		"loose": for q in hits.slice(0, 2): if is_instance_valid(q): var near_ := game.foes.filter(func(o): return o != q and not o.nap and o.state not in ["dead", "in"] and o.mid.distance_to(q.mid) < 120); if near_.size(): g.bolt(q.mid, near_[0].mid, elem, 0.2); game.hurt(near_[0], dmg * 0.4, elem, 20, false, position.x, true)
		"strike":
			if act.move.ends_with("sky1") or act.like == "spear": _hurl(dmg * 0.55, 0.0, hits)
			if heavy and hits.size() and is_instance_valid(hits[0]): var p: Vector2 = hits[0].position; game.later(0.1, func(): _sky(p, dmg * 0.7, 46))
		"wane": for q in hits.slice(0, 6): if is_instance_valid(q) and not q.cfg.has("boss"): q.mark = "cursed"; q.mark_t = 6.0; q.vel.x *= -0.4
		"bite": # it draws something out of each of them, and it goes into the lantern
			if hits.size(): var me: Dictionary = team[now]; me.hp = minf(me.max, me.hp + minf(4, hits.size()) * 0.9)
			for q in hits.slice(0, 5): if is_instance_valid(q): for i in 4: var o: Vector2 = q.mid + Vector2(randf_range(-10, 10), randf_range(-12, 12)); g.bits.append([o.x, o.y, (mid.x - o.x) * 2.0 + randf_range(-30, 30), (mid.y - o.y) * 2.0 - randf_range(10, 60), 0.5, 0.5, randf_range(3, 5), Color("a8dcff") if form <= 0 else Color("ffb0c8"), 0.0, 0.0])
			if heavy: # opened: what was in it goes looking for somebody
				var o := mid + Vector2(f * r * 0.7, 6); game.sfx.hit("nightfall", -8, 1.5); g.ring(o, 60, elem, 0.35); var L := _near_(300.0); L.sort_custom(func(a, b): return a.mid.distance_to(o) < b.mid.distance_to(o))
				for i in 4: var to: Vector2 = L[i % L.size()].mid if L.size() else o + Vector2(f * 200, (i - 1.5) * 40); game.later(0.05 + i * 0.07, func(): game.shoot({"p": o + Vector2(0, -8 * i), "v": (to - o).normalized().rotated((i - 1.5) * 0.16) * 330, "r": 12, "dmg": dmg * 0.3, "elem": elem, "push": 30, "life": 0.95, "mine": true}); game.sfx.hit("gloom", -7, 1.4 + i * 0.1))
		"sweep": for q in hits: if is_instance_valid(q) and not q.cfg.has("heavy") and not q.cfg.has("boss") and not act.has("lift"): q.vel.y = -170; q.ground = false

## Her plain blows are the stream itself (Stream), not a mark in the air.
func _bends() -> bool: return kin == "water" and arm == 0
func _a(x: float) -> float: return x if spr.face > 0 else PI - x

## One bolt, out of whatever is overhead, onto one place.
func _sky(p: Vector2, dmg: float, r: float) -> void:
	var g := game.glow; p.y = game.floor_at(p.x, p.y - 6); for i in 2: g.bolt(p + Vector2(randf_range(-40, 40), -330), p, elem, 0.3)
	g.pillar(p, elem, 0.24, 14 + r * 0.12); g.burst(p + Vector2(0, -8), elem, 16, 260, 50, 4, 0.4); game.sfx.hit("zap", 0, randf_range(0.8, 1.2)); game.shake(5); game.blaze(p, elem, 1.4); game.strike(Rect2(p.x - r, p.y - 110, r * 2, 116), dmg, elem, 70, true, p.x)
## A hand out of the floor for each of them.
func _grasp(who: Array, secs: float) -> void:
	for q in who: if is_instance_valid(q) and q.state != "dead": var y := game.floor_at(q.position.x, q.position.y - 6); game.glow.pillar(Vector2(q.position.x, y), elem, secs, 13); if not q.cfg.has("boss"): q.hold(secs); q.vel = Vector2.ZERO; if q.cfg.has("fly"): q.position.y = minf(q.position.y + 40, y - 6)
func _near_(far: float) -> Array: return game.foes.filter(func(q): return not q.nap and q.state not in ["dead", "in"] and absf(q.position.x - position.x) < far)

func _skill(dmg: float) -> void:
	var f := spr.face; var g := game.glow
	match id:
		"juno": # straight out of her hands, into the first, and on
			game.sfx.hit("thunder", -2, 1.4); game.shake(6); g.stroke("thrust", mid + Vector2(f * 6, 0), f, elem, 1.0, 0.24); game.lens.wave(mid + Vector2(f * 30, 0), 110, 5, 0.35); var from := mid + Vector2(f * 20, -4); var hit_ := []; var far: float = 230.0 * (1 + game.mods.reach)
			for k in 6:
				var best: Foe = null; var d0: float = far if k == 0 else 150.0; for q in game.foes: if q not in hit_ and not q.nap and q.state not in ["dead", "in"] and (k > 0 or (q.position.x - position.x) * f > -10): var d := q.mid.distance_to(from); if d < d0: d0 = d; best = q
				if best == null: break
				hit_.append(best); var a := from; var b := best.mid; from = b; game.later(k * 0.05, func(): g.bolt(a, b, elem, 0.3); g.burst(b, elem, 10, 200, 30, 4, 0.4); game.sfx.hit("zap", -3, 0.9 + k * 0.1); if is_instance_valid(best) and best.state != "dead": game.strike(Rect2(b.x - 12, b.y - 14, 24, 28), dmg * 1.5, elem, 90, true, a.x); if is_instance_valid(best) and best.state != "dead": best.hold(0.5))
			if hit_.is_empty(): g.bolt(from, from + Vector2(f * far, randf_range(-20, 10)), elem, 0.3)
		"morrow": # it goes along the floor without him, and brings them back
			game.sfx.hit("gloom", 2, 0.8); game.shake(4); g.stroke("under", mid + Vector2(-f * 4, 4), f, elem, 1.0, 0.32); game.lens.wave(position + Vector2(f * 70, -16), 150, -6, 0.5); var who := _near_(210.0 * (1 + game.mods.reach)).filter(func(q): return (q.position.x - position.x) * f > -20)
			for i in 6: game.later(i * 0.035, func(): var x := position.x + f * (30 + i * 30); g.spikes(Vector2(x, game.floor_at(x, position.y - 6)), elem, 44, 0.6))
			for q in who.slice(0, 9): game.later(0.08 + absf(q.position.x - position.x) * 0.0008, func(): if is_instance_valid(q) and q.state != "dead": g.vine(mid + Vector2(f * 10, 0), q.mid, 0.3, elem, 6.0); if not q.cfg.has("boss") and not q.cfg.has("heavy"): q.vel.x = (position.x + f * 34 - q.position.x) * 4.2; q.vel.y = -90)
			game.later(0.3, func(): if state != "down": g.stroke("fall", mid + Vector2(f * 10, 0), f, elem, 1.0, 0.3); game.shake(7); game.strike(Rect2(position.x - (20 if f > 0 else 110), position.y - 80, 130, 90), dmg * 2.0, elem, 40, true, position.x))
		"ashka": # a road of flame that runs along the ground and keeps burning
			game.sfx.hit("wildfire", -3); game.shake(4); g.stroke("under", mid + Vector2(-f * 4, 0), f, elem, 0.95, 0.32); game.lens.wave(position + Vector2(f * 30, -20), 110, 4, 0.4)
			for i in 14: game.later(i * 0.08, func(): for n in 3: game.heat.append([Vector2(position.x + f * (60 + n * 50), position.y - 34), 0.1]))
			for i in 6: game.later(i * 0.05, func():
				var p := Vector2(position.x + f * (34 + i * 30), game.floor_at(position.x + f * (34 + i * 30), position.y - 6)); g.jet(p, Vector2(0, -1), elem, 16, 190, 0.5, -40); g.ring(p, 20, elem, 0.3, 0.5); game.strike(Rect2(p.x - 19, p.y - 62, 38, 66), dmg, elem, 110, true, position.x); if i % 2 == 1: game.patch(p, "burning", 34))
		"maren": # a wall of water bursts up round her and leaves the ground wet
			game.sfx.hit("splash", 2); game.sfx.hit("whoosh", 0, 0.7); game.shake(5); game.lens.wave(position + Vector2(0, -20), 170, 7, 0.65); game.later(0.12, func(): game.lens.wave(position + Vector2(0, -20), 130, 4, 0.5)); g.stroke("turn", mid + Vector2(0, 6), f, elem, 1.0, 0.34); game.later(0.08, func(): g.stroke("rise", mid + Vector2(-f * 34, 4), f, elem, 0.9, 0.32))
			for i in range(-4, 5): g.jet(position + Vector2(i * 20, 0), Vector2(i * 0.1, -1), elem, 9, 250 - absi(i) * 22, 0.2, 420)
			game.strike(Rect2(position.x - 98, position.y - 86, 196, 98), dmg, elem, 260, true, position.x); game.patch(position + Vector2(-46, 0), "wet", 48); game.patch(position + Vector2(46, 0), "wet", 48)
		"linden": # roots older than the wood take hold of everyone ahead
			game.sfx.hit("roots", 2); game.shake(4); g.stroke("fall", mid + Vector2(-f * 6, -2), f, elem, 0.9, 0.32); game.lens.wave(position + Vector2(f * 80, 0), 120, 4, 0.5)
			for i in 34: var x := position.x + f * randf_range(0, 170); g.bits.append([x, position.y - randf_range(0, 20), f * randf_range(10, 60), randf_range(-90, -30), 1.4, 1.4, 3.0, elem, 34.0, 1.2])
			for i in 7: game.later(i * 0.035, func(): var x := position.x + f * (26 + i * 21); g.spikes(Vector2(x, game.floor_at(x, position.y - 6)), elem, 34 + 8 * (i % 3), 1.0); g.burst(Vector2(x, position.y), elem, 4, 80, 50, 3))
			game.strike(Rect2(position.x + (10 if f > 0 else -176), position.y - 60, 166, 72), dmg, elem, 20, true, position.x, "hold"); game.patch(position + Vector2(f * 60, 0), "rooted", 44); game.patch(position + Vector2(f * 130, 0), "rooted", 44)

		"kestrel": # two walls of air, one each way, and whatever they meet goes with them
			game.sfx.hit("gust", 3, 0.7); game.shake(5); game.lens.wave(mid, 190, 7, 0.5); g.stroke("turn", mid + Vector2(0, 6), f, elem, 1.0, 0.3); game.later(0.07, func(): g.stroke("turn", mid + Vector2(0, -16), -f, elem, 0.8, 0.3))
			for i in [1, 3, 5]: game.later(i * 0.05, func():
				for q in [-1, 1]: var x: float = position.x + q * i * 32; var y := game.floor_at(x, position.y - 6); g.pillar(Vector2(x, y), elem, 0.34, 10 + i); g.jet(Vector2(x, y - 20), Vector2(q, -0.2), elem, 5, 260, 0.3, 0); game.strike(Rect2(x - 32, y - 84, 64, 90), dmg, elem, 210, true, position.x))

## The great blow of each form: as big as the picture will hold.
func _power(dmg: float) -> void:
	if game.boss == null: game.dusk = 0.9
	if kin == "fire": for i in 7: game.later(0.1 + i * 0.05, func(): for s in [-1, 1]: var x: float = clampf(position.x + s * (30 + i * 40), game.left + 6, game.right - 6); game.glow.spikes(Vector2(x, game.floor_at(x, position.y - 6)), elem, 54, 0.7))
	if kin == "fire": game.later(0.5, func(): if form > 0: game.grove.sweep("nova", position + Vector2(0, -40), spr.face, elem, 2.0, 0.7); game.shake(16))
	var g := game.glow; game.shake(12); game.hud.say_art(kit.power.capitalize(), elem); game.lens.shock(3); game.lens.wave(mid, 300, -8 if kin == "water" else 9, 0.8); game.sfx.hit("roar", -2)
	great(dmg, true)

## The great art of each element: once in a while at any time, and far greater with nothing held back.
func great(dmg: float, all: bool) -> void:
	game.great_at = game.clock
	var g := game.glow; var e := elem; var f := spr.face; var c := position + Vector2(f * 84, 0); var foe := _mark(210); if foe: c.x = foe.position.x
	c.x = clampf(c.x, game.left + 30, game.right - 30); c.y = float(game.floor_at(c.x, position.y - 6)); safe = maxf(safe, 0.5)
	match kin:
		"fire": # there and back, through everyone, too fast to follow; then all of it goes up, among them (so an odd number of times)
			var n := 7 if all else 5; safe = maxf(safe, 0.22 + n * 0.13); var x0 := position.x
			for i in n: game.later(i * 0.075, func():
				var a := position; var to := clampf(x0 + f * ((150.0 if all else 128.0) if i % 2 == 0 else (-110.0 if all else -60.0)), game.left + 14, game.right - 14)
				for q in 7: position.x = lerpf(a.x, to, q / 7.0); position.y = game.floor_at(position.x, minf(a.y, float(game.world.ground(position.x)))); g.ghost(spr, e)
				position = Vector2(to, game.floor_at(to, minf(a.y, float(game.world.ground(to))))); spr.face = 1 if to > a.x else -1; g.shapes.append({"kind": "beam", "p": a + Vector2(0, -26), "q": position + Vector2(0, -26), "elem": e, "t": 0.0, "len": 0.2}); game.sfx.hit("dash", 0, 1.5); game.shake(6 if all else 3)
				game.strike(Rect2(minf(a.x, to), minf(a.y, position.y) - 70, absf(to - a.x), 80), dmg * 0.34, e, 20, false, a.x); if all: game.scar(Vector2((a.x + to) / 2, position.y), e, 60, 8.0))
			game.later(n * 0.075 + 0.1, func():
				game.shake(18 if all else 10); game.sfx.hit("wildfire", 3 if all else 0); game.sfx.hit("slam", 2); game.lens.shock(4 if all else 2); if all: game.flash(0.3, Color("c0e0ff"))
				var r := 170 if all else 104; for i in range(-5 if all else -3, 6 if all else 4): var x := position.x + i * 30; g.pillar(Vector2(x, game.floor_at(x, position.y - 6)), e, 0.6, 16 if all else 12)
				game.strike(Rect2(position.x - r, position.y - 130, r * 2, 140), dmg * 1.1, e, 300, true, position.x))
		"water": # she is not in the wave, she is the wave: everyone it meets comes along, and then it breaks
			var z := 1.3 if all else 1.05; var secs := 0.95 if all else 0.8; locked = secs + 0.34; unseen = secs + 0.12; safe = maxf(safe, locked + 0.4); game.sfx.hit("splash", 3, 0.6); game.sfx.hit("roar", -4, 0.8); g.burst(mid, e, 30, 240, 60, 5, 0.7, 300); game.lens.wave(mid, 200, -6, 0.5)
			var w_ := Call.new(); w_.size = z; w_.begin(game, "breaker", position + Vector2(f * 10, 0), f, dmg * 0.22, e); var last := [position.x]; var n := int(secs / 0.03)
			for i in n: game.later(i * 0.03, func():
				if state == "down": return
				var x: float = clampf(last[0] + f * (13.5 if all else 12.0), game.left + 60, game.right - 60); if absf(x - last[0]) < 1: x = last[0]
				last[0] = x; position = Vector2(x, game.world.ground(x)) if game.hall == null else Vector2(x, position.y); if is_instance_valid(w_): w_.position.x = x
				if i % 3 == 0: g.jet(position + Vector2(f * 30, -randf_range(20, 70)), Vector2(-f, -0.6), e, 5, 260, 0.5, 300)
				for q in game.foes: if not q.nap and q.state not in ["dead", "in"] and not q.cfg.has("boss") and (q.position.x - x) * f > -60 and (q.position.x - x) * f < 84: q.position.x = clampf(x + f * (22 + q.get_instance_id() % 40), game.left + 12, game.right - 12); q.vel = Vector2(0, -30); q.position.y = minf(q.position.y, position.y - 14 - 40 * absf(sin(i * 0.3 + q.get_instance_id() % 9))); q.ground = false; q.held = maxf(q.held, 0.2))
			game.later(secs + 0.02, func(): # it stands up
				if state == "down": return
				if is_instance_valid(w_): w_.t = maxf(w_.t, Call.LIFE.breaker - 0.12)
				game.sfx.hit("splash", 2, 0.8); for i in range(-3, 4): g.jet(position + Vector2(f * 40 + i * 18, 0), Vector2(i * 0.04, -1), e, 8, 420 - absi(i) * 30, 0.14, 420)
				game.grove.pillar(position + Vector2(f * 40, 0), e, 0.4, 30); for q in game.foes: if not q.nap and q.state not in ["dead", "in"] and not q.cfg.has("boss") and absf(q.position.x - position.x) < 130: q.vel = Vector2(0, -430); q.ground = false; q.held = maxf(q.held, 0.4))
			game.later(secs + 0.32, func(): # and comes down
				if state == "down": return
				var c2 := position + Vector2(f * 40, 0); _do({"move": "crash", "len": 0.42, "at": 2.0}, "attack"); g.stroke("fall", mid + Vector2(f * 30, 0), f, e, 1.1, 0.34); game.shake(19 if all else 13); game.stop(0.07); game.sfx.hit("slam", 4, 0.8); game.sfx.hit("splash", 4, 0.6); game.lens.shock(3); game.lens.wave(c2, 300, 10, 0.6); g.burst(c2 + Vector2(0, -20), e, 60, 360, 90, 5, 0.9, 420); for i in range(-4, 5): g.jet(c2 + Vector2(i * 22, 0), Vector2(i * 0.12, -1), e, 6, 300, 0.2, 420)
				for q in game.foes: if not q.cfg.has("fly") and absf(q.position.x - c2.x) < 170: q.vel.y = 700
				var w := 190.0 if all else 140.0; game.strike(Rect2(c2.x - w, c2.y - 230, w * 2, 240), dmg * 2.0, e, 210, true, c2.x); if game.struck.size(): game.impact(c2 + Vector2(0, -30), e)
				game.patch(c2, "wet", 60); if all: for s_ in [-1, 1]: var x := clampf(c2.x + s_ * 84, game.left + 40, game.right - 40); g.great("leviathan", Vector2(x, game.floor_at(x, c2.y - 6)), -s_, e, 0.95, 0.95)
				if all: game.later(0.12, func(): game.strike(Rect2(c2.x - 190, c2.y - 200, 380, 210), dmg * 1.2, e, 120, true, c2.x)); game.scar(c2, e, 90, 8.0))
		"grass": # from one to the next on a vine, and he does not let go of any of them
			var n := 9 if all else 6; var tied := []; var gap_ := 0.085; var x0 := position.x; locked = n * gap_ + 0.42; safe = maxf(safe, locked + 0.4); game.sfx.hit("roots", 2, 1.2)
			for i in n: game.later(i * gap_, func():
				if state == "down": return
				var best: Foe = null; var d0 := 330.0; for q in game.foes: if q not in tied and not q.nap and q.state not in ["dead", "in"]: var d := absf(q.position.x - position.x) + 0.6 * absf(q.mid.y - mid.y); if d < d0: d0 = d; best = q
				if best == null: return
				var a := mid; var side := signf(best.position.x - position.x); if side == 0: side = f
				var to := Vector2(clampf(best.position.x + side * 20, game.left + 14, game.right - 14), 0); to.y = minf(game.floor_at(to.x, best.position.y - 4), best.position.y); g.vine(a, best.mid, 0.3, e, 6.0)
				for k in 5: var u := k / 5.0; position = Vector2(lerpf(a.x, to.x, u), lerpf(a.y + kit.tall * 0.5, to.y, u) - sin(u * PI) * 34); g.ghost(spr, e)
				position = to; spr.face = int(-side); spr.play(["lash", "sweep", "whirl"][i % 3], 0.2, false); tied.append(best); best.hold(1.6); game.sfx.hit("leaf", -2, 0.9 + i * 0.07); game.sfx.hit("whoosh", -8, 1.3); g.burst(best.mid, e, 10, 170, 40, 4, 0.5); game.strike(Rect2(best.position.x - 22, best.position.y - best.cfg.h, 44, best.cfg.h + 6), dmg * 0.45, e, 0, false, a.x); game.shake(3)
				var from_ := tied.duplicate(); if from_.size() > 1 and is_instance_valid(from_[-2]): g.vine(from_[-2].mid, best.mid, 0.9, e, 4.0)) # each to the next
			game.later(n * gap_ + 0.06, func():
				if state == "down": return
				var c2 := Vector2(x0, position.y); if tied.size(): c2 = position
				position = Vector2(c2.x, game.floor_at(c2.x, c2.y - 6)); spr.play("slam", 0.5, false); game.sfx.hit("roots", 3, 0.7); for q in tied: if is_instance_valid(q) and q.state != "dead": g.vine(mid, q.mid, 0.34, e, 7.0)
				for k in 8: game.later(k * 0.03, func(): for q in tied: if is_instance_valid(q) and q.state != "dead" and not q.cfg.has("boss"): q.position.x = lerpf(q.position.x, position.x + signf(q.position.x - position.x) * 26, 0.3); q.position.y = minf(q.position.y, game.world.ground(q.position.x))))
			game.later(n * gap_ + 0.34, func(): # and pulls
				if state == "down": return
				var p := position; game.shake(20 if all else 13); game.stop(0.08); game.sfx.hit("slam", 4, 0.8); game.sfx.hit("bloom", 2, 0.8); game.lens.shock(3); game.lens.wave(p, 260, 10, 0.6); g.burst(p + Vector2(0, -30), e, 50, 330, 50, 5, 1.0, 90); g.burst(p + Vector2(0, -30), Color("f4b4c4"), 34, 260, 40, 4, 1.4, 40); for i in [-3, -2, 2, 3]: game.later(absi(i) * 0.02, func(): var x: float = p.x + i * 40; g.spikes(Vector2(x, game.floor_at(x, p.y - 6)), e, 34, 0.4, 7))
				game.strike(Rect2(p.x - 130, p.y - 130, 260, 140), dmg * 2.0, e, 150, true, p.x); if game.struck.size(): game.impact(p + Vector2(0, -30), e)
				if all: for s_ in [-1, 1]: var x: float = p.x + s_ * 118; g.great("hand", Vector2(x, game.floor_at(x, p.y - 6)), -s_, e, 1.0, 1.0, -s_ * 70.0)
				if all: game.later(0.5, func(): game.shake(14); game.sfx.hit("slam", 3); game.strike(Rect2(p.x - 150, p.y - 170, 300, 180), dmg * 1.5, e, 60, true, p.x, "hold")); var me: Dictionary = team[now]; me.hp = minf(me.max, me.hp + me.max * 0.12); game.tally.count(self, mid + Vector2(0, -40), me.max * 0.12, "heal"); game.scar(p, e, 100, 8.0))
		"volt": # she goes up as one, and comes down as all of them
			var n := 9 if all else 6; var gap_ := 0.1; var secs := 0.16 + n * gap_; var p := position; locked = secs + 0.4; unseen = secs + 0.02; safe = maxf(safe, locked + 0.4); if game.boss == null: game.dusk = secs + 0.3
			g.bolt(p, p + Vector2(0, -340), e, 0.34); g.pillar(p, e, 0.3, 24); game.sfx.hit("thunder", 2, 1.2); game.shake(10); game.flash(0.25, Elements.color(e, 3)); var last := [p]; var done_ := []
			for i in n: game.later(0.16 + i * gap_, func():
				if state == "down": return
				var L := _near_(420.0 if all else 320.0); var fresh := L.filter(func(q): return q not in done_); if fresh.is_empty(): done_.clear(); fresh = L
				var to := Vector2(p.x + f * (60 + i * 26), p.y); if fresh.size(): fresh.sort_custom(func(a, b): return absf(a.position.x - last[0].x) < absf(b.position.x - last[0].x)); done_.append(fresh[0]); to = fresh[0].position
				to = Vector2(clampf(to.x, game.left + 14, game.right - 14), 0); to.y = game.floor_at(to.x, minf(p.y, float(game.world.ground(to.x)))); g.bolt(last[0] + Vector2(0, -30), to + Vector2(0, -20), e, 0.3); last[0] = to; position = to; _sky(to, dmg * 0.62, 44); g.ghost(spr, e); if i % 2: game.lens.wave(to, 130, 5, 0.3))
			game.later(secs + 0.06, func(): # and she is standing in the middle of it
				if state == "down": return
				var c2 := position; spr.play("meteor" if spr.info.moves.has("meteor") else "gale", 0.6, false); game.shake(20 if all else 14); game.stop(0.08); game.sfx.hit("thunder", 5, 0.8); game.sfx.hit("slam", 3); game.lens.shock(4 if all else 3); game.lens.wave(c2, 300, 10, 0.6); game.flash(0.35, Elements.color(e, 3))
				for i in range(-4 if all else -3, 5 if all else 4): var x := c2.x + i * 34; game.later(absi(i) * 0.025, func(): g.pillar(Vector2(x, game.floor_at(x, c2.y - 6)), e, 0.34, 15); g.bolt(Vector2(x + randf_range(-30, 30), c2.y - 320), Vector2(x, game.floor_at(x, c2.y - 6)), e, 0.28))
				var w := 180.0 if all else 128.0; game.strike(Rect2(c2.x - w, c2.y - 170, w * 2, 180), dmg * 2.0, e, 260, true, c2.x); if game.struck.size(): game.impact(c2 + Vector2(0, -30), e)
				if all: game.scar(c2, e, 100, 8.0))
		"dark": # the lights go out, and something is doing this to them
			var secs := 1.0 if not all else 1.25; var far_ := 420.0 if all else 320.0; var p := position; locked = secs + 0.46; unseen = secs; safe = maxf(safe, locked + 0.4); game.dusk = secs + 0.5; game.dim_ = maxf(game.dim_, 0.6); game.sfx.hit("nightfall", 4); game.lens.wave(mid, 340, -8, 0.8); g.burst(mid, e, 30, 120, 40, 6, 0.9, -40)
			var who := _near_(far_); _grasp(who, secs + 0.3); var n := 14 if all else 9
			for i in n: game.later(0.2 + i * (secs - 0.25) / n, func():
				if state == "down": return
				var L := who.filter(func(q): return is_instance_valid(q) and q.state != "dead"); if L.is_empty(): return
				var q: Foe = L[i % L.size()]; var s_ := 1 if i % 2 else -1; position = Vector2(clampf(q.position.x - s_ * 26, game.left + 14, game.right - 14), p.y); spr.face = s_; spr.play(["whip1", "sweep", "lance"][i % 3], 0.2, false); spr.t = 0.5; spr.tick(0.0); g.ghost(spr, e); g.stroke(["over", "under", "thrust"][i % 3], q.mid + Vector2(-s_ * 10, 0), s_, e, 0.8, 0.26); game.sfx.hit("whoosh", -5, 0.7 + i * 0.04); game.sfx.hit("gloom", -8, 1.3); game.shake(3)
				game.strike(Rect2(q.position.x - 30, q.position.y - q.cfg.h, 60, q.cfg.h + 6), dmg * 0.55, e, 0, false, position.x))
			game.later(secs + 0.06, func(): # and he comes up in the middle of what is left
				if state == "down": return
				var L := who.filter(func(q): return is_instance_valid(q) and q.state != "dead"); var x := p.x if L.is_empty() else clampf(L.reduce(func(a, q): return a + q.position.x, 0.0) / L.size(), game.left + 20, game.right - 20); position = Vector2(x, game.floor_at(x, minf(p.y, float(game.world.ground(x))))); spr.face = f; spr.play("crash", 0.7, false); g.pillar(position, e, 0.7, 40 if all else 28)
				for q in L: if not q.cfg.has("boss"): q.vel.x = (x - q.position.x) * 3.4)
			game.later(secs + 0.3, func():
				if state == "down": return
				var c2 := position; var w := 200.0 if all else 140.0; game.shake(20 if all else 13); game.stop(0.09); game.sfx.hit("slam", 4, 0.7); game.sfx.hit("roar", 1, 0.6); game.lens.shock(4 if all else 3); game.lens.wave(c2, 320, 11, 0.6); for i in range(-3, 4): var x := c2.x + i * 38; game.later(absi(i) * 0.03, func(): g.pillar(Vector2(x, game.floor_at(x, c2.y - 6)), e, 0.6, 18 - absi(i) * 2))
				game.strike(Rect2(c2.x - w, c2.y - 180, w * 2, 190), dmg * 1.8, e, 220, true, c2.x); if game.struck.size(): game.impact(c2 + Vector2(0, -30), e); var me: Dictionary = team[now]; var back: float = me.max * minf(0.2, game.struck.size() * (0.03 if all else 0.02)); me.hp = minf(me.max, me.hp + back); game.tally.count(self, mid + Vector2(0, -40), back, "heal")
				if all: game.scar(c2, e, 110, 8.0))
		"wind": # nothing seems to happen, and he is standing behind them
			var secs := 0.72; var far_ := 400.0 if all else 300.0; var p := position; locked = secs + 0.5; unseen = secs; safe = maxf(safe, locked + 0.4); if game.boss == null: game.dusk = secs + 0.2
			var who := game.foes.filter(func(q): return not q.nap and q.state not in ["dead", "in"] and absf(q.position.x - p.x) < far_ and absf(q.mid.y - p.y) < 220); game.sfx.hit("gust", 3, 1.5); g.burst(mid, e, 24, 300, 10, 4, 0.5, 0); for q in 3: g.ghost(spr, e)
			for q in who: if not q.cfg.has("boss"): q.held = maxf(q.held, secs + 0.5); q.vel = Vector2.ZERO
			var n := 26 if all else 18; for i in n: game.later(0.06 + i * (secs - 0.1) / n, func():
				var at_ := Vector2(p.x + randf_range(-far_, far_) * 0.7, p.y - randf_range(14, 90)); if who.size(): var q = who[i % who.size()]; if is_instance_valid(q) and q.state != "dead": at_ = q.mid; if not q.cfg.has("boss"): q.position.y = minf(q.position.y, p.y - 10 - 26 * minf(1, i / 8.0) - q.get_instance_id() % 24); q.vel = Vector2.ZERO; q.ground = false
				var a := randf_range(-0.5, 0.5) + (PI if i % 2 else 0.0); var d := Vector2(cos(a), sin(a)) * randf_range(60, 105); g.shapes.append({"kind": "cut", "p": at_ - d, "q": at_ + d, "elem": e, "t": 0.0, "len": 0.62}); game.sfx.hit("whoosh", -6, 1.5 + 0.03 * i); position = Vector2(clampf(at_.x, game.left + 14, game.right - 14), p.y))
			game.later(secs - 0.02, func(): # there he is
				if state == "down": return
				var x := clampf(p.x + f * (110 if who.size() else 60), game.left + 20, game.right - 20); position = Vector2(x, game.floor_at(x, minf(p.y, float(game.world.ground(x))))); spr.face = f; spr.play("gale", 0.9, false); g.burst(mid, e, 16, 160, 20, 3, 0.5, 0); game.slow = 0.35; game.sfx.hit("gate", -4, 2.0))
			game.later(secs + 0.2, func(): # and there it all is
				if state == "down": return
				game.shake(20 if all else 13); game.stop(0.1); game.sfx.hit("slam", 3, 1.2); game.sfx.hit("gust", 4, 0.7); game.lens.shock(4 if all else 2); game.lens.wave(p, 330, 10, 0.6); g.shapes = g.shapes.filter(func(q): return q.kind != "cut")
				for q in who: if is_instance_valid(q) and q.state != "dead": g.impact(q.mid, e, f, true); g.burst(q.mid, e, 16, 300, 40, 4, 0.6, 60); game.hurt(q, dmg * 2.1, e, 160, true, p.x); if q.state != "dead" and not q.cfg.has("heavy") and not q.cfg.has("boss"): q.held = 0.0; q._go("hurt"); q.vel.y = -260
				if who.size(): game.run_n += who.size(); game.run_t = 2.2; game.impact(who[0].mid if is_instance_valid(who[0]) else p, e)
				if all: game.sfx.hit("screech", 3, 0.8); g.great("falcon", p, 1, e, 1.2, 0.62); game.later(0.24, func(): game.shake(18); game.sfx.hit("slam", 4, 0.8); game.strike(Rect2(p.x - 150, p.y - 190, 300, 200), dmg * 1.4, e, 260, true, p.x); game.scar(p, e, 100, 8.0)))

## What the tree adds to the end of a string: an explosion, a second wave, or five blades.
func _edge(p: Vector2, dmg: float) -> void:
	if game.has("riptide"): game.glow.ring(p, 90, "water", 0.35, 0.4); for q in game.foes: if not q.nap and q.state not in ["dead", "in"] and not q.cfg.has("boss") and absf(q.position.x - p.x) < 190: q.vel.x = (p.x - q.position.x) * 3.2; q.vel.y = minf(q.vel.y, -60)
	if game.mods.edge <= 0 or edge_t > 0: return
	edge_t = 0.9; var f := spr.face; var g := game.glow; var e := elem; p.y = game.floor_at(p.x, position.y - 6)
	match kin:
		"fire": game.later(0.16, func(): game.shake(10); game.sfx.hit("wildfire", 1); game.lens.wave(p + Vector2(0, -24), 130, 6, 0.4); g.ring(p + Vector2(0, -24), 72, e, 0.4); g.pillar(p, e, 0.4, 24); g.burst(p + Vector2(0, -24), e, 44, 320, 60, 5, 0.6); game.strike(Rect2(p.x - 66, p.y - 84, 132, 92), dmg * 0.6, e, 160, true, position.x); game.patch(p, "burning", 40))
		"water": game.later(0.14, func(): var w := Call.new(); w.size = 0.62; w.begin(game, "breaker", Vector2(position.x + f * 40, position.y), f, dmg * 0.55, e); game.sfx.hit("splash", 0, 1.1))
		"grass": game.later(0.12, func(): game.sfx.hit("leaf", 2, 0.8); for i in 5: game.shoot({"p": position + Vector2(f * 16, -28), "v": Vector2(f, 0).rotated((i - 2) * 0.17) * 430, "elem": e, "dmg": dmg * 0.4, "mine": true, "r": 8, "push": 60, "life": 0.7}))
		"wind": game.later(0.12, func(): game.sfx.hit("gust", 1, 1.2); for q in [0.0, 0.16]: _blade(q, dmg * 0.45, 0.8))
		"volt": game.later(0.14, func(): _sky(p, dmg * 0.75, 58))
		"dark": game.later(0.2, func(): game.sfx.hit("gloom", 1, 0.9); g.pillar(p, e, 0.6, 24); game.lens.wave(p, 150, -6, 0.4); game.strike(Rect2(p.x - 70, p.y - 90, 140, 98), dmg * 0.65, e, -90, true, p.x))

## Whoever does this one's work for them.
func _call(dmg: float) -> void:
	if act.get("heavy", false): _edge(position + Vector2(spr.face * act.reach * 0.7, 0), dmg)
	var f := spr.face; var far: float = act.reach * (1 + game.mods.reach); var x := clampf(aim.position.x if aim and absf(aim.position.x - position.x) < far else position.x + f * far * 0.6, position.x - far, position.x + far); var k: String = act.like
	if k == "jaw": x -= f * 26
	if k == "lion": Call.new().begin(game, "lion", position + Vector2(f * 46, -44), f, dmg, elem); game.sfx.hit("wildfire", 0); return
	if k == "tentacle": x -= f * 14
	if k == "serpent": Call.new().begin(game, "serpent", position + Vector2(-f * 30, -34), f, dmg, elem); game.sfx.hit("splash", 2, 0.8); game.sfx.hit("roar", -8, 1.5); game.lens.wave(mid, 150, 5, 0.5); return
	Call.new().begin(game, k, Vector2(x, game.floor_at(x, position.y - 6)), f, dmg, elem); game.sfx.hit("roots" if kin == "grass" else "splash", -2)

## The arts, once they land.
func _cast(which: String, dmg: float) -> void:
	var f := spr.face; var g := game.glow; var e := elem
	if which == "great": great(dmg, form > 0); return
	match which + "_" + kin:
		"low_fire": # it breaks out on both sides, further each time
			game.shake(6); game.sfx.hit("wildfire")
			for i in range(1, 6): game.later(i * 0.07, func():
				for s in [-1, 1]: var x: float = position.x + s * i * 36; var y := game.floor_at(x, position.y - 6); g.pillar(Vector2(x, y), e, 0.45, 15); g.jet(Vector2(x, y), Vector2(0, -1), e, 14, 320, 0.3, -30); game.heat.append([Vector2(x, y - 30), 0.6]); game.strike(Rect2(x - 18, y - 96, 36, 100), dmg, e, 40, true, position.x); game.launch(260); if i % 2: game.patch(Vector2(x, y), "burning", 30)
				game.shake(5); game.sfx.hit("fire", -2, 0.8))
		"low_water": var x := position.x + f * 78; game.pools.append({"p": Vector2(x, game.floor_at(x, position.y - 6)), "t": 3.2, "tick": 0.0, "dmg": dmg, "elem": e}); game.sfx.hit("splash", 2, 0.7)
		"low_grass":
			game.shake(6); game.sfx.hit("roots", 2); game.lens.wave(position, 200, 5, 0.5)
			for foe in game.foes.duplicate():
				if foe.nap or foe.state in ["dead", "in"] or absf(foe.position.x - position.x) > 210: continue
				var p: Vector2 = foe.position; for s in [-1, 1]: g.vine(Vector2(p.x + s * 26, game.world.ground(p.x + s * 26)), foe.mid + Vector2(-s * 8, 0), 1.6, e, 5)
				for i in 3: g.spikes(Vector2(p.x + (i - 1) * 13, game.world.ground(p.x)), "grass", 30, 1.5, 6)
				if foe.cfg.has("fly"): foe.position.y = minf(foe.position.y + 60, game.world.ground(p.x))
				game.hurt(foe, dmg, e, 0, true, p.x); if foe.state != "dead": foe.hold(2.4)
		"low_wind": # the ground lets go of them
			game.shake(6); game.sfx.hit("gust", 3, 0.6); game.lens.wave(position, 190, -7, 0.6); for i in [-2, 0, 2]: game.later(absi(i) * 0.05, func(): var x: float = position.x + i * 42; g.pillar(Vector2(x, game.floor_at(x, position.y - 6)), e, 0.55, 15))
			game.strike(Rect2(position.x - 118, position.y - 120, 236, 128), dmg, e, 20, true, position.x); game.launch(430); vel.y = -330; ground = false
		"rush_wind": Call.new().begin(game, "storm", position + Vector2(f * 50, 0), f, dmg, e); game.sfx.hit("gale", 1, 1.2)
		"ward_wind": Call.new().begin(game, "embers", mid, f, dmg, e); game.sfx.hit("gust", 1, 1.3); g.ring(mid, 60, e, 0.4)
		"high_wind": vel.y = -210; game.sfx.hit("gust", 2, 1.1); for i in 7: game.later(i * 0.03, func(): game.shoot({"p": mid + Vector2(f * 8, 0), "v": Vector2.from_angle(PI / 2 + (i - 3) * 0.2) * 480, "elem": e, "dmg": dmg, "mine": true, "r": 10, "push": 40, "life": 0.7}))
		"ally_wind": Call.new().begin(game, "falcon", mid + Vector2(0, -30), f, dmg, e); g.ring(mid + Vector2(0, -30), 50, e, 0.4); g.burst(mid + Vector2(0, -30), e, 34, 240, 40, 4, 0.7); game.sfx.hit("screech", -1, 1.2)
		"low_volt": # it goes to ground, both ways
			game.shake(6); game.sfx.hit("thunder", 0, 1.3); for i in range(1, 6): game.later(i * 0.06, func(): for s in [-1, 1]: var x: float = position.x + s * i * 38; var y := game.floor_at(x, position.y - 6); g.pillar(Vector2(x, y), e, 0.28, 14); g.bolt(Vector2(x - s * 38, y - 6), Vector2(x, y - 6), e, 0.24); game.sfx.hit("zap", -5, 0.8 + i * 0.08); game.strike(Rect2(x - 20, y - 90, 40, 94), dmg, e, 60, true, position.x); if i % 2: game.patch(Vector2(x, y), "shocked", 28))
		"low_dark": # it opens under all of them
			game.shake(6); game.sfx.hit("gloom", 3, 0.6); game.lens.wave(position, 220, -7, 0.6); var who := _near_(220.0); _grasp(who, 2.0); for q in who: if is_instance_valid(q) and q.state != "dead": game.hurt(q, dmg, e, 0, true, q.position.x)
			for i in [-3, -1, 1, 3]: var x: float = position.x + i * 40; g.spikes(Vector2(x, game.floor_at(x, position.y - 6)), e, 50, 1.0)
		"high_volt": vel.y = -210; game.sfx.hit("zap", 2, 1.2); for i in 6: game.later(i * 0.045, func(): var x := clampf(position.x + (i - 2.5) * 36 + f * 20, game.left + 8, game.right - 8); var y := game.floor_at(x, position.y); g.bolt(mid, Vector2(x, y), e, 0.24); g.pillar(Vector2(x, y), e, 0.22, 10); game.strike(Rect2(minf(x, position.x) - 14, position.y - 20, absf(x - position.x) + 28, y - position.y + 24), dmg * 0.8, e, 40, true, x))
		"high_dark": vel.y = -210; game.sfx.hit("gloom", 2, 1.2); for i in 7: game.later(i * 0.035, func(): game.shoot({"p": mid + Vector2((i - 3) * 16, -10), "v": Vector2((i - 3) * 40, 420), "elem": e, "dmg": dmg, "mine": true, "r": 13, "push": 30, "life": 0.8, "shade": true}))
		"rush_volt": # a ball of it, in no hurry, and it touches everything it passes
			game.sfx.hit("thunder", 1, 0.9); game.shake(8); var x0 := position.x + f * 40; var y0 := position.y - 34; for i in 16: game.later(i * 0.09, func():
				var x := x0 + f * i * 22.0; if x < game.left or x > game.right: return
				var c := Vector2(x, minf(y0, game.world.ground(x) - 30.0)); for k in 3: var a := randf() * TAU; g.bolt(c, c + Vector2(cos(a), sin(a)) * randf_range(26, 50), e, 0.14)
				g.burst(c, e, 8, 120, 10, 5, 0.24, 0); g.shapes.append({"kind": "orb", "p": c, "elem": e, "r": 15.0, "t": 0.0, "len": 0.13}); game.strike(Rect2(c.x - 46, c.y - 46, 92, 84), dmg, e, 20, false, x - f * 20); if i % 3 == 0: game.sfx.hit("zap", -6, 0.8))
		"rush_dark": # hands, one after another, passing them along
			game.sfx.hit("roar", 0, 0.7); game.sfx.hit("gloom", 3, 0.7); game.shake(8); game.lens.wave(mid, 180, -6, 0.6); for i in 11: game.later(i * 0.06, func():
				var x := position.x + f * (40 + i * 28.0); if x < game.left or x > game.right: return
				var y := game.floor_at(x, position.y - 6); g.pillar(Vector2(x, y), e, 0.5, 15); game.shake(3); game.strike(Rect2(x - 28, y - 96, 56, 100), dmg * 0.4, e, 70, true, x - f * 20); for q in game.struck: if is_instance_valid(q) and not q.cfg.has("boss") and not q.cfg.has("heavy"): q.vel.x = f * 330; q.vel.y = -80)
		"ward_volt", "ward_dark": Call.new().begin(game, "embers", mid, f, dmg, e); game.sfx.hit(Sfx.VOICE[kin], 2, 0.9); g.ring(mid, 60, e, 0.4)
		"ally_volt": Call.new().begin(game, "spark", mid + Vector2(0, -40), f, dmg, e); g.burst(mid + Vector2(0, -40), e, 34, 240, 40, 4, 0.7); game.sfx.hit("zap", 2, 0.8)
		"ally_dark": Call.new().begin(game, "falcon", mid + Vector2(0, -30), f, dmg, e); g.burst(mid + Vector2(0, -30), e, 34, 240, 40, 4, 0.7); game.sfx.hit("screech", -1, 0.7)
		"rush_fire": Call.new().begin(game, "wyrm", position + Vector2(f * 20, -34), f, dmg, e); game.sfx.hit("roar", 1, 1.2); game.sfx.hit("wildfire", 1); game.shake(9); game.lens.wave(mid, 170, 6, 0.5)
		"rush_water": Call.new().begin(game, "breaker", position + Vector2(f * 30, 0), f, dmg, e); game.sfx.hit("splash", 3, 0.6); game.shake(8); game.lens.wave(mid, 190, 7, 0.6)
		"rush_grass": Call.new().begin(game, "storm", position + Vector2(f * 50, 0), f, dmg, e); game.sfx.hit("whoosh", 2, 0.6); game.sfx.hit("leaf", 2)
		"ward_fire": Call.new().begin(game, "embers", mid, f, dmg, e); game.sfx.hit("wildfire", 0, 1.3); g.ring(mid, 60, e, 0.4)
		"ward_water": shield = 40.0 + 4.0 * Save.run.level; Call.new().begin(game, "bubble", mid, f, dmg, e); game.sfx.hit("splash", 1, 1.2); g.ring(mid, 60, e, 0.4)
		"ward_grass": for s in [-1, 1]: var x: float = clampf(position.x + s * 62, game.left + 20, game.right - 20); Call.new().begin(game, "hedge", Vector2(x, game.floor_at(x, position.y - 6)), s, dmg, e); game.sfx.hit("roots", 3); game.shake(6)
		"high_water":
			game.sfx.hit("splash", 1); vel.y = -120
			for i in 9: game.later(i * 0.045, func(): var x := position.x + f * (10 + i * 20); game.shoot({"p": Vector2(x, position.y - 90), "v": Vector2(f * 60, 540), "elem": e, "dmg": dmg, "mine": true, "r": 9, "push": 40, "life": 0.9, "last": i == 8}); g.ring(Vector2(x, position.y - 90), 12, e, 0.2))
		"high_grass":
			game.sfx.hit("leaf", 2); vel.y = -140
			for i in 5: game.shoot({"p": position + Vector2(f * 8, -20), "v": Vector2((i - 1) * 62 * f, -60 - 30 * (i % 2)), "g": 620.0, "elem": e, "dmg": dmg, "mine": true, "r": 10, "push": 50, "life": 2.2, "pod": true})
		"ally_fire": Call.new().begin(game, "blue" if form > 0 else "bird", mid + Vector2(0, -30), f, dmg, e); g.ring(mid + Vector2(0, -30), 50, e, 0.4); g.burst(mid + Vector2(0, -30), e, 40, 240, 40, 4, 0.7); game.sfx.hit("wildfire", 1, 1.2)
		"ally_water": Call.new().begin(game, "manta", mid + Vector2(-f * 40, -30), f, dmg, e); g.ring(mid, 60, e, 0.4); g.burst(mid, e, 34, 200, 60, 4, 0.7); game.sfx.hit("splash", 1, 0.8)
		"ally_grass": var x := position.x + f * 34; Call.new().begin(game, "sapling", Vector2(x, game.floor_at(x, position.y - 6)), f, dmg, e); game.sfx.hit("roots", 1); g.burst(Vector2(x, position.y), e, 24, 120, 80, 4, 0.8)

const CHANGE := 1.5     ## how long it takes to let go
func _grow() -> void:
	form = Kit.FORM_TIME + game.mods.form; game.tips.form = true; state = "free"; var f := spr.face; spr.setup(look()); spr.face = f; for a in team[now].arts: team[now].arts[a] = 0.0
	spr.squash = -0.3; safe = 1.0; chain = 0; team[now].cd = 0; team[now].hp = minf(team[now].max, team[now].hp + team[now].max * 0.25); game.end_change(self); _do({"move": "roar", "len": 0.55, "at": 2.0}, "attack")

func _shrink() -> void:
	form = 0; take_up(); state = "free"; safe = 1.2; game.glow.burst(mid, Elements.EVOLVED[kit.elem], 40, 190, 30, 4, 0.7); game.sfx.hit("swap", 0, 0.7)

func _near(d: int) -> int:
	for i in range(1, team.size()): var k := posmod(now + d * i, team.size()); if not team[k].down: return k
	return now

## Trade places. The one who arrives lands a blow of their element, so a swap is a combo.
func swap(i: int, forced := false) -> void:
	if i == now or i >= team.size() or team[i].down or form > 0 or (swap_cd > 0 and not forced): return
	if trying > 0: game.hud.note("A proving is for one. Nobody can take your place"); swap_cd = 1.0; return
	game.glow.ghost(spr, elem); var f := spr.face; now = i; game.refresh(); game.leave_behind(); take_up(); spr.face = f; spr.squash = -0.2; state = "free"; swap_cd = 0.7; chain = 0; safe = maxf(safe, 0.25)
	game.sfx.hit("swap", -2); game.glow.ring(mid, 44, elem, 0.35); game.glow.burst(mid, elem, 24, 170, 20, 3, 0.5); game.tip("swap")
	if not forced and Save.run.stone: # the Braided Stone: whoever comes in comes in swinging
		var q: Array = {"fire": ["wings", 1.15], "water": ["koi", 1.2], "grass": ["briars", 1.15], "wind": ["cyclone", 1.15], "volt": ["cyclone", 1.1], "dark": ["cyclone", 1.1]}[kin]; game.glow.sweep(q[0], mid, spr.face, elem, q[1], 0.42); game.strike(Rect2(position.x - 96, position.y - 80, 192, 90), 30.0 * (1 + game.mods.dmg) * game.might(), elem, 150, true, position.x)
	elif not forced: game.strike(Rect2(position.x - 48, position.y - 62, 96, 72), 8.0 * (1 + game.mods.dmg) * game.might(), elem, 90, false, position.x)

var still_t := 0.0     ## until Still Water can happen again
var spring_t := 0.0    ## and Second Spring
func hurt(dmg: float, from_x: float, e: String) -> void:
	if state == "dash" and still_t <= 0 and game.has("still"): still_t = 5.0; game.hush = 1.1; game.lens.wave(mid, 260, 7, 0.9); game.glow.ring(mid, 80, "water", 0.6); game.sfx.hit("splash", 1, 0.5); game.title_text("STILL WATER", "water"); safe = 0.5
	if safe > 0 or state in ["down", "change", "dash"]: return
	if covers(from_x): _blocked(dmg * Elements.matchup(e, kit.elem), from_x); return
	if game.god: return
	if shield > 0: shield -= dmg; safe = 0.3; game.glow.ring(mid, 46, elem, 0.3); game.sfx.hit("splash", -3, 1.5); return # the bubble has it
	if game.trip != null: dmg = game.trip.softer(dmg, from_x)
	var m := Elements.matchup(e, kit.elem); dmg *= m * (Kit.GUARD if form > 0 else 1.0); var me: Dictionary = team[now]; me.hp -= dmg; game.stats.hurt += dmg; Save.run.heat = maxf(0, Save.run.heat - Spoils.HEAT_HURT); safe = 0.7; spr.flash = 1; game.sfx.hit("hurt"); game.shake(5); game.stop(0.07); game.tally.count(self, mid + Vector2(0, -34), dmg, "hurt"); game.glow.burst(mid, e, 10, 130)
	if form <= 0: state = "hurt"; act_t = 0; sprint = false; aloft = false; turning = 0; latch = false; spr.play("hurt", 0.3); vel = Vector2(signf(position.x - from_x) * 170, -120)
	if game.dev != null and game.dev.C.life: me.hp = me.max
	if me.hp > 0: return
	if game.has("spring") and spring_t <= 0: spring_t = 120.0; me.hp = me.max * 0.4; safe = 2.0; game.title_text("SECOND SPRING", "grass"); game.sfx.hit("bloom", 3); game.flash(0.4, Color("d8e8a0")); game.glow.tree(position + Vector2(-20, 0), 90, 1.8); for i in range(-2, 3): game.glow.spikes(position + Vector2(i * 20, 0), "elder", 40, 1.2)
	if me.hp > 0: return
	if game.trip != null and game.trip.spared(): return
	me.hp = 0; me.down = true
	if form > 0: form = 0; take_up()
	var k := now if trying > 0 else _near(1) # a proving is lost by the one who asked for it
	if k != now: game.title_text(kit.name + " IS DOWN", kit.elem); swap(k, true); safe = 1.6; surge = minf(100, surge + 25)
	else: state = "down"; spr.play("fall", 0.6); game.lose()
