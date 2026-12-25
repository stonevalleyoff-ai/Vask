class_name Projecteur
extends StaticBody3D
## Projecteur de mirador. Il balaie la cour. Pris dans le faisceau trop longtemps, Soren est repéré.
## Il se casse en trois tirs.

@export var amplitude := 0.9
@export var allure := 0.5
@export var inclinaison := -0.55
@export var ouverture := 9.0
var _vie := 3.0
var _t := 0.0
var _dedans := 0.0
var _frein := 0.0
var _tete: Node3D
var _lampe: SpotLight3D
var _cone: MeshInstance3D
var _mat: StandardMaterial3D
var _base := 0.0


func _ready() -> void:
	collision_layer = 4
	collision_mask = 0
	add_to_group("cibles")
	add_to_group("freinable")
	_base = rotation.y
	var f := CollisionShape3D.new()
	f.shape = SphereShape3D.new()
	f.shape.radius = 0.6
	add_child(f)
	_tete = Node3D.new()
	add_child(_tete)
	var m := MeshInstance3D.new()
	m.mesh = CylinderMesh.new()
	m.mesh.top_radius = 0.34
	m.mesh.bottom_radius = 0.5
	m.mesh.height = 0.7
	m.rotation.x = PI / 2.0
	m.material_override = Bloc.materiau(Bloc.Matiere.SOMBRE)
	_tete.add_child(m)
	_lampe = SpotLight3D.new()
	_lampe.light_color = Color("fff1c4")
	_lampe.light_energy = 14.0
	_lampe.spot_range = 46.0
	_lampe.spot_angle = ouverture
	_lampe.position.z = -0.4
	_tete.add_child(_lampe)
	_mat = StandardMaterial3D.new()
	_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	_mat.albedo_color = Color(1.0, 0.95, 0.75, 0.10)
	_cone = MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 0.4
	c.bottom_radius = tan(deg_to_rad(ouverture)) * 34.0
	c.height = 34.0
	c.cap_top = false
	c.cap_bottom = false
	c.radial_segments = 24
	c.rings = 1
	_cone.mesh = c
	_cone.material_override = _mat
	_cone.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_cone.rotation.x = PI / 2.0
	_cone.position.z = -17.4
	_tete.add_child(_cone)


func centre() -> Vector3:
	return global_position


func freiner(t: float) -> void:
	_frein = t


func toucher(n: float, p: Vector3) -> void:
	_vie -= n
	Etincelles.creer(get_parent(), p, Color("f4e26a"), 10, 6.0)
	Sons.jouer("impact", -9.0, 1.4)
	if _vie > 0.0:
		return
	Etincelles.creer(get_parent(), global_position, Color("fff1c4"), 30, 9.0)
	Sons.jouer_ici("explose", global_position, -2.0, 1.8)
	remove_from_group("cibles")
	remove_from_group("freinable")
	_lampe.queue_free()
	_cone.queue_free()
	collision_layer = 0
	set_physics_process(false)


func _physics_process(dt: float) -> void:
	_frein -= dt
	_t += dt * (0.12 if _frein > 0.0 else 1.0)
	_tete.rotation = Vector3(inclinaison + sin(_t * allure * 1.7) * 0.10, sin(_t * allure) * amplitude, 0)
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or not j.actif:
		return
	var o := global_position
	var b := j.global_position + Vector3(0, 1.0, 0)
	var d := b - o
	var axe := -_tete.global_basis.z
	var pris := d.length() < 44.0 and axe.angle_to(d) < deg_to_rad(ouverture) and get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o + axe * 0.9, b, 1)).is_empty()
	_dedans = _dedans + dt if pris else maxf(0.0, _dedans - dt * 2.0)
	_mat.albedo_color = Color(1.0, 0.95 - 0.6 * clampf(_dedans * 1.6, 0, 1), 0.75 - 0.6 * clampf(_dedans * 1.6, 0, 1), 0.10 + 0.08 * clampf(_dedans * 1.6, 0, 1))
	if _dedans > 0.65:
		_dedans = -6.0
		j.message.emit("Repéré par le projecteur.", 2.0)
		for p in get_tree().get_nodes_in_group("pirates"):
			if p.global_position.distance_to(o) < 50.0:
				p.reperer()
				break
