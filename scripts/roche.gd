class_name Roche
extends StaticBody3D
## Paroi des grottes : la collision suit le dessin.

func _ready() -> void:
	Voisinage.solidifier(self, ($Dessin as MeshInstance3D).mesh)
