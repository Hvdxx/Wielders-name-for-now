extends SceneTree
## Writes the shape of the land for tools/build_ground.py: godot --headless --path . -s tools/heights.gd
func _init() -> void:
	var w := World.new(); w.build(); var f := FileAccess.open("res://tools/heights.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"x0": World.X0, "col": World.COL, "heights": Array(w.heights), "regions": World.REGIONS.map(func(g): return [g.from, g.to, g.land])})); f.close(); w.free(); quit()
