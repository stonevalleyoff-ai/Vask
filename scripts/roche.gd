class_name Roche
extends StaticBody3D
## Paroi des grottes : la collision suit le dessin, sauf si on lui donne un mur lisse à part (les pierres taillées des pièces).
@export var choc: Mesh


func _ready() -> void:
	Voisinage.solidifier(self, choc if choc else ($Dessin as MeshInstance3D).mesh)
