class_name Roche
extends StaticBody3D
## Paroi des grottes : la collision suit le dessin.

func _ready() -> void:
	var f := CollisionShape3D.new()
	f.shape = ($Dessin as MeshInstance3D).mesh.create_trimesh_shape()
	add_child(f)
