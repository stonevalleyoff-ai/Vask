class_name Panneau
extends Marker3D
## Message affiché quand on s'approche : porte fermée, passage à rouvrir plus tard.

@export_multiline var texte := ""
@export var rayon := 5.0
var _repos := 0.0


func _process(dt: float) -> void:
	_repos -= dt
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j and _repos <= 0.0 and j.global_position.distance_to(global_position) < rayon:
		_repos = 9.0
		j.message.emit(texte, 4.5)
