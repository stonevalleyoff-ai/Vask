class_name BordHud
extends Control
## Ce que la mise en scène dessine par-dessus l'image : paupières, bandes de cinéma, légendes, repères d'objets, « Passer ».

const OR := Color("f4e26a")
const CREME := Color("fdf8dc")
const NOIR := Color("071318")

var bord: Bord
var paupieres := 0.0               # 0 fermées, 1 ouvertes
var bandes := 0.0                  # 0 aucune, 1 format cinéma
var noir := 1.0
var eclair := 0.0
var teinte := Color.WHITE
var consigne := ""
var legende: Array = []            # lignes, écrites lettre à lettre
var t_legende := -1.0
var repere := {}                   # {p: écran, texte, avance, pres}
var _alpha := 0.0
var _f: Font


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_f = get_theme_default_font()


func _process(dt: float) -> void:
	eclair = maxf(0.0, eclair - dt * 2.6)
	if t_legende >= 0.0:
		t_legende += dt
	_alpha = move_toward(_alpha, 1.0 if consigne != "" else 0.0, dt * 4.0)
	queue_redraw()


func _passer() -> Rect2:
	# sur téléphone, la vitesse occupe le coin : on se met dessous
	return Rect2(size.x - 190, size.y * (0.15 if DisplayServer.is_touchscreen_available() else 0.045), 140, 46)


func _input(e: InputEvent) -> void:
	var p := Vector2.INF
	if e is InputEventScreenTouch and e.pressed:
		p = e.position
	elif e is InputEventMouseButton and e.pressed and not DisplayServer.is_touchscreen_available():
		p = get_global_mouse_position() if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED else Vector2.INF
	if p == Vector2.INF:
		return
	if _passer().grow(10).has_point(p):
		bord.passer()
	elif not repere.is_empty() and repere.pres and p.distance_to(repere.p) < 110.0:
		bord.agir()


func _draw() -> void:
	var s := size
	if paupieres < 1.0 and noir < 1.0:
		# deux paupières, courbes comme une fente d'œil
		var h := s.y * 0.62 * paupieres
		for k in [-1.0, 1.0]:
			var q := PackedVector2Array()
			for i in 25:
				var x := i / 24.0
				q.append(Vector2(x * s.x, s.y * 0.5 + k * h * (0.35 + 0.65 * sin(x * PI))))
			q.append(Vector2(s.x, s.y * 0.5 + k * s.y))
			q.append(Vector2(0, s.y * 0.5 + k * s.y))
			draw_colored_polygon(q, Color(0.01, 0.008, 0.01))
	if noir > 0.0:
		draw_rect(Rect2(Vector2.ZERO, s), Color(0, 0, 0, noir))
	if bandes > 0.0:
		var b := s.y * 0.115 * bandes
		draw_rect(Rect2(0, 0, s.x, b), Color.BLACK)
		draw_rect(Rect2(0, s.y - b, s.x, b + 1), Color.BLACK)
	if eclair > 0.0:
		draw_rect(Rect2(Vector2.ZERO, s), Color(teinte, minf(1.0, eclair)))
	if t_legende >= 0.0:
		var n := int(t_legende * 26.0)
		var a := 1.0 - smoothstep(5.2, 6.0, t_legende)
		for i in legende.size():
			var l: String = legende[i]
			var k := clampi(n, 0, l.length())
			n -= l.length() + 8
			_texte(Vector2(s.x * 0.06, s.y * 0.79 + i * 32), l.substr(0, k) + ("_" if k < l.length() and k > 0 else ""), 26 if i == 0 else 21, Color(OR if i == 0 else CREME, a))
	if not repere.is_empty():
		_repere()
	if _alpha > 0.0:
		_texte(Vector2(s.x * 0.2, s.y * 0.235), consigne, 25, Color(CREME, _alpha), HORIZONTAL_ALIGNMENT_CENTER, s.x * 0.6)
	var q2 := _passer()
	draw_rect(q2, Color(NOIR, 0.45))
	draw_rect(q2, Color(CREME, 0.22), false, 1.5)
	_texte(q2.position + Vector2(0, 31), "Passer", 20, Color(CREME, 0.75), HORIZONTAL_ALIGNMENT_CENTER, q2.size.x)


func _repere() -> void:
	var p: Vector2 = repere.p
	if not repere.pres:
		var b := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.005)
		draw_circle(p, 4.0 + b * 1.5, Color(OR, 0.75))
		draw_arc(p, 11.0 + b * 3.0, 0, TAU, 28, Color(OR, 0.4), 1.5, true)
		return
	draw_circle(p, 30.0, Color(NOIR, 0.55))
	draw_arc(p, 30.0, 0, TAU, 40, Color(CREME, 0.5), 2.0, true)
	draw_arc(p, 30.0, -PI / 2.0, -PI / 2.0 + TAU * repere.avance, 40, OR, 4.0, true)
	draw_circle(p, 6.0, OR)
	_texte(p + Vector2(-160, 62), repere.texte, 23, CREME, HORIZONTAL_ALIGNMENT_CENTER, 320)


func _texte(p: Vector2, t: String, taille: int, c: Color, al := HORIZONTAL_ALIGNMENT_LEFT, l := -1.0) -> void:
	draw_multiline_string_outline(_f, p, t, al, l, taille, -1, 7, Color(0.02, 0.07, 0.09, 0.85 * c.a))
	draw_multiline_string(_f, p, t, al, l, taille, -1, c)
