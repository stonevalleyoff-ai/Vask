class_name Visiere
extends Control
## Dessin de la visière de Soren : cadre, viseur, jauges.

var joueur: Joueur
var _verrou: Node3D = null
var _serre := 0.0
## Secondes de parasites qui restent, après un gros coup.
var hoquet := 0.0
const OR := Color("f4e26a")
const GEL := Color("8fe9ff")
const NOIR := Color("071318")


## Ce que la radio des pirates laisse passer : [qui, prénom, texte, temps restant, âge, visible, prochaine vérification]
var _radios: Array = []


func _ready() -> void:
	add_to_group("visieres")


func radio(qui: Node3D, prenom: String, texte: String) -> void:
	for r in _radios.duplicate():
		if r[0] == qui:
			_radios.erase(r)
	_radios.append([qui, prenom, texte, 2.6 + texte.length() * 0.035, 0.0, false, 0.0])
	if _radios.size() > 3:
		_radios.pop_front()


## Celui qu'on voit parle dans une bulle, au-dessus de sa tête. Les autres s'entendent seulement à la radio :
## leur phrase s'écrit en bas, toujours à la même place, sans rien dire d'où ils sont.
func _paroles(dt: float) -> void:
	var c := joueur.camera
	var prises: Array[Rect2] = []
	var f := ThemeDB.fallback_font
	var bas := size.y * 0.80
	for r in _radios.duplicate():
		r[3] -= dt
		r[4] += dt
		r[6] -= dt
		if is_instance_valid(r[0]) and r[0].get("mort"):
			r[3] = minf(r[3], 0.3)
		if r[3] <= 0.0 or not is_instance_valid(r[0]):
			_radios.erase(r)
			continue
		var w: Vector3 = r[0].global_position + Vector3(0, 2.35, 0)
		var p := c.unproject_position(w) * size / Vector2(get_viewport_rect().size)
		if r[6] <= 0.0:
			r[6] = 0.15
			r[5] = not c.is_position_behind(w) and p.x > size.x * 0.06 and p.x < size.x * 0.94 and _voit(r[0])
		var t: String = "%s : %s" % [r[1], r[2]]
		var l := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x
		var a := minf(1.0, minf(r[4] * 8.0, r[3] * 2.5))
		var col := Color("ffb37a") if r[5] else Color("c9d6d2")
		var b: Rect2
		if r[5]:
			var bord := size.x * 0.09 + l * 0.5
			p = Vector2(clampf(p.x, bord, size.x - bord), clampf(p.y, size.y * 0.20, size.y * 0.62))
			# au-dessus de l'œil, s'il y en a un
			p.y -= 30.0 * float(_vus[r[0]][1]) if _vus.has(r[0]) else 0.0
			b = Rect2(p.x - l * 0.5 - 12, p.y - 34, l + 24, 30)
			for q in prises:
				if q.intersects(b):
					b.position.y = q.position.y - 34
			prises.append(b)
		else:
			b = Rect2((size.x - l) * 0.5 - 27, bas, l + 39, 30)
			bas -= 34
		draw_rect(b, Color(0.03, 0.07, 0.09, 0.62 * a))
		if r[5]:
			draw_rect(Rect2(b.position, Vector2(3, b.size.y)), Color(col, a))
		else:
			# trois ondes : ça vient de la radio
			for k in 3:
				draw_arc(b.position + Vector2(8, 15), 3.0 + k * 4.0, -0.8, 0.8, 8, Color(col, a * (0.9 - k * 0.22)), 1.8, true)
		draw_string(f, b.position + Vector2(12 if r[5] else 27, 21), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 19, Color(col, a))


## Rien entre l'œil de Soren et sa tête, ou au moins sa poitrine.
func _voit(q: Node3D) -> bool:
	var tete: Vector3 = q.corps.tete() if q is Pirate and q.corps else q.global_position + Vector3(0, 1.6, 0)
	for v in [tete, q.global_position + Vector3(0, 1.1, 0)]:
		if joueur._rayon(joueur.camera.global_position, v).is_empty():
			return true
	return false


## La grenade se signale toujours, même hors de vue : c'est un danger.
func _grenades() -> void:
	var c := joueur.camera
	for g in get_tree().get_nodes_in_group("grenades"):
		if g.tenu or g.global_position.distance_to(joueur.global_position) > 14.0:
			continue
		var dos := c.is_position_behind(g.global_position)
		var p := c.unproject_position(g.global_position) * size / Vector2(get_viewport_rect().size)
		if dos:
			p = Vector2(0.0 if p.x > size.x * 0.5 else size.x, size.y * 0.7)
		p = p.clamp(size * Vector2(0.08, 0.16), size * Vector2(0.92, 0.82))
		var k := 0.6 + 0.4 * sin(Time.get_ticks_msec() * 0.02)
		draw_arc(p, 20.0, 0, TAU, 24, Color(1, 0.3, 0.15, k), 3.0, true)
		draw_line(p - Vector2(0, 9), p + Vector2(0, 3), Color(1, 0.3, 0.15, k), 4.0, true)
		draw_circle(p + Vector2(0, 9), 2.6, Color(1, 0.3, 0.15, k))


## Un œil au-dessus d'un pirate qui se doute de quelque chose. Il se remplit : plein, Soren est repéré.
## Seulement si Soren a le pirate sous les yeux : ni à travers le décor, ni hors de l'écran. Il ne trahit jamais personne.
## [remplissage, opacité, prochaine vérification, vu par Soren, depuis combien de temps]
var _vus := {}


func _yeux(dt: float) -> void:
	var c := joueur.camera
	for p: Node3D in get_tree().get_nodes_in_group("pirates"):
		var cherche: bool = p.etat == Pirate.Etat.CHERCHE
		var n: float = p.soupcon() if p.etat in [Pirate.Etat.GARDE, Pirate.Etat.DOUTE, Pirate.Etat.CHERCHE] else 0.0
		var a: Array = _vus.get(p, [0.0, 0.0, 0.0, false, 99.0])
		var d := p.global_position.distance_to(joueur.global_position)
		var w := p.global_position + Vector3(0, 2.75 if p.ferrailleur else 2.35, 0)
		var o := c.unproject_position(w) * size / Vector2(get_viewport_rect().size)
		a[0] = lerpf(a[0], n, minf(1.0, dt * 9.0))
		a[2] -= dt
		a[4] += dt
		if a[2] <= 0.0:
			a[2] = 0.07 if a[3] or n > 0.03 else 0.2
			a[3] = d < 45.0 and not c.is_position_behind(w) and Rect2(Vector2.ZERO, size).has_point(o) and _apercu(p, w)
		if a[3]:
			a[4] = 0.0
		a[1] = move_toward(a[1], 1.0 if (n > 0.03 or cherche) and a[3] else 0.0, dt * (4.0 if a[3] else 12.0))
		_vus[p] = a
		if a[1] > 0.0 and not c.is_position_behind(w):
			_oeil(o, clampf(10.0 / maxf(d, 1.0), 0.72, 1.15) * size.y / 720.0, a[0], a[1], cherche)
	for p in _vus.keys():
		if not is_instance_valid(p) or not p.is_in_group("pirates"):
			_vus.erase(p)


## Soren voit sa tête, et rien ne passe devant l'endroit où l'œil se dessine.
func _apercu(p: Node3D, w: Vector3) -> bool:
	var o := joueur.camera.global_position
	var tete: Vector3 = p.corps.tete() if p.corps else p.global_position + Vector3(0, 1.6, 0)
	return not Regard.bouche(joueur, o, tete) and not Regard.bouche(joueur, o, w)


func _oeil(o: Vector2, e: float, n: float, alpha: float, cherche: bool) -> void:
	var col := OR.lerp(Color("ff5a3c"), smoothstep(0.35, 0.9, n))
	if cherche:
		alpha *= 0.65 + 0.35 * sin(Time.get_ticks_msec() * 0.006)
	var l := 34.0 * e
	var h := 18.0 * e
	var haut := PackedVector2Array()
	var bas := PackedVector2Array()
	for i in 13:
		var x := -1.0 + i / 6.0
		var y := (1.0 - x * x) * h
		haut.append(o + Vector2(x * l, -y))
		bas.append(o + Vector2(x * l, y))
	var fond := haut.duplicate()
	for i in range(11, 0, -1):
		fond.append(bas[i])
	draw_colored_polygon(fond, Color(NOIR, 0.62 * alpha))
	# il se remplit par le bas
	var niveau := lerpf(h, -h, clampf(n, 0.0, 1.0))
	if n > 0.04:
		var plein := Geometry2D.intersect_polygons(fond, PackedVector2Array([o + Vector2(-l, niveau), o + Vector2(l, niveau), o + Vector2(l, h + 1.0), o + Vector2(-l, h + 1.0)]))
		for q in plein:
			if q.size() > 2:
				draw_colored_polygon(q, Color(col, 0.85 * alpha))
	draw_polyline(haut, Color(col, alpha), 3.4 * e, true)
	draw_polyline(bas, Color(col, alpha), 3.4 * e, true)
	draw_circle(o, 8.0 * e, Color(NOIR, alpha))
	draw_circle(o, 3.8 * e, Color(col, alpha))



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
	elif hoquet > 0.0:
		hoquet -= get_process_delta_time()
		_rayures()
	_paroles(get_process_delta_time())
	_grenades()
	_yeux(get_process_delta_time())
	_ciblage()
	_prise()
	# viseur
	var cible := joueur.cible(0.17 if DisplayServer.is_touchscreen_available() else 0.045)
	var col := Color("ff7a59") if cible else OR
	var e := 16.0 + joueur.vitesse_kmh() * 0.06
	var r := joueur.charge * PI / 2.0
	for k in [0.0, PI]:
		var t := Transform2D(r + k, m)
		draw_polyline(PackedVector2Array([t * Vector2(-e, -e + 8), t * Vector2(-e, -e), t * Vector2(-e + 8, -e)]), col, 2.0, true)
	draw_circle(m, 1.8, col)
	if joueur.chaleur > 0.01:
		_chaleur(m)
	var g := Vector2(size.x * 0.05, size.y * (0.12 if DisplayServer.is_touchscreen_available() else 0.93))
	_jauge(g, joueur.energie / joueur.energie_max, Color("ff7a59") if joueur.energie < 30.0 else OR, 1.0)
	_coin(get_process_delta_time())
	for boss in get_tree().get_nodes_in_group("boss"):
		if boss.en_combat():
			_vie_boss(Vector2(m.x, size.y * 0.155), boss)
			break
	var pierre := joueur.portails != null and (joueur.outil == null or joueur.portails.vise)       # avec l'Ancre aussi : la pierre claire décide
	if pierre:
		_charges(Vector2(m.x, size.y * (0.90 if joueur.a_frein else 0.93)))
		if joueur.portails.vise and joueur.portails.charges > 0:
			# la pierre visée accepte un portail : quatre arcs de sa couleur
			for i in 4:
				draw_arc(m, 26.0, i * PI * 0.5 + 0.25, (i + 1) * PI * 0.5 - 0.25, 10, Portails.TEINTES[joueur.portails.prochain], 3.0, true)
	if joueur.outil and not pierre:
		joueur.outil.peindre(self, Vector2(m.x, size.y * (0.90 if joueur.a_frein else 0.935)), m)
	if joueur.a_frein:
		var f := 1.0 - joueur.recharge / joueur.recharge_frein
		var y := size.y * 0.94
		draw_rect(Rect2(m.x - 50, y, 100, 5), Color(NOIR, 0.7))
		# vive seulement quand il peut partir : rechargé, et le canon chargé
		draw_rect(Rect2(m.x - 50, y, 100 * f, 5), GEL if joueur.armee and joueur.recharge <= 0.0 else Color(GEL, 0.35))


## En haut à droite, trois filets gravés dans la visière, qui suivent sa courbe : vitesse, visibilité, température du canon.
var _coin_pts: Array[PackedVector2Array] = []
var _coin_taille := Vector2.ZERO
var _coin_v := [0.0, 0.0, 0.0]
var _visible := 0.5
var _oreille := false
var _t_visible := 0.0


## Un filet parallèle au bord, à d pixels, du haut jusqu'au côté droit.
func _filet(d: float, x0: float, y1: float) -> PackedVector2Array:
	var brut := PackedVector2Array()
	for i in 241:
		var a := -PI / 2.0 + PI / 2.0 * i / 240.0
		var q := Vector2(0.5 + pow(maxf(cos(a), 0.0), 0.32) * 0.487, 0.5 - pow(maxf(-sin(a), 0.0), 0.32) * 0.482) * size
		if brut.is_empty() or q.distance_to(brut[-1]) > 1.0:
			brut.append(q)
	var l := PackedVector2Array()
	for i in range(1, brut.size() - 1):
		var t := (brut[i + 1] - brut[i - 1]).normalized()
		var q := brut[i] + Vector2(-t.y, t.x) * d
		if q.x < x0 * size.x or q.y > y1 * size.y:
			continue
		if l.is_empty() or q.distance_to(l[-1]) > 5.0:
			l.append(q)
	return l


func _coin(dt: float) -> void:
	var e := size.y / 720.0
	if _coin_taille != size:
		_coin_taille = size
		_coin_pts = [_filet(18.0 * e, 0.735, 0.285), _filet(34.0 * e, 0.752, 0.285), _filet(50.0 * e, 0.769, 0.285)]
	_t_visible -= dt
	if _t_visible <= 0.0:
		_t_visible = 0.05
		_visible = Regard.visibilite(joueur, _vus.keys().filter(func(p): return is_instance_valid(p) and _vus[p][4] < 8.0))
	var but := [clampf(joueur.vitesse_kmh() / 80.0, 0.0, 1.0), _visible, clampf(joueur.chaleur, 0.0, 1.0)]
	# dans les Forges, une oreille le cherche aussi : on montre le plus pressant des deux
	var oreille := get_tree().get_first_node_in_group("traqueuse")
	_oreille = oreille != null and (oreille.alerte() >= _visible or not oreille.reveillee)
	if _oreille:
		but[1] = oreille.alerte()
	for i in 3:
		_coin_v[i] = lerpf(_coin_v[i], but[i], 1.0 - exp(-dt * [14.0, 7.0, 20.0][i]))
	var chaud := OR.lerp(Color("ff5a3c"), smoothstep(0.45, 0.9, _coin_v[2]))
	if joueur.surchauffe:
		chaud = chaud.lerp(Color("ffd08a"), 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.02))
	var teintes := [OR.lerp(Color("ff9a4a"), smoothstep(0.35, 0.8, _coin_v[0])), GEL.lerp(OR, smoothstep(0.12, 0.45, _coin_v[1])).lerp(Color("ff5a3c"), smoothstep(0.55, 0.95, _coin_v[1])), chaud]
	for i in 3:
		var l := _coin_pts[i]
		if l.size() < 4:
			continue
		draw_polyline(l, Color(NOIR, 0.40), 5.0 * e, true)
		draw_polyline(l, Color(OR, 0.20), 1.4 * e, true)
		var n: float = _coin_v[i] * (l.size() - 1)
		var k := int(n)
		var f := l.slice(0, k + 1)
		if k + 1 < l.size():
			f.append(l[k].lerp(l[k + 1], n - k))
		if f.size() > 1 and _coin_v[i] > 0.01:
			draw_polyline(f, Color(teintes[i], 0.80), 3.6 * e, true)
			draw_circle(f[-1], 3.0 * e, Color(teintes[i], 0.95))
		_signe(i, l[0] - Vector2(16.0 * e, 0), e * 1.3, Color(teintes[i], 0.85))
	# le cran où la charge est prête
	var c := _coin_pts[2]
	var b := int(Joueur.BASCULE * (c.size() - 1))
	var t := (c[b + 1] - c[b]).normalized().orthogonal() * 5.0 * e
	draw_line(c[b] - t, c[b] + t, Color(1, 0.97, 0.86, 0.6), 1.6 * e, true)


## Un petit signe par filet : un chevron double, un œil, un thermomètre.
func _signe(i: int, o: Vector2, e: float, c: Color) -> void:
	if i == 1 and _oreille:
		# un point, et trois ondes
		draw_circle(o - Vector2(5.0, 0) * e, 1.7 * e, c)
		for k in 3:
			draw_arc(o - Vector2(5.0, 0) * e, (4.0 + k * 3.2) * e, -0.85, 0.85, 8, c, 1.5 * e, true)
		return
	match i:
		0:
			for x in [-3.5, 1.0]:
				draw_polyline(PackedVector2Array([o + Vector2(x - 2.0, -4.0) * e, o + Vector2(x + 2.0, 0) * e, o + Vector2(x - 2.0, 4.0) * e]), c, 1.8 * e, true)
		1:
			for s in [-1.0, 1.0]:
				var l := PackedVector2Array()
				for k in 9:
					var x := -1.0 + k / 4.0
					l.append(o + Vector2(x * 6.5, s * (1.0 - x * x) * 3.8) * e)
				draw_polyline(l, c, 1.5 * e, true)
			draw_circle(o, 1.7 * e, c)
		2:
			# le tube et sa boule, d'un seul trait, et le liquide dedans
			var l := PackedVector2Array()
			for k in 7:
				l.append(o + (Vector2(0, -5.6) + Vector2.from_angle(PI + PI * k / 6.0) * 2.3) * e)
			for k in 13:
				l.append(o + (Vector2(0, 3.6) + Vector2.from_angle(-0.72 + (TAU - 1.70) * k / 12.0) * 3.7) * e)
			l.append(l[0])
			draw_polyline(l, c, 1.4 * e, true)
			draw_line(o + Vector2(0, -2.0) * e, o + Vector2(0, 3.6) * e, c, 1.5 * e, true)
			draw_circle(o + Vector2(0, 3.6) * e, 1.9 * e, c)


## La chaleur du canon : une jauge courbe à droite du viseur, avec un cran à la bascule.
func _chaleur(m: Vector2) -> void:
	var c := joueur.chaleur
	var bas := 0.95
	var ampl := -1.9
	var clign := 0.5 + 0.5 * sin(Time.get_ticks_msec() * (0.012 + 0.03 * maxf(0.0, c - 0.75) / 0.25))
	var col := OR.lerp(Color("ff8a3c"), smoothstep(0.35, 0.75, c))
	if c >= Joueur.BASCULE or joueur.surchauffe:
		col = Color("ff4a2b").lerp(Color("ffd08a"), 0.55 * clign if not joueur.surchauffe else 0.0)
	draw_arc(m, 46.0, bas, bas + ampl, 32, Color(NOIR, 0.55), 8.0, true)
	draw_arc(m, 46.0, bas, bas + ampl * c, 32, col, 5.0, true)
	var d := Vector2.from_angle(bas + ampl * Joueur.BASCULE)
	draw_line(m + d * 40.0, m + d * 54.0, Color(1, 0.97, 0.86, 0.9), 2.0, true)
	if joueur.armee:
		# une charge attend
		draw_arc(m, 27.0, 0, TAU, 40, Color(col, 0.55 + 0.4 * clign), 3.0, true)
	if joueur.surchauffe:
		draw_string_outline(get_theme_default_font(), m + Vector2(-100, 74), "SURCHAUFFE", HORIZONTAL_ALIGNMENT_CENTER, 200, 18, 6, Color(NOIR, 0.8))
		draw_string(get_theme_default_font(), m + Vector2(-100, 74), "SURCHAUFFE", HORIZONTAL_ALIGNMENT_CENTER, 200, 18, Color(Color("ffb08a"), 0.75 + 0.25 * sin(Time.get_ticks_msec() * 0.012)))


## Les blocs de passage en réserve : une petite pierre à huit pans par bloc. Le trait du dessous dit combien de fois la paire peut encore servir.
func _charges(c: Vector2) -> void:
	var p := joueur.portails
	for i in p.charges_max:
		var q := c + Vector2((i - (p.charges_max - 1) * 0.5) * 19.0, 0)
		var col: Color = Portails.TEINTES[(p.prochain + p.charges - 1 - i) % 2 if i < p.charges else 0]
		draw_arc(q, 6.5, PI / 8.0, TAU + PI / 8.0, 9, col if i < p.charges else Color(1, 0.97, 0.86, 0.28), 3.0 if i < p.charges else 1.5, true)
		if i < p.charges:
			draw_circle(q, 2.4, col.lightened(0.4))
	if p.paire[0].ouvert and p.paire[1].ouvert:
		for i in p.passages_max:
			draw_rect(Rect2(c.x - p.passages_max * 13.0 + i * 26.0 + 2.0, c.y + 13.0, 22.0, 3.0), Color(1, 0.97, 0.86, 0.9 if i < p.passages else 0.22))


## Quatre coins autour de l'objet à portée des pinces.
func _prise() -> void:
	var o := joueur.objet_vise
	if o == null or not is_instance_valid(o) or joueur.camera.is_position_behind(o.global_position):
		return
	var p := joueur.camera.unproject_position(o.global_position) * size / Vector2(get_viewport_rect().size)
	var r := clampf(o.rayon * 1.25 / joueur.camera.global_position.distance_to(o.global_position) * size.y * 0.62, 14.0, size.y * 0.2) + 3.0 * sin(Time.get_ticks_msec() * 0.006)
	for a in [Vector2(1, 1), Vector2(-1, 1), Vector2(-1, -1), Vector2(1, -1)]:
		var q: Vector2 = p + a * r
		draw_polyline(PackedVector2Array([q - Vector2(a.x * r * 0.4, 0), q, q - Vector2(0, a.y * r * 0.4)]), Color(1, 0.83, 0.42, 0.75), 2.0, true)


## La cible verrouillée : trois mâchoires se referment dessus. Orange pour un ennemi, bleu pour une bête paisible.
func _ciblage() -> void:
	var v := joueur.verrou
	if v == null or not is_instance_valid(v):
		_verrou = null
		return
	if v != _verrou:
		_verrou = v
		_serre = 0.0
	_serre = minf(1.0, _serre + get_process_delta_time() * 4.5)
	var c := joueur.camera
	var w: Vector3 = v.centre()
	if c.is_position_behind(w):
		return
	var p := c.unproject_position(w) * size / Vector2(get_viewport_rect().size)
	var d := maxf(1.0, c.global_position.distance_to(w))
	var r := clampf(joueur._rayon_cible(v) / d * size.y * 0.62, 26.0, size.y * 0.20)
	var e := 1.0 - pow(1.0 - _serre, 3.0)
	r *= lerpf(2.6, 1.0, e)
	var col := Color("ff8a3d") if v.is_in_group("cibles") else GEL
	var t := Time.get_ticks_msec() * 0.001
	var tour := t * 0.5 + (1.0 - e) * 3.0
	for k in 3:
		var a := tour + TAU * k / 3.0
		draw_arc(p, r, a - 0.47, a + 0.47, 14, Color(0.02, 0.05, 0.08, 0.5 * e), 7.0, true)
		draw_arc(p, r, a - 0.44, a + 0.44, 14, Color(col, 0.9 * e), 3.5, true)
		var q := Transform2D(a, p)
		draw_colored_polygon(PackedVector2Array([q * Vector2(r - 3, 0), q * Vector2(r + 10, -7), q * Vector2(r + 10, 7)]), Color(col, 0.95 * e))
	draw_arc(p, r + 15.0, -tour * 1.7, -tour * 1.7 + 1.1, 16, Color(col, 0.35 * e), 1.5, true)
	draw_arc(p, r + 15.0, -tour * 1.7 + PI, -tour * 1.7 + PI + 1.1, 16, Color(col, 0.35 * e), 1.5, true)
	draw_string(ThemeDB.fallback_font, p + Vector2(r + 20, 6), "%d m" % roundi(d), HORIZONTAL_ALIGNMENT_LEFT, -1, 17, Color(col, 0.85 * e))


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


## L'image de la visière saute : quelques bandes décalées, le temps d'un clin d'œil.
func _rayures() -> void:
	for k in 6:
		var y := randf() * size.y
		var x := randf() * size.x * 0.7
		var l := size.x * randf_range(0.12, 0.45)
		draw_rect(Rect2(x, y, l, randf_range(2.0, 9.0)), Color(1.0, 0.62, 0.5, randf_range(0.10, 0.30)))
		draw_rect(Rect2(x + 14.0, y + 3.0, l * 0.6, 2.0), Color(0.6, 0.95, 1.0, 0.35))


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
