class_name Orbe
extends Node3D
## Tir des pirates. Lent et lisible : il s'esquive, et le Frein le ralentit.

var _v := Vector3.ZERO
var _vie := 5.0
var _frein := 0.0
var degats := 9.0


func lancer(o: Vector3, v: Vector3, d: float) -> void:
	global_position = o
	reset_physics_interpolation()
	_v = v
	degats = d


func freiner(t: float) -> void:
	_frein = t


func _physics_process(dt: float) -> void:
	_frein -= dt
	var k := dt * (0.14 if _frein > 0.0 else 1.0)
	_vie -= k
	var b := global_position + _v * k
	var q := PhysicsRayQueryParameters3D.create(global_position, b, 1)
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	global_position = b
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	var fini := not r.is_empty() or _vie <= 0.0
	if j:
		var d := b - j.global_position
		if Vector2(d.x, d.z).length() < 0.55 and d.y > -0.15 and d.y < (1.05 if j.bas else 1.85):
			j.blesser(degats)
			fini = true
	if fini:
		Etincelles.creer(get_parent(), b, Color("ff4a2b"), 5, 3.0)
		queue_free()
