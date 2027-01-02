extends SceneTree
## Presses every button of the test build's panel in the middle of a run, a moment apart, and says what came of it. Errors print as they happen.
##   tools/dev/godot.sh h --fixed-fps 60 -s res://tools/dev/press.gd -- hero=juno trip room=6 seed=4 dev
var game: Game
var n := 0
func _initialize() -> void: _go()
func _wait(k: int) -> void: for i in k: await process_frame
func _go() -> void:
	game = (load("res://main.tscn") as PackedScene).instantiate(); root.add_child(game); while game.mode != "play": await process_frame
	await _wait(60); var D: Dev = game.dev
	for p in Dev.PAGES:
		D.page = p; D.open_ = true; D._show(); var all := D.body.find_children("*", "Button", true, false).map(func(b): return b.text)
		for i in all.size():
			if all[i] in ["Lose", "Title screen"]: continue
			if game.mode != "play" or game.trip == null and p != "World": D.room(6, "gift"); while game.mode != "play": await process_frame
			D.page = p; D.open_ = true; D._show(); await _wait(2); var L := D.body.find_children("*", "Button", true, false); var at := L.find_custom(func(b): return b.text == all[i]); if at < 0: continue
			print("> ", p, ": ", all[i]); L[at].pressed.emit(); n += 1; D.open_ = false; await _wait(24)
			var t := 0; while game.mode not in ["play", "draft"] and t < 600: t += 1; await process_frame
			if game.mode == "draft": game.trip.choose(0)
			if game.mode != "play": print("STUCK in ", game.mode, " after ", all[i])
	D.C = Dev.FRESH.duplicate(); D.C.life = true; game.hero.hurt(99999, game.hero.position.x + 9, "fire"); print("unlimited health holds: ", game.hero.team[0].hp == game.hero.team[0].max and game.mode == "play")
	D.C.life = false; D.C.ghost = false; game.god = false; game.hero.safe = 0; game.hero.hurt(99999, game.hero.position.x + 9, "fire"); await _wait(200); print("and without it: ", game.mode); D._fall_(); D.room(3, "gift"); while game.mode != "play": await process_frame
	await _wait(30); print("back in room ", Save.run.trip.n, " with ", game.foes.size(), " foes"); print("PRESSED ", n); quit()
