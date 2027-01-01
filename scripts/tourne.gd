extends Node3D
## Ce qui tourne sans fin sur son axe : un arbre à cames, un engrenage.
@export var axe := Vector3.RIGHT
@export var vitesse := 0.9


func _process(dt: float) -> void:
	rotate_object_local(axe, vitesse * dt)
