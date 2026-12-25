class_name Sirene
extends StaticBody3D
## Alarme du camp. Un pirate qui a vu Soren court l'actionner : des renforts arrivent.
## Un tir suffit à la mettre hors service, avant ou pendant.

@export var renforts := PackedVector3Array()
## Entrées de rechange, si Soren est juste à côté de la première.
@export var secours := PackedVector3Array()
@export var duree := 12.0
var _t := -1.0
var _cassee := false
var _servie := false
var _lampe: OmniLight3D
var _mat: StandardMaterial3D
var _voix: AudioStreamPlayer3D


func _ready() -> void:
	collision_layer = 5
	collision_mask = 0
	add_to_group("sirenes")
	add_to_group("cibles")
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = Vector3(0.9, 2.6, 0.9)
	f.position.y = 1.3
	add_child(f)
	_mat = StandardMaterial3D.new()
	_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_mat.albedo_color = Color("f4e26a")
	for m in [[Vector3(0.3, 2.0, 0.3), Vector3(0, 1.0, 0), Bloc.materiau(Bloc.Matiere.SOMBRE)], [Vector3(0.8, 0.7, 0.6), Vector3(0, 1.5, 0), Bloc.materiau(Bloc.Matiere.ROUILLE)], [Vector3(0.34, 0.34, 0.34), Vector3(0, 2.2, 0), _mat]]:
		var o := MeshInstance3D.new()
		o.mesh = BoxMesh.new()
		o.mesh.size = m[0]
		o.position = m[1]
		o.material_override = m[2]
		add_child(o)
	_lampe = OmniLight3D.new()
	_lampe.light_color = Color("ff4a2b")
	_lampe.omni_range = 22.0
	_lampe.light_energy = 0.0
	_lampe.position.y = 2.6
	add_child(_lampe)


func centre() -> Vector3:
	return global_position + Vector3(0, 1.7, 0)


func disponible() -> bool:
	return not _cassee and not _servie


func toucher(_n: float, p: Vector3) -> void:
	if _cassee:
		return
	_cassee = true
	remove_from_group("cibles")
	_mat.albedo_color = Color("33383f")
	Etincelles.creer(get_parent(), p, Color("f4e26a"), 26, 8.0)
	Sons.jouer_ici("decharge", global_position, 2.0, 0.8)
	if _t < 0.0:
		get_tree().get_first_node_in_group("joueur").message.emit("Alarme hors service.", 2.5)


func declencher() -> void:
	if not disponible():
		return
	_servie = true
	_t = duree
	_voix = AudioStreamPlayer3D.new()
	_voix.bus = &"Effets"
	_voix.stream = Sons.boucle("sirene")
	_voix.unit_size = 24.0
	_voix.volume_db = 2.0
	add_child(_voix)
	_voix.play()
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	j.message.emit("L'alarme ! Des renforts arrivent.", 3.5)
	for p in get_tree().get_nodes_in_group("pirates") + get_tree().get_nodes_in_group("drones"):
		if p.global_position.distance_to(global_position) < 60.0:
			p.reperer(true)
	await get_tree().create_timer(1.6).timeout
	for i in renforts.size():
		var r := get_parent()
		while not r is Region:
			r = r.get_parent()
		var p := renforts[i]
		if p.distance_to(j.global_position) < 14.0 and i < secours.size():
			p = secours[i]
		var e: Node3D = r.renfort("cogneur" if i == renforts.size() - 1 else "rodeur", p)
		e.reperer(true)


func _process(dt: float) -> void:
	if _t < 0.0:
		return
	_t -= dt
	var b := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.012)
	_lampe.light_energy = b * 3.0
	_mat.albedo_color = Color("ff4a2b") if b > 0.5 else Color("5a1a12")
	if _t < 0.0 or _cassee:
		_t = -1.0
		_lampe.light_energy = 0.0
		_voix.queue_free()
