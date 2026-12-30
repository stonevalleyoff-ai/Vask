class_name Nids
extends Canyon
## Les Nids : la falaise, les aiguilles au-dessus des nuages, le Grappin, et l'escalier que Maar fait sauter.
## Le décor vient de outils/nids.py. Personne n'y vit, à part les bêtes (voir Nichee).

## L'escalier des nuées : la première marche, et son cap au départ (en degrés, 90 : le nord).
@export var pied := Vector3(4, 40, -1.4)
const MARCHES := 66
## Celles qui restent après l'explosion.
const RESTE := 3
## Celles où l'on peut marcher avant.
const SOLIDES := 13
const LEVEE := 0.62
const PAS := 2.36
## Les plus proches sont détaillées ; les autres, plus haut dans le ciel, sont toutes simples.
const PROCHES := 18
## Depuis l'écran de départ : « grappin » commence à la tour, avec le Grappin.
static var lieu := ""
var _mm: Array[MultiMesh] = []
var _places: Array[Transform3D] = []
var _chute: Array[Dictionary] = []
var _tombe := -1.0
var _corps: Array[StaticBody3D] = []
var _charges: MultiMeshInstance3D
var _ici: Marker3D
var _premier := true


func _ready() -> void:
	var direct := essai == nom_zone
	super()
	_escalier()
	if fait("escalier"):
		_sans_escalier()
	if direct:
		joueur.bottes = true
		donner_ancre()
		joueur.orienter(0.0)
		if lieu == "grappin":
			var m: Marker3D = $Reprises/Tour
			joueur.global_position = m.global_position
			joueur.reprise = m.global_position
			joueur.orienter(m.get_meta("lacet", 0.0))
			joueur.reset_physics_interpolation()
			joueur.donner_grappin()
			_expliquer.call_deferred()
	lieu = ""
	_conseiller()
	var o := get_node_or_null("Objets/Grappin") as Objet
	if o and joueur.grappin:
		o.queue_free()
	elif o:
		# on montre l'outil lui-même : le dévidoir du fileur
		var d: MeshInstance3D = o.get_node("Dessin")
		d.mesh = load("res://scenes/region/nids_pieces/devidoir.res")
		d.material_override = Bloc.peint()
		d.scale = Vector3.ONE * 1.1
		o.pris.connect(func(_o): _expliquer())


func _expliquer() -> void:
	_conseiller()
	hud.objectif("Le Grappin est à toi\nRegarde un anneau d'or, puis appuie sur Grappin")


## Avec le Grappin, on ne monte plus par l'ouest.
func _conseiller() -> void:
	if joueur.grappin:
		$Salles/ND1.conseil = "D'anneau en anneau, vers le grand escalier" if not fait("escalier") else "D'anneau en anneau"


func _physics_process(dt: float) -> void:
	super(dt)
	# après une chute, on reprend au dernier endroit sûr où Soren s'est tenu, et pas au début de la salle
	if joueur.au_sol():
		for m: Marker3D in $Reprises.get_children():
			var d := m.global_position - joueur.global_position
			if m != _ici and absf(d.y) < 1.8 and Vector2(d.x, d.z).length() < float(m.get_meta("rayon", 5.0)):
				_ici = m
				break
	if _ici:
		joueur.reprise = _ici.global_position
		joueur.reprise_lacet = _ici.get_meta("lacet", 0.0)
	if _premier and joueur.grappin and joueur.grappin.tient():
		_premier = false
		joueur.message.emit("Le joystick donne de l'élan. Saute pour lâcher, quand tu remontes.", 4.0)
	if _tombe < 0.0 and not fait("escalier") and joueur.actif:
		var p := joueur.global_position
		if p.y > pied.y + LEVEE * 3.0 and p.distance_to(_places[4].origin) < 4.0:
			_rien_de_personnel()


# --- l'escalier des nuées --------------------------------------------------------------------
## Il part vers le nord, tourne vers l'ouest, et se perd dans le ciel.
func _escalier() -> void:
	var p := pied
	var cap := PI / 2.0
	for i in MARCHES:
		_places.append(Transform3D(Basis(Vector3.UP, cap - PI / 2.0), p))
		cap += deg_to_rad(0.35 + i * 0.045)
		p += Vector3(cos(cap), 0, -sin(cap)) * PAS + Vector3(0, LEVEE, 0)
	var ou := AABB(Vector3(-170, -40, -190), Vector3(240, 150, 240))
	for nom: String in ["marche", "marche_loin"]:
		var m := MultiMesh.new()
		m.transform_format = MultiMesh.TRANSFORM_3D
		m.mesh = load("res://scenes/region/nids_pieces/%s.res" % nom)
		m.instance_count = PROCHES if nom == "marche" else MARCHES - PROCHES
		var n := MultiMeshInstance3D.new()
		n.name = "Marches" if nom == "marche" else "MarchesLoin"
		n.multimesh = m
		n.material_override = Bloc.peint()
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.custom_aabb = ou
		add_child(n)
		_mm.append(m)
	for i in MARCHES:
		_marche(i, _places[i])
	for i in SOLIDES:
		var c := StaticBody3D.new()
		var f := CollisionShape3D.new()
		f.shape = BoxShape3D.new()
		f.shape.size = Vector3(5.0, 0.5, 2.3)
		f.position.y = -0.25
		c.add_child(f)
		c.transform = _places[i]
		add_child(c)
		_corps.append(c)
	# les paquets de la Main Noire, attachés sous les marches
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = load("res://scenes/region/pirates/dynamite.res")
	mm.instance_count = 9
	for i in mm.instance_count:
		var t := _places[i * 3 + 4]
		mm.set_instance_transform(i, t * Transform3D(Basis(Vector3.UP, PI / 2.0).scaled(Vector3.ONE * 1.5), Vector3(-1.7 if i % 2 else 1.7, 0.22, 0.7)))
	_charges = MultiMeshInstance3D.new()
	_charges.multimesh = mm
	_charges.material_override = Bloc.peint()
	_charges.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_charges.custom_aabb = ou
	add_child(_charges)


func _marche(i: int, t: Transform3D) -> void:
	if i < PROCHES:
		_mm[0].set_instance_transform(i, t)
	else:
		_mm[1].set_instance_transform(i - PROCHES, t)


func _reste_trois() -> void:
	_mm[0].visible_instance_count = RESTE
	_mm[1].visible_instance_count = 0


func _sans_escalier() -> void:
	_reste_trois()
	_charges.visible = false
	for i in range(RESTE, _corps.size()):
		_corps[i].queue_free()
	_corps.resize(RESTE)


## Maar le fait sauter sous ses yeux, du haut vers le bas.
func _rien_de_personnel() -> void:
	_tombe = 0.0
	Sons.jouer("radio1", -4.0)
	for i in 3:
		Sons.jouer("bip", -4.0, 1.2)
		await get_tree().create_timer(0.35).timeout
	hud.dire("Maar, à la radio : « Rien de personnel. »", 5.0)
	await get_tree().create_timer(1.1).timeout
	faire("escalier")
	_charges.visible = false
	for i in range(MARCHES - 1, RESTE - 1, -1):
		_chute.append({"i": i, "t": -(MARCHES - 1 - i) * 0.048, "p": _places[i].origin, "b": _places[i].basis, "v": Vector3.ZERO, "w": Vector3.ZERO, "parti": false})


func _process(dt: float) -> void:
	if _chute.is_empty():
		return
	var finie := true
	var e := Effets.ici(self)
	for c in _chute:
		c.t += dt
		if c.t < 0.0:
			finie = false
			continue
		if not c.parti:
			c.parti = true
			c.v = Vector3(randf_range(-3, 3), randf_range(1.0, 6.0), randf_range(-3, 3))
			c.w = Vector3(randf_range(-2.2, 2.2), randf_range(-1, 1), randf_range(-2.2, 2.2))
			var pres := joueur.global_position.distance_to(c.p)
			if c.i % 3 == 0 or pres < 25.0:
				e.impact(c.p, Vector3.UP, Color(1.0, 0.55, 0.2), 2.6, Color("dccfb4"), false)
				e.fumee(c.p, Vector3.UP, 5, 2.4, 3.0, 1.8, Color(0.95, 0.88, 0.76))
			if c.i % 4 == 0 or pres < 14.0:
				Sons.jouer_ici("explose", c.p, 10.0, randf_range(0.6, 0.85))
				joueur.secouer(clampf(14.0 / maxf(pres, 8.0), 0.12, 0.8))
			if c.i < _corps.size():
				_corps[c.i].queue_free()
			if c.i == MARCHES - 9:
				$Nichee.effrayer()
		c.v.y -= 13.0 * dt
		c.p += c.v * dt
		c.b = Basis.from_euler(c.w * dt) * c.b
		if c.p.y > -8.0:
			finie = false
			_marche(c.i, Transform3D(c.b, c.p))
		else:
			_marche(c.i, Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3(0, -40, 0)))
	if finie:
		_chute.clear()
		_corps.resize(RESTE)
		_reste_trois()
		hud.objectif("L'escalier est tombé\nLa ville est hors d'atteinte par ici")
