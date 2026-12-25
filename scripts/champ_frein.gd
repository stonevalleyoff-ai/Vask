extends Node3D
## Bulle du Frein : tout ce qui est dans le groupe "freinable" et assez proche ralentit.

@export var rayon := 8.0
@export var duree := 5.0
var _t := 0.0


func ouvrir(p: Vector3) -> void:
	global_position = p
	add_to_group("bulles_frein")
	reset_physics_interpolation()
	Sons.jouer("bulle", -6.0)
	for f in get_tree().get_nodes_in_group("freinable"):
		var c: Vector3 = f.centre_proche(p) if f.has_method("centre_proche") else f.centre() if f.has_method("centre") else f.global_position
		# les grosses machines ajoutent une marge, pour réagir même si l'impact est à côté
		var marge = f.get("marge_frein")
		if c.distance_to(p) < rayon + (marge if marge != null else 0.0):
			f.freiner(duree)


func _process(dt: float) -> void:
	_t += dt
	$Bulle.scale = Vector3.ONE * rayon * (1.0 - exp(-_t * 7.0))
	$Bulle.material_override.set_shader_parameter("force", 0.8 * (1.0 - _t / duree))
	if _t > duree:
		queue_free()
