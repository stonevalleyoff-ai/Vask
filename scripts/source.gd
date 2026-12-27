class_name Source
extends Node3D
## Source chaude : l'eau répare l'armure.

@export var rayon := 6.5
var _dit := 0.0


func _process(dt: float) -> void:
	_dit -= dt
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or Vector2(j.global_position.x - global_position.x, j.global_position.z - global_position.z).length() > rayon or absf(j.global_position.y - global_position.y) > 3.0:
		return
	j.puiser()
	if j.energie < j.energie_max:
		if _dit <= 0.0:
			_dit = 20.0
			j.message.emit("L'eau chaude s'infiltre dans l'armure. L'énergie remonte.", 4.0)
			Sons.jouer("energie", -8.0, 0.8)
		j.energie = minf(j.energie_max, j.energie + 14.0 * dt)
