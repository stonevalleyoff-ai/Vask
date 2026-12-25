class_name Raccourci
extends Marker3D
## Une grille qui ne se déverrouille que de ce côté. Elle s'ouvre quand Soren approche, et le reste.

@export var bloc := ""             # chemin du bloc à ouvrir, depuis la région
@export var rayon := 4.0
@export_multiline var texte := "Un raccourci est ouvert."


func _physics_process(_dt: float) -> void:
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	var r := get_tree().current_scene as Region if get_tree().current_scene is Region else owner as Region
	if j == null or r == null or j.global_position.distance_to(global_position) > rayon:
		return
	if bloc in r._ouverts:
		queue_free()
		return
	r.ouvrir_raccourci(bloc)
	Sons.jouer("porte", -3.0)
	j.message.emit(texte, 4.0)
	queue_free()
