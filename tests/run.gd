extends SceneTree
## Rule tests, no window needed: godot --headless --path . -s tests/run.gd
var bad := 0; var n := 0
func ok(cond: bool, what: String) -> void:
	n += 1
	if not cond: bad += 1; print("  x ", what)
func _init() -> void:
	# the triangle: everything beats one, loses to one, and the evolved forms keep their family
	for e in Elements.BASE:
		var beats := Elements.BASE.filter(func(d): return Elements.matchup(e, d) > 1); var loses := Elements.BASE.filter(func(d): return Elements.matchup(e, d) < 1)
		ok(beats.size() == 1 and loses.size() == 1 and beats != loses, "triangle: " + e)
		ok(Elements.matchup(Elements.EVOLVED[e], beats[0]) == Elements.STRONG and Elements.FAMILY[Elements.EVOLVED[e]] == e and Elements.MARK[Elements.EVOLVED[e]] == Elements.MARK[e], "evolved is more of the same element: " + e)
		for d in Elements.BASE: ok(Elements.reaction(Elements.MARK[d], Elements.EVOLVED[e]) == Elements.reaction(Elements.MARK[d], e), "evolved %s reacts as %s does" % [e, e])
	ok(Elements.matchup("fire", "grass") > 1 and Elements.matchup("grass", "water") > 1 and Elements.matchup("water", "fire") > 1, "classic order")
	ok(Elements.matchup("fire", "") == 1.0, "no element: plain damage")
	for a in Elements.BASE: # wind takes no side, and carries whatever it meets
		var w_ := Elements.reaction(Elements.MARK[a], "wind"); ok(w_ != "" and (a == "fire" or w_ == Elements.reaction("swept", a)) and w_ == Elements.reaction(Elements.MARK[a], "gale") and Elements.REACTION[w_].spread == Elements.MARK[a], "wind spreads " + a); ok(Elements.matchup("wind", a) == 1.0 and Elements.matchup(a, "gale") == 1.0, "wind is even with " + a)
		ok(Elements.REACTION[w_].radius > Elements.REACTION.values().filter(func(q): return not q.has("spread") or q.radius < 100).map(func(q): return q.radius).max(), "and further than anything else does")
	ok(Elements.reaction("swept", "wind") == "", "wind does nothing to wind")
	for e in Elements.ALL: ok(Kit.ORDER.filter(func(h): return Kit.HEROES[h].elem == e).size() == 1 and Fx.SHEET.has(Elements.EVOLVED[e]) and Hud.ORDER_.has(Elements.EVOLVED[e]) and FileAccess.file_exists("res://assets/type/runes_%s.png" % Elements.EVOLVED[e]), "one hero, and all its signs: " + e)
	# any two of the three elements react, in either order, to the same thing
	for a in Elements.BASE:
		for b in Elements.BASE:
			var r := Elements.reaction(Elements.MARK[a], b)
			if a == b: ok(r == "", "same element does nothing: " + a)
			else: ok(r != "" and r == Elements.reaction(Elements.MARK[b], a), "%s then %s = %s then %s" % [a, b, b, a])
	for k in Elements.REACTIONS: ok(Elements.REACTION.has(Elements.REACTIONS[k]), "has rules: " + k)
	for e in Elements.EVOLVED.values(): ok(Elements.COLORS.has(e), "has colours: " + e)
	_more(); _trips(); _hanging(); _apart()
	print("%d checks, %d failed" % [n, bad]); quit(1 if bad else 0)
func fr_() -> Dictionary: return Save.FRESH
func _more() -> void:
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/sprites.json"))
	for h in Kit.ORDER:
		var k: Dictionary = Kit.HEROES[h]; ok(info.has(h) and info.has(h + "_x") and Kit.FORM.has(h) and Kit.ARTS.has(h), "has a sheet, a form and arts: " + h)
		for m in ["idle", "run", "sprint", "air", "roll", "skid", "land", "dash", "hurt", "fall", "transform", "victory", k.skill.move]: ok(info[h].moves.has(m), h + " can " + m)
		for c in k.combo: ok(info[h].moves.has(c.move) and c.at > 0 and c.at < 1, h + " combo: " + c.move)
		var F: Dictionary = Kit.FORM[h]; for c in F.combo + F.air + [F.skill]: ok(info[h + "_x"].moves.has(c.move) and c.at > 0 and c.at < 1, h + " let loose can " + c.move)
		for m in info[h].moves: ok(info[h + "_x"].moves.has(m), h + " keeps in the form: " + m)
		ok(F.speed > 1 and F.rush > 1 and F.combo.any(func(c): return c.has("scar")), h + " is faster in the form, and marks the land")
		var best: float = F.combo.map(func(c): return c.dmg * c.get("multi", 1)).max(); ok(best > 1.5 * k.combo.map(func(c): return c.dmg * c.get("multi", 1)).max(), h + " hits far harder in the form")
		for a in ["low", "high", "ally", "rush", "ward"]: ok(info[h].moves.has(Kit.ARTS[h][a].move) and info[h + "_x"].moves.has(Kit.ARTS[h][a].move) and Kit.ARTS[h][a].cd > 4, h + " can use " + Kit.ARTS[h][a].name)
		ok(info[h].moves.has(k.rush_hit.move) and k.rush > k.speed * 1.6 and Ride.LIFT.has(k.elem) and ResourceLoader.exists("res://assets/audio/rush_%s.wav" % k.elem), "sprints on their element: " + h)
		for m in ["turn", "dive"] + {"ashka": ["fly", "hover"], "maren": ["carve"], "linden": ["perch", "glide"], "kestrel": ["soar"], "juno": ["fly", "hover"], "morrow": ["hover"]}[h]: ok(info[h].moves.has(m), h + " in the air: " + m)
		for c in k.air: ok(info[h].moves.has(c.move) and c.at > 0 and c.at < 1, h + " air string: " + c.move)
		var seen := {}; for c in k.combo: seen[c.move] = 1
		ok(k.combo.size() >= 6 and seen.size() >= 4, h + " has a long, varied string")
		ok(k.lore.size() == 2, "has its lore: " + h)
	for k in Kit.BEASTS: for q in ["a", "b", "c"]: ok(Tells.ALL.has(k + "_" + q), "says what it is about to do: %s %s" % [k, q])
	for q in Tells.ALL: var T: Dictionary = Tells.ALL[q]; ok(T.say != "" and T.do != "" and T.at > 0 and T.at < 1, "a warning is complete: " + q)
	var ta := Tells.area(Tells.ALL.antler_a, Vector2(100, 300), -1); ok(ta.end.x < 100 and ta.position.y < ta.end.y and Tells.area(Tells.ALL.lure_b, Vector2.ZERO, 1).size == Vector2.ZERO, "the red is on the side it is facing")
	for b in Puzzle.BOONS: ok(Elements.ALL.filter(func(e): return Puzzle.works(b, e)).size() == 1, "one element, and only one, can use " + b)
	for a in Elements.BASE: var d_: String = Elements.BEATS[a]; ok(Elements.matchup(a, d_, true) > 1 and Elements.matchup(a, d_, true) < Elements.matchup(a, d_) and Elements.matchup(d_, a, true) == Elements.matchup(d_, a), "the right element helps against a boss, but less: " + a)
	for id in Trees.SHAPE: ok(Trees.SHAPE[id].k.keys().any(func(q): return q in ["art", "string", "leap", "dive", "soar", "low", "high", "rush", "ally", "ward", "edge", "great", "can_form"]), "a point buys something you can do: " + id)
	ok(Trees.sum([], 1).dmg == 0 and Trees.sum([], Trees.TOP).dmg > 0 and Trees.sum([], Trees.TOP).skill > 0 and Trees.sum([], Trees.TOP).crit > 0, "the rest comes with levels, free"); ok(Trees.points(9, ["root", "form"]) == 6 + Trees.extra, "a great art costs two")
	for h in Kit.ORDER: for n in [1, 2]: # the form, with each of the other two in their hands
		var X_: String = Arms.sheet(h, n) + "_x"; ok(info.has(X_), "has a form with it: " + X_); if info.has(X_): ok((Arms.string(h, n).slice(0, 4) + Kit.HEROES[h].air.slice(0, 2) + Kit.FORM[h].combo.slice(-2) + Kit.FORM[h].air.slice(-2) + [Kit.FORM[h].skill, Kit.HEROES[h].rush_hit, Kit.DIVE] + Kit.ARTS[h].values().filter(func(q): return q.has("move"))).all(func(q): return info[X_].moves.has(q.move)) and ["idle", "run", "sprint", "air", "hurt", "fall", "roar"].all(func(m): return info[X_].moves.has(m)), "and every blow of it: " + X_)
	for h in Kit.ORDER: # each hero can be challenged, waits on level ground by a fire, and has a form to take
		var Q: Dictionary = Kit.RIVALS[h]; ok(World.CAMPS.any(func(c): return absf(c - Q.at) == 100), "waits by a fire: " + h); ok(info.has(h + "_x") and ["idle", "run", "air", "hurt", "roar"].all(func(q): return info[h + "_x"].moves.has(q)), "has a form: " + h)
		for m in ["punch1", "punch2", "comet", "blast", "upper", "whip1", "whip2", "lance", "raise", "crash", "lash", "cast1", "plant", "sweep", "slam", "oak", "undertow", "meteor", "burst"]: if info[h].moves.has(m) or info[h + "_x"].moves.has(m): ok(info[h + "_x"].moves.has(m), "%s, let loose, can %s" % [h, m])
		var own: Dictionary = Kit.HEROES[h]; ok(Q.hp > own.hp * 4 and Q.has("boss"), "is a real opponent: " + h)
	ok(Rival.fair("water", "grass") < 1 and Rival.fair("grass", "water") == 1.0 and Rival.fair("fire", "water") < 1, "a rival with the better element holds back")
	for h in Kit.ORDER: ok(Kit.ARTS[h].has("great") and info[h].moves.has(Kit.ARTS[h].great.move) and Trees.WORDS[Kit.HEROES[h].elem].has("great"), "has a great art: " + h)
	ok(Image.load_from_file("res://assets/sprites/greats.png").get_size() == Vector2i(1056, Fx.GREATS.size() * 176), "the great arts are all drawn")
	for e in Elements.ALL: ok(fr_().learned.has(e), "a new game has a tree for " + e)
	ok(Fx.small.get_string_size("M", HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x == roundf(Fx.small.get_string_size("M", HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x) and Fx.tall.get_string_size("M", HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x == roundf(Fx.tall.get_string_size("M", HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x), "letters sit on the pixels")
	for k in Tells.ALL: ok(Fx.small.get_string_size("Next time: " + Tells.ALL[k].do, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x < 310 and Fx.small.get_string_size(Tells.ALL[k].say + ":  " + Tells.ALL[k].do, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x < 330, "fits on the screen: " + k)
	for e in Elements.COLORS:
		var sh: Texture2D = load("res://assets/sprites/strokes_%s.png" % e); ok(sh != null and sh.get_size() == Vector2(240 * 6, 176 * Fx.STROKES.size()), "strokes are painted for " + e)
		var im := sh.get_image(); if im.is_compressed(): im.decompress()
		for r in Fx.STROKES.size():
			var full := im.get_region(Rect2i(240, r * 176, 240, 176)).get_used_rect(); var first := im.get_region(Rect2i(0, r * 176, 240, 176)).get_used_rect(); ok(first.get_area() > full.get_area() * 0.85, "a blow is there whole at once: %s %s" % [e, Fx.STROKES[r]])
	for k in Fx.AS_STROKE.values(): ok(k in Fx.STROKES, "a stroke that exists: " + k)
	for e in Elements.COLORS: var ch: Texture2D = load("res://assets/sprites/change_%s.png" % e); ok(ch != null and ch.get_size() == Vector2(4080, 200), "a change is painted for " + e)
	# the loop
	ok(is_equal_approx(Spoils.boost(10), 0.1) and Spoils.boost(500) == Spoils.MOST and Spoils.boost(0) == 0, "what you carry makes you stronger, up to a point")
	ok(Spoils.times(0) == 1.0 and Spoils.times(99) == 3.0 and Spoils.worth("imp", 0.0) == 1 and Spoils.worth("brute", 2.0) == 12 and Spoils.worth("imp", 1.0, true) == 6, "there is more of it the longer you stay out")
	for f_ in Spoils.DROPS: ok(Kit.FOES.has(f_), "a foe that exists: " + f_)
	for e in Elements.BASE + ["wind"]:
		var mine := Spoils.TEMPERS.keys().filter(func(t): return Spoils.TEMPERS[t].elem == e); ok(mine.size() == 5 and Spoils.KINDS.has(e), "five tempers and a treasure for " + e)
		var o1 := Spoils.offers(e, [], 4); ok(o1.size() == 3 and o1 == Spoils.offers(e, [], 4) and o1.all(func(t): return Spoils.TEMPERS[t].elem == e), "three to choose from, and they stay put: " + e)
		ok(Spoils.offers(e, mine.slice(0, 4), 9).size() == 1 and Spoils.offers(e, mine, 9).is_empty() and Spoils.price(e, mine.slice(0, 2)) == 80 and Spoils.price(e, []) == 20, "each costs more than the last, until there are none: " + e)
	ok(Spoils.has("patch", "fire", ["heel"]) and not Spoils.has("patch", "water", ["heel"]), "a temper works only for its own element")
	var w_ := World.new(); w_.build() if w_.has_method("build") else null
	ok(Spoils.HEARTS == Puzzle.HALLS.size(), "a crystal in every shrine, for each element")
	for lv_ in range(1, 20): # hordes: a great many, more each wave and each time, and never more at once than there are
		var W_ := Horde.plan(lv_); ok(W_.size() == Horde.WAVES and W_[0].n >= 9 and W_[2].n > W_[0].n and W_.all(func(w): return w.live <= w.n and w.live <= 24) and Horde.size(lv_, 1) > Horde.size(lv_) and Horde.size(lv_) >= Horde.size(maxi(1, lv_ - 1)), "the waves grow (level %d)" % lv_)
	for i in 40: ok(Kit.FOES.has(Horde.who(1 + i % 14, i / 40.0)), "somebody who exists comes")
	ok(Horde.who(1, 0.999) not in ["shell", "drifter", "toad"], "and nobody too strange at the start")
	for id in Kit.ORDER: # three weapons each, every one with moves that have been drawn, and none of them a fist in disguise
		ok(Arms.ALL[id].size() == 3 and not Arms.can(1, 0) and Arms.can(1, 1) and Arms.can(2, 3) and not Arms.can(2, 2), "crystals bring weapons: " + id)
		for n_ in 3:
			var sh := Arms.sheet(id, n_); ok(info.has(sh), "drawn: " + sh); var C_ := Arms.string(id, n_) + Arms.air(id, n_); ok(Arms.string(id, n_).size() == 6 and C_.all(func(b): return info[sh].moves.has(b.move)), "every blow of it: " + sh)
			ok(["idle", "run", "sprint", "air", "roll", "dash", "hurt", "fall", "victory", "transform", "dive", "turn", Kit.HEROES[id].skill.move].all(func(q): return info[sh].moves.has(q)) and Kit.ARTS[id].values().all(func(q): return info[sh].moves.has(q.move)), "and everything else they do: " + sh)
			var pace_: float = Arms.string(id, n_).reduce(func(a, b): return a + b.dmg * b.get("multi", 1), 0.0) / Arms.string(id, n_).reduce(func(a, b): return a + b.len, 0.0); ok(pace_ > 32 and pace_ < 62, "none far better than another: %s %.0f a second" % [sh, pace_])
	for sheet_ in info: # every frame is cut exactly to what is painted in it: if one is not, sheet and index are from different builds
		var im: Image = load("res://assets/sprites/%s.png" % sheet_).get_image(); var off := 0
		for f in info[sheet_].lit: if f[2] > 2 and f[3] > 2: var r_ := Rect2i(f[0], f[1], f[2], f[3]); if not Rect2i(Vector2i.ZERO, im.get_size()).encloses(r_) or absi(im.get_region(r_).get_used_rect().size.y - r_.size.y) > 1: off += 1
		ok(off == 0, "sheet and index agree: %s (%d)" % [sheet_, off])
	for id_ in Arms.ALL: for A_ in Arms.ALL[id_]: ok(Fx.cut(12).get_multiline_string_size(A_.say, HORIZONTAL_ALIGNMENT_CENTER, 168, Fx.fit(12)).y <= Fx.cut(12).get_height(Fx.fit(12)) * 2.5, "fits its card: " + A_.name)
	var held_ := Save.FRESH.duplicate(true); held_.arms = {"maren": 2}; ok(Arms.held("maren", held_) == 0 and not Arms.due("maren", 2, held_), "you cannot hold what you have not earned"); held_.finds.water = [0, 1, 4]; ok(Arms.held("maren", held_) == 0 and Arms.due("maren", 2, held_), "crystals only give you the right to try"); held_.earned = ["maren2"]; ok(not Arms.due("maren", 2, held_) and Arms.held("maren", held_) == 2 and Arms.held("ashka", held_) == 0, "and you can once you have")
	for id_ in 1: for b_ in Kit.HEROES.maren.combo + Kit.HEROES.maren.air: # her stream goes where the blow goes, and no further
		if b_.like not in ["whip", "spear", "twirl"]: continue
		var far_ := 0.0; for i in 21: far_ = maxf(far_, Stream.lead(b_.like, b_.move, i / 20.0, b_.reach).x)
		ok(far_ > b_.reach * 0.7 and far_ < b_.reach * 1.25, "the stream reaches as far as the blow: %s %.0f of %.0f" % [b_.move, far_, b_.reach])
	ok(Stream.lead("crash", "crash", 0.5, 100) == Vector2.INF, "and is led by nothing else")
	ok(Ride.size(160) > Ride.size(60) * 1.5 and Ride.rise(200, Ride.size(160)) > 0 and Ride.rise(200, Ride.size(40)) == 0, "a taller wave has a wider foot")
	ok(Strip.gap(300, 290) == 10 and Strip.gap(280, 290) == -10 and Strip.gap(500, 290) == INF, "what stands on the ground reaches down to it, or tears")
	var G_ := Kit.BLOCK; ok(G_.perfect > 0.15 and G_.perfect < 0.35 and G_.chip < 0.25 and G_.back[1] > G_.back[0] * 2 and G_.cost * 3 < 1.0, "a block holds for a few blows, and one in time is worth far more")
	for e_ in Elements.BASE + ["wind"]:
		ok(info.has("reaver_" + e_) and ["idle", "run", "swipeR", "smash", "spit", "hurt", "stunned", "fall"].all(func(q): return info["reaver_" + e_].moves.has(q)), "the reaver is drawn: " + e_)
	for id in Kit.ORDER: for sh_ in [id, id + "_x", id + "_2", id + "_3"]: ok(info[sh_].moves.has("guard"), "can hold their ground: " + sh_)
	ok(Hero.WALLS.size() == Elements.ALL.size() * 2 and Kit.HEROES.values().all(func(h_): return h_.elem in Hero.WALLS and Elements.EVOLVED[h_.elem] in Hero.WALLS), "a wall of their own for every element")
	ok(Horde.REAVERS[0].is_empty() and Horde.REAVERS[2].size() >= Horde.REAVERS[1].size() and Kit.FOES.reaver.hp > Kit.FOES.imp.hp * 4, "the hard ones come later, and are hard")
	ok(Elements.feeds("burning", "wind") and Elements.feeds("burning", "gale") and Elements.feeds("swept", "fire") and Elements.feeds("swept", "azure") and not Elements.feeds("wet", "fire") and not Elements.feeds("burning", "fire"), "fire and wind feed each other, both ways")
	ok(Elements.reaction("burning", "wind") == "firestorm" and Elements.reaction("swept", "fire") == "flashover", "a tornado one way, a chain of explosions the other")
	ok(Spoils.life("fire", {"fire": [0, 3]}) == 20.0 and Spoils.whole({"fire": [1.0]}) == {"fire": [1], "water": [], "grass": [], "wind": [], "volt": [], "dark": []}, "what they give adds up, and old saves have none")
	for turn in 60:
		var lv_: int = 1 + turn % 14; var H_ := Spoils.hunts(w_, ["gloam", "hollow", "cinder", "spire", "sky"], lv_, "fire", turn)
		ok(H_.size() == 3 and H_.map(func(q): return q.kind) == ["marked", "nest", "seek"] and H_.all(func(q): return w_.region(q.at).lv <= lv_ and q.pay > 0 and q.n > 0 and Spoils.spot(w_, q.at)), "three hunts, none that would kill you to reach (turn %d)" % turn)
	for h in Kit.ORDER: # what they become is no larger than they are
		var tall_ := func(w: String) -> int: var q: Array = info[w].lit[int(info[w].moves.idle[0])]; return -int(q[5])
		ok(tall_.call(h + "_x") < tall_.call(h) * 1.75, "%s stays their own size: %d, %d" % [h, tall_.call(h), tall_.call(h + "_x")])
	var fr := Save.FRESH; ok(fr.allies.is_empty() and not fr.stone, "you begin with one hero")
	for d in Puzzle.HALLS: # every shrine has a hall, every hall an answer, and nothing is solved before you touch it
		ok(World.ALTARS.any(func(q): return q[0] == d.at and q[1] == d.elem) and Puzzle.BOONS.has(d.boon), "stands behind a shrine: " + d.name)
		var p := Puzzle.new().setup(d); var way := p.solve(); ok(way.size() > 2 and not p.solved, "has an answer worth finding: " + d.name)
		for w in way:
			if w is int: p.hit(w)
			elif w[0] == "hit": p.hit(w[1])
		if d.kind == "climb": ok(way[-1] == ["go", 100 + d.goal], "leads to the flower: " + d.name)
		else: ok(p.solved, "and the answer is right: " + d.name)
	ok(Puzzle.HALLS.size() == World.ALTARS.size() and Puzzle.HALLS.map(func(d): return d.boon).all(func(b): return Puzzle.HALLS.filter(func(d): return d.boon == b).size() == 1), "each shrine teaches something of its own")
	var fires := Puzzle.new().setup(Puzzle.HALLS[2]); ok(fires.hit(fires.data.seq[0]) == "right" and fires.hit(fires.data.seq[0]) == "wrong" and fires.step == 0, "a wrong fire starts the round again")
	var leaf := Puzzle.new().setup(Puzzle.HALLS[1]); leaf.hit(0); leaf.tick(3.0); ok(leaf.state[0] > 0, "a leaf holds a while"); leaf.tick(9.0); ok(leaf.state[0] == 0, "and withers")
	ok(Puzzle.ends(1, 1) == [2, 3] and Puzzle.ends(0, 1) == [1, 3], "pipes turn by quarters")
	for k in Kit.BEASTS: # the great ones: painted, placed on level ground, and worth beating
		var B: Dictionary = Kit.BEASTS[k]; ok(info.has(k) and World.LAIRS.has(k) and Elements.COLORS.has(B.elem), "is somewhere: " + k)
		for m in ["idle", "run", "a", "b", "c", "stunned", "fall"]: ok(info[k].moves.has(m), k + " can " + m)
		for q in B.k: ok(q == "hp" or Trees.NONE.has(q), "gives something real: " + k)
		var one := {"hp": 0}; ok(Trees.points(5, ["root"]) == 4 + Trees.extra, "points count the beasts")
	ok(Elements.matchup("fire", "wind") == 1.0 and Elements.matchup("wind", "fire") == 1.0, "the sky's own element has no strong side")
	for e in Hud.SHOTS: ok(Elements.COLORS.has(e), "is thrown in its own colours: " + e)
	for f in Kit.FOES: for e in Elements.ALL: if f != "warden" or e in Elements.BASE: ok(info.has(f + "_" + e), "painted in every element: " + f)
	for l in World.REGIONS:
		for p in ["sky", "far", "mid", "near", "slab", "fore", "mist"]: ok(ResourceLoader.exists("res://assets/scenery/%s_%s.png" % [l.land, p]), l.land + " has " + p)
		ok(l.lv <= l.foes[0] and l.foes[0] <= l.foes[1], "asks for no more than its foes: " + l.name); ok(ResourceLoader.exists("res://assets/type/logo_%s.png" % l.land), "has a sign of its own: " + l.name); for ch in l.name: ok(ch == " " or Hud.RUNES.order.contains(ch), "can be written: " + l.name)
	# shrines: any other element sets one off, its own only doubles; and flyers fly
	for a in World.ALTARS:
		for e in Elements.ALL + Elements.EVOLVED.values():
			var r := Elements.shrine(a[1], e); ok(r == "" or Elements.REACTION.has(r), "shrine of %s and %s" % [a[1], e])
		for e in Elements.ALL + Elements.EVOLVED.values(): ok((Elements.shrine(a[1], e) == "") == (a[1] == Elements.FAMILY[e] or Elements.answers(Elements.FAMILY[e], a[1]) == ""), "shrine of %s answers %s" % [a[1], e])
	ok(Kit.FOES.values().filter(func(f): return f.has("fly")).size() >= 2, "some foes fly")
	var g := Foe.new(); g.cfg = Kit.FOES.shell; g.state = "move"; g.position = Vector2(0, 300); g.spr.face = 1
	ok(g.blocks(Vector2(40, 280)) and not g.blocks(Vector2(-40, 280)) and not g.blocks(Vector2(40, 200)), "a shell blocks its front, not its back or its top"); g.held = 1; ok(not g.blocks(Vector2(40, 280)), "nor while it is stunned"); g.spr.free(); g.free()
	# the skill trees
	for e in Elements.ALL: for id in Trees.SHAPE: ok(Trees.WORDS[e].has(id), "%s names %s" % [e, id])
	var L := []; var lv := 1; var steps := 0
	while L.size() < Trees.SHAPE.size() and steps < 99:
		steps += 1; var any := false
		for id in Trees.SHAPE: if Trees.can(id, L, lv): L.append(id); any = true
		if not any: lv += 1
	ok(L.size() == Trees.SHAPE.size() and lv <= Trees.TOP, "a whole tree can be learned, by level %d" % lv)
	ok(not Trees.can("form", [], 20) and not Trees.can("root", ["root"], 20) and not Trees.can("str4", ["root"], 1), "order, no repeats, points must be earned")
	var bare := Trees.sum([]); ok(["art", "string", "leap", "dive", "soar", "low", "high", "rush", "ally", "ward", "edge", "great", "can_form"].all(func(q): return bare[q] == 0), "a new hero has only the plain things")
	ok(Trees.sum(L).string == 3 and Trees.sum(L).leap == 1 and Trees.sum(L).soar > 0 and Trees.sum(L).dive > 0 and Trees.sum(L).art > 0, "and can earn all the rest")
	ok(Tally.kind_of(1.5, true) == "crit" and Tally.kind_of(1.5, false) == "strong" and Tally.kind_of(0.6, false) == "weak" and Tally.kind_of(1.0, false) == "hit", "each kind of blow has its own figure")
	var seen_c := {}; for q in Tally.KINDS.values(): seen_c[q.c.to_html()] = 1
	ok(seen_c.size() == Tally.KINDS.size(), "no two kinds of figure share a color"); ok(Kit.CRIT.chance > 0 and Kit.CRIT.chance + Trees.sum(L, Trees.TOP).crit < 0.3 and Kit.CRIT.times > 1.4, "critical hits are rare and worth it")
	for q in ["wings", "claws", "nova", "koi", "kraken", "frond", "briars"]: ok(q in Fx.SWEEPS, "a blow of its own: " + q)
	for h in Kit.ORDER: ok(Kit.HEROES[h].combo.slice(0, 3).all(func(c): return not c.has("call") and not c.has("lift")), h + " begins with the plain part of the string")
	ok(Trees.sum(L).can_form > 0 and Trees.sum([]).can_form == 0, "the form has to be learned"); for a in ["low", "high", "ally", "rush", "ward", "edge", "great"]: ok(Trees.sum(L)[a] > 0 and Trees.sum([])[a] == 0, "an art has to be learned: " + a)
	for id in Trees.SHAPE: ok(id in Hud.ICONS, "has a picture: " + id)
	for q in Call.ROWS: ok(Call.LIFE.has(q) or q == "blow", "a called thing leaves again: " + q)
	for n in range(1, Trees.TOP): ok(Trees.need(n + 1) > Trees.need(n), "levels cost more each time")
	# the world: joined up, walkable, and gentle round the fires
	for k in Weather.KINDS: ok(Weather.KINDS[k].loves.keys().all(func(q): return Weather.KINDS[k].say.has(q)) and Weather.LAND.values().any(func(L): return k in L), "says what it does, and comes over somewhere: " + k)
	ok(Weather.lift("rain", "volt") > Weather.lift("rain", "water"), "nobody likes rain more than lightning")
	var A := Arc.make(Vector2.ZERO, Vector2(200, 0), 4); ok(A.main.size() > 16 and A.main[0] == Vector2.ZERO and A.main[-1] == Vector2(200, 0) and A.twigs.size() >= 3 and Arc.make(Vector2.ZERO, Vector2(200, 0), 4).main == A.main, "a bolt breaks many times, branches, and is the same for the same seed")
	for k in Beast.COMBO: ok(Kit.BEASTS[k].secs.has("d") and info[k].moves.has("d") and Beast.COMBO[k].all(func(q): return q.size() > 1 and q.all(func(m): return m in ["a", "b", "c"])), "knows what comes after what: " + k)
	ok("form" not in Gifts.arts(["root", "great"], RandomNumberGenerator.new(), 30, 99), "the form is won, never dealt"); ok(Game.PACE.size() == 3 and Game.PACE[1] < 1.0 and int(Save.OPTIONS.pace) == 1, "steady to begin with, and you can change it")
	ok(Arms.open_("juno", 0, {}) and not Arms.open_("juno", 1, {}) and Arms.open_("juno", 1, {"arms": {"juno": [1.0]}}), "a weapon won once can be set out with")
	var w := World.new(); w.build(); ok(World.REGIONS[0].from == World.X0 and World.REGIONS[-1].to == World.END, "regions cover the world")
	for i in World.REGIONS.size() - 1: ok(World.REGIONS[i].to == World.REGIONS[i + 1].from, "regions meet")
	ok(w.region(0).lv == 1 and w.foe_level(100) == 1 and w.foe_level(1900) > 2 and w.foe_level(-1400) > 2, "home is safe, and further is harder both ways")
	ok(w.decor.size() > 30, "landmarks along the way: %d" % w.decor.size()); for l in World.LANDS.size(): for n in 5: ok(w.decor.any(func(d): return d.land == l and d.n == n), "landmark %d of land %d is somewhere" % [n, l])
	for d in w.decor: ok(World.CAMPS.all(func(c): return absf(c - d.x) > 100) and range(-World.WIDTH[d.land][d.n] + 4, World.WIDTH[d.land][d.n] - 3, 4).all(func(k): return w.ground(d.x + k) == w.ground(d.x)), "a landmark stands level and clear at %d" % d.x)
	for e in Elements.COLORS: for c in Elements.COLORS[e]: ok(not (c.h > 0.2 and c.h < 0.42 and c.s > 0.5 and c.v > 0.7), "no bright green in " + e)
	var worst := 0; for x in range(World.X0 + 16, World.X1 - 32, 16): worst = maxi(worst, absi(w.ground(x + 16) - w.ground(x)))
	ok(worst <= 48, "no step a jump cannot clear: %d" % worst)
	for k in World.LAIRS: var lx: float = World.LAIRS[k][0]; ok(range(-300, 301, 16).all(func(q): return w.ground(lx + q) == w.ground(lx)), "room to fight at the lair of " + k)
	for x in range(World.SKY0 + 16, World.SKY1 - 32, 16): worst = maxi(worst, absi(w.ground(x + 16) - w.ground(x)))
	ok(worst <= 48, "nor in the sky"); ok(w.bounds(0).y <= World.X1 and w.bounds(World.PERCH).x >= World.SKY0, "the two worlds do not touch")
	for x in World.WINDS + [World.GATE, World.PERCH]: ok(w.ground(x) > 200, "the wind blows from the ground at %d" % x)
	for x in [World.X0, 0, World.X1 - 20, World.SKY0, World.SKY1]: ok(Rect2(0, 0, 600, 300).has_point(Hud.on_map(x, 300)), "is on the map: %d" % x)
	for a in World.ALTARS: ok(absi(w.ground(a[0] - 60) - w.ground(a[0] + 60)) == 0, "level ground at the shrine at %d" % a[0]); ok(World.CAMPS.all(func(c): return absf(c - a[0]) > 300), "no shrine crowds a fire")
	for c in World.CAMPS: ok(absi(w.ground(c - 40) - w.ground(c + 40)) == 0, "level ground at the fire at %d" % c)
	ok(Array(w.heights) == World.PIECES.heights.map(func(q): return int(q)), "the painted ground is the ground you walk on (if not: tools/heights.gd, then build_ground.py)")
	w.free()
	ok(Lens.usable(true, 0) and not Lens.usable(false, 0) and not Lens.usable(true, 2.4), "lens effects switch off by choice or on a slow device")
	for n in ["camp", "flame"]: ok(ResourceLoader.exists("res://assets/scenery/%s.png" % n), "campfire has its " + n)

## Runs: rooms, doors, gifts, and turning an attack on whoever sent it.
func _trips() -> void:
	var info: Dictionary = PixelSprite.INFO
	for a in Elements.ALL:
		var L := Elements.ALL.filter(func(b): return Elements.answers(a, b) != ""); ok(L.size() >= 3 and a not in L, "answers at least three others, and never its own: " + a)
		for b in L: ok(Elements.answers(b, a) != "" and Elements.REACTION.has(Elements.answers(a, b)), "%s and %s answer each other" % [a, b])
		var G: Dictionary = Gifts.ALL[a]; ok(G.size() in [14, 15] and G.values().any(func(g): return g.get("cost", false)) and Gifts.ALL.size() == Elements.ALL.size(), "enough gifts, and one of them a bargain: " + a); var names := G.values().map(func(g): return g.name); ok(names.all(func(q): return names.count(q) == 1), "each with a name of its own: " + a)
		for id in G:
			ok(Screens.AT.has(G[id].does) and G[id].v.size() == Gifts.RANKS and (G[id].v[2] > G[id].v[1] and G[id].v[1] > G[id].v[0] or id == "overdraw" and G[id].v[2] < G[id].v[0]), "drawn, and better each time: " + id); if G[id].has("k"): ok(Trees.NONE.has(G[id].k), "adds to something: " + id)
			for r_ in [1, 2, 3]: ok("#" not in Gifts.say(a, id, r_) and Fx.cut(12).get_multiline_string_size(Gifts.say(a, id, r_), HORIZONTAL_ALIGNMENT_CENTER, 152, Fx.fit(12)).y < 66, "fits its card: %s %d" % [id, r_])
		for id in Trees.WORDS[a]: ok(Fx.cut(12).get_multiline_string_size(Trees.WORDS[a][id][1], HORIZONTAL_ALIGNMENT_CENTER, 152, Fx.fit(12)).y < 82, "fits its card: %s %s" % [a, id])
		var r := RandomNumberGenerator.new(); r.seed = 5; for i in 30: var o := Gifts.offer(a, {G.keys()[0]: 3, G.keys()[1]: 1}, r); ok(o.size() == 3 and G.keys()[0] not in o and o.all(func(q): return o.count(q) == 1), "three to choose from, none finished: " + a)
		ok(Gifts.raise(a, {G.keys()[0]: 3, G.keys()[1]: 1}, r) == [G.keys()[1]] and Gifts.offer(a, {}, r, 99, 0.0, ["leap"]).size() == G.size() - 1 and Gifts.offer(a, {}, r, 99, 0.0, ["soar"]).size() == G.size() - 2 and Gifts.offer(a, {}, r, 99).size() == G.size() - 3, "only what can be better is made better: " + a)
		ok(Gifts.arts(["root"], r, 0, 99).all(func(id): return Gifts.AFTER.get(id, Trees.SHAPE[id].from) == "root") and Gifts.arts(Trees.SHAPE.keys(), r, 30).is_empty(), "moves come in order: " + a)
		for i in 20: var o := Gifts.arts(["root", "great", "form"], r, 20); ok(o.size() <= 3 and o.all(func(id): return Gifts.other(id) == "" or Gifts.other(id) in o), "two ways are laid down together: %s" % [o])
		ok(not Gifts.arts(["root", "leap"], r, 20, 99).has("soar") and not Gifts.arts(["root", "soar"], r, 20, 99).has("leap"), "and taking one closes the other: " + a); ok(Zip.STEP.has(a) and Zip.STEP[a].len < 0.3, "a dash of its own: " + a); ok(Weather.of(a) != "" and Weather.lift(Weather.of(a), a) > 1 and Weather.lift("", a) == 1.0, "a sky of its own: " + a)
	ok(Gifts.much("fire", "echo", {"twice": 2}) == 60 and Gifts.has("fire", "patch", {"heel": 1}) and not Gifts.has("fire", "patch", {}), "a gift does what its rank says")
	var T := Trip.fresh("fire", 9, Save.META); var seen := {}
	for n_ in Trip.total() + 1:
		T.n = n_; var D := Trip.doors(n_, T, Trip.dice(T, 9)); ok(D == Trip.doors(n_, T, Trip.dice(T, 9)), "the same doors if you come back: %d" % n_)
		if n_ == Trip.total(): ok(D.is_empty(), "nothing after the last"); continue
		ok(D == ["boss"] if Trip.is_boss(n_) else D.size() >= 2 and "boss" not in D and D.all(func(k): return D.count(k) == 1), "doors into room %d: %s" % [n_, D]); if n_ % Trip.ROOMS == 3: ok("fire" in D, "a fire before whoever owns the land: %d" % n_)
		for k in D: ok(Trip.DOORS.has(k) and Screens.AT.has(k), "a door with a sign: " + k); seen[k] = 1
		for hard in [false, true] if n_ > 2 else [false]: ok(Trip.plan(n_, hard).all(func(w): return w.n >= 5 and w.live <= 20), "a room with somebody in it: %d" % n_)
		if n_: ok(Trip.level(n_) >= Trip.level(n_ - 1) and Trip.foes(n_) >= Trip.foes(n_ - 1), "nobody gets weaker: %d" % n_)
	ok(Trip.level(Trip.total() - 1) <= Trees.TOP and Trip.BOSS.keys() == Trip.LANDS, "and it ends where it should")
	var w := World.new(); w.build(); for land in Trip.LANDS: for i in 8: T.seed = i * 31; var at := Trip.place(w, land, Trip.dice(T)); ok(w.region(at - Trip.HALF).land == land and w.region(at + Trip.HALF).land == land and w.ground(at - Trip.HALF) > 200 and w.ground(at + Trip.HALF) > 200, "a room lies inside its land: %s %d" % [land, at])
	w.free()
	# no two weapons are used alike, and none of them leaves another's mark
	var firsts := {}; var marks := {}
	for h in Arms.ALL: for n in 3: var m_: String = Arms.string(h, n)[0].move; ok(not firsts.has(m_ if n else h + m_) and not (n and m_ == Arms.string(h, 0)[0].move), "%s %d begins as nobody else does (%s)" % [h, n, m_]); firsts[m_ if n else h + m_] = 1
	for h in Fx.MARKS: for q in Fx.MARKS[h]: ok(not marks.has(q) and ResourceLoader.exists("res://assets/sprites/strokes_%s.png" % q) and ResourceLoader.exists("res://assets/sprites/strokes_%sx.png" % q), "a mark of its own: " + q); marks[q] = 1
	for h in Arms.ALL: for n in [1, 2]: for b in Arms.air(h, n): ok(PixelSprite.INFO["%s_%d" % [h, n + 1]].moves.has(b.move) , "%s %d can do %s in the air" % [h, n, b.move])
	# the bow is never used to hit anybody in the air, and the spear can be held back and thrown from either place
	for b in Arms.air("juno", 1): ok(b.like in ["shot", "shot3", "volley"], "in the air the bow shoots: " + b.move)
	for q in ["aim", "hurl", "air_aim", "air_hurl"]: ok(PixelSprite.INFO["juno_3"].moves.has(q) and PixelSprite.INFO["juno_3_x"].moves.has(q), "the spear: " + q)
	# hints wait for one another, and none is lost or said twice
	var q_ := []; var H_: GDScript = load("res://scripts/hud.gd"); for w_ in ["a", "b", "a", "c"]: H_.queue(q_, w_)
	ok(q_.size() == 3, "a hint already waiting is not asked for again"); var heard := []
	for i in 140: 
		if q_.size() and (heard.is_empty() or heard[-1] != q_[0].s): heard.append(q_[0].s)
		H_.tell(q_, 0.1)
	ok(heard == ["a", "b", "c"] and q_.is_empty(), "each is said in its turn, and then it is quiet")
	# each element has a hand of its own, and nothing else is written in any of them
	var hands := {}
	for e in Elements.ALL: var f_: FontFile = Fx.face(e, 16); hands[f_.resource_path] = 1; ok(f_.has_char("K".unicode_at(0)) and not f_.has_char("7".unicode_at(0)), "a hand for names only: " + e)
	ok(hands.size() == Elements.ALL.size() and Fx.small.resource_path.ends_with("Letters16.ttf"), "no two elements share one")
	for h in Kit.HEROES: ok(Kit.HEROES[h].say not in ["GRASS", "WIND"], "earth and air, by name")
	# who is dangerous stands as tall as a hero, and nothing but a guardian stands taller
	for k in Kit.FOES: var h_: float = Kit.FOES[k].h; ok(h_ >= 38 and (h_ >= 80 and h_ <= 92 if Kit.FOES[k].has("heavy") and not Kit.FOES[k].has("boss") else true), "a fair size: " + k)
	for k in Kit.FOES: for q in ([PixelSprite.INFO.get(k + "_fire")] if PixelSprite.INFO.has(k + "_fire") else []): var tall := 0.0; for i in int(q.moves.idle[1]): tall = maxf(tall, -float(q.lit[int(q.moves.idle[0]) + i][5])); ok(tall > Kit.FOES[k].h * 0.7 or Kit.FOES[k].has("fly"), "%s is painted the size it is struck at (%d, %d)" % [k, tall, Kit.FOES[k].h])
	# a plain blow is quiet, the end of a string less so, and what has been earned is loud
	var who_ := Hero.new(); who_.act = {"move": "bat1"}; var low_ := who_.volume(); who_.act = {"heavy": true}; var mid_ := who_.volume(); who_.act = {"skill": true}; ok(low_ < 0.5 and low_ < mid_ and mid_ < who_.volume() and who_.volume() == 1.0, "effects are earned"); who_.free()
	ok(PixelSprite.have("juno_9") == "juno" and PixelSprite.have("juno") == "juno", "a sheet that is not here yet is stood in for")
	var kept := Save.whole(JSON.parse_string(JSON.stringify({"hero": "juno", "level": 4, "trip": Trip.fresh("volt", 3, Save.META)}))); ok(kept.trip.n is int and kept.trip.rolls is int and kept.hero == "juno" and Save.whole({}).is_empty(), "a run comes back as it was")
	var M := Save.META.duplicate(true); M.hearth = {"volt": {"luck": 2, "last": 1}}; var q := Trip.fresh("volt", 3, M); ok(q.rolls == 3 and q.lives == 1 and Trip.fresh("fire", 3, M).rolls == 1, "the Hearth is for the element that paid for it")
	for id in Gifts.HEARTH: ok(Gifts.price(id, 0) > 0 and Gifts.price(id, 99) == -1, "has a price, and an end: " + id)
	for e in Elements.FOES: for k in ["imp", "spitter", "brute", "moth", "drifter", "toad", "shell", "reaver"]: ok(PixelSprite.INFO.has(k + "_" + e), "is drawn: %s_%s" % [k, e])

## An `else` after a one-line `if` with another `if` in it belongs to the second one. It has cost us a fish. Never again.
func _hanging() -> void:
	var strings := RegEx.create_from_string("\"(\\\\.|[^\"\\\\])*\""); var other := RegEx.create_from_string("^(\\t*)(elif|else)\\b"); var first := RegEx.create_from_string("^\\t*(if|elif) .*[:;] if ")
	for f in DirAccess.get_files_at("res://scripts"):
		if not f.ends_with(".gd"): continue
		var L := FileAccess.get_file_as_string("res://scripts/" + f).split("\n")
		for i in range(1, L.size()):
			var m := other.search(L[i]); if m == null: continue
			var j := i - 1; while j > 0 and (L[j].strip_edges() == "" or L[j].strip_edges().begins_with("#")): j -= 1
			var p := strings.sub(L[j], "''", true); var ind := m.get_string(1); ok(not (p.begins_with(ind) and not p.begins_with(ind + "\t") and first.search(p) != null), "%s:%d an else that belongs to somebody else" % [f, j + 1])

## The test build is a thing apart: its own save, its own export, and nothing of it in the game itself.
func _apart() -> void:
	ok(not Dev.here({}) and Dev.here({"dev": "1"}) and not Lumen.on and not Lumen.lit(), "the game itself has no panel and no new light")
	ok(Save.PATH == "user://wielders.json" and Dev.SAVE != Save.PATH, "the test build keeps its own save")
	ok(not Dev.FRESH.values().any(func(v): return v is bool and v), "every cheat is off to begin with")
	var s := PixelSprite.new(); s.setup("ashka"); ok(s.body.material.shader == PixelSprite.shader_ and s.body.light_mask == 1, "people are drawn as they always were"); s.free()
	Lumen.on = true; s = PixelSprite.new(); s.setup("ashka"); ok(s.body.material.shader == Lumen.body() and s.body.light_mask & Lumen.ACTOR, "and with a shape when there is light to fall on it"); s.free(); Lumen.on = false
	for l in World.LANDS: ok(Lumen.SKY.has(l), "has a light of its own: " + l)
	ok(Lumen.body().code.contains("NORMAL") and Lumen.body().code.count("{") == Lumen.body().code.count("}") and Lumen.body().get_shader_uniform_list().size() >= 5 and Lumen.land().shader.get_shader_uniform_list().size() == 1, "the light can be drawn")
	var c := ConfigFile.new(); c.load("res://export_presets.cfg"); var P := {}; for i in 3: P[c.get_value("preset.%d" % i, "name")] = "preset.%d" % i
	ok(P.has("Web Test") and c.get_value(P["Web Test"], "custom_features", "") == "dev" and "dev" not in str(c.get_value(P["Web"], "custom_features", "")) and "dev" not in str(c.get_value(P["Windows"], "custom_features", "")) and c.get_value(P["Web Test"], "export_path") != c.get_value(P["Web"], "export_path"), "only the test export has it")
	for w in Kit.ORDER: for i in 3: ok(Arms.ALL[w][i].has("name"), "the panel can name it: %s %d" % [w, i])
	for e in Elements.ALL: for id in Trees.SHAPE: ok(Trees.WORDS[e].has(id), "the panel can name it: %s %s" % [e, id])
