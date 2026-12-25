class_name Interrupteur
extends StaticBody3D
## Interrupteur à toucher d'un tir. Il ouvre une porte, puis elle se referme.

@export var porte: NodePath
@export var duree := 3.0
var _reste := 0.0
var _bip := 0.0
var _mat: StandardMaterial3D
@onready var _porte: Bloc = get_node(porte)


func _ready() -> void:
	collision_layer = 4
	collision_mask = 0
	add_to_group("cibles")
	var f := CollisionShape3D.new()
	f.shape = SphereShape3D.new()
	f.shape.radius = 0.75
	add_child(f)
	_mat = StandardMaterial3D.new()
	_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	for r in [[0.34, true], [0.62, false]]:
		var m := MeshInstance3D.new()
		if r[1]:
			m.mesh = SphereMesh.new()
			m.mesh.radius = r[0]
			m.mesh.height = r[0] * 2.0
			m.material_override = _mat
		else:
			m.mesh = TorusMesh.new()
			m.mesh.inner_radius = r[0] - 0.12
			m.mesh.outer_radius = r[0]
			m.rotation.x = PI / 2.0
			m.material_override = Bloc.materiau(Bloc.Matiere.SOMBRE)
		add_child(m)


func centre() -> Vector3:
	return global_position


func toucher(_n: float, _p: Vector3) -> void:
	if _reste <= 0.0:
		_porte.ouvrir()
	_reste = duree
	_bip = 0.0
	Sons.jouer("porte", -5.0, 1.3)


func _physics_process(dt: float) -> void:
	_mat.albedo_color = Color("8fe9ff") if _reste > 0.0 else Color("ff7a3a")
	if _reste <= 0.0:
		return
	_reste -= dt
	_bip -= dt
	if _bip <= 0.0:
		# le rythme s'accélère quand la porte va se refermer
		_bip = 0.22 if _reste < 1.0 else 0.45
		Sons.jouer("scan", -16.0, 1.6)
	if _reste <= 0.0:
		var j: Joueur = get_tree().get_first_node_in_group("joueur")
		var d := (j.global_position + Vector3(0, 0.5, 0) - _porte.global_position).abs() - _porte.taille / 2.0
		if d.x < 0.5 and d.y < 0.6 and d.z < 0.5:
			_reste = 0.3
			return
		_porte.fermer()
		Sons.jouer("presse", -8.0)
