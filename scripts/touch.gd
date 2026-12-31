class_name Touch
extends Control
## Buttons for phones: a stick on the left half, moves on the right. Appears at the first touch.
## Everything it presses goes through the same input as the keys.

const BUTTONS := {"attack": [Vector2(574, 300), 27, "HIT"], "jump": [Vector2(516, 324), 21, "JUMP"], "skill": [Vector2(604, 240), 20, "SKILL"], "dash": [Vector2(528, 272), 19, "DASH"], "form": [Vector2(552, 222), 18, "FORM"], "ally": [Vector2(500, 222), 17, "CALL"], "great": [Vector2(470, 252), 17, "ART"], "next": [Vector2(612, 186), 17, "SWAP"], "tree": [Vector2(600, 78), 16, "TREE"], "map": [Vector2(560, 78), 16, "MAP"], "use": [Vector2(466, 296), 17, "USE"], "guard": [Vector2(446, 334), 19, "BLOCK"], "pause": [Vector2(486, 18), 13, "II"]}
var game: Game
var on := false
var fingers := {}  ## finger -> button name, or "stick"
var origin := Vector2.ZERO
var pull := Vector2.ZERO
var fresh := {}    ## pressed since the game last looked

func _ready() -> void: set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = Control.MOUSE_FILTER_IGNORE
func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		on = true; queue_redraw()
		if not e.pressed:
			if fingers.get(e.index) == "stick": pull = Vector2.ZERO
			fingers.erase(e.index); return
		if game.mode != "play": game.hud.click(e.position); fresh.ok = game.mode == "won"; return
		for i in 4: if Rect2(4, 6 + i * 26, 100, 26).has_point(e.position): fresh["hero%d" % (i + 1)] = true; return
		for b in BUTTONS: if shows(b) and e.position.distance_to(BUTTONS[b][0]) < BUTTONS[b][1] + 7: fingers[e.index] = b; fresh[b] = true; return
		if e.position.x < 300: fingers[e.index] = "stick"; origin = e.position; pull = Vector2.ZERO
	elif e is InputEventScreenDrag and fingers.get(e.index) == "stick": pull = (e.position - origin).limit_length(34); queue_redraw()

func merge(input: Dictionary) -> void:
	if not on: return
	if absf(pull.x) > 8: input.x = signf(pull.x)
	if pull.y > 20: input.down = true
	if "jump" in fingers.values(): input.hold_jump = true
	if "dash" in fingers.values(): input.hold_dash = true
	if "attack" in fingers.values(): input.hold_attack = true
	if "guard" in fingers.values(): input.hold_guard = true
	for k in fresh: input[k] = true
	fresh = {}

## Only the buttons that do something now.
func shows(b: String) -> bool:
	match b:
		"next": return game.hero.team.size() > 1 or game.trip != null and Save.run.earned.size() > 0
		"form": return game.mods.can_form > 0
		"ally": return game.mods.ally > 0 or game.mods.ward > 0
		"great": return game.mods.great > 0
		"skill": return game.mods.art > 0
		"use": return game.hud.near != ""
		"tree", "map": return game.trip == null
	return true

func _draw() -> void:
	if not on or game.mode != "play": return
	if "stick" in fingers.values(): draw_circle(origin, 30, Color(1, 1, 1, 0.08)); draw_circle(origin + pull, 13, Color(1, 1, 1, 0.24))
	else: draw_circle(Vector2(92, 280), 30, Color(1, 1, 1, 0.07)); draw_circle(Vector2(92, 280), 12, Color(1, 1, 1, 0.14))
	for b in BUTTONS:
		if not shows(b): continue
		var q: Array = BUTTONS[b]; var held: bool = b in fingers.values(); var c := Elements.color(game.hero.elem, 2)
		if b == "form" and game.hero.surge < 100: c = Color("6a6270")
		if b == "ally" and game.hero.team[game.hero.now].arts.ally > 0: c = Color("6a6270")
		if b == "great" and game.hero.team[game.hero.now].arts.great > 0: c = Color("6a6270")
		draw_circle(q[0], q[1], Color(0.05, 0.03, 0.08, 0.5)); draw_arc(q[0], q[1], 0, TAU, 26, Color(c, 0.95 if held else 0.55), 2)
		var w: float = Fx.small.get_string_size(q[2], HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x; draw_string(Fx.small, (q[0] + Vector2(-w / 2, 4)).round(), q[2], HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(1, 1, 1, 0.9))
