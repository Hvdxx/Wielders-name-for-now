class_name Ride
extends Node2D
## What carries a hero at a sprint. Fire throws Ashka forward from her palms, a wave runs under
## Maren, and a root tears along beneath Linden. Drawn in pixel columns along the way they came,
## so it follows every rise, step and leap.

const LIFT := {"fire": 0.0, "water": 11.0, "grass": 12.0, "wind": 6.0}  ## how far it holds their feet off the ground
var game: Game
var power := 0.0       ## 0..1: rises as they set off, sinks away when they stop
var way := []          ## where the feet have been, newest first: Vector2
var dir := 1
var elem := "fire"
var hue := "fire"      ## whose colours it wears: the element, or what it has become
var tower := 0.0       ## 0..1: off the ground, and standing on it
var roots := []        ## where they come out of the earth: {x, y, t: grown 0..1, tip, live}. They stay where they are planted
var over: Ride = null  ## the part drawn in front of the hero
var under: Ride = null

func lift() -> float: return LIFT.get(elem, 0.0) * power

func start(e: String, f: int) -> void:
	if e != elem: power = 0; tower = 0
	if e != elem or f != dir: way = []; power *= 0.7
	elem = e; dir = f; for q in [self, over]: q.material = q.get_meta("shine") if e != "grass" else null # a root is lit like anything else that grows here

func step(at: Vector2, on: bool, dt: float, up := false) -> void:
	tower = move_toward(tower, 1.0 if up and on else 0.0, dt * (5.0 if up else 3.2)); _plant(at, on and up and elem == "grass", dt)
	if not up and tower > 0.6: way = [at] # let go of: the rest of it falls
	power = move_toward(power, 1.0 if on else 0.0, dt * (6.5 if on else 3.6))
	visible = power > 0 or roots.size() > 0; over.visible = visible
	if not visible: way = []
	else:
		if way.is_empty() or absf(way[0].x - at.x) > 60: way = [at]
		elif (at.x - way[0].x) * dir > 0.5: way.push_front(at)
		else:
			way[0] = Vector2(way[0].x, at.y); if way.size() > 2: way.pop_back() # stopped: the tail catches up
		if way.size() > 60: way.resize(60)
		queue_redraw(); over.queue_redraw()

## A new root breaks the ground ahead whenever he has gone too far for the last one to hold him.
func _plant(at: Vector2, up: bool, dt: float) -> void:
	var held: Dictionary = roots[-1] if roots.size() and roots[-1].live else {}
	if up and (held.is_empty() or absf(held.x - at.x) > 66 and held.t > 0.95):
		var x := at.x + (dir * 40.0 if held.size() else -dir * 14.0); var y := float(game.world.ground(x)); roots.append({"x": x, "y": y, "t": 0.0, "tip": at, "live": true}); game.lit.burst(Vector2(x, y), Color("6b6a5e"), 12, 90, 60, 4, 0.5); game.glow.burst(Vector2(x, y), "grass", 6, 70, 40)
	elif not up: for q in roots: q.live = false
	if roots.size() > 1 and roots[-1].t > 0.9: for i in roots.size() - 1: roots[i].live = false # the last one lets go only when the next can hold him
	for q in roots: q.t = move_toward(q.t, 1.0 if q.live else 0.0, dt * (9.0 if q.live else 2.4)); if q.live: q.tip = at
	roots = roots.filter(func(q): return q.live or q.t > 0.03)

## Height of the way at each 2 pixels back from the feet.
func _trail(n: int) -> PackedFloat32Array:
	var out := PackedFloat32Array(); var k := 0; var x0: float = way[0].x
	for i in n:
		var d := i * 2.0
		while k < way.size() - 1 and absf(way[k + 1].x - x0) < d: k += 1
		if k >= way.size() - 1: if d > absf(way[-1].x - x0) + 2: break
		var a: Vector2 = way[k]; var b: Vector2 = way[mini(k + 1, way.size() - 1)]; var span := absf(b.x - a.x)
		out.append(lerpf(a.y, b.y, clampf((d - absf(a.x - x0)) / span, 0, 1) if span > 0.1 else 0.0))
	return out

func _drop(way_: PackedFloat32Array, i: int) -> float: return 0.0 if i < 0 or i + 1 >= way_.size() else way_[i + 1] - way_[i]
func _px(x: float, y: float, w: float, h: float, c: Color) -> void: draw_rect(Rect2(roundf(x), roundf(y), w, h), c)

func _draw() -> void:
	var src: Ride = under if under else self
	if src.elem == "grass" and not under: for q in src.roots: _stalk(q, src)
	if src.way.is_empty() or src.power <= 0: return
	match src.elem:
		"fire": _fire(src)
		"water": _water(src)
		"grass": _root(src)
		"wind": _wind(src)

## A road of air: long torn streaks behind him at every height, and a curl under each foot.
func _wind(s: Ride) -> void:
	var P: Vector2 = s.way[0]; var t := game.clock; var C: Array = Elements.COLORS[s.hue]; var f := s.dir; var way_ := s._trail(74)
	for l in 9:
		if (l % 3 == 0) != (under != null): continue
		var y0 := -4.0 - l * 6.6; var from := int(fmod(t * 60 + l * 17, 26.0)); var long := 20 + (l * 7) % 22
		for i in range(from, mini(way_.size(), from + long)):
			var u := float(i - from) / long; var w := sin(u * PI) * (3.4 if l % 2 else 2.2) * s.power; if w < 0.7: continue
			var y := way_[i] + y0 + sin(i * 0.16 + l * 2.1 - t * 9) * (2.0 + 5.0 * u); _px(P.x - f * i * 2, y - w / 2, 3, maxf(1, w), Color(C[2 if l % 2 else 1], 0.85)); if w > 1.8: _px(P.x - f * i * 2, y - w / 2, 3, 1, C[3])
	if under: return
	for n in 2: # what he stands on
		var c := Vector2(P.x + (n * 22 - 13) * f, P.y - 1 - n * 2); for i in 15: var a := t * -13 * f + i * 0.4 + n * 2; var r := (3.0 + i * 0.62) * s.power; _px(c.x + cos(a) * r * 1.5, c.y + sin(a) * r * 0.5, 3, 2, C[3] if i > 9 else C[2])

## Fire pushing straight down from palms and soles: what holds her when she is not going anywhere.
func _thrust(P: Vector2, s: Ride, C: Array) -> void:
	var t := game.clock; var climb := clampf(-game.hero.vel.y / 240.0, -0.6, 1.0)
	for q in [[-11.0, -20.0, 1.0], [12.0, -20.0, 1.0], [-5.0, -3.0, 0.8], [5.0, -1.0, 0.8]]:
		var L: float = (30 + 26 * climb + 6 * sin(t * 37 + q[0])) * q[2] * s.tower
		for i in int(L / 2):
			var k := 1.0 - i * 2 / L; var w: float = (8.0 * pow(k, 0.7) + sin(i * 1.7 - t * 44) * 1.4) * q[2]; var x: float = P.x + q[0] - s.dir * game.hero.vel.x * s.dir * 0.0009 * i * i + sin(i * 0.5 - t * 20 + q[0]) * (1 - k) * 3; var y: float = P.y + q[1] + i * 2
			if w >= 1: _px(x - w / 2, y, w, 2, C[1] if k > 0.2 else C[0]); if k > 0.35: _px(x - w * 0.3, y, w * 0.6, 2, C[2]); if k > 0.65: _px(x - w * 0.15, y, maxf(1, w * 0.3), 2, C[3])

func _fire(s: Ride) -> void:
	var P: Vector2 = s.way[0]; var t := game.clock; var C: Array = Elements.COLORS[s.hue]; var f := s.dir
	if not under and s.tower > 0.1 and absf(game.hero.vel.x) < 170: _thrust(P, s, C)
	if under: # tongues of it slip off her shoulders and back
		for n in 5: var q := fmod(t * 3.4 + n * 0.37, 1.0); var y := P.y - 46 + n * 6 + sin(n * 9.0) * 3; var w := roundf(9 * sin(q * PI) * s.power); if w > 1: _px(P.x - f * (3 + q * 22) - (w if f > 0 else 0.0), y - q * 3, w, 2, Color(C[2 if q < 0.6 else 1], 0.9))
		return
	var way_ := s._trail(62)
	for hand in 2: # a jet from each palm, twisting round one another
		for i in way_.size():
			var k := 1.0 - i / 62.0; var x := P.x - f * (9 + i * 2); var y := way_[i] - 24 - hand * 5 + sin(i * 0.17 - t * 24 + hand * PI) * (1.5 + (1 - k) * 7) - (1 - k) * 5
			var w := (13.0 * pow(k, 0.8) * minf(1, 0.3 + i * 0.1) + sin(i * 1.3 + t * 47) * 1.6) * s.power
			if w < 1: continue
			var g := _drop(way_, i); var e := absf(g); y += minf(0, g)
			_px(x, y - w * 0.5, 2, w + e, C[0] if k < 0.25 else C[1]); if k > 0.3: _px(x, y - w * 0.31, 2, maxf(1, w * 0.62) + e, C[2]); if k > 0.62: _px(x, y - w * 0.14, 2, maxf(1, w * 0.3) + e, C[3])
	for i in range(3, way_.size()): # and the ground alight behind her
		var k := 1.0 - i / 62.0; var x := floorf((P.x - f * i * 2) / 2.0) * 2.0; var h := roundf((sin(x * 0.31 + t * 13) + sin(x * 0.77 - t * 19) + 1.1) * 4.5 * k * s.power); var g: float = game.floor_at(x, way_[i] - 8)
		if h > 0 and g - way_[i] < 12: _px(x, g - h, 2, h + 1, C[1]); _px(x, g - h * 0.6, 2, h * 0.6 + 1, C[2]); if h > 5: _px(x, g - h * 0.3, 2, h * 0.3 + 1, C[3])

## How high the wave stands `d` pixels behind her, as a share of its crest: a hollow face in front
## that sweeps out at the foot, her place on the shoulder, and a long back.
static func rise(d: float) -> float:
	if d < -8: return pow(clampf((d + 46) / 38.0, 0, 1), 2.6)
	return 1.0 if d < 18 else pow(clampf(1 - (d - 18) / 150.0, 0, 1), 1.7)

## The wave itself, standing on the ground under her.
func _wall(P: Vector2, s: Ride, C: Array) -> void:
	var t := game.clock; var f := s.dir; var tall := float(game.world.ground(P.x)) - P.y
	for i in range(-23, 84):
		var d := i * 2.0; var x := roundf(P.x - f * d); var g := float(game.world.ground(x)); var h := (tall * rise(d) + sin(d * 0.13 + t * 6) * 1.6) * s.tower + (g - P.y - tall) * rise(d); if h < 3: continue
		var top := g - h; var u := clampf((d + 46) / 214.0, 0, 1) # 0 at the foot of the face, 1 at the end of the back
		_px(x, top, 2, h + 1, C[0]); _px(x, top, 2, h * (0.84 - u * 0.55 + 0.05 * sin(d * 0.2 - t * 5)), C[1]); if d < 24: _px(x, top, 2, h * (0.34 + 0.06 * sin(d * 0.24 + t * 6)), C[1].lightened(0.25))
		for n in 3: # it draws up the face and runs down the back
			var q := fmod(t * (1.1 + n * 0.17) + n * 0.34 + d * 0.013 * (1 if d < 18 else -2), 1.0); if fmod(absf(d) + n * 7, 14.0) < 4: _px(x, top + h * (1 - q if d < 18 else q), 2, 4 + 7 * sin(q * PI), Color(C[2], 0.75 * sin(q * PI)))
		_px(x, top - 1, 2, 3 if d < 24 else 2, C[3]); _px(x, top + 2, 2, 2, C[2])
		if fmod(absf(d), 6) < 4: var b := absf(sin(d * 0.7 + t * 11)); _px(x - 1, g - 2 - b * 4, 3, 3 + b * 3, C[3]) # foam along the ground

func _water(s: Ride) -> void:
	var P: Vector2 = s.way[0]; var t := game.clock; var C: Array = Elements.COLORS[s.hue]; var f := s.dir; var way_ := s._trail(66)
	if not under and s.tower > 0.02: _wall(P, s, C)
	if s.tower > 0.02: var tall := float(game.world.ground(P.x)) - P.y; for i in way_.size(): way_[i] = lerpf(way_[i], P.y + tall * (1 - rise(i * 2.0)), s.tower) # what trails behind her lies along the back of it
	for i in range(-15, way_.size()):
		if s.tower > 0.4 and i > 21: break
		var d := i * 2.0; var x := P.x - f * d; var y: float = way_[maxi(0, i)]; if i < 0: y = minf(y + 2, game.floor_at(x, y - 20)) if P.y > game.floor_at(P.x, P.y - 6) - 6 else y - i * 0.3
		# the shape of the wave: a lip in front, her feet, the crest that chases her, a long back
		var h := 13.0 * smoothstep(-30.0, -4.0, d) + 21.0 * exp(-pow((d - 34.0) / 15.0, 2)) - 13.0 * smoothstep(48.0, 130.0, d); h = maxf(0, h + sin(d * 0.16 + t * 17) * 1.5) * s.power
		if h < 1.5: continue
		if under: # foam over her ankles
			if i > -14 and i < 13 and i % 2 == 0: var n := absf(sin(i * 1.9 + t * 21)); _px(x, y - minf(h, 13) + 1 - n * 3, 3, 2 + n * 3, Color(C[3], 0.9)); _px(x, y - minf(h, 13) + 4, 3, 2, C[2])
			continue
		_px(x, y - h, 2, h + 2, C[0]); _px(x, y - h, 2, h * (0.62 + 0.12 * sin(d * 0.21 - t * 9)), C[1])
		if int(d + t * 90 * f) % 22 < 9: _px(x, y - h * 0.5, 2, 2, C[2])
		var e := minf(12, absf(_drop(way_, i))); _px(x, y - h, 2, 2 + e, C[3] if d < 60 or i % 3 else C[2]); _px(x, y - h + 2 + e, 2, 2, C[2])
	if under or way_.size() < 12: return
	var c := Vector2(P.x - f * 26, way_[11] - 26 * s.power) # the lip of the crest curls over toward her
	for i in 12: var a := lerpf(-2.6, 0.7, i / 11.0); var r := 9.0 * s.power; var w := 6.0 - i * 0.4; var q := c + Vector2(f * cos(a) * r * 1.25, sin(a) * r); _px(q.x - w / 2, q.y - w / 2, w, w, C[1]); _px(q.x - w / 2, q.y - w / 2, w, 2, C[3])

const BARK := [Color("2b1f1a"), Color("4e382a"), Color("74563c"), Color("a08058")]
## A root standing in the ground he planted it in: paving pushed up round its foot, bark, a vine
## winding up it, leaves. Let go of, it bows back down into the earth.
func _stalk(r: Dictionary, s: Ride) -> void:
	var L: Array = Elements.COLORS[s.hue]; var t := game.clock; var k: float = r.t; var a := Vector2(r.x, r.y + 3); var tip: Vector2 = r.tip + Vector2(0, -11); var b := a.lerp(tip, k) if r.live else Vector2(lerpf(a.x + (tip.x - a.x) * 1.3, tip.x, k), lerpf(a.y - 6, tip.y, k * k)); var tall := a.y - b.y; if tall < 4: return
	var m1 := Vector2(a.x + (a.x - b.x) * 0.12, a.y - tall * 0.5); var m2 := Vector2(lerpf(b.x, a.x, 0.45), b.y + tall * 0.12); var n := maxi(8, int(a.distance_to(b) / 2.2)); var last := a; var B := _bark()
	for i in n + 1:
		var u := float(i) / n; var p := a.bezier_interpolate(m1, m2, b, u); var w := (lerpf(16, 8, pow(u, 0.7)) + 9 * (1 - smoothstep(0.0, 0.16, u))) * (0.4 + 0.6 * k); var top := minf(p.y, last.y) - 1; var hh := absf(p.y - last.y) + 3
		_px(p.x - w / 2, top, w, hh, B[0]); _px(p.x - w / 2, top, w * 0.74, hh, B[1]); _px(p.x - w * 0.38, top, w * 0.28, hh, B[2] if i % 6 else B[3])
		var v := sin(u * 17 + r.x) * w * 0.5; if k > 0.6: _px(p.x + v - 1, p.y, 3, 3, L[1]); _px(p.x + v - 1, p.y, 2, 1, L[2])
		if i % 9 == 5 and u < 0.95 and k > 0.5: var sd := 1 if i % 2 else -1; var g := (5 + 3 * sin(t * 2 + i)) * k; _px(p.x + sd * w * 0.5 - (g if sd < 0 else 0.0), p.y - 2, g, 3, L[1]); _px(p.x + sd * w * 0.5 - (g if sd < 0 else 0.0) + 1, p.y - 2, g * 0.7, 1, L[3])
		last = p
	if r.live and k > 0.5: # it opens under him into something to stand on
		for i in 15: var x := (i - 7) * 2.0; var y := b.y - 3 - pow(absf(x) / 14.0, 2) * 5 * k; _px(b.x + x, y, 2, 5 - absf(x) * 0.16, B[1]); _px(b.x + x, y, 2, 2, B[2] if i % 3 else B[3])
		for sd in [-1, 1]: _px(b.x + sd * 15 - (6 if sd < 0 else 0), b.y - 12, 6, 3, L[2]); _px(b.x + sd * 15 - (4 if sd < 0 else 0), b.y - 13, 4, 1, L[3])
	for q in [-1, 1]: # side roots gripping the ground on each side, at the height it has there
		for i in 11: var x: float = r.x + q * (5 + i * 2.2); var y := float(game.world.ground(x)); if absf(y - r.y) < 12: _px(x, y - 5 * (1 - i / 11.0) * k, 3, 6 * (1 - i / 11.0) * k + 2, B[1])
		var c: Color = {"gloam": Color("54685f"), "hollow": Color("3c6474"), "cinder": Color("7a4e40"), "spire": Color("5c4e64"), "sky": Color("bcb0b0")}[game.world.region(r.x).land]
		for i in 3: var x: float = r.x + q * (11 + i * 6); var y := float(game.world.ground(x)); if absf(y - r.y) < 12: _px(x - 3, y - (4 - i) * k, 7 - i, 4 - i, c.darkened(0.25)); _px(x - 3, y - (4 - i) * k, 7 - i, 1, c.lightened(0.25)) # stones it has lifted

## The bark takes the colour of the land it grows from.
func _bark() -> Array:
	var c: Color = {"gloam": Color(1, 1, 1), "hollow": Color(0.62, 0.8, 1.05), "cinder": Color(1.05, 0.78, 0.68), "spire": Color(0.86, 0.76, 1.05), "sky": Color(1.2, 1.12, 1.1)}[game.world.region(game.cam.x + 320).land]; return BARK.map(func(q): return q * c)

func _root(s: Ride) -> void:
	if under: return
	if s.tower > 0.5: return
	var BARK := _bark()
	var P: Vector2 = s.way[0]; var t := game.clock; var L: Array = Elements.COLORS[s.hue]; var f := s.dir; var way_ := s._trail(70)
	for strand in 2: # a thin root that winds round the thick one
		for i in range(-13, way_.size()):
			var d := i * 2.0; var x := P.x - f * d; var y: float = way_[maxi(0, i)]; var k := 1.0 - maxf(0, d) / 140.0; var u := x * 0.055 * f
			if i < 0: y -= pow(-d / 26.0, 2) * 13 # the tip rears up ahead of him
			var back := smoothstep(8.0, 40.0, d); y -= (7.0 + sin(u + strand * 2.4) * (8.0 if strand == 0 else 11.0) * back - back * 3.0) * s.power
			var w := (9.0 if strand == 0 else 4.0) * (k if i >= 0 else 1.0 + d / 30.0) * s.power * (1 - s.tower) + 0.6
			if w < 1.2 or y - w * 0.5 > game.floor_at(x, way_[maxi(0, i)] - 8) + 2: continue
			var fall := _drop(way_, i); var e := absf(fall); y += minf(0, fall)
			_px(x, y - w * 0.5, 2, w + e, BARK[0]); _px(x, y - w * 0.5, 2, w * 0.72 + e, BARK[1]); _px(x, y - w * 0.5, 2, maxf(1, w * 0.3) + e * 0.6, BARK[2] if int(x) % 7 else BARK[3])
			var n := int(floorf(x / 2.0)) # leaves open where he has passed, and stay put as he goes on
			if strand == 0 and i > 3 and n % 6 == 0:
				var o := smoothstep(6.0, 26.0, d) * k; var up := 1 if n % 12 == 0 else -1; var g := 9.0 * o * s.power
				if up > 0: _px(x, y - w * 0.5 - g, 1, g, L[1]); _px(x - g * 0.45, y - w * 0.5 - g, g * 0.9, maxf(1, g * 0.4), L[2]); _px(x - g * 0.2, y - w * 0.5 - g - 1, g * 0.5, 1, L[3])
				else: _px(x - f * g * 0.6, y - w * 0.5 - g * 0.5, g * 0.7, maxf(1, g * 0.36), L[1])
