class_name Tally
extends Node2D
## The figures that fly off a blow, over everything else on the screen (digits painted by tools/build_digits.py).
## Blows on one foe that come fast are added into one figure, and there are never more than three over anyone.
##   tally.count(foe, foe.mid, 34, "crit")
const CHARS := "0123456789+-!XP"
## What each kind of figure looks like. big: the large digits. secs: how long it stays.
const KINDS := {
	"hit": {"c": Color("ffffff"), "secs": 0.75},                                 ## an ordinary blow
	"weak": {"c": Color("a8a4b4"), "secs": 0.6},                                 ## their element holds it off
	"strong": {"c": Color("ff9a3c"), "secs": 0.85},                              ## your element beats theirs
	"crit": {"c": Color("ffd92e"), "secs": 1.05, "big": true, "after": "!"},     ## a critical hit
	"hurt": {"c": Color("ff4a4a"), "secs": 1.0, "before": "-"},                  ## what you lose
	"heal": {"c": Color("8fe08a"), "secs": 1.0, "before": "+"},                  ## what you get back
	"xp": {"c": Color("7cb4ff"), "secs": 1.5, "before": "+", "after": " XP"},    ## experience
}
var game: Game
var list := []
static var digits: Texture2D = load("res://assets/type/digits.png")

## Which kind a blow is: a critical hit comes before what the elements say.
static func kind_of(matchup: float, crit: bool) -> String: return "crit" if crit else "strong" if matchup > 1 else "weak" if matchup < 1 else "hit"

func count(who, p: Vector2, n: float, kind: String) -> void:
	if game.busy > 0.25 and (kind == "xp" or who is Foe and who.mob and kind != "crit"): return # in a crowd their bars say enough: only what stands out is written down
	for q in list: if is_same(q.who, who) and q.kind == kind and q.t < (1.0 if kind == "xp" else 0.3) and kind != "crit" and q.words == "": q.n += n; q.t = 0.0; q.p.x = lerpf(q.p.x, p.x, 0.5); return
	_make_room(who, p, 26.0 if KINDS[kind].has("big") else 15.0); list.append({"who": who, "p": p.round(), "n": n, "kind": kind, "t": 0.0, "words": "", "c": KINDS[kind].c, "secs": KINDS[kind].secs, "up": 0.0})
## Words instead: a reaction's name, BLOCKED, a warning.
func say(p: Vector2, words: String, c: Color, size := 16) -> void:
	for q in list: if q.words == words and q.t < 0.5 and absf(q.p.x - p.x) < 60: return
	_make_room(null, p, 16.0); list.append({"who": null, "p": p.round(), "n": 0.0, "kind": "", "t": 0.0, "words": words, "c": c, "secs": 0.8 if size < 18 else 1.1, "up": 0.0, "size": size})

## Whatever is there already moves up; a fourth one lets the oldest go.
func _make_room(who, p: Vector2, tall: float) -> void:
	var here := list.filter(func(q): return (who != null and is_same(q.who, who)) or absf(q.p.x - p.x) < 34 and absf(q.p.y - q.up - p.y) < 60)
	while here.size() > 2: list.erase(here.pop_front())
	for q in here: q.up += tall

func tick(dt: float) -> void:
	position = game.stage.position
	for q in list: q.t += dt; q.up += dt * 14
	list = list.filter(func(q): return q.t < q.secs); queue_redraw()

func _draw() -> void:
	if not Save.options.numbers: return
	var put_: Array[Rect2] = []; var order := list.duplicate(); order.sort_custom(func(a, b): return a.p.y - a.up > b.p.y - b.up) # the lowest first; the others go up over it
	for q in order:
		var pop := 1.0 + 0.45 * maxf(0, 1 - q.t * 9); var a := minf(1, (q.secs - q.t) * 5); var at: Vector2 = q.p - Vector2(0, q.up); var c: Color = q.c
		at.x = clampf(at.x, -position.x + 24, -position.x + 616); at.y = maxf(at.y, -position.y + 40)
		var word: String = q.words if q.words != "" else str(int(ceil(q.n))); var big_: bool = q.words == "" and KINDS[q.kind].has("big") and game.busy < 0.4; var tall := 26.0 if big_ else 15.0; var w_: float = Fx.cut(q.size).get_string_size(word, HORIZONTAL_ALIGNMENT_LEFT, -1, Fx.fit(q.size)).x + 4 if q.words != "" else (KINDS[q.kind].get("before", "").length() + word.length() + KINDS[q.kind].get("after", "").length()) * (15.0 if tall > 20 else 8.0) + 8
		at.x = clampf(at.x, -position.x + w_ / 2 + 2, -position.x + 638 - w_ / 2); var rr := Rect2(at.x - w_ / 2, at.y - tall * 0.5, w_, tall) if q.words == "" else Rect2(at.x - w_ / 2, at.y - q.size * 0.9 - 1, w_, q.size * 1.05 + 4); var tries := 0 # it never lies over another, nor over anything written on the screen
		while tries < 60 and (put_.any(func(o): return o.intersects(rr)) or game.hud.taken.any(func(o): return o.intersects(Rect2(rr.position + position, rr.size)))): rr.position.y -= 3; at.y -= 3; tries += 1
		if tries >= 60 or rr.position.y + position.y < 2: continue
		put_.append(rr); if game.opts.has("overlap"): game.hud.seen.append([Rect2(rr.position + position, rr.size), word])
		if q.words != "": var f := Fx.cut(q.size); var z := Fx.fit(q.size); var w := f.get_string_size(q.words, HORIZONTAL_ALIGNMENT_LEFT, -1, z).x; draw_set_transform(at, 0, Vector2(pop, pop)); draw_string_outline(f, Vector2(-w / 2, 0).round(), q.words, HORIZONTAL_ALIGNMENT_LEFT, -1, z, 5, Color(0.05, 0.03, 0.08, a)); draw_string(f, Vector2(-w / 2, 0).round(), q.words, HORIZONTAL_ALIGNMENT_LEFT, -1, z, Color(c, a)); continue
		var K: Dictionary = KINDS[q.kind]; var big: bool = big_; var s: String = K.get("before", "") + str(int(ceil(q.n))) + K.get("after", ""); var step := 15 if big else 8; var wide := s.length() * step; draw_set_transform(at, 0, Vector2(pop, pop))
		if not big: draw_rect(Rect2(-wide / 2.0 - 3, -8, wide + 6, 15), Color(0.05, 0.03, 0.08, 0.72 * a)); draw_rect(Rect2(-wide / 2.0 - 4, -7, wide + 8, 13), Color(0.05, 0.03, 0.08, 0.72 * a)) # its own dark plate: nothing behind it can swallow it
		if big: # a critical hit has a burst behind it, so that it is not only the color that says so
			for i in 9: var b := TAU * i / 9 + 0.2; var r := (wide * 0.5 + 9.0) * (1.0 if i % 2 else 0.74) * (1 + 0.12 * maxf(0, 1 - q.t * 5)); var d := Vector2(cos(b) * 1.15, sin(b) * 0.62); var o := d.orthogonal().normalized() * 6; draw_primitive(PackedVector2Array([-o, d * r, o]), PackedColorArray([Color("a81e1e", a), Color("e0401e", a), Color("a81e1e", a)]), PackedVector2Array())
		for i in s.length():
			var k := CHARS.find(s[i]); if k < 0: continue
			var x := -wide / 2.0 + i * step; if big: draw_texture_rect_region(digits, Rect2(x - 2, -13, 20, 26), Rect2(k * 20, 16, 20, 26), Color(c, a))
			else: draw_texture_rect_region(digits, Rect2(x - 1, -7, 11, 14), Rect2(k * 11, 0, 11, 14), Color(c, a))
	draw_set_transform(Vector2.ZERO)
