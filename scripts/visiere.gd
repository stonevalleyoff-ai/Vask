class_name Visiere
extends Control
## Dessin de la visière de Soren : cadre, viseur, jauges.

var joueur: Joueur
const OR := Color("f4e26a")
const GEL := Color("8fe9ff")
const NOIR := Color("071318")


func _process(_dt: float) -> void:
	queue_redraw()


static func contour(s: Vector2) -> PackedVector2Array:
	# contour arrondi, creusé vers le nez en bas
	var pts := PackedVector2Array()
	for i in 97:
		var a := TAU * i / 96.0
		var c := cos(a)
		var d := sin(a)
		var p := Vector2(signf(c) * pow(absf(c), 0.32), signf(d) * pow(absf(d), 0.32))
		var q := Vector2(0.5 + p.x * 0.487, 0.5 + p.y * 0.482)
		q.y -= 0.022 * exp(-pow((q.x - 0.5) / 0.12, 2.0)) * maxf(0.0, p.y)
		pts.append(q * s)
	return pts


func _draw() -> void:
	if joueur == null:
		return
	var pts := contour(size)
	# cadre : quadrilatères entre le contour et le bord de l'écran
	var m := size / 2.0
	for i in 96:
		var a := pts[i]
		var b := pts[i + 1]
		var ea := m + (a - m) * 1.6
		var eb := m + (b - m) * 1.6
		draw_colored_polygon(PackedVector2Array([a, b, eb, ea]), NOIR)
	draw_polyline(pts, Color(OR, 0.55), 2.0, true)
	if joueur.scan:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.35, 0.42, 0.28))
		_scan()
	if joueur.paralysie > 0.0:
		_parasites(pts)
	# viseur
	var cible := joueur.cible(0.17 if DisplayServer.is_touchscreen_available() else 0.045)
	var col := Color("ff7a59") if cible else OR
	var e := 16.0 + joueur.vitesse_kmh() * 0.06
	var r := joueur.charge * PI / 2.0
	for k in [0.0, PI]:
		var t := Transform2D(r + k, m)
		draw_polyline(PackedVector2Array([t * Vector2(-e, -e + 8), t * Vector2(-e, -e), t * Vector2(-e + 8, -e)]), col, 2.0, true)
	draw_circle(m, 1.8, col)
	if joueur.charge > 0.0:
		draw_arc(m, 27.0, -PI / 2.0, -PI / 2.0 + TAU * joueur.charge, 40, OR, 3.0, true)
	var g := Vector2(size.x * 0.05, size.y * (0.12 if DisplayServer.is_touchscreen_available() else 0.93))
	_jauge(g, joueur.energie / joueur.energie_max, Color("ff7a59") if joueur.energie < 30.0 else OR, 1.0)
	_jauge(Vector2(size.x - g.x, g.y), joueur.elan, Color("ff7a59"), -1.0)
	for boss in get_tree().get_nodes_in_group("boss"):
		if boss.en_combat():
			_vie_boss(Vector2(m.x, size.y * 0.155), boss)
			break
	if joueur.a_frein:
		var f := 1.0 - joueur.recharge / joueur.recharge_frein
		var y := size.y * 0.94
		draw_rect(Rect2(m.x - 50, y, 100, 5), Color(NOIR, 0.7))
		draw_rect(Rect2(m.x - 50, y, 100 * f, 5), GEL)


## Crochets autour de la bête scannée, avec l'avancée de l'analyse.
func _scan() -> void:
	var g := joueur.get_parent() as Region
	if g == null or g.scan_cible == null or not is_instance_valid(g.scan_cible):
		return
	var c := joueur.camera
	var w: Vector3 = g.scan_cible.centre()
	if c.is_position_behind(w):
		return
	var p := c.unproject_position(w) * size / Vector2(get_viewport_rect().size)
	var r := clampf(900.0 / maxf(4.0, c.global_position.distance_to(w)), 34.0, 120.0)
	for k in 4:
		var t := Transform2D(k * PI / 2.0, p)
		draw_polyline(PackedVector2Array([t * Vector2(-r, -r + 16), t * Vector2(-r, -r), t * Vector2(-r + 16, -r)]), GEL, 2.5, true)
	draw_arc(p, r * 0.8, -PI / 2.0, -PI / 2.0 + TAU * g.scan_avance, 48, OR, 4.0, true)
	draw_string(ThemeDB.fallback_font, p + Vector2(r + 12, -r + 14), g.scan_nom, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, GEL)


## Décharge électrique : des éclairs courent sur le bord de la visière.
func _parasites(pts: PackedVector2Array) -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.56, 0.91, 1.0, 0.10 + randf() * 0.10))
	for k in 7:
		var i := randi() % 88
		var l := PackedVector2Array()
		for q in 9:
			var p := pts[i + q]
			l.append(p.lerp(size / 2.0, randf_range(0.0, 0.16)))
		draw_polyline(l, Color(0.84, 0.97, 1.0, 0.9), randf_range(1.5, 4.0), true)


## Vie de la machine, coupée en trois : une part par phase.
func _vie_boss(p: Vector2, boss: Node3D) -> void:
	var l := minf(520.0, size.x * 0.42)
	var c := GEL if boss.ralentie() else Color("ff7a59")
	for i in 3:
		var x := p.x - l / 2.0 + l / 3.0 * i
		var v := clampf(boss.vie / boss.vie_max * 3.0 - i, 0.0, 1.0)
		draw_rect(Rect2(x + 2, p.y, l / 3.0 - 4, 9), Color(NOIR, 0.7))
		draw_rect(Rect2(x + 2, p.y, (l / 3.0 - 4) * v, 9), c)


func _jauge(p: Vector2, v: float, c: Color, sens: float) -> void:
	var l := 210.0
	var q := PackedVector2Array([p, p + Vector2(sens * l, 5), p + Vector2(sens * l, 12), p + Vector2(0, 9)])
	draw_colored_polygon(q, Color(NOIR, 0.65))
	var k := clampf(v, 0.0, 1.0)
	if k > 0.01:
		draw_colored_polygon(PackedVector2Array([p, p + Vector2(sens * l * k, 5 * k), p + Vector2(sens * l * k, 9 + 3 * k), p + Vector2(0, 9)]), c)
