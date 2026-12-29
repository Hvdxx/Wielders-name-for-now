class_name Puzzle
extends RefCounted
## The riddles inside the shrines, as rules only: nothing here draws. hit(n) works the nth thing,
## tick(dt) lets time pass, `solved` says it is done, and solve() finds an answer (tests and the bot use it).
##
## order: the fires show an order, each time one longer: give it back.   flip: a blow turns a fire and its neighbours.
## pipes: turn the pieces until the spring reaches the basin.            tide: each wheel lifts its own column and the next.
## climb: seeds grow leaves to stand on; some leaves wither again, or wither others.
const FLOOR := 300.0
const RISE := 56.0      ## as high as anyone can step up with the one jump they have in here
const GAP := 58.0       ## and as far across
const HALLS := [
	{"at": -700, "elem": "water", "kind": "pipes", "name": "THE DRY SPRING", "hint": "Turn the pipes until the water runs", "boon": "still", "cols": 4, "rows": 2, "in": 1, "out": 0, "types": [1, 1, 0, 0, 0, 1, 1, 1], "rot": [0, 2, 0, 0, 0, 0, 3, 1]},
	{"at": 960, "elem": "grass", "kind": "climb", "name": "THE SEED STAIR", "hint": "Strike a seed and climb what grows. It does not last", "boon": "spring", "leaves": [[196, 246, 84], [330, 192, 84], [462, 138, 84]], "stones": [[330, 86, 80]], "pods": [{"x": 130, "y": 300, "on": -1, "grow": [0], "kill": [], "secs": 9.0}, {"x": 262, "y": 246, "on": 0, "grow": [1], "kill": [], "secs": 8.0}, {"x": 396, "y": 192, "on": 1, "grow": [2], "kill": [], "secs": 8.0}], "goal": 0},
	{"at": -2150, "elem": "fire", "kind": "order", "name": "THE REMEMBERING FIRES", "hint": "Watch the fires, then light them in the same order", "boon": "cinder", "n": 5, "seq": [2, 0, 3, 1, 4], "from": 3},
	{"at": -4100, "elem": "water", "kind": "pipes", "name": "THE SUNKEN LOCK", "hint": "Turn the pipes until the water runs", "boon": "riptide", "cols": 6, "rows": 2, "in": 0, "out": 1, "types": [1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 0], "rot": [0, 3, 1, 0, 2, 0, 1, 0, 0, 2, 3, 1]},
	{"at": 2820, "elem": "fire", "kind": "flip", "name": "THE FIVE BRAZIERS", "hint": "Every blow turns a fire and its neighbours. Light them all", "boon": "afterglow", "n": 5, "start": [0, 1, 1, 1, 0]},
	{"at": 4380, "elem": "grass", "kind": "climb", "name": "THE JEALOUS VINES", "hint": "What one seed raises, another pulls down", "boon": "gleaning", "leaves": [[150, 246, 84], [286, 246, 84], [424, 192, 84], [286, 138, 84]], "stones": [[424, 86, 84]], "pods": [{"x": 118, "y": 300, "on": -1, "grow": [0, 1], "kill": [2], "secs": 0.0}, {"x": 560, "y": 300, "on": -1, "grow": [2], "kill": [0], "secs": 0.0}, {"x": 488, "y": 192, "on": 2, "grow": [3], "kill": [1], "secs": 0.0}], "goal": 0},
	{"at": 5700, "elem": "water", "kind": "tide", "name": "THE FOUR TIDES", "hint": "Each wheel lifts its own water and the next. Bring all to the gold line", "boon": "echo", "n": 4, "start": [1, 0, 2, 1], "goal": [3, 2, 2, 3]},
	{"at": 8220, "elem": "wind", "kind": "climb", "name": "THE HANGING GARDEN", "hint": "Be quick. Up here nothing holds on for long", "boon": "wings", "leaves": [[430, 246, 96], [298, 192, 96], [168, 246, 92], [168, 138, 92], [298, 86, 96]], "stones": [[432, 86, 98]], "pods": [{"x": 556, "y": 300, "on": -1, "grow": [0], "kill": [], "secs": 8.0}, {"x": 460, "y": 246, "on": 0, "grow": [1], "kill": [], "secs": 7.5}, {"x": 326, "y": 192, "on": 1, "grow": [2, 3], "kill": [0], "secs": 8.0}, {"x": 192, "y": 138, "on": 3, "grow": [4], "kill": [2], "secs": 6.0}], "goal": 0},
]
## Whose a gift is: only a hero of that element can use it.
static func whose(boon: String) -> String:
	for d in HALLS: if d.boon == boon: return d.elem
	return ""
static func works(boon: String, elem: String) -> bool: return whose(boon) == elem
## What each shrine teaches. Each belongs to the element of its shrine, and works only while you play that element.
const BOONS := {
	"still": {"name": "STILL WATER", "gives": "Dash through a blow and time slows down"},
	"spring": {"name": "SECOND SPRING", "gives": "A killing blow leaves you standing, once every two minutes"},
	"cinder": {"name": "CINDER STEP", "gives": "Your dash bursts into flame where it starts and where it ends"},
	"riptide": {"name": "UNDERTOW", "gives": "Heavy blows drag everyone near into them"},
	"afterglow": {"name": "AFTERGLOW", "gives": "Each kill warms you: 25% more damage for five seconds"},
	"gleaning": {"name": "GLEANING", "gives": "Every twelfth hit in a row heals you"},
	"echo": {"name": "ECHO", "gives": "Your skill and your arts strike a second time, at half strength"},
	"wings": {"name": "TAILWIND", "gives": "You fly twice as long"},
}
var data := {}
var kind := ""
var solved := false
var state := []          ## order: nothing. flip: lit or not. pipes: quarter turns. tide: levels. climb: seconds each leaf has left (0: gone)
var long := 0            ## order: how many of the sequence are asked for now
var step := 0            ## order: how many have been given back
var fresh := true        ## order: it has to be shown again

func setup(d: Dictionary) -> Puzzle:
	data = d; kind = d.kind; solved = false; step = 0; fresh = true
	match kind:
		"order": long = d.from
		"flip", "tide": state = d.start.duplicate()
		"pipes": state = d.rot.duplicate()
		"climb": state = d.leaves.map(func(_l): return 0.0)
	return self

func count() -> int: return {"order": data.get("n", 0), "flip": data.get("n", 0), "tide": data.get("n", 0), "pipes": data.get("types", []).size(), "climb": data.get("pods", []).size(), "duel": 0, "proving": 0}[kind]

## Work the nth thing. Returns "right", "wrong", "turn", "done" or "".
func hit(n: int) -> String:
	if solved: return ""
	match kind:
		"order":
			if data.seq[step] != n: step = 0; fresh = true; return "wrong"
			step += 1
			if step < long: return "right"
			step = 0; long += 1; fresh = true; solved = long > data.seq.size()
			return "done" if solved else "turn"
		"flip":
			for i in [n - 1, n, n + 1]: if i >= 0 and i < data.n: state[i] = 1 - state[i]
			solved = state.all(func(v): return v == 1)
		"pipes": state[n] = (state[n] + 1) % 4; solved = flow().done
		"tide":
			for i in [n, n + 1]: if i < data.n: state[i] = (state[i] + 1) % 4
			solved = state == data.goal
		"climb":
			var p: Dictionary = data.pods[n]
			for i in p.grow: state[i] = p.secs if p.secs > 0 else 9999.0
			for i in p.kill: state[i] = 0.0
	return "done" if solved else "turn"

func tick(dt: float) -> void: if kind == "climb" and not solved: for i in state.size(): if state[i] < 9000: state[i] = maxf(0, state[i] - dt)
func reach_goal() -> void: solved = true

# ---- pipes. Sides: 0 up, 1 right, 2 down, 3 left. A straight piece joins up and down, a bend joins right and down; each turn moves both on by one.
static func ends(type: int, rot: int) -> Array: return [(0 + rot) % 4, (2 + rot) % 4] if type == 0 else [(1 + rot) % 4, (2 + rot) % 4]
func flow() -> Dictionary:
	var c := 0; var r: int = data["in"]; var side := 3; var wet := []
	while c >= 0 and c < data.cols and r >= 0 and r < data.rows:
		var i: int = r * data.cols + c; var e := ends(data.types[i], state[i])
		if side not in e or i in wet: return {"wet": wet, "done": false}
		wet.append(i); var out: int = e[0] if e[1] == side else e[1]; c += [0, 1, 0, -1][out]; r += [-1, 0, 1, 0][out]; side = (out + 2) % 4
	return {"wet": wet, "done": c == data.cols and r == data.out}

# ---- answers
## What to hit, in order. For a climb: ["go", place] and ["hit", pod] by turns; place -1 is the floor, 0.. the leaves, 100.. the stones.
func solve() -> Array:
	match kind:
		"order":
			var o := []; for n in range(long, data.seq.size() + 1): o.append_array(data.seq.slice(0, n))
			return o
		"pipes":
			var best := []; var turn := func(i: int, want: int) -> int: return posmod(want - state[i], 4)
			var walk := func(me: Callable, c: int, r: int, side: int, way: Array) -> void:
				if c == data.cols and r == data.out: if best.is_empty() or way.size() < best.size(): best.assign(way)
				if c < 0 or c >= data.cols or r < 0 or r >= data.rows: return
				var i: int = r * data.cols + c; if way.any(func(w): return w[0] == i): return
				var seen := []
				for rot in 4:
					var e := ends(data.types[i], rot); if side not in e: continue
					var out: int = e[0] if e[1] == side else e[1]; if out in seen: continue
					seen.append(out); me.call(me, c + [0, 1, 0, -1][out], r + [-1, 0, 1, 0][out], (out + 2) % 4, way + [[i, rot]])
			walk.call(walk, 0, data["in"], 3, [])
			var hits := []; for w in best: for k in mini(turn.call(w[0], w[1]), turn.call(w[0], w[1] + (2 if data.types[w[0]] == 0 else 0))): hits.append(w[0])
			return hits
		"flip", "tide":
			var q := [[state.duplicate(), []]]; var seen := {str(state): true}
			while q.size():
				var a: Array = q.pop_front(); if (a[0].all(func(v): return v == 1) if kind == "flip" else a[0] == data.goal): return a[1]
				for n in count():
					var p := Puzzle.new().setup(data); p.state = a[0].duplicate(); p.hit(n)
					if not seen.has(str(p.state)): seen[str(p.state)] = true; q.append([p.state, a[1] + [n]])
		"climb":
			var up := state.map(func(v): return v > 0); var q := [[-1, up, []]]; var seen := {}
			while q.size():
				var a: Array = q.pop_front(); if a[0] == 100 + data.goal: return a[2]
				if seen.has(str([a[0], a[1]])): continue
				seen[str([a[0], a[1]])] = true
				for n in data.pods.size():
					if data.pods[n].on != a[0]: continue
					var b: Array = a[1].duplicate(); for i in data.pods[n].grow: b[i] = true
					for i in data.pods[n].kill: b[i] = false
					q.append([a[0], b, a[2] + [["hit", n]]])
				for to in [-1] + range(data.leaves.size()) + range(100, 100 + data.stones.size()): if to != a[0] and (to < 0 or to >= 100 or a[1][to]) and can_step(place(a[0]), place(to)): q.append([to, a[1], a[2] + [["go", to]]])
	return []
func place(i: int) -> Array: return [0, FLOOR, 640] if i < 0 else data.stones[i - 100] if i >= 100 else data.leaves[i]
static func can_step(a: Array, b: Array) -> bool: return a[1] - b[1] <= RISE and maxf(b[0] - a[0] - a[2], a[0] - b[0] - b[2]) <= GAP
