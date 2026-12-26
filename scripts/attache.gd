class_name Attache
extends StaticBody3D
## Attache rouillée de la foreuse. Trois tirs la font sauter.

signal rompue
var vie := 3.0
var _mat: StandardMaterial3D
var _t := randf() * 5.0


func _ready() -> void:
	collision_layer = 4
	collision_mask = 0
	add_to_group("cibles")
	var f := CollisionShape3D.new()
	f.shape = SphereShape3D.new()
	f.shape.radius = 1.1
	add_child(f)
	for q in [[Vector3(1.1, 0.7, 1.1), Vector3.ZERO, Bloc.Matiere.ROUILLE], [Vector3(0.35, 2.6, 0.35), Vector3(0, 1.4, 0), Bloc.Matiere.SOMBRE]]:
		var m := MeshInstance3D.new()
		m.mesh = BoxMesh.new()
		m.mesh.size = q[0]
		m.position = q[1]
		m.material_override = Bloc.materiau(q[2])
		add_child(m)
	var b := MeshInstance3D.new()
	b.mesh = SphereMesh.new()
	b.mesh.radius = 0.42
	b.mesh.height = 0.84
	b.position.y = -0.4
	_mat = StandardMaterial3D.new()
	_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	b.material_override = _mat
	add_child(b)


func centre() -> Vector3:
	return global_position


func toucher(n: float, p: Vector3) -> void:
	if vie <= 0.0:
		return
	vie -= clampf(n / 10.0, 1.0, 3.0)
	Etincelles.creer(get_parent(), p, Color("ff7a3a"), 12, 6.0, 0.1)
	Sons.jouer_ici("ricoche", global_position, 0.0, 0.8)
	if vie <= 0.0:
		Etincelles.creer(get_parent(), global_position, Color("ffb347"), 36, 9.0, 0.18)
		Sons.jouer_ici("chaine", global_position, 4.0, 0.7)
		Sons.jouer_ici("explose", global_position, -4.0, 1.4)
		rompue.emit()
		queue_free()


func _process(dt: float) -> void:
	_t += dt * (1.0 + 3.0 * (3.0 - vie))
	_mat.albedo_color = Color("ff7a3a").lerp(Color("ffd08a"), 0.5 + 0.5 * sin(_t * 5.0))
