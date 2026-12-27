class_name Radeau
extends AnimatableBody3D
## Dalle de pierre légère. Elle dort au fond de la citerne et flotte quand l'eau monte.

@export var bief: NodePath
@export var ecart := 0.16
var _repos := 0.0
var _t := randf() * 9.0
var _poids := 0.0
var _b: Bief


func _ready() -> void:
	sync_to_physics = false
	_repos = global_position.y
	_b = get_node(bief)
	var m := MeshInstance3D.new()
	m.mesh = Aqueduc.forme("radeau")
	m.material_override = Aqueduc.matiere(Vector3(0.85, 0.98, 0.90))
	m.rotation.y = randf() * TAU
	add_child(m)
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = 2.35
	f.shape.height = 0.75
	f.position.y = -0.48
	add_child(f)


func _physics_process(dt: float) -> void:
	_t += dt
	var j: Joueur = _region_joueur()
	var l := j.global_position - global_position
	var dessus := Vector2(l.x, l.z).length() < 2.3 and l.y > -0.3 and l.y < 0.8
	_poids = lerpf(_poids, 0.14 if dessus else 0.0, 1.0 - exp(-5.0 * dt))
	global_position.y = maxf(_repos, _b.niveau + ecart + 0.05 * sin(_t * 1.3) - _poids)


func _region_joueur() -> Joueur:
	return get_tree().get_first_node_in_group("joueur")
