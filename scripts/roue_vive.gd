class_name RoueVive
extends Node3D
## Une roue que l'eau fait tourner, et qui porte Soren. L'Ancre fige la chute qui la pousse : la roue s'arrête, ses plateaux deviennent des marches.
## Droite, elle tourne autour de z (la noria géante) ; couchée, autour de y (le manège). Les formes viennent de outils/prise_pieces.py.

@export var rayon := 7.0
@export var nombre := 8
## En radians par seconde. Le signe donne le sens.
@export var vitesse := 0.55
@export var couchee := false
@export var phase := 0.0
## La chute qui la fait tourner (CascadeVive).
@export var chute: NodePath
var tourne := 0.0
var _a := 0.0
var _roue: MeshInstance3D
var _plateaux: Array[AnimatableBody3D] = []
var _eau: CascadeVive
var _bruit: AudioStreamPlayer3D
var _craque := 3.0


func _ready() -> void:
	_eau = get_node_or_null(chute)
	_a = phase
	tourne = vitesse
	var forme := "manege" if couchee else "roue"
	_roue = MeshInstance3D.new()
	_roue.mesh = load("res://scenes/region/prise_pieces/%s.res" % forme)
	_roue.material_override = Bloc.peint()
	add_child(_roue)
	for i in nombre:
		var b := AnimatableBody3D.new()
		b.sync_to_physics = false
		b.add_to_group("lisse")
		add_child(b)
		var m := MeshInstance3D.new()
		m.mesh = load("res://scenes/region/prise_pieces/%s.res" % ("plateau" if couchee else "auget"))
		m.material_override = Bloc.peint()
		b.add_child(m)
		var f := CollisionShape3D.new()
		f.shape = BoxShape3D.new()
		f.shape.size = Vector3(3.0, 0.35, 2.8) if couchee else Vector3(3.0, 0.28, 2.3)
		f.position.y = -f.shape.size.y * 0.5
		b.add_child(f)
		_plateaux.append(b)
	if couchee:
		# le moyeu, trop gros pour qu'on passe au travers
		var c := StaticBody3D.new()
		var f := CollisionShape3D.new()
		f.shape = CylinderShape3D.new()
		f.shape.radius = 1.7
		f.shape.height = 3.5
		f.position.y = -0.8
		c.add_child(f)
		add_child(c)
	_bruit = AudioStreamPlayer3D.new()
	_bruit.bus = &"Effets"
	_bruit.stream = Sons.boucle("eau_court")
	_bruit.volume_db = -4.0
	_bruit.unit_size = 9.0
	_bruit.max_distance = 55.0
	add_child(_bruit)
	_bruit.play.call_deferred()
	_placer()


func _placer() -> void:
	if couchee:
		_roue.rotation.y = _a
	else:
		_roue.rotation.z = _a
	for i in nombre:
		var c := _a + TAU * i / nombre
		if couchee:
			_plateaux[i].transform = Transform3D(Basis(Vector3.UP, c), Vector3(cos(c), 0, -sin(c)) * rayon)
		else:
			_plateaux[i].position = Vector3(cos(c), sin(c), 0) * rayon


func _physics_process(dt: float) -> void:
	var prise := _eau != null and _eau.ancre
	tourne = move_toward(tourne, 0.0 if prise else vitesse, absf(vitesse) * dt * (2.6 if prise else 0.9))
	_bruit.pitch_scale = clampf(absf(tourne / vitesse), 0.05, 1.0)
	_bruit.volume_db = -4.0 if absf(tourne) > 0.02 else -60.0
	if tourne == 0.0:
		return
	_a = fposmod(_a + tourne * dt, TAU)
	_placer()
	_craque -= dt
	if _craque <= 0.0:
		_craque = randf_range(7.0, 20.0)
		var j: Node3D = get_tree().get_first_node_in_group("joueur")
		if j and j.global_position.distance_to(global_position) < 30.0:
			Sons.jouer_ici("grince", global_position, -16.0 + randf() * 3.0, randf_range(0.42, 0.66))


## Le plateau le plus proche d'un point (pour les essais).
func plateau(p: Vector3) -> AnimatableBody3D:
	var r := _plateaux[0]
	for b in _plateaux:
		if b.global_position.distance_to(p) < r.global_position.distance_to(p):
			r = b
	return r
