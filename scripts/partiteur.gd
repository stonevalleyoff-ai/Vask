class_name Partiteur
extends Node3D
## La rigole tournante, au milieu du partiteur. Trois disques dorés, un au-dessus de chaque sortie : un tir, et l'eau change de chemin.

## Direction de chaque sortie, puis place de son disque : citerne, roue, puits.
@export var sorties := PackedVector3Array()
@export var disques := PackedVector3Array()
var _region: Aqueduc
var _bras: Node3D
var _angle := 0.0
var _occupe := 0.0
var _disques: Array[Disque] = []
var _filet: MeshInstance3D
var _mat: ShaderMaterial
var _bruit: AudioStreamPlayer3D


class Disque extends StaticBody3D:
	const NOMS := ["la citerne", "la grande roue", "le puits"]
	var i := 0
	var maitre: Partiteur
	var mat: StandardMaterial3D
	var _eclat := 0.0
	var repos_scan := 3.0

	func _ready() -> void:
		collision_layer = 4
		collision_mask = 0
		add_to_group("cibles")
		add_to_group("scannables")
		add_to_group("lisse")
		var f := CollisionShape3D.new()
		f.shape = SphereShape3D.new()
		f.shape.radius = 0.95
		add_child(f)
		mat = StandardMaterial3D.new()
		mat.albedo_color = Color(0.86, 0.64, 0.24)
		mat.metallic = 0.35
		mat.roughness = 0.4
		mat.emission_enabled = true
		mat.emission = Color(1.0, 0.74, 0.30)
		_anneau(0.62, 0.78, Vector3.ZERO, 26)
		match i:
			0:  # trois vagues
				for k in 3:
					for q in 3:
						_barre(Vector3(0.24, 0.09, 0.10), Vector3(-0.26 + 0.26 * q, 0.24 - 0.24 * k, 0), 0.42 if q % 2 else -0.42)
			1:  # la roue et ses rayons
				_anneau(0.28, 0.38, Vector3.ZERO, 16)
				for k in 4:
					_barre(Vector3(1.16, 0.08, 0.09), Vector3.ZERO, PI * k / 4.0)
			2:  # une flèche qui monte
				_barre(Vector3(0.12, 0.86, 0.10), Vector3(0, -0.06, 0), 0.0)
				_barre(Vector3(0.44, 0.11, 0.10), Vector3(-0.14, 0.24, 0), 0.8)
				_barre(Vector3(0.44, 0.11, 0.10), Vector3(0.14, 0.24, 0), -0.8)

	func _anneau(a: float, b: float, p: Vector3, n: int) -> void:
		var m := TorusMesh.new()
		m.inner_radius = a
		m.outer_radius = b
		m.rings = n
		m.ring_segments = 6
		_mettre(m, Transform3D(Basis(Vector3.RIGHT, PI / 2.0), p))

	func _barre(t: Vector3, p: Vector3, a: float) -> void:
		var m := BoxMesh.new()
		m.size = t
		_mettre(m, Transform3D(Basis(Vector3.BACK, a), p))

	func _mettre(m: Mesh, t: Transform3D) -> void:
		var d := MeshInstance3D.new()
		d.mesh = m
		d.transform = t
		d.material_override = mat
		add_child(d)

	func centre() -> Vector3:
		return global_position

	func toucher(_n: float, p: Vector3) -> void:
		_eclat = 1.0
		Etincelles.creer(get_parent(), p, Color("ffd27a"), 12, 6.0, 0.09)
		maitre.choisir(i)

	func fiche() -> Array:
		return ["disque%d" % i, "Disque oumé", "Il commande la rigole : un tir, et l'eau part vers %s." % NOMS[i]]

	func _process(dt: float) -> void:
		_eclat = maxf(0.0, _eclat - dt * 1.5)
		var ici := maitre._region.eau and maitre._region.eau_vers == i
		mat.emission_energy_multiplier = _eclat * 2.0 + (0.85 + 0.2 * sin(Time.get_ticks_msec() * 0.004) if ici else 0.10)


func _ready() -> void:
	var p := get_parent()
	while p and not p is Aqueduc:
		p = p.get_parent()
	_region = p
	_bras = Node3D.new()
	add_child(_bras)
	var m := MeshInstance3D.new()
	m.mesh = Aqueduc.forme("rigole")
	m.material_override = Aqueduc.matiere(Vector3(1.0, 0.96, 0.84))
	_bras.add_child(m)
	var s := AnimatableBody3D.new()
	s.sync_to_physics = false
	_bras.add_child(s)
	var f := CollisionShape3D.new()
	f.shape = m.mesh.create_trimesh_shape()
	s.add_child(f)
	_filet = MeshInstance3D.new()
	_filet.mesh = Aqueduc.forme("filet")
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/flot.gdshader")
	_mat.set_shader_parameter("grain", load("res://modeles/grain_grotte.png"))
	_filet.material_override = _mat
	_bras.add_child(_filet)
	for i in 3:
		var d := Disque.new()
		d.i = i
		d.maitre = self
		d.position = disques[i]
		add_child(d)
		var v := -disques[i]
		d.rotation.y = atan2(v.x, v.z)
		_disques.append(d)
	_bruit = AudioStreamPlayer3D.new()
	_bruit.bus = &"Effets"
	_bruit.stream = Sons.boucle("eau_court")
	_bruit.unit_size = 8.0
	_bruit.max_distance = 60.0
	add_child(_bruit)
	await get_tree().process_frame
	_angle = _vers(_region.eau_vers)
	_bras.rotation.y = _angle


func _vers(i: int) -> float:
	return atan2(-sorties[i].z, sorties[i].x)


func choisir(i: int) -> void:
	if not _region.eau:
		_region.hud.dire("La rigole grince. Sans eau, elle n'a rien à diriger.", 3.0)
		Sons.jouer_ici("grince", global_position, -4.0, 0.9)
		return
	if _occupe > 0.0:
		return
	if i == _region.eau_vers:
		_region.hud.dire("L'eau y va déjà.", 2.0)
		return
	_occupe = 1.6
	Sons.jouer_ici("grince", global_position, 2.0, 0.6)
	_region.envoyer(i)


func _physics_process(dt: float) -> void:
	_occupe -= dt
	var but := _vers(_region.eau_vers)
	if absf(angle_difference(_bras.rotation.y, but)) > 0.001:
		_bras.rotation.y = rotate_toward(_bras.rotation.y, but, 1.5 * dt)
	var coule := _region.eau
	_mat.set_shader_parameter("front", 30.0 if coule else 0.0)
	if coule != _bruit.playing:
		_bruit.playing = coule
