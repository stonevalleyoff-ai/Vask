extends Control
## Commandes tactiles : pouce gauche pour courir, pouce droit pour viser, boutons à droite.

var joueur: Joueur
var masques: Array = []             # boutons cachés, tant qu'ils ne servent pas
var _stick := -1
var _origine := Vector2.ZERO
var _pos := Vector2.ZERO
var _regards := {}
var _boutons := {}
var _appuis := {}                   # doigts posés ailleurs que sur un bouton : [moment, endroit]


func _ready() -> void:
	visible = DisplayServer.is_touchscreen_available()
	set_process_input(visible)


func _placer() -> Dictionary:
	var s := size
	var d := {"Tir": [Vector2(s.x - 165, s.y - 165), 62.0], "Saut": [Vector2(s.x - 62, s.y - 120), 46.0], "Glisse": [Vector2(s.x - 66, s.y - 226), 44.0], "Dash": [Vector2(s.x - 180, s.y - 58), 44.0], "Scan": [Vector2(s.x - 66, s.y - 330), 40.0]}
	if joueur and joueur.a_frein:
		d["Frein"] = [Vector2(s.x - 165, s.y - 292), 46.0]
	if joueur and joueur.portails and (joueur.outil == null or joueur.portails.vise):
		d["Portail"] = [Vector2(s.x - 165, s.y - 292) if not joueur.a_frein else Vector2(s.x - 282, s.y - 290), 46.0]
	elif joueur and joueur.outil:
		d[joueur.outil.nom] = [Vector2(s.x - 165, s.y - 292) if not joueur.a_frein else Vector2(s.x - 282, s.y - 290), 46.0]
	if joueur and (joueur.a_eclats or joueur.a_percuteur or joueur.a_ricochet or joueur.a_fusion):
		d["Arme"] = [Vector2(s.x - 282, s.y - 196), 40.0]
	if joueur and joueur.grappin:
		d["Grappin"] = [Vector2(s.x - 286, s.y - 88), 46.0]
	if _carte() and joueur.actif:
		d["Carte"] = [Vector2(62, 128), 36.0]
	if joueur and joueur.lampe:
		d["Lampe"] = [Vector2(s.x - 58, s.y - 418), 32.0]
	for n in masques:
		d.erase(n)
	return d


func _bouton(p: Vector2) -> String:
	var l := _placer()
	for n in l:
		if p.distance_to(l[n][0]) < l[n][1] + 8.0:
			return n
	return ""


func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed:
			var b := _bouton(e.position)
			if b == "":
				_appuis[e.index] = [Time.get_ticks_msec(), e.position]
			if b != "":
				_boutons[e.index] = b
				_regards[e.index] = true
				_appui(b, true)
			elif e.position.x < size.x * 0.45 and _stick < 0:
				_stick = e.index
				_origine = e.position
				_pos = e.position
			else:
				_regards[e.index] = true
		else:
			if _appuis.has(e.index):
				# bref et sans glisser : c'est une touche, pas un regard
				var q: Array = _appuis[e.index]
				_appuis.erase(e.index)
				if Time.get_ticks_msec() - int(q[0]) < 280 and e.position.distance_to(q[1]) < 22.0:
					joueur.toucher_ecran(e.position)
			if e.index == _stick:
				_stick = -1
				joueur.tactile = Vector2.ZERO
			if _boutons.has(e.index):
				_appui(_boutons[e.index], false)
				_boutons.erase(e.index)
			_regards.erase(e.index)
	elif e is InputEventScreenDrag:
		if e.index == _stick:
			_pos = e.position
			joueur.tactile = ((_pos - _origine) / 70.0).limit_length(1.0)
		elif _regards.has(e.index):
			joueur.tourner(e.relative * 0.0042)


func _carte() -> bool:
	return get_parent().get("carte") != null


## Tous les doigts levés d'un coup : la carte s'ouvre, le jeu s'arrête.
func relacher_tout() -> void:
	for i in _boutons.keys():
		_appui(_boutons[i], false)
	_boutons.clear()
	_regards.clear()
	_appuis.clear()
	_stick = -1
	joueur.tactile = Vector2.ZERO


func _appui(b: String, on: bool) -> void:
	if joueur.outil and b == joueur.outil.nom:
		if on:
			joueur.tirer_portail()
		return
	match b:
		"Tir":
			joueur.tir_tactile = on
			if on:
				joueur.presser()
			else:
				joueur.relacher()
		"Saut": joueur.appui_saut(on)
		"Glisse": if on: joueur.demander_glisse()
		"Dash": if on: joueur.esquiver()
		"Frein": if on: joueur.tirer_frein()
		"Portail": if on: joueur.tirer_portail()
		"Arme": if on: joueur.changer_arme()
		"Grappin": if on: joueur.grappin.appuyer()
		"Lampe": if on: joueur.lampe.basculer()
		"Carte": if on: get_parent().ouvrir_carte.call_deferred()
		"Scan": if on: joueur.scan_tactile = not joueur.scan_tactile


func _process(_dt: float) -> void:
	queue_redraw()


## À l'arrêt, le bouton Glisse sert à se baisser et à se relever.
func _nom(n: String) -> String:
	if n == "Grappin" and joueur.grappin.tient():
		return "Lâcher"
	if n != "Glisse":
		return n
	if joueur.accroupi:
		return "Debout"
	return "Baisser" if joueur.au_sol() and not joueur.bas and not joueur._surf and Vector2(joueur.velocity.x, joueur.velocity.z).length() <= 4.0 else n


func _draw() -> void:
	var f := get_theme_default_font()
	var l := _placer()
	for n in l:
		var on: bool = n in _boutons.values() or n == "Lampe" and Lampe.allumee
		if n == "Dash" and joueur.prise:
			# le Guetteur est accroché : c'est ce bouton qui le décroche
			var b := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.014)
			draw_circle(l[n][0], l[n][1] + 8.0 + b * 8.0, Color("ff7a59", 0.35 + 0.4 * b))
		draw_circle(l[n][0], l[n][1], Color("f4e26a", 0.75) if on else Color(0.04, 0.12, 0.15, 0.5))
		draw_arc(l[n][0], l[n][1], 0, TAU, 40, Color(1, 0.97, 0.86, 0.6), 2.0, true)
		if n == "Carte" and get_parent().carte.neuve:
			# une salle de plus sur la carte
			draw_arc(l[n][0], l[n][1] + 3.0, 0, TAU, 40, Color("ffd45a", 0.45 + 0.35 * sin(Time.get_ticks_msec() * 0.005)), 4.0, true)
		if n == "Tir" and joueur.chaleur > 0.01:
			# la chaleur du canon, autour du pouce
			var c := joueur.chaleur
			var col := Color("ffd45a").lerp(Color("ff8a3c"), smoothstep(0.35, 0.75, c)) if c < Joueur.BASCULE and not joueur.surchauffe else Color("ff4a2b")
			draw_arc(l[n][0], l[n][1] - 4.0, -PI / 2.0, -PI / 2.0 + TAU * c, 48, col, 6.0, true)
		if n == "Frein":
			# éteint tant que le canon n'est pas chargé
			if joueur.armee and joueur.recharge <= 0.0:
				draw_arc(l[n][0], l[n][1] - 5.0, 0, TAU, 40, Color("8fe9ff"), 5.0, true)
			else:
				draw_circle(l[n][0], l[n][1], Color(0.02, 0.05, 0.07, 0.45))
		if n == "Grappin":
			# doré quand un anneau est à portée du fil
			if joueur.grappin.vise or joueur.grappin.tient():
				draw_arc(l[n][0], l[n][1] - 5.0, 0, TAU, 40, Color("ffd45a"), 5.0, true)
			else:
				draw_circle(l[n][0], l[n][1], Color(0.02, 0.05, 0.07, 0.45))
		if n == "Portail":
			# la couleur du prochain portail
			if joueur.armee and joueur.portails.charges > 0:
				draw_arc(l[n][0], l[n][1] - 5.0, 0, TAU, 40, Portails.TEINTES[joueur.portails.prochain], 5.0, true)
			else:
				draw_circle(l[n][0], l[n][1], Color(0.02, 0.05, 0.07, 0.45))
		elif joueur.outil and n == joueur.outil.nom:
			draw_arc(l[n][0], l[n][1] - 5.0, -PI / 2.0, -PI / 2.0 + TAU * clampf(joueur.outil.jauge, 0.0, 1.0), 40, Color(joueur.outil.teinte, 1.0 if joueur.outil.utilisable() else 0.35), 5.0, true)
			if not joueur.outil.utilisable():
				draw_circle(l[n][0], l[n][1], Color(0.02, 0.05, 0.07, 0.45))
		draw_string(f, l[n][0] + Vector2(-50, 6), _nom(n), HORIZONTAL_ALIGNMENT_CENTER, 100, {"Lampe": 14, "Carte": 16}.get(n, 17), Color("0b1f27") if on else Color("fdf8dc"))
	if _stick >= 0:
		draw_arc(_origine, 78, 0, TAU, 48, Color(1, 0.97, 0.86, 0.4), 2.0, true)
		draw_circle(_origine + (_pos - _origine).limit_length(60.0), 30, Color(1, 0.97, 0.86, 0.5))
