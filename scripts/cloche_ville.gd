extends StaticBody3D
## Ce que le tir touche, dans un clocher.
var horloge: HorlogeVille


func _ready() -> void:
	collision_layer = 4
	collision_mask = 0
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = 0.95
	f.shape.height = 1.7
	f.position.y = -0.9
	add_child(f)
	add_to_group("cibles")


func toucher(_n: float, _p: Vector3) -> void:
	horloge.sonner()


func centre() -> Vector3:
	return horloge.centre()
