class_name PetitOume
extends Node3D
## Un Oumé : petit, oreilles couchées, museau fin, robe raide, menton haut, et un grand disque d'or derrière la tête. Première allure, à valider.
## « fantome » : un souvenir de lumière, visible seulement avec la Mémoire. « fige » : en chair, il ne bouge que si le temps des Oumé tourne.

signal geste(i: int)
@export_enum("fantome", "fige") var genre := "fantome"
@export var chemin := PackedVector3Array()   # dans le repère du parent
@export var vitesse := 2.6
@export var pause := 0.0              # arrêt à chaque étape, avec un geste
@export var boucle := true
@export var paroles := PackedStringArray()
var _s := 0                           # étape visée
var _attente := 0.0
var _pas := 0.0
var _corps: Node3D
var _bras: Array[Node3D] = []
var _dit := 0
var _silence := 0.0
var _depart: Transform3D
static var _souvenir: ShaderMaterial


func _ready() -> void:
	add_to_group("oumes")
	add_to_group("remise")
	_depart = transform
	_corps = _modele(genre == "fantome")
	add_child(_corps)
	_bras = [_corps.get_node("BrasG"), _corps.get_node("BrasD")]
	if genre == "fantome":
		visible = false
	else:
		var s := StaticBody3D.new()
		var f := CollisionShape3D.new()
		f.shape = CapsuleShape3D.new()
		f.shape.radius = 0.28
		f.shape.height = 1.1
		f.position.y = 0.55
		s.add_child(f)
		s.add_to_group("lisse")
		add_child(s)


static func voile() -> ShaderMaterial:
	if _souvenir == null:
		_souvenir = ShaderMaterial.new()
		_souvenir.shader = load("res://shaders/souvenir.gdshader")
	return _souvenir


static func _dessine(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
	m.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	m.roughness = 0.6
	m.rim_enabled = true
	m.rim = 0.35
	return m


static func _modele(fantome: bool) -> Node3D:
	var n := Node3D.new()
	var tissu: Material = voile() if fantome else _dessine(Color("234a66"))
	var or_: Material = voile() if fantome else _dessine(Color("d8a24a"))
	var poil: Material = voile() if fantome else _dessine(Color("8c6f60"))
	var clair: Material = voile() if fantome else _dessine(Color("cdb594"))
	var oeil: Material = Portail._lueur(Color("fff3c4") if fantome else Color("7ff0d8"))
	var poser := func(m: Mesh, mat: Material, t: Transform3D, p: Node3D = n) -> MeshInstance3D:
		var i := MeshInstance3D.new()
		i.mesh = m
		i.material_override = mat
		i.transform = t
		if fantome:
			i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		p.add_child(i)
		return i
	# la robe, en cloche, et son col raide
	poser.call(Terminal._tourne([[0.0, 0.03], [0.27, 0.03], [0.275, 0.09], [0.19, 0.36], [0.145, 0.58], [0.135, 0.68], [0.0, 0.70]]), tissu, Transform3D())
	poser.call(Terminal._tourne([[0.265, 0.05], [0.292, 0.065], [0.284, 0.115], [0.250, 0.135]]), or_, Transform3D())
	poser.call(Terminal._tourne([[0.138, 0.57], [0.160, 0.58], [0.215, 0.73], [0.185, 0.735]]), or_, Transform3D())
	poser.call(Terminal._tourne([[0.140, 0.43], [0.182, 0.43], [0.170, 0.47], [0.140, 0.47]]), or_, Transform3D())
	# la parure : un grand disque d'or porté derrière la tête, pour qu'on le remarque de loin
	var disque := TorusMesh.new()
	disque.inner_radius = 0.30
	disque.outer_radius = 0.36
	disque.rings = 26
	disque.ring_segments = 6
	poser.call(disque, or_, Transform3D(Basis(Vector3.RIGHT, PI / 2.0 - 0.10), Vector3(0, 0.98, 0.17)))
	for i in 5:
		var a := lerpf(0.25, PI - 0.25, i / 4.0)
		poser.call(Terminal._tourne([[0.0, 0.0], [0.028, 0.02], [0.018, 0.11], [0.0, 0.13]]), or_, Transform3D(Basis(Vector3.BACK, a - PI / 2.0), Vector3(cos(a) * 0.34, 0.98 + sin(a) * 0.34, 0.17)))
	# la tête, un peu levée : le menton haut
	var tete := Node3D.new()
	tete.position = Vector3(0, 0.86, 0)
	tete.rotation.x = 0.16
	n.add_child(tete)
	var boule := SphereMesh.new()
	boule.radius = 0.5
	boule.height = 1.0
	boule.radial_segments = 16
	boule.rings = 10
	# un visage étroit : front haut, museau court et fin, paupières tombantes
	poser.call(boule, poil, Transform3D(Basis.from_scale(Vector3(0.315, 0.36, 0.33)), Vector3(0, 0.01, 0)), tete)
	poser.call(boule, poil, Transform3D(Basis.from_scale(Vector3(0.25, 0.24, 0.26)), Vector3(0, 0.13, 0.03)), tete)
	poser.call(boule, clair, Transform3D(Basis.from_scale(Vector3(0.125, 0.115, 0.22)), Vector3(0, -0.055, -0.135)), tete)
	poser.call(boule, clair, Transform3D(Basis.from_scale(Vector3(0.20, 0.15, 0.20)), Vector3(0, -0.105, -0.06)), tete)
	poser.call(boule, tissu, Transform3D(Basis.from_scale(Vector3(0.042, 0.030, 0.035)), Vector3(0, -0.028, -0.24)), tete)
	poser.call(boule, or_, Transform3D(Basis.from_scale(Vector3(0.045, 0.075, 0.03)), Vector3(0, 0.155, -0.105)), tete)
	for s: float in [-1.0, 1.0]:
		poser.call(boule, oeil, Transform3D(Basis.from_scale(Vector3(0.070, 0.060, 0.04)), Vector3(s * 0.085, 0.028, -0.135)), tete)
		poser.call(boule, poil, Transform3D(Basis(Vector3.BACK, s * 0.22) * Basis.from_scale(Vector3(0.105, 0.055, 0.07)), Vector3(s * 0.085, 0.060, -0.132)), tete)
		# de petites oreilles en pointe, couchées sur les côtés
		var b := Basis(Vector3.BACK, -s * 1.25) * Basis(Vector3.RIGHT, 0.35)
		poser.call(boule, poil, Transform3D(b * Basis.from_scale(Vector3(0.10, 0.23, 0.06)), Vector3(s * 0.205, 0.075, 0.03)), tete)
		poser.call(boule, clair, Transform3D(b * Basis.from_scale(Vector3(0.055, 0.15, 0.035)), Vector3(s * 0.205, 0.072, 0.008)), tete)
		var bras := Node3D.new()
		bras.name = "BrasG" if s < 0.0 else "BrasD"
		bras.position = Vector3(s * 0.175, 0.60, 0)
		n.add_child(bras)
		poser.call(boule, tissu, Transform3D(Basis(Vector3.BACK, s * 0.28) * Basis.from_scale(Vector3(0.13, 0.34, 0.13)), Vector3(s * 0.05, -0.13, 0)), bras)
		poser.call(boule, poil, Transform3D(Basis.from_scale(Vector3(0.085, 0.09, 0.085)), Vector3(s * 0.10, -0.30, 0)), bras)
	return n


func remise() -> void:
	transform = _depart
	_s = 0
	_attente = 0.0


## Les fantômes reprennent toujours leur trajet du début quand le souvenir s'ouvre.
func epoque(passe: bool) -> void:
	if genre != "fantome":
		return
	remise()
	_silence = 1.2 + 2.0 * randf()
	if passe and not chemin.is_empty():
		position = chemin[0]
		_s = 1 if chemin.size() > 1 else 0
		_attente = pause
		if pause > 0.0:
			geste.emit(0)
	visible = passe


func _physics_process(dt: float) -> void:
	var k := (1.0 if visible else 0.0) if genre == "fantome" else MoteurTemps.k
	_silence -= dt
	if k <= 0.0:
		return
	dt *= k
	var marche := false
	if _attente > 0.0:
		_attente -= dt
	elif chemin.size() > 1 and _s >= 0:
		var d := chemin[_s] - position
		if d.length() < vitesse * dt + 0.01:
			position = chemin[_s]
			_attente = pause
			if pause > 0.0:
				geste.emit(_s)
			_s = (_s + 1) % chemin.size() if boucle or _s + 1 < chemin.size() else -1
		else:
			position += d.normalized() * vitesse * dt
			marche = true
			if Vector2(d.x, d.z).length() > 0.05:
				rotation.y = lerp_angle(rotation.y, atan2(-d.x, -d.z), 1.0 - exp(-9.0 * dt))
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if genre == "fantome" and j and not paroles.is_empty() and _silence <= 0.0 and j.get_parent() is Region and j.global_position.distance_to(global_position) < 7.5:
		# un souvenir ne voit pas Soren : il parle à quelqu'un d'autre
		var t := paroles[_dit % paroles.size()]
		_dit += 1
		_silence = 3.2 + t.length() * 0.045 + randf() * 1.5
		j.message.emit("« %s »" % t if (j.get_parent() as Region).langue else "« Sou-la ti né… »", 2.4 + t.length() * 0.03)
		Repetiteur.syllabes(self, "ti-sou-la-né", 1.05 + 0.25 * fmod(absf(global_position.x), 1.0), -6.0)
	if genre == "fige" and j and not paroles.is_empty():
		var d := j.global_position - global_position
		if d.length() < 3.4:
			rotation.y = lerp_angle(rotation.y, atan2(-d.x, -d.z), 1.0 - exp(-6.0 * dt))
			marche = false
			if _silence <= 0.0 and MoteurTemps.k > 0.8:
				j.message.emit(paroles[_dit], 3.6)
				_dit = (_dit + 1) % paroles.size()
				_silence = 5.0
	# petits pas pressés
	if marche:
		_pas += dt * vitesse * 4.6
	_corps.position.y = 0.045 * absf(sin(_pas))
	_corps.rotation.z = 0.05 * sin(_pas)
	var leve := 1.0 if _attente > pause * 0.35 and pause > 0.0 else 0.0
	_bras[0].rotation.x = 0.5 * sin(_pas) if marche else lerpf(_bras[0].rotation.x, 0.0, 0.1)
	_bras[1].rotation.x = lerpf(_bras[1].rotation.x, 2.2 * leve, 0.2) if not marche else -0.5 * sin(_pas)
