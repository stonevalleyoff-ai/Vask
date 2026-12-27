class_name Panneau
extends Marker3D
## Indice affiché quand on s'approche : porte fermée, passage à rouvrir plus tard. Il ne se lit qu'une fois par partie.

@export_multiline var texte := ""
@export var rayon := 5.0


func _process(_dt: float) -> void:
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j and j.actif and j.global_position.distance_to(global_position) < rayon:
		j.indice(texte)
		set_process(false)
