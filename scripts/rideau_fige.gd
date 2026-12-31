class_name RideauFige
extends BlocChute
## Le rideau de sable, vu par l'Ancre : une seule chose qui tombe, énorme. Figé, il ne coule plus : on passe, et on descend par où il partait.

var rideau: Rideau


func _ready() -> void:
	add_to_group("ancrables")
	rayon = 9.0
	taille = Vector3.ZERO
	collision_layer = 0
	collision_mask = 0
	sync_to_physics = false


func centre() -> Vector3:
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	var l := rideau.to_local(j.camera.global_position)
	return rideau.to_global(Vector3(clampf(l.x, -rideau.taille.x * 0.4, rideau.taille.x * 0.4), clampf(l.y, -8.0, 4.0), 0))


func ancrer(t: float) -> void:
	ancre = true
	reste = t
	rideau.figer(true)


func lacher() -> void:
	ancre = false
	rideau.figer(false)


func remise() -> void:
	pass


func _process(_dt: float) -> void:
	pass


func _physics_process(dt: float) -> void:
	if ancre:
		reste -= dt
		if reste <= 0.0:
			lacher()
