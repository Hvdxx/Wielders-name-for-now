class_name Ride
extends Node2D
## What carries a hero at a sprint. Fire throws Ashka forward from her palms, a wave runs under
## Maren, and a root tears along beneath Linden. Drawn in pixel columns along the way they came,
## so it follows every rise, step and leap.

const LIFT := {"fire": 0.0, "water": 11.0, "grass": 12.0}  ## how far it holds their feet off the ground
var game: Game
var power := 0.0       ## 0..1: rises as they set off, sinks away when they stop
var way := []          ## where the feet have been, newest first: Vector2
var dir := 1
var elem := "fire"
var over: Ride = null  ## the part drawn in front of the hero
var under: Ride = null

func lift() -> float: return LIFT.get(elem, 0.0) * power

func start(e: String, f: int) -> void:
	if e != elem or f != dir: way = []; power = 0
	elem = e; dir = f

func step(at: Vector2, on: bool, dt: float) -> void:
	power = move_toward(power, 1.0 if on else 0.0, dt * (6.5 if on else 3.6))
	visible = power > 0; over.visible = visible
	if not visible: way = []
	else:
		if way.is_empty() or absf(way[0].x - at.x) > 60: way = [at]
		elif (at.x - way[0].x) * dir > 0.5: way.push_front(at)
		else: way[0] = Vector2(way[0].x, at.y)
		if way.size() > 60: way.resize(60)
		queue_redraw(); over.queue_redraw()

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
	if src.way.is_empty() or src.power <= 0: return
	match src.elem:
		"fire": _fire(src)
		"water": _water(src)
		"grass": _root(src)

func _fire(s: Ride) -> void:
	var P: Vector2 = s.way[0]; var t := game.clock; var C: Array = Elements.COLORS.fire; var f := s.dir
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

func _water(s: Ride) -> void:
	var P: Vector2 = s.way[0]; var t := game.clock; var C: Array = Elements.COLORS.water; var f := s.dir; var way_ := s._trail(66)
	for i in range(-15, way_.size()):
		var d := i * 2.0; var x := P.x - f * d; var y: float = way_[maxi(0, i)]; if i < 0: y = minf(y + 2, game.floor_at(x, y - 20)) if P.y > game.floor_at(P.x, P.y - 6) - 6 else y - i * 0.3
		# the shape of the wave: a lip in front, her feet, the crest that chases her, a long back
		var h := 13.0 * smoothstep(-30.0, -4.0, d) + 21.0 * exp(-pow((d - 34.0) / 15.0, 2)) - 13.0 * smoothstep(48.0, 130.0, d); h = maxf(0, h + sin(d * 0.16 + t * 17) * 1.5) * s.power
		if h < 1.5: continue
		if under: # foam over her ankles
			if i > -14 and i < 13 and i % 2 == 0: var n := absf(sin(i * 1.9 + t * 21)); _px(x, y - minf(h, 13) + 1 - n * 3, 3, 2 + n * 3, Color(C[3], 0.9)); _px(x, y - minf(h, 13) + 4, 3, 2, C[2])
			continue
		_px(x, y - h, 2, h + 2, C[0]); _px(x, y - h, 2, h * (0.62 + 0.12 * sin(d * 0.21 - t * 9)), C[1])
		if int(d + t * 90 * f) % 22 < 9: _px(x, y - h * 0.5, 2, 2, C[2])
		var e := absf(_drop(way_, i)); _px(x, y - h, 2, 2 + e, C[3] if d < 60 or i % 3 else C[2]); _px(x, y - h + 2 + e, 2, 2, C[2])
	if under or way_.size() < 12: return
	var c := Vector2(P.x - f * 26, way_[11] - 26 * s.power) # the lip of the crest curls over toward her
	for i in 12: var a := lerpf(-2.6, 0.7, i / 11.0); var r := 9.0 * s.power; var w := 6.0 - i * 0.4; var q := c + Vector2(f * cos(a) * r * 1.25, sin(a) * r); _px(q.x - w / 2, q.y - w / 2, w, w, C[1]); _px(q.x - w / 2, q.y - w / 2, w, 2, C[3])

const BARK := [Color("2b1f1a"), Color("4e382a"), Color("74563c"), Color("a08058")]
func _root(s: Ride) -> void:
	if under: return
	var P: Vector2 = s.way[0]; var t := game.clock; var L: Array = Elements.COLORS.grass; var f := s.dir; var way_ := s._trail(70)
	for strand in 2: # a thin root that winds round the thick one
		for i in range(-13, way_.size()):
			var d := i * 2.0; var x := P.x - f * d; var y: float = way_[maxi(0, i)]; var k := 1.0 - maxf(0, d) / 140.0; var u := x * 0.055 * f
			if i < 0: y -= pow(-d / 26.0, 2) * 13 # the tip rears up ahead of him
			var back := smoothstep(8.0, 40.0, d); y -= (7.0 + sin(u + strand * 2.4) * (8.0 if strand == 0 else 11.0) * back - back * 3.0) * s.power
			var w := (9.0 if strand == 0 else 4.0) * (k if i >= 0 else 1.0 + d / 30.0) * s.power + 0.6
			if w < 1.2 or y - w * 0.5 > game.floor_at(x, way_[maxi(0, i)] - 8) + 2: continue
			var fall := _drop(way_, i); var e := absf(fall); y += minf(0, fall)
			_px(x, y - w * 0.5, 2, w + e, BARK[0]); _px(x, y - w * 0.5, 2, w * 0.72 + e, BARK[1]); _px(x, y - w * 0.5, 2, maxf(1, w * 0.3) + e * 0.6, BARK[2] if int(x) % 7 else BARK[3])
			var n := int(floorf(x / 2.0)) # leaves open where he has passed, and stay put as he goes on
			if strand == 0 and i > 3 and n % 6 == 0:
				var o := smoothstep(6.0, 26.0, d) * k; var up := 1 if n % 12 == 0 else -1; var g := 9.0 * o * s.power
				if up > 0: _px(x, y - w * 0.5 - g, 1, g, L[1]); _px(x - g * 0.45, y - w * 0.5 - g, g * 0.9, maxf(1, g * 0.4), L[2]); _px(x - g * 0.2, y - w * 0.5 - g - 1, g * 0.5, 1, L[3])
				else: _px(x - f * g * 0.6, y - w * 0.5 - g * 0.5, g * 0.7, maxf(1, g * 0.36), L[1])
