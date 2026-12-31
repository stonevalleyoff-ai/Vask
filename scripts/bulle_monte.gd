class_name BulleMonte
extends AnimatableBody3D
## Une grosse bulle sans braise, à la sortie du nid : elle prend Soren sur son dos, et le remonte jusqu'à la forêt. Puis elle redescend l'attendre.

@export var course := 26.0
@export var vitesse := 4.2
var _peau: MeshInstance3D
var _u := 0.0                         # 0 : en bas, 1 : en haut
var _attend := 0.0
var _depart := Vector3.ZERO


func _ready() -> void:
	_depart = position
	sync_to_physics = false
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = 1.7
	f.shape.height = 0.8
	f.position.y = -0.4
	add_child(f)
	_peau = MeshInstance3D.new()
	_peau.mesh = SphereMesh.new()
	_peau.mesh.radius = 1.95
	_peau.mesh.height = 2.7
	_peau.position.y = -1.22
	_peau.material_override = ShaderMaterial.new()
	_peau.material_override.shader = load("res://shaders/bulle.gdshader")
	_peau.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_peau)
	_peau.set_instance_shader_parameter("fige", 0.35)


func _physics_process(dt: float) -> void:
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	var d := j.global_position - global_position
	var dessus := Vector2(d.x, d.z).length() < 1.8 and d.y > -0.3 and d.y < 1.2
	_attend += dt if dessus or _u > 0.0 else -_attend
	if dessus and _u < 1.0 and _attend > 0.5:
		if _u == 0.0:
			Sons.jouer_ici("bulle", global_position, 2.0, 0.4)
		_u = minf(1.0, _u + vitesse * dt / course)
	elif not dessus and _u > 0.0:
		var bas := j.global_position.y < _depart.y + 6.0
		if bas or Vector2(d.x, d.z).length() > 5.0:
			_u = maxf(0.0, _u - 2.0 * vitesse * dt / course)
	position = _depart + Vector3(0, course * smoothstep(0.0, 1.0, _u), 0)
