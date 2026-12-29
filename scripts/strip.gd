class_name Strip
extends Node2D
## A picture that stands on the ground, whatever the ground does. It is drawn in narrow upright strips: the upper half as it was painted, the
## lower half drawn out or drawn in until it meets the earth under each strip. Where there is no ground to meet, it does not end in a straight
## line: it tears. Used like a Sprite2D (texture, region_rect, offset); `foot` is how far down the picture its foot line lies.
const WIDE := 3.0
const REACH := 64.0     ## further down than this and it is in the air
var game: Game
var texture: Texture2D
var offset := Vector2.ZERO
var foot := 88.0
var region_rect := Rect2():
	set(v): region_rect = v; queue_redraw()

## How far the foot of a strip has to go to reach the ground, or INF when there is none near.
static func gap(ground: float, feet: float) -> float: var d := ground - feet; return INF if d > REACH else maxf(d, -30.0)

func _draw() -> void:
	if texture == null or game == null: return
	var R := region_rect; var own: Node2D = get_parent(); var sx: float = own.scale.x * scale.x; var sy: float = maxf(0.01, own.scale.y * scale.y); var half := roundf(foot * 0.5); var x := 0.0
	while x < R.size.x:
		var w := minf(WIDE, R.size.x - x); var at: float = own.position.x + (position.x + offset.x + x + w / 2) * sx; var feet: float = own.position.y + (position.y + offset.y + foot) * sy; var g := gap(game.floor_at(at, feet - 28.0), feet)
		draw_texture_rect_region(texture, Rect2(offset + Vector2(x, 0), Vector2(w, half)), Rect2(R.position + Vector2(x, 0), Vector2(w, half)))
		if g != INF: draw_texture_rect_region(texture, Rect2(offset + Vector2(x, half), Vector2(w, maxf(3, R.size.y - half + g / sy))), Rect2(R.position + Vector2(x, half), Vector2(w, R.size.y - half)))
		else:
			var tear := 6.0 + 26.0 * Aura.h(floorf(x / WIDE) * 1.7 + floorf(game.clock * 9)); var h := maxf(2, R.size.y - half - tear); draw_texture_rect_region(texture, Rect2(offset + Vector2(x, half), Vector2(w, h)), Rect2(R.position + Vector2(x, half), Vector2(w, h)))
		x += w
