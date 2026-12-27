class_name RoueEau
extends Node3D
## La grande roue à aubes. Quand le partiteur lui envoie l'eau, elle tourne et ses huit augets servent d'ascenseur.

@export var rayon := 9.0
@export var vitesse := 0.25
var _region: Aqueduc
var _roue: MeshInstance3D
var _augets: Array[AnimatableBody3D] = []
var _a := 0.2
var _v := 0.0
var _bruit: AudioStreamPlayer3D
var _craque := 0.0


func _ready() -> void:
	var p := get_parent()
	while p and not p is Aqueduc:
		p = p.get_parent()
	_region = p
	var mat := Aqueduc.matiere(Vector3(1.7, 1.6, 1.35))
	_roue = MeshInstance3D.new()
	_roue.mesh = Aqueduc.forme("roue")
	_roue.material_override = mat
	add_child(_roue)
	for i in 8:
		var b := AnimatableBody3D.new()
		b.sync_to_physics = false
		b.add_to_group("lisse")
		add_child(b)
		var m := MeshInstance3D.new()
		m.mesh = Aqueduc.forme("auget")
		m.material_override = mat
		b.add_child(m)
		var f := CollisionShape3D.new()
		f.shape = BoxShape3D.new()
		f.shape.size = Vector3(3.0, 0.28, 2.3)
		f.position.y = -0.14
		b.add_child(f)
		_augets.append(b)
	_bruit = AudioStreamPlayer3D.new()
	_bruit.bus = &"Effets"
	_bruit.stream = Sons.boucle("eau_court")
	_bruit.unit_size = 9.0
	_bruit.max_distance = 70.0
	_bruit.position.y = -rayon
	add_child(_bruit)
	_placer()


func _placer() -> void:
	_roue.rotation.z = _a
	for i in 8:
		var c := _a + TAU * i / 8.0
		_augets[i].position = Vector3(cos(c), sin(c), 0) * rayon


func _physics_process(dt: float) -> void:
	var va: bool = _region.eau and _region.eau_vers == 1 and _region._flots.roue.front > 20.0
	_v = move_toward(_v, vitesse if va else 0.0, 0.06 * dt)
	if va != _bruit.playing:
		_bruit.playing = va
	if _v == 0.0:
		return
	_a = fmod(_a + _v * dt, TAU)
	_placer()
	_craque -= dt
	if _craque <= 0.0:
		_craque = randf_range(7.0, 24.0)
		var j: Node3D = get_tree().get_first_node_in_group("joueur")
		if j and j.global_position.distance_to(global_position) < 34.0:
			Sons.jouer_ici("grince", global_position, -15.0 + randf() * 3.0, randf_range(0.42, 0.66))
	if fmod(_a, 0.2) < _v * dt:
		Etincelles.creer(get_parent(), global_position + Vector3(randf_range(-3, 1), -rayon - 0.9, randf_range(-1, 1)), Color("d6f5ee"), 5, 4.0, 0.12)
