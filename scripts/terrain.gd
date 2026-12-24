@tool
class_name Terrain
extends StaticBody3D
## Sol du désert. Le relief vient de outils/region_dunes.py, la collision suit le dessin.

func _ready() -> void:
	if Engine.is_editor_hint():
		return
	var f := CollisionShape3D.new()
	f.shape = ($Dessin as MeshInstance3D).mesh.create_trimesh_shape()
	add_child(f)
