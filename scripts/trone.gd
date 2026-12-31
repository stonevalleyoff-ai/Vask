class_name Trone
extends Canyon
## Le Trône du Géant : l'escalier à sa taille, l'arène au-dessus des nuages, le combat, et la deuxième clé. Le décor vient de outils/trone.py.

const DORE := Color("ffd873")
## Depuis l'écran de départ : « geant » commence devant lui.
static var lieu := ""
var _geant: Geant
var _bords: Array[Node3D] = []
var _tombe := 0.0                     # 0 : les bords sont en place, 1 : ils sont tombés
var _veut := 0.0
var _fils: StaticBody3D
var _fils_mat: StandardMaterial3D
var _tendus := false
var _haut := true
var _niche := false


func _ready() -> void:
	var direct := essai == nom_zone
	super()
	_geant = $TR3_Arene/Geant
	for k in 10:
		_bords.append(get_node("TR3_Arene/Bord%d" % (k + 1)))
	_tendre()
	if direct:
		joueur.bottes = true
		donner_ancre()
		joueur.donner_grappin()
		if lieu == "geant":
			joueur.global_position = Vector3(0, 0.2, 11.0)
			joueur.reprise = joueur.global_position
			joueur.orienter(0.0)
			joueur.reset_physics_interpolation()
	lieu = ""
	# tomber dans le vide ne fait pas tout recommencer : seule une vraie défaite le fait
	joueur.mort.connect(func():
		if not avale:
			_geant.souffler())
	_geant.temps.connect(func(k: int):
		hud.objectif("Le Géant de pierre\n" + ("Retiens sa main avec l'Ancre, tire dans son cœur" if k == 2 else "Son cœur est à nu. Saute le trait de lumière")))
	_geant.cede.connect(_cede)
	_geant.offre.connect(_offrir)
	_geant.bords.connect(func(t: bool): _veut = 1.0 if t else 0.0)
	if fait("geant"):
		_geant.deja_vaincu()
		if not "CleCoeur2" in _pris_noms:
			_poser_cle.call_deferred(_geant.to_global(Vector3(1.2, 1.3, -7.8)))


## Des fils d'or tendus entre l'arène et l'escalier : on n'en sort pas pendant le combat.
func _tendre() -> void:
	_fils = StaticBody3D.new()
	_fils.collision_layer = 0
	_fils.collision_mask = 0
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = Vector3(26, 14, 0.5)
	f.position = Vector3(0, 6, 13.3)
	_fils.add_child(f)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = BoxMesh.new()
	mm.mesh.size = Vector3(0.05, 1.0, 0.05)
	mm.instance_count = 34
	for i in 34:
		var x := -11.0 + i * 22.0 / 33.0
		mm.set_instance_transform(i, Transform3D(Basis(Vector3.BACK, 0.05 * sin(i * 2.1)).scaled(Vector3(1, 13.0 + 2.0 * sin(i * 1.3), 1)), Vector3(x, 4.6, 13.3 + 0.12 * sin(i * 3.7))))
	var m := MultiMeshInstance3D.new()
	m.name = "Fils"
	m.multimesh = mm
	_fils_mat = AnimeOs.voile(Color(DORE, 0.0))
	m.material_override = _fils_mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_fils.add_child(m)
	add_child(_fils)


func _physics_process(dt: float) -> void:
	super(dt)
	var p := joueur.global_position
	if _geant.etat == Geant.Etat.DORT and ancre and joueur.actif and joueur.au_sol() and absf(p.y) < 1.0 and Vector2(p.x, p.z).length() < 9.5:
		_geant.reveiller()
		joueur.reprise = Vector3(0, 0.1, 7.4)
		joueur.reprise_lacet = 0.0
		hud.objectif("Le Géant de pierre\nBrise les sceaux d'or de ses poignets")
		_ranger_les_pierres(true)
	var veut := _geant.etat != Geant.Etat.DORT and _geant.etat < Geant.Etat.CEDE
	if veut != _tendus and (not veut or p.z < 12.6):
		_tendus = veut
		_fils.collision_layer = 1 if veut else 0
		Sons.jouer("chaine", -8.0, 1.4 if veut else 1.0)
	_fils_mat.albedo_color.a = move_toward(_fils_mat.albedo_color.a, 0.55 if _tendus else 0.0, dt * 0.8)
	(_fils.get_node("Fils") as Node3D).visible = _fils_mat.albedo_color.a > 0.01
	if _tombe != _veut:
		_bouger_les_bords(dt)
	# du bas de l'escalier, la dernière marche cache toute l'arène : on ne la dessine pas
	var haut := p.y > -4.3 or p.z < 14.0
	if haut != _haut:
		_haut = haut
		for n in ["TR3_Arene", "Habits/grand_trone", "Habits/fixe_niche"]:
			var q := get_node_or_null(n) as Node3D
			if q:
				q.visible = haut
	# de la niche, derrière sa tête, on ne voit plus l'escalier
	var niche := p.z < -31.0 and p.y > 8.0
	if niche != _niche:
		_niche = niche
		for n in ["TR2_Escalier", "Habits/grand_marches_0", "Habits/grand_marches_1", "Habits/grand_marches_2"]:
			var q := get_node_or_null(n) as Node3D
			if q:
				q.visible = not niche


## Pendant le combat, l'Ancre ne doit viser que lui : les pierres de l'escalier se taisent.
func _ranger_les_pierres(oui: bool) -> void:
	for n in $TR2_Escalier.get_children():
		if n is BlocChute:
			n.visible = not oui
			n.process_mode = Node.PROCESS_MODE_DISABLED if oui else Node.PROCESS_MODE_INHERIT
			if oui:
				n.remove_from_group("ancrables")
			else:
				n.add_to_group("ancrables")


## Les bords tombent l'un après l'autre, et reviennent en remontant du vide quand il s'est calmé.
func _bouger_les_bords(dt: float) -> void:
	_tombe = move_toward(_tombe, _veut, dt / (2.2 if _veut > 0.5 else 3.4))
	for k in 10:
		var b := _bords[k]
		var d := float((k * 7) % 10) / 10.0 * 0.45
		var u := clampf((_tombe - d) / 0.55, 0.0, 1.0)
		var a := b.rotation.y
		b.position = Vector3(cos(a), 0, -sin(a)) * u * 2.0 + Vector3(0, -42.0 * u * u, 0)
		b.rotation.z = -0.5 * u
		b.visible = u < 0.98
		(b as StaticBody3D).collision_layer = 1 if u < 0.05 else 0
	if _tombe == _veut:
		Sons.jouer("eboule", -6.0, 0.7)


func _cede(_p: Vector3) -> void:
	faire("geant")
	hud.objectif("Le Géant a baissé les bras")
	_ranger_les_pierres(false)


func _offrir(p: Vector3) -> void:
	hud.objectif("Il ouvre la main. Prends la clé")
	_poser_cle(p)
	Etincelles.creer(self, p, DORE, 30, 4.0, 0.12)
	Sons.jouer("scan", -4.0, 0.7)


func _poser_cle(p: Vector3) -> void:
	var o: Objet = OBJET.instantiate()
	o.name = "CleCoeur2"
	o.genre = Objet.Genre.CLE
	o.texte = "Deuxième clé du Cœur. Il ne l'a pas perdue : il l'a donnée."
	o.position = p
	o.pris.connect(_pris)
	$Objets.add_child(o)


func _pris(o: Objet) -> void:
	super(o)
	if o.genre != Objet.Genre.CLE:
		return
	if _geant.etat == Geant.Etat.OFFRE:
		_geant.veiller()
	await get_tree().create_timer(5.0).timeout
	for l in [
		["Maar : « Deux. Tu vas plus vite que mes équipes. »", 4.0],
		["Maar : « Il t'a ouvert la main ? Moi, il m'a ouvert la jambe. »", 4.6],
		["Maar : « Garde-les bien au chaud, Soren. Toutes les deux. »", 4.6],
	]:
		if not is_inside_tree():
			return
		Sons.jouer("scan", -14.0, 0.6)
		hud.dire(l[0], l[1])
		await get_tree().create_timer(l[1] + 0.4).timeout
	if is_inside_tree():
		hud.objectif("Sa main attend encore. Elle monte si on s'y tient")
