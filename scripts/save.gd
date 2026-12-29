class_name Save
## Your progress and your options, kept on the device (user://). In a browser that is the browser's own storage.
const PATH := "user://wielders.json"
const FRESH := {"hero": "", "level": 1, "xp": 0, "learned": {"fire": [], "water": [], "grass": [], "wind": []}, "stone": false, "won": false, "camp": 0, "fires": [0], "seen": ["gloam"], "beasts": [], "boons": [], "allies": [], "tree": 0, "kills": 0, "time": 0.0,
	"carry": {"fire": 0, "water": 0, "grass": 0, "wind": 0}, "bank": {"fire": 0, "water": 0, "grass": 0, "wind": 0}, "heat": 0.0, "lost": {}, "tempers": [], "hunt": {}, "turn": 1, "hunted": 0, "open": [], "depth": {}, "arms": {}, "earned": [], "finds": {"fire": [], "water": [], "grass": [], "wind": []}}
const TREE := 3          ## goes up when the skill tree changes shape
static var regrown := false
const OPTIONS := {"music": 0.7, "sound": 0.8, "shake": 1.0, "numbers": true, "smooth": true, "lens": true}
static var run: Dictionary = FRESH.duplicate(true)
static var options: Dictionary = OPTIONS.duplicate()

static func load_all() -> void:
	for p in [PATH, PATH + ".old"]: # the last good one, if the newest was cut short
		if not FileAccess.file_exists(p): continue
		var d = JSON.parse_string(FileAccess.get_file_as_string(p))
		if d is not Dictionary: continue
		for k in FRESH: if d.get("run", {}).has(k): run[k] = d.run[k]
		for k in OPTIONS: if d.get("options", {}).has(k): options[k] = d.options[k]
		run.level = int(run.level); run.xp = int(run.xp); run.camp = int(run.camp); run.turn = int(run.turn); run.finds = Spoils.whole(run.finds); for q in ["carry", "bank"]: for e in Elements.ALL: run[q][e] = int(run[q].get(e, 0))
		run.fires = run.fires.map(func(q): return int(q)); run.open = run.open.filter(func(q): return q is float or q is int).map(func(q): return int(q)); for q in ["depth", "arms"]: for k in run[q]: run[q][k] = int(run[q][k])
		if not d.run.has("earned"): for id in run.arms: if run.arms[id] > 0: run.earned.append(id + str(run.arms[id])) # carried before there were provings
		if run.stone and run.allies.is_empty() and not d.run.has("allies"): run.allies = Kit.ORDER.slice(0, 3).filter(func(q): return q != run.hero) # earned under the old rules
		if int(run.tree) < TREE: # the trees have grown since this was saved: every point back, to spend again
			for e in run.learned: run.learned[e] = []
			run.tree = TREE; regrown = run.hero != ""
		for e in Elements.ALL: if not run.learned.has(e): run.learned[e] = [] # someone new since this was saved
		return
## Written beside the old one first, so that a crash half way through costs nothing.
static func write() -> void:
	var f := FileAccess.open(PATH + ".new", FileAccess.WRITE)
	if f == null or not f.store_string(JSON.stringify({"run": run, "options": options})): return
	f.close(); if FileAccess.file_exists(PATH): DirAccess.rename_absolute(PATH, PATH + ".old")
	DirAccess.rename_absolute(PATH + ".new", PATH)
static func new_run(hero: String) -> void: run = FRESH.duplicate(true); run.hero = hero; run.tree = TREE; write()
