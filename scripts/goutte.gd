class_name Goutte
extends Node3D
## Un peu d'énergie laissée par un ennemi abattu. Elle vient d'elle-même quand Soren est tout près.

static var _mat: StandardMaterial3D
static var _forme: SphereMesh
var valeur := 6.0
var _t := 0.0
var _v := Vector3.ZERO
var _sol := 0.0


static func creer(parent: Node, p: Vector3, n := 1, energie := 6.0) -> void:
	if _mat == null:
		_mat = StandardMaterial3D.new()
		_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_mat.albedo_color = Color("ff9d8a")
		_forme = SphereMesh.new()
		_forme.radius = 0.13
		_forme.height = 0.34
		_forme.radial_segments = 8
		_forme.rings = 4
	for i in n:
		var g := Goutte.new()
		var m := MeshInstance3D.new()
		m.mesh = _forme
		m.material_override = _mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		g.add_child(m)
		g.valeur = energie
		parent.add_child(g)
		g.global_position = p
		g._v = Vector3(randf_range(-2.5, 2.5), 3.5, randf_range(-2.5, 2.5))
		var r := g.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p, p - Vector3(0, 40, 0), 1))
		g._sol = (r.position.y if not r.is_empty() else p.y - 1.0) + 0.7
		g.reset_physics_interpolation()


func _physics_process(dt: float) -> void:
	_t += dt
	rotation.y = _t * 3.0
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null:
		return
	var d := j.global_position + Vector3(0, 0.9, 0) - global_position
	if _t > 0.4 and d.length() < j.aimant:
		_v = d.normalized() * (9.0 + Vector2(j.velocity.x, j.velocity.z).length())
	else:
		_v = _v.move_toward(Vector3(0, (_sol + sin(_t * 3.0) * 0.12 - global_position.y) * 3.0, 0), 16.0 * dt)
	global_position += _v * dt
	if _t > 0.4 and d.length() < 0.9:
		j.energie = minf(j.energie_max, j.energie + valeur)
		Sons.jouer("energie", -13.0, 1.5)
		queue_free()
	elif _t > 18.0:
		queue_free()
