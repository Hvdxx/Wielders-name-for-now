class_name World
extends Node2D
## The land itself: one long world you can walk either way. Rolling ground, ledges, campfires,
## and regions that want a certain level of you. Only the part near the camera exists at a time.
##   world.ground(x) -> height of the ground    world.region(x) -> where x is

const COL := 16                ## one step of ground
const X0 := -5200              ## the western rock
const X1 := 6900               ## the eastern wall
## lv: the level the place asks of you. foes: the level of what lives there, from its near side to its far side.
const REGIONS := [
	{"from": -5200, "to": -1500, "land": "hollow", "name": "THE DROWNED HOLLOW", "elem": "water", "lv": 4, "foes": [4, 7], "tint": Color(0.62, 0.72, 0.9), "why": "The water here has teeth."},
	{"from": -1500, "to": 2200, "land": "gloam", "name": "THE GLOAMWOOD", "elem": "grass", "lv": 1, "foes": [1, 4], "tint": Color(0.7, 0.75, 0.78), "why": ""},
	{"from": 2200, "to": 5000, "land": "cinder", "name": "THE CINDER WASTE", "elem": "fire", "lv": 7, "foes": [7, 11], "tint": Color(0.82, 0.72, 0.7), "why": "The air alone would cook you."},
	{"from": 5000, "to": 6900, "land": "spire", "name": "THE HEARTSPIRE", "elem": "", "lv": 12, "foes": [12, 14], "tint": Color(0.7, 0.64, 0.84), "why": "It knows you are not ready."},
]
const CAMPS := [0, -1330, -3000, 2040, 3600, 5120]  ## campfires: rest, wake here if you fall
const SHRINE := -4560          ## where the Braided Stone is earned
## Small shrines where an element is still at work: fight beside them, and strike them while they wake.
const ALTARS := [[-4100, "water"], [-2150, "fire"], [-700, "water"], [960, "grass"], [2820, "fire"], [4380, "grass"], [5700, "water"]]
const WIDTH := [[26, 28, 50, 14, 24], [28, 26, 62, 36, 24], [32, 66, 32, 30, 30], [16, 16, 36, 18, 46]] ## half as wide as each landmark is, by land: none may hang over a step
var decor := []                ## {x, n, land, flip}: things that stand about
var altars := []               ## {x, elem, t, heat, spent, braid}
const THRONE := 6420           ## the Warden
var heights := PackedInt32Array()
var ledges := []               ## [x, y, width, land]
var wild := []                 ## natural patches: {p, kind, r}
var chunks := {}
var tex := {}
var clock := 0.0

func build() -> void:
	var r := RandomNumberGenerator.new(); r.seed = 20; var n := int((X1 - X0) / float(COL)); heights.resize(n + 1); var h := 300; var i := 0
	while i <= n:
		var run := r.randi_range(5, 13); var x := X0 + i * COL; var step := 0
		if not _flat(x) and not _flat(x + run * COL): step = [-8, 8, -8, 8, -16, 16, -16, 16, -24, 24, -40, 40][r.randi_range(0, 11 if h > 230 and h < 370 else 7)]
		if h + step < 220 or h + step > 380: step = -step
		if _flat(x) or _flat(x + run * COL): h += clampi(300 - h, -16, 16); run = 2 # ease down to level ground
		else: h += step
		for k in run: if i + k <= n: heights[i + k] = h
		i += run
	var x := X0 + 300
	while x < X1 - 300:
		if not _flat(x) and not _flat(x + 130):
			var top := 999; for k in range(0, 132, 16): top = mini(top, ground(x + k))
			var y := top - r.randi_range(58, 70); ledges.append([x, y, 128.0, region(x + 64).land]); if r.randf() < 0.55: ledges.append([x + r.randi_range(104, 150), y - r.randi_range(54, 66), 128.0, region(x + 200).land])
		x += r.randi_range(330, 560)
	x = X0 + 420
	while x < X1 - 500: # the land helps a lone hero: pools, brambles and embers mark whoever stands in them
		var g := region(x); if g.elem != "" and not _flat(x) and absi(ground(x - 30) - ground(x + 30)) < 9: wild.append({"p": Vector2(x, ground(x)), "kind": {"water": "wet", "grass": "rooted", "fire": "burning"}[g.elem if r.randf() < 0.55 else Elements.BASE[r.randi_range(0, 2)]], "r": 34.0, "wild": true, "t": 9.0, "tick": 0.0})
		x += r.randi_range(260, 460)
	for a in ALTARS: altars.append({"x": float(a[0]), "elem": a[1], "t": randf() * 7, "heat": 0.0, "spent": 0.0, "braid": false}); for q in ["", "_glow"]: tex["altar_" + a[1] + q] = load("res://assets/scenery/altar_%s%s.png" % [a[1], q])
	altars.append({"x": float(SHRINE), "elem": "fire", "t": 0.0, "heat": 0.0, "spent": 0.0, "braid": true})
	var q2 := RandomNumberGenerator.new(); q2.seed = 77; x = X0 + 260; var prev := -1
	while x < X1 - 260: # landmarks, wherever there is level ground and nothing else
		var land: int = ["gloam", "hollow", "cinder", "spire"].find(region(x).land); var room := 0; while room < 70 and ground(x - room - 4) == ground(x) and ground(x + room + 4) == ground(x) and region(x - room - 4).land == region(x + room + 4).land: room += 4
		var fits := range(5).filter(func(n): return WIDTH[land][n] <= room and n != prev)
		if fits.size() and CAMPS.all(func(c): return absf(c - x) > 120) and ALTARS.all(func(a): return absf(a[0] - x) > 150) and absf(x - SHRINE) > 130 and absf(x - THRONE) > 90 and REGIONS.all(func(g): return absf(g.from - x) > 50):
			var used := func(n): return decor.filter(func(d): return d.land == land and d.n == n).size()
			fits.sort_custom(func(a, b): return used.call(a) < used.call(b) or used.call(a) == used.call(b) and WIDTH[land][a] > WIDTH[land][b]); prev = fits[0] # whatever has been seen least; a big thing first, since few places hold one
			decor.append({"x": x, "n": prev, "land": land, "flip": q2.randf() < 0.5}); x += q2.randi_range(120, 230)
		else: x += 24
	for prop in ["decor", "decor_glow", "camp", "flame"]: tex[prop] = load("res://assets/scenery/%s.png" % prop)
	for g in REGIONS: for p in ["ground", "slab", "wall"]: tex[g.land + p] = load("res://assets/scenery/%s_%s.png" % [g.land, p])

func _flat(x: float) -> bool:
	for a in ALTARS: if absf(x - a[0]) < 130: return true
	for c in CAMPS: if absf(x - c) < 210: return true
	return absf(x - SHRINE) < 420 or x > THRONE - 480

func ground(x: float) -> int: return heights[clampi(int((x - X0) / COL), 0, heights.size() - 1)]
func region(x: float) -> Dictionary:
	for g in REGIONS: if x < g.to: return g
	return REGIONS[-1]
## How strong foes are at x: stronger the further from home.
func foe_level(x: float) -> int:
	var g := region(x); var k := inverse_lerp(g.from, g.to, x); if g.to <= 0: k = 1 - k
	if g.land == "gloam": k = absf(x) / 2000.0
	return roundi(lerpf(g.foes[0], g.foes[1], clampf(k, 0, 1)))

func near_camp(x: float, r := 46.0) -> int:
	for c in CAMPS: if absf(x - c) < r: return c
	return 99999

const WIDE := 512
## Keep only the stretch round the camera built.
func show_near(cx: float) -> void:
	var a := floori((cx - 200) / WIDE); var b := floori((cx + 840) / WIDE)
	for k in chunks.keys(): if k < a or k > b: chunks[k].queue_free(); chunks.erase(k)
	for k in range(a, b + 1): if not chunks.has(k): var c := Chunk.new(); c.world = self; c.k = k; add_child(c); chunks[k] = c; return # one a frame at most
func forget() -> void:
	for k in chunks: chunks[k].queue_free()
	chunks = {}

class Flame extends Sprite2D:
	var t := randf()
	func _ready() -> void: hframes = 12; offset = Vector2(0, -28); var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; material = m
	func _process(dt: float) -> void: t += dt * 15; frame = int(t) % 12

## What shines on a landmark: lamps, embers, candles. It breathes a little.
class Glim extends Sprite2D:
	var t := randf() * 9
	func _ready() -> void: var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; material = m
	func _process(dt: float) -> void: t += dt; modulate.a = 0.78 + 0.22 * sin(t * 3.1) * sin(t * 1.3)

## The part of a shrine that shines, as brightly as it is awake.
class Ember extends Sprite2D:
	var a := {}
	func _ready() -> void: var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; material = m
	func _process(_dt: float) -> void: modulate = Color(1, 1, 1, 0.3 + 0.7 * a.heat) if a.spent <= 0 else Color(0.4, 0.4, 0.5, 0.5)

class Chunk extends Node2D:
	var world: World
	var k := 0
	func _ready() -> void: # the flames stand behind the kettle
		for c in CAMPS: if c >= k * WIDE and c < k * WIDE + WIDE: var f := Flame.new(); f.position = Vector2(c, world.ground(c) - 2); f.texture = world.tex.flame; f.show_behind_parent = true; add_child(f)
	func _enter_tree() -> void:
		for d in world.decor: if d.x >= k * WIDE and d.x < k * WIDE + WIDE: var s := Glim.new(); s.texture = world.tex.decor_glow; s.region_enabled = true; s.region_rect = Rect2(d.n * 132, d.land * 88, 132, 88); s.flip_h = d.flip; s.position = Vector2(d.x, world.ground(d.x) - 39); add_child(s)
		for a in world.altars: if not a.braid and a.x >= k * WIDE and a.x < k * WIDE + WIDE: var s := Ember.new(); s.a = a; s.texture = world.tex["altar_" + a.elem + "_glow"]; s.position = Vector2(a.x, world.ground(a.x) - 46); add_child(s)
	func _draw() -> void: # drawn once, then kept
		var x0 := k * WIDE; var x := x0
		for d in world.decor: if d.x >= x0 and d.x < x0 + WIDE: draw_texture_rect_region(world.tex.decor, Rect2(d.x - 66, world.ground(d.x) - 83, -132 if d.flip else 132, 88), Rect2(d.n * 132, d.land * 88, 132, 88))
		while x < x0 + WIDE:
			if x < X0 - 700 or x > X1 + 700: x += COL; continue
			var g := world.region(x); var h := world.ground(x) if x >= X0 and x < X1 else 40; var t: Texture2D = world.tex[g.land + "ground"]; var u := posmod(x, 1280); var L := {"gloam": Color("0a090f"), "hollow": Color("060814"), "cinder": Color("0d080d"), "spire": Color("08060f")}
			draw_rect(Rect2(x, h + 120, COL, 560), L[g.land]); draw_texture_rect_region(t, Rect2(x, h - 26, COL, 150), Rect2(u, 0, COL, 150))
			for g2 in REGIONS: # one land runs out into the next over a few steps
				if g2.from <= X0 or absf(x + COL / 2.0 - g2.from) > 100: continue
				var far: Dictionary = world.region(g2.from - 4 if x >= g2.from else g2.from + 4)
				for q in range(0, COL, 4): var a := roundf(clampf(0.5 - absf(x + q + 2 - g2.from) / 200.0, 0, 0.5) * 12) / 12; if a > 0: draw_texture_rect_region(world.tex[far.land + "ground"], Rect2(x + q, h - 26, 4, 150), Rect2(u + q, 0, 4, 150), Color(1, 1, 1, a))
			for s in [-1, 1]: # the shaded face of a step
				if x + s * COL >= X0 and x + s * COL < X1 and world.ground(x + s * COL) > h + 7: _side(x, h, world.ground(x + s * COL) - h, s, world.tex[g.land + "wall"])
			x += COL
		for l in world.ledges: if l[0] >= x0 and l[0] < x0 + WIDE: draw_texture(world.tex[l[3] + "slab"], Vector2(l[0] - 2, l[1] - 17))
		for g in REGIONS: if g.from >= x0 and g.from < x0 + WIDE and g.from > X0: _post(Vector2(g.from, world.ground(g.from)))
		for c in CAMPS: if c >= x0 and c < x0 + WIDE: draw_texture(world.tex.camp, Vector2(c - 64, world.ground(c) - 53))
		for a in world.altars: if not a.braid and a.x >= x0 and a.x < x0 + WIDE: draw_texture(world.tex["altar_" + a.elem], Vector2(a.x - 60, world.ground(a.x) - 96))
		if SHRINE >= x0 and SHRINE < x0 + WIDE: _shrine(Vector2(SHRINE, world.ground(SHRINE)))
	## The face of a step: real masonry, not a cut.
	func _side(x: float, h: float, deep: float, s: int, t: Texture2D) -> void:
		if s < 0: draw_texture_rect_region(t, Rect2(x, h + 3, 24, deep + 26), Rect2(0, 0, 24, deep + 26))
		else: draw_texture_rect_region(t, Rect2(x + COL - 24, h + 3, -24, deep + 26), Rect2(0, 0, 24, deep + 26))
	func _r(p: Vector2, x: int, y: int, w: int, h: int, c: String) -> void: draw_rect(Rect2(p + Vector2(x, y), Vector2(w, h)), Color(c))
	func _post(p: Vector2) -> void: _r(p, -2, -44, 4, 46, "3a2a22"); _r(p, -2, -44, 1, 46, "6a4e38"); _r(p, -17, -42, 34, 13, "4a3528"); _r(p, -17, -42, 34, 1, "8a6a4a"); _r(p, -17, -30, 34, 1, "2a1c18"); _r(p, -4, -39, 8, 6, "d8c8a0"); _r(p, -2, -37, 1, 2, "2a1c18"); _r(p, 1, -37, 1, 2, "2a1c18"); _r(p, -1, -34, 2, 1, "2a1c18")
	func _shrine(p: Vector2) -> void:
		for s in [[-46, -6, 92, 8, "2c3e58"], [-36, -13, 72, 8, "38506c"], [-26, -20, 52, 8, "466482"]]: _r(p, s[0], s[1], s[2], s[3], s[4]); _r(p, s[0], s[1], s[2], 1, "86aabc")
		for s in [-40, 32]: _r(p, s, -92, 9, 87, "34496a"); _r(p, s, -92, 2, 87, "6c90ac"); _r(p, s - 3, -97, 15, 6, "4a6888")
		_r(p, -46, -104, 92, 8, "3c5474"); _r(p, -46, -104, 92, 1, "86aabc"); _r(p, -5, -46, 10, 27, "4e6e8e"); _r(p, -5, -46, 2, 27, "86aabc")
