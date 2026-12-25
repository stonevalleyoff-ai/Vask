class_name IntroHud
extends Control
## Visière de Soren aux commandes du Créancier : cadre, coque, matériel à sauver, commandes tactiles.

const OR := Color("f4e26a")
const GEL := Color("8fe9ff")
const ROUGE := Color("ff7a59")
const NOIR := Color("071318")
const CREME := Color("fdf8dc")

var intro: Intro
var ouverture := 0.0               # la visière s'allume : 0 éteinte, 1 en marche
var consigne := ""
var alerte := ""                   # grand mot au centre
var objets: Array = []             # [nom, état] : 0 à venir, 1 en cours, 2 sauvé, 3 perdu
var _stick := -1
var _origine := Vector2.ZERO
var _pos := Vector2.ZERO
var _tir := -1
var _tact := DisplayServer.is_touchscreen_available()
var _f: Font


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_f = get_theme_default_font()


func _process(_dt: float) -> void:
	queue_redraw()


# --- pouces -------------------------------------------------------------------------
func _bouton_tir() -> Vector2:
	return Vector2(size.x - 160, size.y - 150)


func _bouton_tonneau() -> Vector2:
	return Vector2(size.x - 78, size.y - 268)


func _passer() -> Rect2:
	return Rect2(size.x - 190, size.y * 0.045, 140, 46)


func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed:
			if _passer().grow(10).has_point(e.position):
				intro.passer()
			elif e.position.distance_to(_bouton_tir()) < 78.0:
				_tir = e.index
				intro.tire = true
			elif e.position.distance_to(_bouton_tonneau()) < 58.0:
				intro.tonneau()
			elif _stick < 0 and e.position.x < size.x * 0.6:
				_stick = e.index
				_origine = e.position
				_pos = e.position
		else:
			if e.index == _stick:
				_stick = -1
				intro.manche = Vector2.ZERO
			if e.index == _tir:
				_tir = -1
				intro.tire = false
	elif e is InputEventScreenDrag and e.index == _stick:
		_pos = e.position
		intro.manche = ((_pos - _origine) / 62.0).limit_length(1.0)
	elif e is InputEventMouseButton and not _tact and e.pressed and _passer().has_point(e.position):
		intro.passer()


# --- dessin -------------------------------------------------------------------------
func _draw() -> void:
	var s := size
	var m := s / 2.0
	if ouverture <= 0.0:
		draw_rect(Rect2(Vector2.ZERO, s), Color.BLACK)
		return
	# la visière s'ouvre d'un trait de lumière, puis se déplie
	var h := smoothstep(0.25, 0.75, ouverture)
	if h < 1.0:
		var y := m.y * h
		draw_rect(Rect2(0, 0, s.x, m.y - y), Color.BLACK)
		draw_rect(Rect2(0, m.y + y, s.x, m.y - y + 2), Color.BLACK)
		var l := m.x * smoothstep(0.0, 0.3, ouverture)
		draw_line(Vector2(m.x - l, m.y - y), Vector2(m.x + l, m.y - y), Color(OR, 1.0 - h * 0.6), 3.0)
		draw_line(Vector2(m.x - l, m.y + y), Vector2(m.x + l, m.y + y), Color(OR, 1.0 - h * 0.6), 3.0)
	var v := smoothstep(0.6, 1.0, ouverture)
	var pts := Visiere.contour(s)
	for i in 96:
		var a := pts[i]
		var b := pts[i + 1]
		draw_colored_polygon(PackedVector2Array([a, b, m + (b - m) * 1.6, m + (a - m) * 1.6]), NOIR)
	draw_polyline(pts.slice(0, 2 + int(95.0 * v)), Color(OR, 0.55 + 0.4 * (1.0 - v)), 2.0, true)
	if v <= 0.0:
		return
	var haut := 0.12 if _tact else 0.90
	var g := Vector2(s.x * 0.05, s.y * haut)
	_jauge(g, intro.coque / 100.0 * v, ROUGE if intro.coque < 40.0 else OR, 1.0)
	_texte(g + Vector2(0, -12), "%d %%  Coque" % ceili(intro.coque), 24, Color(CREME, v))
	var d := Vector2(s.x * 0.95, g.y)
	if not _tact:
		_texte(d + Vector2(-260, -12), "%d km/h" % intro.allure, 24, Color(CREME, v), HORIZONTAL_ALIGNMENT_RIGHT, 260)
	else:
		_texte(g + Vector2(0, 42), "%d km/h" % intro.allure, 20, Color(CREME, v * 0.8))
	# le matériel que la soute perd
	for i in objets.size():
		var o: Array = objets[i]
		var c: Color = [Color(CREME, 0.35), OR, Color("9fe0cf"), Color(ROUGE, 0.8)][o[1]]
		var p := Vector2(s.x * 0.5 - 330 + i * 220, s.y * 0.125)
		draw_rect(Rect2(p.x, p.y + 10, 212, 4), Color(NOIR, 0.6))
		if o[1] > 0:
			draw_rect(Rect2(p.x, p.y + 10, 212.0 * (o[2] if o[1] == 1 else 1.0), 4), c)
		_texte(p + Vector2(0, 2), (o[3] if o[1] == 2 else o[4] if o[1] == 3 else o[0]), 18, c, HORIZONTAL_ALIGNMENT_CENTER, 212)
	if consigne != "":
		_texte(Vector2(s.x * 0.18, s.y * 0.225), consigne, 23, CREME, HORIZONTAL_ALIGNMENT_CENTER, s.x * 0.64)
	if alerte != "" and fmod(Time.get_ticks_msec() / 1000.0, 0.26) < 0.17:
		_texte(Vector2(0, m.y + 24), alerte, 92, ROUGE, HORIZONTAL_ALIGNMENT_CENTER, s.x)
	if intro.libre():
		_viseur(m)
		if _tact:
			_commandes()
	var q := _passer()
	draw_rect(q, Color(NOIR, 0.55))
	draw_rect(q, Color(CREME, 0.25), false, 1.5)
	_texte(q.position + Vector2(0, 31), "Passer", 20, Color(CREME, 0.8), HORIZONTAL_ALIGNMENT_CENTER, q.size.x)


func _viseur(m: Vector2) -> void:
	var c := ROUGE if intro.accroche else OR
	var e := 20.0
	for k in 4:
		var t := Transform2D(PI / 2.0 * k, m)
		draw_polyline(PackedVector2Array([t * Vector2(-e, -e + 9), t * Vector2(-e, -e), t * Vector2(-e + 9, -e)]), c, 2.0, true)
	draw_circle(m, 2.0, c)


func _commandes() -> void:
	for b in [[_bouton_tir(), 66.0, "Tir", _tir >= 0], [_bouton_tonneau(), 50.0, "Tonneau", intro.repos_tonneau() > 0.0]]:
		draw_circle(b[0], b[1], Color(OR, 0.7) if b[3] else Color(0.04, 0.12, 0.15, 0.5))
		draw_arc(b[0], b[1], 0, TAU, 44, Color(CREME, 0.6), 2.0, true)
		_texte(b[0] + Vector2(-60, 7), b[2], 19, NOIR if b[3] else CREME, HORIZONTAL_ALIGNMENT_CENTER, 120)
	if _stick >= 0:
		draw_arc(_origine, 74, 0, TAU, 48, Color(CREME, 0.4), 2.0, true)
		draw_circle(_origine + (_pos - _origine).limit_length(62.0), 30, Color(CREME, 0.5))


func _texte(p: Vector2, t: String, taille: int, c: Color, al := HORIZONTAL_ALIGNMENT_LEFT, l := -1.0) -> void:
	draw_multiline_string_outline(_f, p, t, al, l, taille, -1, 7, Color(0.02, 0.07, 0.09, 0.85 * c.a))
	draw_multiline_string(_f, p, t, al, l, taille, -1, c)


func _jauge(p: Vector2, v: float, c: Color, sens: float) -> void:
	var l := 210.0
	draw_colored_polygon(PackedVector2Array([p, p + Vector2(sens * l, 5), p + Vector2(sens * l, 12), p + Vector2(0, 9)]), Color(NOIR, 0.65))
	var k := clampf(v, 0.0, 1.0)
	if k > 0.01:
		draw_colored_polygon(PackedVector2Array([p, p + Vector2(sens * l * k, 5 * k), p + Vector2(sens * l * k, 9 + 3 * k), p + Vector2(0, 9)]), c)
