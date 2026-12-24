class_name Save
## Your progress and your options, kept on the device (user://). In a browser that is the browser's own storage.
const PATH := "user://wielders.json"
const FRESH := {"hero": "", "level": 1, "xp": 0, "learned": {"fire": [], "water": [], "grass": []}, "stone": false, "won": false, "camp": 0, "kills": 0, "time": 0.0}
const OPTIONS := {"music": 0.7, "sound": 0.8, "shake": 1.0, "numbers": true, "smooth": true, "lens": true}
static var run: Dictionary = FRESH.duplicate(true)
static var options: Dictionary = OPTIONS.duplicate()

static func load_all() -> void:
	if not FileAccess.file_exists(PATH): return
	var d = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	if d is not Dictionary: return
	for k in FRESH: if d.get("run", {}).has(k): run[k] = d.run[k]
	for k in OPTIONS: if d.get("options", {}).has(k): options[k] = d.options[k]
	run.level = int(run.level); run.xp = int(run.xp); run.camp = int(run.camp)
static func write() -> void:
	var f := FileAccess.open(PATH, FileAccess.WRITE)
	if f: f.store_string(JSON.stringify({"run": run, "options": options}))
static func new_run(hero: String) -> void: run = FRESH.duplicate(true); run.hero = hero; write()
