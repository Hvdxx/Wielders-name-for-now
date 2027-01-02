class_name PixelSprite
extends Node2D
## Plays the sheets painted by tools/build_sprites.py. The parts that shine are a second sheet,
## drawn over the first and never darkened by the room.
##   s.setup("ashka"); s.play("punch1", 0.3); s.tick(delta)   s.done is true when a move has ended

static var INFO: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/sprites.json"))
const SHADER := "shader_type canvas_item; uniform float flash = 0.0; uniform vec4 tint : source_color = vec4(0.0); uniform vec4 flat_ = vec4(0.0); uniform vec4 rim = vec4(0.0); void fragment(){ vec4 c = texture(TEXTURE, UV); c.rgb = mix(c.rgb, tint.rgb * (0.35 + dot(c.rgb, vec3(0.5))), tint.a); c.rgb = mix(c.rgb, vec3(1.0, 0.97, 0.9), flash); COLOR = c * COLOR; COLOR.rgb = mix(COLOR.rgb, flat_.rgb, flat_.a);  if (rim.a > 0.0 && c.a < 0.1) { vec2 q = TEXTURE_PIXEL_SIZE; float n = max(max(texture(TEXTURE, UV + vec2(q.x, 0.0)).a, texture(TEXTURE, UV - vec2(q.x, 0.0)).a), max(texture(TEXTURE, UV + vec2(0.0, q.y)).a, texture(TEXTURE, UV - vec2(0.0, q.y)).a)); if (n > 0.5) COLOR = rim; } }"
## Made once and shared: a crowd arriving must not mean a crowd of shaders to build.
static var shader_: Shader = _shader()
static func _shader() -> Shader: var s := Shader.new(); s.code = SHADER; return s
static var plain_: CanvasItemMaterial = _plain()
static func _plain() -> CanvasItemMaterial: var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; return m
var who := ""
var info := {}
var body := Sprite2D.new()
var shine := Sprite2D.new()
var move := ""
var t := 0.0
var length := 1.0
var looped := false
var done := false
var frame := 0
var flash := 0.0
var tint := Color(0, 0, 0, 0)
var squash := 0.0
var face := 1
var lit := Color.WHITE
var floor_ := INF        ## nothing of them is drawn lower than this, measured from their feet: they are in the ground, or in water

## The sheets with other weapons and with nothing held back come after the rest of the game (see Rest). Until they are here, whoever it is keeps their own.
static func have(name: String) -> String: return name if ResourceLoader.exists("res://assets/sprites/%s.png" % name) else name.get_slice("_", 0)
func setup(name: String) -> void:
	name = have(name); who = name; info = INFO[name]
	if body.get_parent() == null:
		for s in [body, shine]: s.region_enabled = true; s.centered = false; add_child(s)
		body.material = ShaderMaterial.new(); body.material.shader = shader_ if not Lumen.on else Lumen.body()
		shine.material = plain_
	if Lumen.on: Lumen.dress(self)
	body.texture = load("res://assets/sprites/%s.png" % name); shine.texture = load("res://assets/sprites/%s_glow.png" % name)
	lit = Color(1.16, 1.16, 1.18) if name.ends_with("_x") else Color(1.32, 1.3, 1.26) # people stand out a little from the dark; with nothing held back they bring their own light
	body.self_modulate = lit; move = ""; play("idle", 0.9, true)

func play(m: String, secs: float, loop := false, restart := true) -> void:
	if not info.moves.has(m): m = "air2" if info.moves.has("air2") else "idle" # never nothing at all
	if move == m and not restart: length = secs; return
	move = m; length = maxf(0.01, secs); looped = loop; t = 0.0; done = false; _show()

## Hold a move at one moment of it, k = 0..1: a jump is posed by its speed, not by the clock.
func hold(m: String, k: float) -> void:
	move = m; length = 1e9; looped = false; done = false; t = clampf(k, 0, 0.999)

## One flat colour for an impact picture; a clear one gives everything back.
## A thin line round the whole figure: who you are fighting.
func rim(c: Color) -> void: body.material.set_shader_parameter("rim", c)
var inked := false
func ink(c: Color) -> void: inked = c.a > 0; shine.visible = c.a <= 0; body.self_modulate = Color.WHITE if c.a > 0 else lit; body.material.set_shader_parameter("flat_", c)

func tick(dt: float) -> void:
	t += dt / length
	if t >= 1.0:
		if looped: t = fmod(t, 1.0)
		else: t = 1.0; done = true
	_show()
	flash = maxf(0, flash - dt * 7.0); squash = lerpf(squash, 0.0, 1.0 - exp(-12.0 * dt))
	body.material.set_shader_parameter("flash", flash); body.material.set_shader_parameter("tint", tint)
	scale = Vector2(face * (1.0 + squash), 1.0 - squash)

func _show() -> void:
	var a = info.moves[move]; frame = mini(int(t * a[1]), int(a[1]) - 1)
	var k := int(a[0]) + frame
	for q in [[body, info.lit[k]], [shine, info.shine[k]]]: var f: Array = q[1]; q[0].region_rect = Rect2(f[0], f[1], f[2], clampf(floor_ - f[5], 0, f[3])); q[0].visible = floor_ > f[5] and (q[0] == body or not inked); q[0].offset = Vector2(f[4], f[5]) # each frame is cut to what is in it
