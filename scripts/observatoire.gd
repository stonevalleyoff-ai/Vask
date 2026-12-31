class_name Observatoire
extends Canyon
## L'Observatoire brisé. Le retour aux Dunes commence ici, sur une explosion : les dynamiteurs font sauter la falaise étage par étage pendant que
## Soren la grimpe. Arrivé en haut, la dernière explosion s'arrête en plein vol, et tout se tait. Puis les lentilles, le planétarium, le Passage, le Seuil.
## Le décor vient de outils/observatoire.py.

## Depuis l'écran de départ : « haut » commence sur le parvis, « seuil » devant la crevasse avec le Passage.
static var lieu := ""
## Les étages de l'escalade : combien de secondes avant que ça saute, et ce qui tombe avec.
const DUREES := [26.0, 38.0, 34.0, 70.0, 38.0]
const TOMBE := [["Corniche1", "Corniche2"], ["Corniche3", "Echafaud1"], ["Echafaud2"], ["Corniche4", "Echafaud3", "Echafaud4"], ["Dalle1", "Dalle2", "Dalle3", "Dalle4", "Echafaud5"]]
const PLANCHERS := [0.0, 4.6, 10.4, 17.6, 33.4, 41.6]
const CRIS := ["« Il est dans l'ascenseur ! Allumez tout ! »", "« Il monte ! Fais sauter le deuxième ! »", "« Encore ! Encore ! »", "« Il a l'Ancre de la lieutenante, celui-là ! »", "« Plus haut ! Mets le paquet ! »"]
const FEU := Color(1.0, 0.55, 0.2)
var _etage := -1                  # l'étage où brûle la mèche ; -1 : rien ne brûle
var _reste := 0.0
var _plein := 1.0
var _echecs := 0
var _bip := 0.0
var _etinc := 0.0
var _places := {}
var _chutes := {}
var _voyant: OmniLight3D
var _figee: ExplosionFigee
var _armilles: Array[Node3D] = []
var _groupes := {}
var _tic := 0.0
var _ou := ""
var _t := 0.0
var _lentilles: Array[Lentille] = []
var _attente := -1.0
var _prochain := 3.0


func _ready() -> void:
	var direct := essai == nom_zone
	_figee = ExplosionFigee.new()
	_figee.chemin = PackedVector3Array([Vector3(-12, 1, 3), Vector3(3, 1, 3), Vector3(15, 6, 3), Vector3(9.4, 9, 7), Vector3(3, 12, 3), Vector3(-6, 14, 2), Vector3(-8, 19, 3), Vector3(-1.2, 21, 7), Vector3(6, 24, 4), Vector3(12.2, 28, 7), Vector3(15, 29, 4), Vector3(5.4, 33, 7.8), Vector3(-2, 35, 3), Vector3(-14, 38, 4), Vector3(-6, 41, 7.6), Vector3(3, 43, 3)])
	add_child(_figee)
	_armiller()
	super()
	_voyant = OmniLight3D.new()
	_voyant.light_color = Color(1.0, 0.35, 0.15)
	_voyant.omni_range = 7.0
	_voyant.light_energy = 0.0
	add_child(_voyant)
	for i in 3:
		_lentilles.append(get_node("OB3_Lentilles/Lentille%d" % (i + 1)))
	_lentilles[0].reglee.connect(func(): _lentilles[1].eclairer(); hud.dire("La lumière traverse la salle. Une autre lentille s'allume, là-haut.", 4.0))
	_lentilles[1].reglee.connect(func(): _lentilles[2].eclairer(); hud.dire("Encore une. Puis le cristal, au milieu.", 3.0))
	_lentilles[2].reglee.connect(_aligner)
	if fait("lentilles"):
		for l in _lentilles:
			l.eclairer(true)
		$OB3_Lentilles/Cristal.ouvrir(true)
		$OB4_Planetarium/Globe.allumer(true)
	else:
		_lentilles[0].eclairer()
	var t: Terminal = $OB4_Planetarium/Terminal
	t.visible = fait("lentilles")
	t.process_mode = Node.PROCESS_MODE_INHERIT if t.visible else Node.PROCESS_MODE_DISABLED
	if direct:
		joueur.bottes = true
		donner_ancre()
		joueur.donner_grappin()
		if lieu == "seuil":
			donner_portail()
		if lieu != "":
			_poser_a({"haut": "Parvis", "salle": "Salle", "seuil": "Crevasse", "planetarium": "Planetarium"}.get(lieu, "Parvis"))
			if not fait("falaise"):
				faits.append("falaise")
	lieu = ""
	for n in $OB1_Falaise.get_children():
		if n is Node3D:
			_places[String(n.name)] = n.transform
	joueur.mort.connect(_recommencer)
	if fait("falaise"):
		_apres()
	else:
		_attente = 1.4
	_trier.call_deferred()


func _poser_a(n: String) -> void:
	var m: Marker3D = $Reprises.get_node(n)
	joueur.global_position = m.global_position
	joueur.reprise = m.global_position
	joueur.orienter(float(m.get_meta("lacet", 0.0)))
	joueur.reset_physics_interpolation()


func _arriver(entree: String) -> void:
	super(entree)
	if entree == "epreuve" and portail:
		(func(): hud.dire("Le Passage est à toi. Un bloc sur la pierre claire, puis un second : les deux n'en font qu'un.", 7.0)).call_deferred()


## Les trois cercles du ciel, pendus sous la coupole. Ils tournent encore.
func _armiller() -> void:
	var h := Node3D.new()
	h.name = "Armilles"
	h.position = Vector3(0, 58.6, -30)
	add_child(h)
	for n in ["armille_a", "armille_b", "armille_c", "armille_etoile"]:
		var m := MeshInstance3D.new()
		m.mesh = load("res://scenes/region/observatoire_pieces/%s.res" % n)
		m.material_override = Bloc.peint()
		h.add_child(m)
		_armilles.append(m)


# --- la falaise saute -----------------------------------------------------------------------
func _charges(k: int) -> Array:
	return $OB1_Falaise.get_children().filter(func(n): return String(n.name).begins_with("Charge%d_" % (k + 1)))


func _allumer(k: int, plus := 1.0) -> void:
	_etage = k
	_plein = DUREES[k] * plus
	_reste = _plein
	_bip = 0.0


func _physics_process(dt: float) -> void:
	super(dt)
	_t += dt
	_bouger_le_ciel()
	_tic -= dt
	if _tic <= 0.0:
		_tic = 0.2
		_montrer_ici()
	var p := joueur.global_position
	if not fait("falaise"):
		_escalader(dt, p)
	elif p.y < 41.0 and p.z > -1.0 and p.x < 18.5 and salle and salle.code == "ob1":
		_ne_pas_plonger(p)


func _bouger_le_ciel() -> void:
	if _armilles.is_empty() or not _armilles[0].is_visible_in_tree():
		return
	_armilles[0].basis = Basis(Vector3.UP, _t * 0.05) * Basis(Vector3.RIGHT, 1.25)
	_armilles[1].basis = Basis(Vector3.UP, -_t * 0.08) * Basis(Vector3.RIGHT, 0.75) * Basis(Vector3.BACK, _t * 0.03)
	_armilles[2].basis = Basis(Vector3.RIGHT, _t * 0.10 + 0.4) * Basis(Vector3.UP, 0.6)
	_armilles[3].rotation.y = _t * 0.2


## Le plus haut étage atteint par Soren, debout.
func _palier(p: Vector3) -> int:
	if p.y > 41.2:
		return 5
	if p.y > 33.0 and p.x < 2.0 and p.y < 34.2:
		return 4
	if p.y > 17.2 and p.y < 19.0 and p.x < -5.8:
		return 3
	if p.y > 10.0 and p.y < 12.4 and p.x < 6.6:
		return 2
	if p.y > 4.2 and p.y < 6.4 and p.x > 12.6:
		return 1
	return 0


func _escalader(dt: float, p: Vector3) -> void:
	if _attente > 0.0:
		# sans l'Ancre ni le Grappin, personne ne monte : la falaise reste tranquille
		if joueur.actif and ancre and joueur.grappin:
			_attente -= dt
			if _attente <= 0.0:
				_commencer()
		return
	if _etage < 0:
		return
	if joueur.au_sol():
		var q := _palier(p)
		if q > _etage:
			var vieux := _etage
			_echecs = 0
			for k in range(vieux, mini(q, 5)):
				_sauter(k, 0.5 + 0.35 * (k - vieux))
			if q < 5:
				_allumer(q)
				_crier(q)
			else:
				_etage = 5
				_reste = 999.0
				_voyant.light_energy = 0.0
				hud.objectif("Encore un saut")
	if p.y > 43.6 and p.z < -0.2 and joueur.au_sol():
		_etage = -1
		_bouquet()
		return
	_ne_pas_plonger(p)
	if _etage >= 5:
		return
	_reste -= dt
	_bruler(dt)
	_canonner(dt)
	if _reste <= 0.0:
		_trop_tard()


## Tomber d'un étage déjà parti : on reprend tout de suite, sans attendre le fond.
func _ne_pas_plonger(p: Vector3) -> void:
	var k := clampi(_etage, 0, 5)
	if fait("falaise"):
		k = 0
		for i in PLANCHERS.size():
			if _ici and _ici.global_position.y > PLANCHERS[i] - 0.5:
				k = i
	if p.y < PLANCHERS[k] - 8.0 and joueur.actif:
		avaler()
		_reste = maxf(_reste, 9.0)


func _commencer() -> void:
	hud.objectif("Ils font sauter la falaise\nMonte")
	Sons.jouer("alerte", -6.0, 0.8)
	_allumer(0)
	_crier(0)
	# le premier coup part tout de suite, à côté : le ton est donné
	for q in [[0.9, Vector3(13, -4, 7)], [1.5, Vector3(-3, 9, 3)], [1.9, Vector3(16, 15, 6)]]:
		_plus_tard(q[0], func(): _boum(q[1], 1.6))


func _crier(k: int) -> void:
	_plus_tard(0.4, func(): joueur.message.emit(CRIS[k], 2.6))


func _plus_tard(t: float, f: Callable) -> void:
	await get_tree().create_timer(t).timeout
	if is_inside_tree() and not en_route:
		f.call()


## La mèche : des étincelles aux charges, un voyant qui bat, un bip de plus en plus pressé.
func _bruler(dt: float) -> void:
	var u := clampf(_reste / _plein, 0.0, 1.0)
	_bip -= dt
	_etinc -= dt
	var l := _charges(_etage)
	if l.is_empty():
		return
	var pres: Node3D = l[0]
	for c in l:
		if c.global_position.distance_to(joueur.global_position) < pres.global_position.distance_to(joueur.global_position):
			pres = c
	_voyant.global_position = pres.global_position + Vector3(0, 1.2, 0.5)
	_voyant.light_energy = move_toward(_voyant.light_energy, 0.0, dt * 9.0)
	if _bip <= 0.0:
		_bip = lerpf(0.11, 1.0, u)
		_voyant.light_energy = 2.4
		Sons.jouer_ici("bip", pres.global_position, lerpf(-2.0, -10.0, u), lerpf(1.35, 0.9, u))
	if _etinc <= 0.0:
		_etinc = 0.09
		var c: Node3D = l.pick_random()
		Etincelles.creer(self, c.global_position + Vector3(-0.6, lerpf(1.1, 0.4, u), 0.4), Color("ffd68a"), 3, 3.0, 0.07)


func _boum(p: Vector3, gros := 2.2) -> void:
	var e := Effets.ici(self)
	ExplosionFigee.souffler(self, p, 1.25 * gros)
	e.debris(p, Vector3(0, 0.5, 1), Color("2c3348"), int(10 * gros), 13.0, 0.24)
	e.fumee(p, Vector3(0, 0.8, 0.6), int(3 * gros), 1.2 * gros, 3.4, 1.5, Color(0.62, 0.50, 0.46))
	e.eclairer(p, FEU, 4.5, 20.0)
	Sons.jouer_ici("explose", p, 7.0, randf_range(0.55, 0.85))
	joueur.secouer(clampf(0.75 - joueur.global_position.distance_to(p) * 0.03, 0.12, 0.6))


## Ça saute aussi devant lui, sur les côtés et au-dessus : jamais sur son chemin, toujours dans sa vue.
func _canonner(dt: float) -> void:
	_prochain -= dt
	if _prochain > 0.0:
		return
	_prochain = randf_range(1.7, 3.3)
	var c := joueur.camera.global_transform
	for essai in 8:
		var d := (-c.basis.z).rotated(Vector3.UP, randf_range(-0.7, 0.7))
		var q := c.origin + Vector3(d.x, clampf(d.y, -0.15, 0.6) + randf_range(-0.05, 0.35), d.z).normalized() * randf_range(10.0, 17.0)
		q.x = clampf(q.x, -16.5, 17.0)
		# contre la paroi, ou dans le vide : une charge lancée d'en bas
		q.z = 1.6 if q.z < 5.0 else clampf(q.z, 11.0, 17.0)
		if q.distance_to(c.origin) > 7.5 and _figee._libre(q, 3.6):
			_boum(q, randf_range(1.5, 2.6))
			ExplosionFigee.projeter(self, q, 5, 1.5, 9.0)
			return


func _sauter(k: int, delai := 0.4) -> void:
	var l := _charges(k)
	for i in l.size():
		var c: Node3D = l[i]
		_plus_tard(delai + 0.22 * i, func():
			_boum(c.global_position + Vector3(0, 0.6, 0.3))
			c.visible = false)
	_plus_tard(delai + 0.15, func():
		for n: String in TOMBE[k]:
			_lacher($OB1_Falaise.get_node(n))
		# ce que le souffle arrache monte d'en bas, et passe devant lui
		ExplosionFigee.projeter(self, Vector3(joueur.global_position.x, PLANCHERS[k] - 2.0, 6.0), 12, 9.0, 21.0)
		Sons.jouer("eboule", -2.0, 0.8))


## Un morceau de falaise, ou un échafaudage : il se détache, bascule, et tombe.
func _lacher(n: Node3D) -> void:
	if n is StaticBody3D:
		n.collision_layer = 0
	var t := create_tween().set_parallel()
	_chutes[n] = t
	var a: Transform3D = _places[String(n.name)]
	var g := randf_range(-0.9, 0.9)
	t.tween_method(func(u: float):
		n.position = a.origin + Vector3(g * 2.0 * u, -34.0 * u * u, 5.0 * u)
		n.basis = a.basis * Basis(Vector3.RIGHT, 1.7 * u) * Basis(Vector3.BACK, g * u), 0.0, 1.0, 1.9)
	t.chain().tween_callback(func(): n.visible = false)


func _remettre(k: int) -> void:
	for n: String in TOMBE[k]:
		var q: Node3D = $OB1_Falaise.get_node(n)
		if _chutes.has(q):
			(_chutes[q] as Tween).kill()
			_chutes.erase(q)
		q.transform = _places[n]
		q.visible = true
		if q is StaticBody3D and not n.begins_with("Echafaud"):
			q.collision_layer = 1
	for c in _charges(k):
		c.visible = true


## La mèche a gagné : l'étage part avec Soren dessus. On le reprend, avec un peu plus de temps.
func _trop_tard() -> void:
	var k := _etage
	_etage = -1
	_voyant.light_energy = 0.0
	_boum(joueur.global_position + Vector3(0, 0.3, -1.0), 2.6)
	_sauter(k, 0.05)
	joueur.pousser(Vector3(0, 7, 6), 14.0)
	joueur.secouer(0.9)
	await get_tree().create_timer(1.0).timeout
	if not is_inside_tree() or en_route:
		return
	_echecs += 1
	avale = true
	joueur.reapparaitre("")
	avale = false
	_reprendre_a(k)


func _reprendre_a(k: int) -> void:
	await get_tree().create_timer(1.0).timeout          # le temps que tout soit tombé
	if not is_inside_tree() or en_route or fait("falaise"):
		return
	_remettre(k)
	_poser_a("Etage%d" % k)
	_ici = $Reprises.get_node("Etage%d" % k)
	_allumer(k, 1.0 + 0.35 * mini(_echecs, 4))
	hud.dire("La mèche est rallumée. Cette fois, tu sais où aller." if _echecs < 3 else "Prends ton temps : la mèche est plus longue.", 2.6)


## Vaincu pendant l'escalade : l'étage recommence.
func _recommencer() -> void:
	if avale or fait("falaise") or _etage < 0:
		return
	var k := mini(_etage, 4)
	_etage = -1
	_echecs += 1
	_reprendre_a(k)


## Le bouquet : tout ce qui reste part d'un coup. Le souffle retourne Soren, il voit le feu monter. Et s'arrêter.
func _bouquet() -> void:
	faire("falaise")
	hud.objectif("")
	joueur.message.emit("« TOUT ! Fais TOUT sauter ! »", 1.6)
	await get_tree().create_timer(0.9).timeout
	if not is_inside_tree():
		return
	Sons.jouer("explose", 2.0, 0.5)
	joueur.secouer(1.0)
	joueur.actif = false
	joueur.velocity = Vector3.ZERO
	var de := joueur.global_position
	var vers := Vector3(clampf(de.x, -4.0, 6.0), 44.02, -7.6)
	var l0 := joueur.tete.rotation.y
	var h0 := joueur.camera.rotation.x
	var t := create_tween()
	t.tween_method(func(u: float):
		joueur.global_position = de.lerp(vers, u) + Vector3(0, sin(u * PI) * 0.7, 0)
		joueur.orienter(lerp_angle(l0, PI + atan2(1.5 - vers.x, 22.0), u), lerpf(h0, 0.13, u)), 0.0, 1.0, 0.55).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	for i in 6:
		_boum(Vector3(randf_range(-13, 13), 38.0 + 1.6 * i, 9.0), 2.6)
		await get_tree().create_timer(0.09).timeout
		if not is_inside_tree():
			return
	joueur.secouer(1.2)
	Sons.jouer("explose", 3.0, 0.42)
	Sons.jouer("eboule", 2.0, 0.6)
	_figee.partir()
	await get_tree().create_timer(0.74).timeout
	if not is_inside_tree():
		return
	# le temps hésite, comme le jour du crash
	Sons.jouer("fige", 0.0, 0.5)
	for n in $OB1_Falaise.get_children():
		if String(n.name).begins_with("Echafaud") or String(n.name).begins_with("Charge"):
			n.visible = false
	_retenir(true)
	_taire()
	await get_tree().create_timer(1.5).timeout
	if not is_inside_tree():
		return
	joueur._libre = joueur.global_position
	joueur.actif = true
	await get_tree().create_timer(1.6).timeout
	if not is_inside_tree():
		return
	_apres()
	hud.dire("L'explosion s'est arrêtée. Elle est encore là, en l'air.", 5.0)
	await get_tree().create_timer(6.0).timeout
	if not is_inside_tree():
		return
	_retenir(false)
	if salle and salle.code == "ob2":
		hud.objectif("L'Observatoire brisé\nPersonne")


## Les pierres qui tombaient s'arrêtent aussi, le temps que tout se taise.
func _retenir(oui: bool) -> void:
	for n in $OB1_Falaise.get_children():
		if n is BlocChute:
			n.set_physics_process(not oui)


## Plus un bruit. Puis le vent revient, tout bas.
func _taire() -> void:
	var t := create_tween()
	t.tween_property(Sons.ambiance, "volume_db", -60.0, 0.12)
	t.tween_interval(5.0)
	t.tween_property(Sons.ambiance, "volume_db", _fond()[1], 7.0)


## La falaise telle qu'elle est restée : les corniches tiennent encore, au milieu de l'explosion.
func _apres() -> void:
	_figee.deja()
	_etage = -1
	_voyant.light_energy = 0.0
	for k in 5:
		_remettre(k)
	for n in $OB1_Falaise.get_children():
		if String(n.name).begins_with("Echafaud") or String(n.name).begins_with("Charge"):
			n.visible = false
	for n in ["Habits/detail_falaise_fils"]:
		if has_node(n):
			get_node(n).visible = false
	if not has_node("Solitude"):
		var s := Solitude.new()
		s.name = "Solitude"
		s.sec = true
		add_child(s)


## Une fois la falaise passée, le lieu est à Soren seul : la visière ne dit plus rien d'elle-même.
func discret() -> bool:
	return false


# --- les lentilles --------------------------------------------------------------------------
func _aligner() -> void:
	faire("lentilles")
	$OB3_Lentilles/Cristal.ouvrir()
	hud.dire("Le sol s'ouvre comme un œil.", 3.5)
	await get_tree().create_timer(3.0).timeout
	if not is_inside_tree():
		return
	$OB4_Planetarium/Globe.allumer()
	var t: Terminal = $OB4_Planetarium/Terminal
	t.visible = true
	t.process_mode = Node.PROCESS_MODE_INHERIT
	hud.objectif("La lumière descend sous la salle\nSuis-la : elle retient la chute")


func _terminal(t: Terminal) -> void:
	if t.epreuve == "portail" and portail:
		hud.dire("Le Passage est déjà à toi. Le terminal reste tiède.", 4.0)
		return
	super(t)


# --- ce qu'on dessine : selon l'endroit, on oublie ce qu'on ne peut pas voir ------------------
const VOIT := {
	"falaise": ["0", "1", "2", "loin", "haut_dehors"],
	"dehors": ["0", "1", "2", "3", "6", "loin", "haut_dehors", "salle"],
	"salle": ["1", "2", "3", "4", "loin", "salle", "plan"],
	"plan": ["3", "4", "5", "7", "plan", "creve"],
	"creve": ["4", "5", "plan", "creve"],
	"escalier": ["2", "4", "7", "plan", "haut_dehors"],
	"vis": ["2", "6", "loin", "haut_dehors"],
}


func _trier() -> void:
	for n in find_children("*", "Node3D", true, false):
		if joueur.is_ancestor_of(n) or not (n is GeometryInstance3D or n is OmniLight3D or n is Lentille or n is CristalPuits or n is GrandSeuil or n is BlocChute):
			continue
		var g := _a_qui(n)
		if g != "":
			_groupes[n] = g


func _a_qui(n: Node3D) -> String:
	var nom := String(n.name)
	var par := String(n.get_parent().name)
	if par.begins_with("Roche_"):
		return par.substr(6)
	if n is Lentille or n is CristalPuits or par == "Armilles" or nom.begins_with("Voute") and n is BlocChute:
		return "salle"
	if n is GrandSeuil:
		return "creve"
	if par == "Lointain" or nom == "Desert":
		return "loin"
	if par == "Habits" or n.get_parent().get_parent() and String(n.get_parent().get_parent().name) == "Habits":
		for q in [["salle", "salle"], ["plan", "plan"], ["contrepoids", "plan"], ["reserve", "plan"], ["crevasse", "creve"], ["escalier", "7"], ["parvis", "haut_dehors"], ["facade", "haut_dehors"], ["falaise", "0"], ["guetteur", "0"], ["astronome", "salle"], ["vis", "6"], ["dalles", "creve"]]:
			if nom.get_slice("_", 1) == q[0]:
				return q[1]
		return ""
	if nom.begins_with("Lampe") and n is OmniLight3D:
		return _endroit(n.global_position).replace("falaise", "0").replace("dehors", "haut_dehors").replace("escalier", "7").replace("vis", "6")
	return ""


func _endroit(p: Vector3) -> String:
	var r := Vector2(p.x, p.z + 30.0).length()
	if p.x > 12.8 and p.y < 42.5 and p.z < -19.0:
		return "creve"
	if r < 13.3 and p.y < 43.6:
		return "plan"
	if p.y < 32.5 and p.z < -39.0 and p.y > 26.0:
		return "plan"
	if r < 13.6 and p.y > 43.5 or p.x < -14.0 and p.y > 54.0 and p.z < -26.0:
		return "salle"
	if p.x > 19.5 and p.z > -9.0 and p.y < 43.0:
		return "vis"
	if p.z < -1.5 and p.y < 43.2:
		return "escalier"
	if p.y > 40.8:
		return "dehors"
	return "falaise"


func _montrer_ici() -> void:
	var c := get_viewport().get_camera_3d()
	var o := _endroit(c.global_position - Vector3(0, 1.4, 0) if c else joueur.global_position)
	if o == _ou:
		return
	_ou = o
	var v: Array = VOIT[o]
	for n in _groupes:
		if is_instance_valid(n):
			n.visible = _groupes[n] in v
