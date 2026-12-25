class_name BoiteTir
extends RigidBody3D
## Boîte de conserve posée sur l'étagère : un tir la fait valser.

signal tombee
var _touchee := false


func _ready() -> void:
	collision_layer = 4
	collision_mask = 1 | 4
	mass = 0.4
	freeze = true
	add_to_group("cibles")
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = 0.062
	f.shape.height = 0.125
	f.position.y = 0.0625
	add_child(f)


func centre() -> Vector3:
	return global_position + Vector3(0, 0.06, 0)


func toucher(_n: float, p: Vector3) -> void:
	Sons.jouer("boite", -2.0, randf_range(0.85, 1.15))
	valser((centre() - p).normalized() * Vector3(1, 0, 1) * 0.6 + Vector3(randf_range(-0.5, 0.5), 1.4, -1.6))


func valser(v: Vector3) -> void:
	freeze = false
	linear_velocity += v
	angular_velocity += Vector3(randf_range(-9, 9), randf_range(-9, 9), randf_range(-9, 9))
	if not _touchee:
		_touchee = true
		remove_from_group("cibles")
		tombee.emit()
