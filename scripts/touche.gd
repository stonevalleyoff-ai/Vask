class_name Touche
extends StaticBody3D
## Une forme qui dit seulement qu'un tir l'a touchée.
signal touche


func poser(rayon: float, haut: float, y: float) -> Touche:
	collision_layer = 4
	collision_mask = 0
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = rayon
	f.shape.height = haut
	f.position.y = y
	add_child(f)
	return self


func toucher(_n: float, _p: Vector3) -> void:
	touche.emit()
