class_name Save
## Your progress and your options, kept on the device (user://). In a browser that is the browser's own storage.
static var PATH := "user://wielders.json" ## the test build keeps its own (Dev.SAVE)
const FRESH := {"hero": "", "level": 1, "xp": 0, "learned": {"fire": [], "water": [], "grass": [], "wind": [], "volt": [], "dark": []}, "stone": false, "won": false, "camp": 0, "fires": [0], "seen": ["gloam"], "beasts": [], "boons": [], "allies": [], "tree": 0, "kills": 0, "time": 0.0,
	"carry": {"fire": 0, "water": 0, "grass": 0, "wind": 0, "volt": 0, "dark": 0}, "bank": {"fire": 0, "water": 0, "grass": 0, "wind": 0, "volt": 0, "dark": 0}, "heat": 0.0, "lost": {}, "tempers": [], "hunt": {}, "turn": 1, "hunted": 0, "open": [], "depth": {}, "arms": {}, "trip": {}, "earned": [], "finds": {"fire": [], "water": [], "grass": [], "wind": [], "volt": [], "dark": []}}
const TREE := 3          ## goes up when the skill tree changes shape
static var regrown := false
const OPTIONS := {"pace": 1.0, "music": 0.7, "sound": 0.8, "shake": 1.0, "numbers": true, "smooth": true, "lens": true}
static var run: Dictionary = FRESH.duplicate(true)
static var options: Dictionary = OPTIONS.duplicate()

## What outlasts a run: what each element has in store, what it has been spent on, how far each has come.
const META := {"arms": {}, "bank": {}, "hearth": {}, "best": {}, "wins": {}, "runs": 0, "last": ""}
static var meta: Dictionary = META.duplicate(true)
## Two journeys are kept side by side: the run ("trip") and the open world ("world"). `run` is whichever is being played.
static var slot := "trip"
static var slots := {"trip": {}, "world": {}}
static func use(which: String) -> void: slots[slot] = run; slot = which; run = slots[which] if slots[which].size() else FRESH.duplicate(true)
static func has_run(which: String) -> bool: var r: Dictionary = run if slot == which else slots[which]; return r.get("hero", "") != "" and (which == "world" or r.get("trip", {}).size() > 0)

static func load_all() -> void:
	for p in [PATH, PATH + ".old"]: # the last good one, if the newest was cut short
		if not FileAccess.file_exists(p): continue
		var d = JSON.parse_string(FileAccess.get_file_as_string(p))
		if d is not Dictionary: continue
		for k in OPTIONS: if d.get("options", {}).has(k): options[k] = d.options[k]
		for k in META: if d.get("meta", {}).has(k): meta[k] = d.meta[k]
		for q in ["bank", "best", "wins"]: for e in meta[q]: meta[q][e] = int(meta[q][e])
		slots = {"trip": whole(d.get("trip", {})), "world": whole(d.get("run", {}))}; slot = "trip"; run = slots.trip if slots.trip.size() else FRESH.duplicate(true)
		return
## What was written down, made good: numbers that should be whole, and whatever has been added since.
static func whole(was: Dictionary) -> Dictionary:
	if was.is_empty(): return {}
	var run := FRESH.duplicate(true); for k in FRESH: if was.has(k): run[k] = was[k]
	run.level = int(run.level); run.xp = int(run.xp); run.camp = int(run.camp); run.turn = int(run.turn); run.finds = Spoils.whole(run.finds); for q in ["carry", "bank"]: for e in Elements.ALL: run[q][e] = int(run[q].get(e, 0))
	run.fires = run.fires.map(func(q): return int(q)); run.open = run.open.filter(func(q): return q is float or q is int).map(func(q): return int(q)); for q in ["depth", "arms"]: for k in run[q]: run[q][k] = int(run[q][k])
	if not was.has("earned"): for id in run.arms: if run.arms[id] > 0: run.earned.append(id + str(run.arms[id])) # carried before there were provings
	if run.stone and run.allies.is_empty() and not was.has("allies"): run.allies = Kit.ORDER.slice(0, 3).filter(func(q): return q != run.hero) # earned under the old rules
	for k in ["n", "seed", "shrines", "provings", "duels", "rolls", "lives", "kills", "found"]: if run.trip.has(k): run.trip[k] = int(run.trip[k])
	if run.trip.has("seen"): run.trip.seen = run.trip.seen.map(func(q): return int(q))
	if run.trip.has("gifts"): for k in run.trip.gifts: run.trip.gifts[k] = int(run.trip.gifts[k])
	if int(run.tree) < TREE: # the trees have grown since this was saved: every point back, to spend again
		for e in run.learned: run.learned[e] = []
		run.tree = TREE; regrown = run.hero != ""
	for e in Elements.ALL: if not run.learned.has(e): run.learned[e] = [] # someone new since this was saved
	return run
## Written beside the old one first, so that a crash half way through costs nothing.
static func write() -> void:
	var f := FileAccess.open(PATH + ".new", FileAccess.WRITE)
	if f == null or not f.store_string(JSON.stringify({"run": run if slot == "world" else slots.world, "trip": run if slot == "trip" else slots.trip, "meta": meta, "options": options})): return
	f.close(); if FileAccess.file_exists(PATH): DirAccess.rename_absolute(PATH, PATH + ".old")
	DirAccess.rename_absolute(PATH + ".new", PATH)
static func new_run(hero: String) -> void: run = FRESH.duplicate(true); run.hero = hero; run.tree = TREE; write()
