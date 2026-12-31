class_name HorlogeVille
extends Node3D
## Une horloge des faubourgs. Elle s'est arrêtée à l'heure du départ. Un tir dans la cloche la réveille : elle sonne, ses quatre cadrans
## s'allument, et l'une des trois lampes du pont du marché avec elle. L'origine est au milieu du plancher du clocher.

const PIECES := "res://scenes/region/faubourgs/piece_%s.res"
@export var cle := "horloge_a"
@export var nom := "l'horloge"
var _region: Ville
var _corps: StaticBody3D
var _cloche: Node3D
var _cadrans: Array[Node3D] = []
var _rayon: MeshInstance3D
var _mat: StandardMaterial3D
var _onde: MeshInstance3D
var _r := -1.0
var _bat := 0.0
var _t := 0.0
var _tic := 0.0
var _sonne := 0
var _dans := 0.0
var reveillee := false
var _repos := 0.0


func _ready() -> void:
	add_to_group("scannables")
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	_cloche = Node3D.new()
	_cloche.position = Vector3(0, 3.35, 0)
	add_child(_cloche)
	_cloche.add_child(Ville.piece(PIECES % "cloche"))
	var c := StaticBody3D.new()
	c.set_script(load("res://scripts/cloche_ville.gd"))
	c.horloge = self
	_corps = c
	_cloche.add_child(c)
	_mat = StandardMaterial3D.new()
	_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	_mat.albedo_color = Color(1.0, 0.72, 0.32, 0.0)
	_mat.disable_fog = true
	_onde = MeshInstance3D.new()
	_onde.mesh = TorusMesh.new()
	_onde.mesh.inner_radius = 0.985
	_onde.mesh.outer_radius = 1.0
	_onde.mesh.rings = 72
	_onde.mesh.ring_segments = 4
	_onde.material_override = _mat
	_onde.position.y = 2.4
	_onde.visible = false
	add_child(_onde)
	for i in 4:
		var q := Node3D.new()
		var a := i * PI / 2.0
		q.position = Vector3(cos(a), 0, sin(a)) * 3.32 + Vector3(0, -3.3, 0)
		q.rotation.y = PI / 2.0 - a
		q.visible = false
		add_child(q)
		q.add_child(Ville.piece(PIECES % "cadran"))
		for n in ["heures", "minutes"]:
			var m := Ville.piece(PIECES % n)
			m.name = n
			q.add_child(m)
		_cadrans.append(q)
	if _region and _region.fait(cle):
		_allumer()


func centre() -> Vector3:
	return _cloche.global_position + Vector3(0, -0.9, 0)


func _allumer() -> void:
	reveillee = true
	for q in _cadrans:
		q.visible = true
	_corps.remove_from_group("cibles")
	# un trait de lumière, qu'on voit de tout le quartier : celle-ci est faite
	_rayon = MeshInstance3D.new()
	_rayon.mesh = CylinderMesh.new()
	_rayon.mesh.top_radius = 0.05
	_rayon.mesh.bottom_radius = 0.22
	_rayon.mesh.height = 90.0
	_rayon.mesh.radial_segments = 6
	_rayon.mesh.rings = 1
	_rayon.mesh.cap_top = false
	_rayon.mesh.cap_bottom = false
	_rayon.position.y = 57.0
	var m: StandardMaterial3D = _mat.duplicate()
	m.albedo_color = Color(1.0, 0.70, 0.30, 0.34)
	_rayon.material_override = m
	_rayon.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_rayon)


## Un tir a touché la cloche.
func sonner() -> void:
	if _repos > 0.0:
		return
	_repos = 0.35
	_bat = 1.0
	_r = 1.0
	Sons.jouer_ici("cloche", centre(), 6.0, 1.0 if cle == "horloge_a" else (0.89 if cle == "horloge_b" else 1.19))
	if reveillee:
		return
	_allumer()
	_sonne = 2
	_dans = 1.9
	_region.joueur.secouer(0.25)
	_region.reveiller_horloge(cle)


func _physics_process(dt: float) -> void:
	_t += dt
	_repos -= dt
	_bat = move_toward(_bat, 0.0, dt * 0.16)
	_cloche.rotation.x = sin(_t * 3.4) * 0.34 * _bat
	if _sonne > 0:
		_dans -= dt
		if _dans <= 0.0:
			_dans = 2.1
			_sonne -= 1
			_bat = 1.0
			_r = 1.0
			Sons.jouer_ici("cloche", centre(), 2.0, 1.0 if cle == "horloge_a" else (0.89 if cle == "horloge_b" else 1.19))
	if _r > 0.0:
		_r += dt * 34.0
		_onde.visible = _r < 90.0
		_onde.scale = Vector3(_r, 14.0, _r)
		_mat.albedo_color.a = 0.8 * clampf((90.0 - _r) / 70.0, 0.0, 1.0)
		if _r >= 90.0:
			_r = -1.0
	if reveillee:
		# les aiguilles repartent, d'un cran à la fois
		_tic -= dt
		if _tic <= 0.0:
			_tic = 1.0
			for q in _cadrans:
				(q.get_node("minutes") as Node3D).rotation.z -= TAU / 60.0
				(q.get_node("heures") as Node3D).rotation.z -= TAU / 720.0
			var j := _region.joueur
			if j.global_position.distance_to(global_position) < 16.0:
				Sons.jouer_ici("tic", global_position + Vector3(0, -3, 0), -8.0, randf_range(0.97, 1.03))


func fiche() -> Array:
	if reveillee:
		return ["horloge_va", "HORLOGE DES FAUBOURGS", "Elle est repartie. Elle a mille ans de retard, et elle a l'air de s'en moquer."]
	return ["horloge", "HORLOGE DES FAUBOURGS", "Arrêtée à l'heure du départ. Le mécanisme est intact : il attend un coup sur la cloche."]
