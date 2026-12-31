class_name PieceOumee
extends StaticBody3D
## Une pièce de décor sculptée à part (outils/<x>_pieces.py), avec sa collision : on y marche.

@export var forme := ""               # dossier/nom, dans scenes/region
@export var solide := true


func _ready() -> void:
	var m := MeshInstance3D.new()
	m.name = "Dessin"
	m.mesh = load("res://scenes/region/%s.res" % forme)
	m.material_override = Bloc.peint()
	add_child(m)
	if solide:
		Voisinage.solidifier(self, m.mesh)
	else:
		collision_layer = 0
