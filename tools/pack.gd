extends SceneTree
## The second half of the web build: godot --headless --path . -s tools/pack.gd. Every sheet that is only wanted with another weapon in hand, or with
## nothing held back, goes into build/web/rest.pck; the Web preset leaves the same ones out (export_presets.cfg). See scripts/rest.gd.
func _init() -> void:
	var P := PCKPacker.new(); P.pck_start("res://build/web/rest.pck"); var n := 0
	for f in DirAccess.get_files_at("res://assets/sprites"):
		if not f.ends_with(".png.import"): continue
		var name := f.trim_suffix(".png.import").trim_suffix("_glow"); if not (name.ends_with("_2") or name.ends_with("_3") or name.ends_with("_x")): continue
		var cfg := ConfigFile.new(); cfg.load("res://assets/sprites/" + f); var at: String = cfg.get_value("remap", "path"); P.add_file(at, at)
		var slim := ConfigFile.new(); var to := "res://build/web/slim_" + f
		for k in cfg.get_section_keys("remap"): slim.set_value("remap", k, cfg.get_value("remap", k))
		slim.save(to); P.add_file("res://assets/sprites/" + f, to); n += 1
	P.flush()
	for f in DirAccess.get_files_at("res://build/web"): if f.begins_with("slim_"): DirAccess.remove_absolute("res://build/web/" + f)
	print(n, " pictures in the second half"); quit()
