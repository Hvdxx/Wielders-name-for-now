class_name Halo
extends Node2D
## Light spilling from everything that shines: a soft glow over each blow, shot and fire, a flare
## across the picture when a giant arrives, and beams that lean through the wood and the caves.
var game: Game
var rays := {"gloam": Color("9fd6c0"), "hollow": Color("5aa8e0"), "cinder": Color("ffb060"), "spire": Color("b08ae0"), "sky": Color("fff0c8")}

func _ready() -> void: var m := CanvasItemMaterial.new(); m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD; m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; material = m
func _hue(e, i := 1) -> Color: return e if e is Color else Elements.color(e, i)
func spot(p: Vector2, r: float, c: Color, a: float, flat := 1.0) -> void: if a > 0.01: draw_texture_rect(Game.soft, Rect2(p - Vector2(r, r * flat), Vector2(r, r * flat) * 2), false, Color(c, minf(a, 1)))

func _draw() -> void:
	if not Save.options.lens: return
	_beams(); var t := game.clock
	for c in World.CAMPS: if absf(c - game.cam.x - 320) < 480: var y := game.world.ground(c); spot(Vector2(c, y - 24), 78 + 5 * sin(t * 9 + c), Color("ff8a3a"), 0.34 + 0.05 * sin(t * 13)); spot(Vector2(c, y - 2), 120, Color("ff7a30"), 0.16, 0.16)
	for s in game.glow.shapes + game.grove.shapes:
		var k: float = (1 - s.t) * (0.16 if s.get("elem") is String and Fx.bright(s.elem) and not Fx.hot(s.elem) else 1.0)
		match s.kind:
			"slash": var a: float = lerpf(s.a0, s.a1, minf(1, s.t * 2)); spot(s.p + Vector2(cos(a), sin(a) * 0.8) * s.r * 0.8, s.r * 0.9, _hue(s.elem), k * 0.55)
			"ring": spot(s.p, s.r * (0.6 + s.t * 0.5), _hue(s.elem), k * 0.3, s.flat if s.flat > 0.5 else 0.5)
			"pillar": spot(s.p - Vector2(0, 60), s.w * 3.6, _hue(s.elem), k * 0.2); if s.w > 40: spot(s.p - Vector2(0, 70), 420 * (0.5 + k * 0.5), _hue(s.elem, 2), k * 0.9, 0.022); spot(s.p - Vector2(0, 70), 230, _hue(s.elem, 3), k * 0.7, 0.012)
			"hit": spot(s.p, s.r * 1.3, _hue(s.elem), k * 0.45)
			"beam": spot((s.p + s.q) / 2, 80, _hue(s.elem), k * 0.6, 0.4)
			"bolt": spot(s.pts[-1], 70, _hue(s.elem), k * 0.8); spot(s.pts[s.pts.size() / 2], 50, _hue(s.elem), k * 0.5)
	for a in game.world.altars: if a.heat > 0.02 and absf(a.x - game.cam.x - 320) < 520: var y := game.world.ground(a.x); spot(Vector2(a.x, y - 46), 60 + 70 * a.heat, _hue(a.elem), 0.5 * a.heat + 0.05 * sin(t * 7)); spot(Vector2(a.x, y), 190, _hue(a.elem), 0.22 * a.heat, 0.14)
	for s in game.calls: if s.kind in ["bird", "blue"]: spot(s.position, 54, _hue("fire" if s.kind == "bird" else "azure"), 0.5)
	if game.hero.form > 0: spot(game.hero.mid, 104, _hue(game.hero.elem), 0.2 + 0.04 * sin(t * 11)); spot(game.hero.position, 110, _hue(game.hero.elem), 0.3, 0.14)
	for s in game.shots: spot(s.p, 26, _hue(s.elem), 0.6)
	var r := game.ride; if r.power > 0 and r.way.size(): spot(r.way[0] + Vector2(-r.dir * 30, -20), 90, _hue(r.elem), r.power * (0.45 if r.elem != "grass" else 0.2), 0.6)

## Five beams that drift slowly, only where there is a sky or a crack for them to come through.
func _beams() -> void:
	var land: String = game.world.region(game.cam.x + 320).land; var day := 0.35 + 0.65 * clampf(0.6 - cos(game.day * TAU), 0, 1); var c: Color = rays[land]; var a = {"gloam": 0.2, "hollow": 0.22, "cinder": 0.1, "spire": 0.12, "sky": 0.1}[land] * day
	for i in 5:
		var x := fposmod(i * 197.0 - game.cam.x * 0.45 + sin(game.clock * 0.07 + i) * 24, 900.0) - 130; var w := 26.0 + (i * 37 % 5) * 9; var b = a * (0.65 + 0.35 * sin(game.clock * 0.4 + i * 2.1)); var o := game.cam
		draw_polygon(PackedVector2Array([o + Vector2(x + 60, -10), o + Vector2(x + 60 + w * 0.6, -10), o + Vector2(x - 60 + w * 1.5, 330), o + Vector2(x - 60, 330)]), PackedColorArray([Color(c, b), Color(c, b * 0.7), Color(c, 0), Color(c, 0)]))
