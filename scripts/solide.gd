class_name Solide
extends Roche
## Le solide d'une zone de la Cité : une seule grande forme, à part du dessin. Ses faces arrêtent des deux côtés : les garde-corps sont minces.


func _ready() -> void:
	var f := choc.create_trimesh_shape()
	f.backface_collision = true
	shape_owner_add_shape(create_shape_owner(self), f)
