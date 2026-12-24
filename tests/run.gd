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
		ok(Elements.matchup(Elements.EVOLVED[e], beats[0]) == Elements.STRONG, "evolved keeps its family: " + e)
	ok(Elements.matchup("fire", "grass") > 1 and Elements.matchup("grass", "water") > 1 and Elements.matchup("water", "fire") > 1, "classic order")
	ok(Elements.matchup("fire", "") == 1.0, "no element: plain damage")
	# any two of the three elements react, in either order, to the same thing
	for a in Elements.BASE:
		for b in Elements.BASE:
			var r := Elements.reaction(Elements.MARK[a], b)
			if a == b: ok(r == "", "same element does nothing: " + a)
			else: ok(r != "" and r == Elements.reaction(Elements.MARK[b], a), "%s then %s = %s then %s" % [a, b, b, a])
	for k in Elements.REACTIONS: ok(Elements.REACTION.has(Elements.REACTIONS[k]), "has rules: " + k)
	for e in Elements.EVOLVED.values(): ok(Elements.COLORS.has(e), "has colours: " + e)
	_more()
	print("%d checks, %d failed" % [n, bad]); quit(1 if bad else 0)
func _more() -> void:
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/sprites.json"))
	for h in Kit.ORDER:
		var k: Dictionary = Kit.HEROES[h]; ok(info.has(h) and info.has(k.titan), "has a sheet and a giant: " + h)
		for m in ["idle", "run", "jump", "fallair", "dash", "hurt", "fall", "transform", "victory", k.skill.move]: ok(info[h].moves.has(m), h + " can " + m)
		for c in k.combo: ok(info[h].moves.has(c.move) and c.at > 0 and c.at < 1, h + " combo: " + c.move)
		for c in Kit.TITAN.combo + [Kit.TITAN.skill]: ok(info[k.titan].moves.has(c.move), k.titan + " can " + c.move)
		ok(k.lore.size() == 2, "has its lore: " + h)
	for f in Kit.FOES: for e in Elements.BASE: ok(info.has(f + "_" + e), "painted in every element: " + f)
	for l in Kit.LANDS:
		for p in ["sky", "far", "mid", "near", "ground", "slab", "fore"]: ok(ResourceLoader.exists("res://assets/scenery/%s_%s.png" % [l.id, p]), l.id + " has " + p)
		for fight in l.fights: for wave in fight: for s in wave: ok(Kit.FOES.has(s.split(":")[0]) and s.split(":")[1] in ["e", "o"], "real foe: " + s)
	var g := {"dmg": 0.0, "react": 0.0, "wide": 0.0, "surge": 0.0, "form": 0.0, "dash": 0.0, "skill": 0.0, "swap": 0.0, "leech": 0.0, "burn": 0.0, "hold": 0.0, "hp": 0.0}
	for u in Kit.UPGRADES: ok(g.has(u.k) and u.v > 0, "upgrade does something: " + u.id)
