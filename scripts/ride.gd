class_name Ride
extends Node2D
## What carries a hero at a sprint. Fire throws Ashka forward from her palms, a wave runs under
## Maren, and Linden stands on one enormous leaf. Drawn in pixel columns along the way they came,
## so it follows every rise, step and leap.

const LIFT := {"fire": 0.0, "water": 11.0, "grass": 9.0, "wind": 6.0, "volt": 0.0, "dark": 5.0}  ## how far it holds their feet off the ground
var game: Game
var power := 0.0       ## 0..1: rises as they set off, sinks away when they stop
var way := []          ## where the feet have been, newest first: Vector2
var dir := 1
var elem := "fire"
var hue := "fire"      ## whose colours it wears: the element, or what it has become
var tower := 0.0       ## 0..1: off the ground, and standing on it
var over: Ride = null  ## the part drawn in front of the hero
var under: Ride = null

func lift() -> float: return LIFT.get(elem, 0.0) * power

func start(e: String, f: int) -> void:
	if e != elem: power = 0; tower = 0
	if e != elem or f != dir: way = []; power *= 0.7
	elem = e; dir = f; for q in [self, over]: q.material = q.get_meta("shine")

func step(at: Vector2, on: bool, dt: float, up := false) -> void:
	tower = move_toward(tower, 1.0 if up and on else 0.0, dt * (5.0 if up else 3.2)); pass
	if not up and tower > 0.6: way = [at] # let go of: the rest of it falls
	power = move_toward(power, 1.0 if on else 0.0, dt * (6.5 if on else 3.6))
	visible = power > 0; over.visible = visible
	if not visible: way = []
	else:
		if way.is_empty() or absf(way[0].x - at.x) > 60: way = [at]
		elif (at.x - way[0].x) * dir > 0.5: way.push_front(at)
		else:
			way[0] = Vector2(way[0].x, at.y); if way.size() > 2: way.pop_back() # stopped: the tail catches up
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
		"grass": _loose(src)
		"wind": _wind(src)
		"volt": _spark(src)
		"dark": _shade(src)

## Nothing carries her: she runs, and it is only that the ground cannot keep hold of her. Three of her, where she just was; one clean line off
## each heel, that breaks once or twice and is gone; and where a foot comes down it goes to earth.
func _spark(s: Ride) -> void:
	if under or s.tower > 0.5 and under: return
	var P: Vector2 = s.way[0]; var C: Array = Elements.COLORS[s.hue]; var f := s.dir; var way_ := s._trail(74); var n := floorf(game.clock * 13); if way_.size() < 6: return
	for l in 2: # the lines off her heels: long, nearly straight, thinning to nothing
		var y0 := -7.0 - l * 25.0; var L := mini(way_.size() - 1, 72 - l * 20); var last := P + Vector2(-f * 10, y0); var cuts := 5
		for i in range(1, cuts + 1):
			var u := i / float(cuts); var j := int(u * L); var q := Vector2(P.x - f * (10 + j * 2), way_[j] + y0 * (1 - u * 0.25) + ((i % 2) * 2 - 1) * (3 + 6 * Aura.h(i * 2.3 + l * 7 + n)) * (1 if i < cuts else 0)); var w := maxf(1, (4.0 - 3.0 * u - l) * s.power)
			draw_line(last.round(), q.round(), Color(C[1], 0.9 * (1 - u * 0.6)), w + 2); draw_line(last.round(), q.round(), C[3] if u < 0.65 else C[2], w); last = q
	var beat := fmod(game.hero.spr.t if "t" in game.hero.spr else game.clock * 3.2, 1.0) # and where a foot has just come down
	if game.hero.ground: for k in 2: var i := 4 + k * 26 + int(n) % 6; if i < way_.size(): var a := Vector2(P.x - f * i * 2, way_[i]); for d in [-1, 1]: var b := a + Vector2(d * (8 + 8 * Aura.h(n + k)), -3 - 5 * Aura.h(n + d)); draw_line(a, b, C[2], 2); draw_line(b, b + Vector2(d * 9, 4), C[1], 1); if beat < 0: pass
## He is standing on it. It pours along under his coat and closes behind him.
func _shade(s: Ride) -> void:
	var P: Vector2 = s.way[0]; var t := game.clock; var C: Array = Elements.COLORS[s.hue]; var f := s.dir; var way_ := s._trail(76)
	for i in range(-9, way_.size()):
		var u := maxf(0, i) / 76.0; var y: float = way_[maxi(0, i)] if i < way_.size() else P.y; var h := (15.0 * pow(1 - u, 0.7) + 3 * sin(i * 0.31 - t * 11) + 2.4 * sin(i * 0.77 + t * 7)) * s.power * (1.0 if i > 0 else 1.0 + i / 10.0); if h < 1.5: continue
		var x := P.x - f * i * 2; if under == null: _px(x, y - h, 2, h + 3, Color(C[0], 0.94)); _px(x, y - h, 2, maxf(1, h * 0.26), C[1]); if (i + int(t * 40)) % 9 < 5: _px(x, y - h, 2, 1, C[2])
		elif i % 5 == 0 and i > 0: var up := h + 10 + 14 * absf(sin(i * 1.3 + t * 5)); _px(x, y - up, 2, up - h, Color(C[1], 0.7 * (1 - u))); _px(x - f, y - up - 3, 2, 3, Color(C[2], 0.7 * (1 - u)))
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

## How high the wave stands `d` pixels behind her, as a share of its crest: a hollow face in front that sweeps out at the foot, her place on the
## shoulder, and a long back. k: how large it is as a whole. A taller wave is wider at the foot too, before her and behind.
static func rise(d: float, k := 1.0) -> float:
	d /= k; if d < -8: return pow(clampf((d + 46) / 38.0, 0, 1), 2.6)
	return 1.0 if d < 18 else pow(clampf(1 - (d - 18) / 170.0, 0, 1), 2.5)
static func size(tall: float) -> float: return clampf(tall / 84.0, 0.3, 2.0)

## The wave itself. Its foot lies on the land under every part of it; its back is one line, however the land steps. The current shows as bands that follow
## its shape, up the face and down the back, and foam is torn off the front of it in hooks.
func _wall(P: Vector2, s: Ride, C: Array) -> void:
	var t := game.clock; var f := s.dir; var tall := float(game.world.ground(P.x)) - P.y; var k := size(tall); var hooks := []
	for i in range(-int(23 * k) - 1, int(84 * k) + 1):
		var d := i * 2.0; var x := roundf(P.x - f * d); var g := float(game.world.ground(x)); var even := 0.0; for q in 5: even += game.world.ground(x + (q - 2) * 14) / 5.0
		var r := rise(d, k); var top := even - (even - P.y) * r * pow(s.tower, 0.3) + sin(d * 0.13 + t * 6) * 1.6; var h := g - top; if h < 3 or r <= 0.01: continue
		var face_ := d < 18 * k; var n := clampi(int(h / 6.0), 2, 22); var y0 := roundf(top)
		for q in n: # bands of it, bent the way the wave is bent
			var v := (q + 0.5) / n; var y1 := roundf(top + h * (q + 1) / n); var b := fposmod(v * h * 0.052 + absf(d) * 0.05 * (0.6 if face_ else 1.0) + 0.5 * sin(d * 0.07 + v * 4 - t * 2) + t * (1.9 if face_ else -1.5), 2.0); var c: Color = C[0].lerp(C[1], 0.25) if b < 0.34 else C[1] if b < 1.3 else C[1].lerp(C[2], 0.4) if b < 1.74 else C[2]
			draw_rect(Rect2(x, y0, 2, y1 - y0 + 1), c.lerp(C[0], clampf(v * 0.75 - 0.2 - (0.16 if face_ else 0.0), 0, 0.6))); y0 = y1
		_px(x, top - 2, 2, 2, C[0]); _px(x, top, 2, 3, C[3]); _px(x, top + 3, 2, 2, C[2])
		if posmod(i, 5) == 0 and h > 12: hooks.append([Vector2(x, top + 1), (3.5 + 5.5 * k * (1.0 if face_ else 0.45)) * (0.7 + 0.5 * absf(sin(d * 1.3 + t * 7))), face_])
		var z := (2.5 + 4.5 * k * absf(sin(d * 0.41 + t * 5) * sin(d * 0.17 - t * 3))) * minf(1, h / 16.0); if posmod(i, 2) == 0: _px(x - 2, g - z, 5, z + 2, C[3]); _px(x - 1, g - z - 2, 3, 2, C[2]) # where it meets the land it breaks, more of it the higher it stands
	for q in hooks: var a: Vector2 = q[0]; var z: float = q[1]; var way_ := Vector2(f, -0.75 if q[2] else -0.35).normalized(); var side := way_.orthogonal() * z * 0.42; draw_primitive(PackedVector2Array([a - side - way_ * z * 0.3, a + way_ * z + Vector2(f * z * 0.35, z * 0.3), a + side - way_ * z * 0.3]), PackedColorArray([C[3], C[3], C[3]]), PackedVector2Array())
	var z := 21.0 * k * s.power; var c := Vector2(P.x + f * 15 * k, P.y + z * 0.72); var m := int(z * 1.7) # the crest: it goes over in front of her, and is always about to fall
	for lay in 3:
		for i in m:
			var u := i / float(m); var a := lerpf(-2.5, 1.15, u) + 0.05 * sin(t * 5 + u * 6); var o := Vector2(f * cos(a) * 1.12, sin(a)); var w := z * 0.44 * pow(1 - u, 0.6) * (1 + 0.12 * sin(u * 19 - t * 13)); var p := c + o * z
			match lay:
				0: _px(p.x - w / 2 - 2, p.y - w / 2 - 2, w + 4, w + 4, C[0])
				1: _px(p.x - w / 2, p.y - w / 2, w, w, C[1]); if fposmod(u * 7 - t * 3, 1.0) < 0.4: var e := p - o * w * 0.22; _px(e.x - w * 0.2, e.y - w * 0.2, w * 0.4 + 1, w * 0.4 + 1, C[2])
				2:
					var e := p + o * w * 0.5; _px(e.x - 2, e.y - 2, 4, 4, C[3]); if i % 5 == 2 and u < 0.92: var g := Vector2(-o.y * f, o.x * f) if f > 0 else Vector2(o.y * f, -o.x * f); g = Vector2(-sin(a) * f, cos(a)); var y := (4.0 + 5.0 * k) * (0.7 + 0.5 * absf(sin(u * 17 + t * 6))); draw_primitive(PackedVector2Array([e - g * y * 0.5, e + o * y * 0.8 + g * y * 0.9, e + g * y * 0.5]), PackedColorArray([C[3], C[3], C[3]]), PackedVector2Array())

func _water(s: Ride) -> void:
	var P: Vector2 = s.way[0]; var t := game.clock; var C: Array = Elements.COLORS[s.hue]; var f := s.dir; var way_ := s._trail(66)
	if not under and s.tower > 0.02: _wall(P, s, C)
	if s.tower > 0.02: var tall := float(game.world.ground(P.x)) - P.y; for i in way_.size(): way_[i] = lerpf(way_[i], P.y + tall * (1 - rise(i * 2.0, size(tall))), s.tower) # what trails behind her lies along the back of it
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

## Linden's leaf is painted, and the hero carries it (Hero.board). What is here is only what comes loose behind it.
func _loose(s: Ride) -> void:
	if under: return
	var P: Vector2 = s.way[0]; var t := game.clock; var C: Array = Elements.COLORS[s.hue]; var way_ := s._trail(74)
	for n in 13:
		var q := fmod(t * (0.9 + 0.5 * Aura.h(n)) + n / 13.0, 1.0); var i := int(q * 70); if i >= way_.size(): continue
		var p := Vector2(P.x - s.dir * (18 + i * 2), way_[i] - 6 + (Aura.h(n + 3) - 0.5) * 26 * q + sin(t * 5 + n * 2) * 5 * q); var a := t * 6 + n * 1.7; var z := (4.5 - 2.5 * q) * s.power; if z < 1: continue
		var d := Vector2(cos(a), sin(a) * 0.6) * z; var m := d.orthogonal() * 0.45; var lc := Color(C[1 + n % 2], 1 - q * 0.6); draw_primitive(PackedVector2Array([p - d, p + m, p + d, p - m]), PackedColorArray([lc, lc, lc, lc]), PackedVector2Array())
	for l in 3: # and the air it cuts
		for i in range(6 + l * 5, mini(way_.size(), 34 + l * 9)): var u := float(i) / 50.0; if (i + int(t * 40) + l * 7) % 11 < 7: _px(P.x - s.dir * (14 + i * 2), way_[i] + 3 - l * 5 + sin(i * 0.2 - t * 8 + l) * 2, 2, 1, Color(C[3], (0.6 - u * 0.6) * s.power))
