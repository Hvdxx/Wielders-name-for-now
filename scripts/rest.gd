class_name Rest
extends Node
## The second half of the game on the web: the sheets for the other weapons and for the form. The page starts the game without them, brings them in
## while you are choosing, and leaves them where this looks (tools/build_page.py). Anywhere else they were never apart, and this does nothing.
const AT := "/rest.pck"
var game: Game
var ready_ := false
var t := 0.0

func _ready() -> void:
	if ResourceLoader.exists("res://assets/sprites/ashka_2.png"): ready_ = true; queue_free()
func _process(dt: float) -> void:
	t -= dt; if t > 0 or ready_: return
	t = 0.4; if not OS.has_feature("web") or int(JavaScriptBridge.eval("window.wieldersRest || 0")) != 1: return # a number comes over as 1.0
	ready_ = ProjectSettings.load_resource_pack(AT, false)
	if ready_: print("second half in: ", ResourceLoader.exists("res://assets/sprites/juno_2_x.png") and load("res://assets/sprites/juno_2_x.png") != null); game.sheets_here(); queue_free()
	else: t = 1e9 # it came broken: the game goes on with what it has
