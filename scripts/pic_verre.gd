class_name PicVerre
extends Node3D
## Éclat arraché au dos du Colosse et lancé sur Soren.

static var _maille: Mesh
static var _mat: StandardMaterial3D
var _v := Vector3.ZERO
var _vie := 3.0
var _degats := 12.0
var _plante := false


static func maille() -> Mesh:
	if _maille == null:
		var c := CylinderMesh.new()
		c.top_radius = 0.0
		c.bottom_radius = 0.17
		c.height = 1.0
		c.radial_segments = 5
		c.rings = 0
		_maille = c
	return _maille


static func matiere() -> StandardMaterial3D:
	if _mat == null:
		_mat = StandardMaterial3D.new()
		_mat.albedo_color = Color("5fc9b4")
		_mat.roughness = 0.1
		_mat.metallic_specular = 0.8
		_mat.emission_enabled = true
		_mat.emission = Color("3fa894")
		_mat.emission_energy_multiplier = 0.3
	return _mat


func lancer(o: Vector3, dir: Vector3, vitesse: float, degats: float) -> void:
	var m := MeshInstance3D.new()
	m.mesh = maille()
	m.material_override = matiere()
	m.scale = Vector3(1.2, 1.5, 1.2)
	m.rotation.x = -PI / 2.0
	add_child(m)
	global_position = o
	look_at(o + dir, Vector3.UP if absf(dir.y) < 0.98 else Vector3.RIGHT)
	reset_physics_interpolation()
	_v = dir * vitesse
	_degats = degats


func _physics_process(dt: float) -> void:
	_vie -= dt
	if _vie <= 0.0:
		Etincelles.creer(get_parent(), global_position, Color("9fe8d8"), 10, 5.0, 0.12)
		queue_free()
		return
	if _plante:
		return
	var b := global_position + _v * dt
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j:
		var d := b - j.global_position
		if Vector2(d.x, d.z).length() < 0.7 and d.y > -0.2 and d.y < (1.1 if j.bas else 1.95):
			j.blesser(_degats, global_position - _v)
			_vie = 0.0
			return
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(global_position, b, 1))
	if not r.is_empty():
		global_position = r.position
		_plante = true
		_vie = 1.6
		Etincelles.creer(get_parent(), r.position, Color("9fe8d8"), 8, 6.0, 0.1)
		Sons.jouer("bulle", -10.0, 1.6)
		return
	global_position = b
