class_name JaugePieds
extends Control
## Sous le viseur, deux semelles qui rougissent : combien de temps la croûte de la braise porte encore Soren.
var _v := 0.0
var _a := 0.0
var _sur := false


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func montrer(v: float, sur: bool) -> void:
	_v = v
	_sur = sur


func _process(dt: float) -> void:
	_a = move_toward(_a, 1.0 if _v > 0.01 else 0.0, dt * 4.0)
	if _a > 0.0 or visible:
		visible = _a > 0.0
		queue_redraw()


func _draw() -> void:
	var e := size.y / 720.0
	var c := Vector2(size.x * 0.5, size.y * 0.79)
	var feu := Color("f0cf4c").lerp(Color("ff5a3c"), smoothstep(0.45, 0.9, _v))
	if _sur and _v > 0.72 and fmod(Time.get_ticks_msec() * 0.001, 0.24) > 0.12:
		feu = Color("fff0c0")
	for s: float in [-1.0, 1.0]:
		var o := c + Vector2(s * 15.0, 0) * e
		var l := PackedVector2Array()
		for p in [[-5, 17], [-6.5, 6], [-5, 0], [-7.5, -9], [-4.5, -17], [2, -19], [7, -13], [7, -4], [4.5, 1], [5.5, 9], [4, 17], [-5, 17]]:
			l.append(o + Vector2(p[0] * s, p[1]) * e)
		draw_colored_polygon(l.slice(0, l.size() - 1), Color(0.05, 0.03, 0.05, 0.42 * _a))
		# le remplissage monte du talon
		var h := lerpf(17.0, -19.0, _v)
		var bande := PackedVector2Array([o + Vector2(-12, h) * e, o + Vector2(12, h) * e, o + Vector2(12, 20) * e, o + Vector2(-12, 20) * e])
		for q in Geometry2D.intersect_polygons(l.slice(0, l.size() - 1), bande):
			if q.size() > 2:
				draw_colored_polygon(q, Color(feu, 0.85 * _a))
		draw_polyline(l, Color(feu, 0.8 * _a), 1.8 * e, true)
