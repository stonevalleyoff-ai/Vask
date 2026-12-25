class_name VerreCoupant
extends Node3D
## Nappe d'éclats ou champ de pics. Chaque pointe est posée sur le sol réel au démarrage.
## Marcher dessus blesse ; on saute, on contourne, ou on se faufile entre deux pointes.
## Les plaques trempées protègent des éclats, pas des grands pics.

@export var rayon := Vector2(5, 3)
@export var grands_pics := false
@export var degats := 8.0
var _pointes: Array[Vector3] = []
static var _maille: CylinderMesh
static var _mat: StandardMaterial3D


func _ready() -> void:
	if _maille == null:
		_maille = CylinderMesh.new()
		_maille.top_radius = 0.0
		_maille.bottom_radius = 0.2
		_maille.height = 1.0
		_maille.radial_segments = 4
		_maille.rings = 0
		_mat = StandardMaterial3D.new()
		_mat.albedo_color = Color("dff6ee")
		_mat.roughness = 0.12
		_mat.metallic_specular = 0.8
		_mat.emission_enabled = true
		_mat.emission = Color("bfe9e2")
		_mat.emission_energy_multiplier = 0.22
	# le relief n'a sa collision qu'après la première image de physique
	await get_tree().physics_frame
	await get_tree().physics_frame
	if is_inside_tree():
		_poser()


func _poser() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = hash(name)
	var espace := get_world_3d().direct_space_state
	var n := int(rayon.x * rayon.y * PI * (0.75 if grands_pics else 1.5))
	var poses: Array[Transform3D] = []
	for i in clampi(n, 8, 110):
		var a := r.randf() * TAU
		var q := sqrt(r.randf())
		var p := global_position + Vector3(cos(a) * rayon.x * q, 0, sin(a) * rayon.y * q)
		var c := espace.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, 3.5, 0), p - Vector3(0, 7, 0), 1))
		if c.is_empty() or c.normal.y < 0.75 or c.collider is StaticBody3D and c.collider.has_method("_refaire") and c.position.y > global_position.y + 0.8:
			continue
		_pointes.append(c.position)
		var h := r.randf_range(1.3, 2.4) if grands_pics else r.randf_range(0.3, 0.75)
		var e := r.randf_range(1.0, 1.7) if grands_pics else r.randf_range(0.5, 1.0)
		var b := Basis(Vector3(r.randf_range(-1, 1), 0, r.randf_range(-1, 1)).normalized(), r.randf_range(0.0, 0.42)) * Basis(Vector3.UP, r.randf() * TAU)
		poses.append(Transform3D(b.scaled_local(Vector3(e, h, e)), c.position + b.y * (h * 0.5 - 0.06)))
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = _maille
	mm.instance_count = poses.size()
	for i in poses.size():
		mm.set_instance_transform(i, global_transform.affine_inverse() * poses[i])
	var d := MultiMeshInstance3D.new()
	d.multimesh = mm
	d.material_override = _mat
	d.visibility_range_end = 140.0
	add_child(d)


func _physics_process(_dt: float) -> void:
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or not j.actif or j.invulnerable > 0.0 or (j.plaques and not grands_pics):
		return
	var p := j.global_position
	if absf(p.x - global_position.x) > rayon.x + 1.0 or absf(p.z - global_position.z) > rayon.y + 1.0:
		return
	var haut := 1.2 if grands_pics else 0.3
	for c in _pointes:
		var dy := p.y - c.y
		if dy > -0.5 and dy < haut and Vector2(p.x - c.x, p.z - c.z).length() < 0.62:
			j.blesser(degats)
			j.velocity.y = maxf(j.velocity.y, 5.0)
			Etincelles.creer(get_parent(), c + Vector3(0, 0.4, 0), Color("dff6ee"), 10, 6.0, 0.1)
			Sons.jouer("bulle", -10.0, 1.9)
			return
