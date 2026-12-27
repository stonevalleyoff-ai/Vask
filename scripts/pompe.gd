class_name Pompe
extends Node3D
## La pompe des pirates. Elle vide l'aqueduc pour refroidir leurs machines. Trois raccords à faire sauter.

signal cedee
## Les raccords, autour de la pompe : deux sur le barrage, un sur la cuve.
@export var raccords := PackedVector3Array()
var _reste := 0
var _t := 0.0
var _corps: MeshInstance3D
var _bruit: AudioStreamPlayer3D
var _fuites: Array[Vector3] = []
var _folle := 0.0
var _morte := false
var _region: Region


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	_corps = MeshInstance3D.new()
	_corps.mesh = Aqueduc.forme("pompe")
	_corps.material_override = Aqueduc.matiere(Vector3(1.45, 1.36, 1.18))
	add_child(_corps)
	var s := StaticBody3D.new()
	add_child(s)
	for q in [[Vector3(6.2, 3.5, 3.0), Vector3(0, 1.75, 0)], [Vector3(2.8, 1.6, 1.8), Vector3(0, 4.2, 0)]]:
		var f := CollisionShape3D.new()
		f.shape = BoxShape3D.new()
		f.shape.size = q[0]
		f.position = q[1]
		s.add_child(f)
	_bruit = AudioStreamPlayer3D.new()
	_bruit.bus = &"Effets"
	_bruit.stream = Sons.boucle("reacteur")
	_bruit.pitch_scale = 0.62
	_bruit.unit_size = 11.0
	_bruit.max_distance = 90.0
	_bruit.volume_db = -8.0
	add_child(_bruit)
	await get_tree().process_frame
	if _region.eau:
		epave()
		return
	_bruit.play()
	for o in raccords:
		var a := Attache.new()
		a.position = o
		a.rompue.connect(_rompue.bind(o))
		add_child(a)
		_reste += 1


## Après l'explosion : une carcasse de travers, muette.
func epave() -> void:
	_morte = true
	_bruit.stop()
	_corps.rotation = Vector3(0.10, 0.12, -0.13)
	_corps.position = Vector3(0.3, -0.45, 0.2)
	(_corps.material_override as ShaderMaterial).set_shader_parameter("lumiere", Vector3(0.80, 0.80, 0.76))


func _rompue(o: Vector3) -> void:
	_reste -= 1
	_fuites.append(global_position + o)
	_region.joueur.secouer(0.3)
	Sons.jouer_ici("vapeur", global_position + o, 3.0, 0.8)
	_bruit.pitch_scale += 0.16
	if _reste > 0:
		_region.hud.dire("Un raccord de moins. La pompe force. Encore %d." % _reste, 2.8)
		return
	_folle = 1.5
	_region.hud.dire("La pompe s'emballe !", 2.0)


func _physics_process(dt: float) -> void:
	if _morte:
		return
	_t += dt
	# elle tousse et tremble, de plus en plus
	var k := 0.012 + 0.02 * (raccords.size() - _reste) + (0.09 if _folle > 0.0 else 0.0)
	_corps.position = Vector3(sin(_t * 47.0), sin(_t * 61.0), sin(_t * 53.0)) * k
	if fmod(_t, 0.24) < dt:
		var e := Effets.ici(self)
		e.fumee(global_position + Vector3(-2.6, 7.3, -0.6), Vector3.UP, 2, 0.5, 2.2, 1.6)
		for f in _fuites:
			e.gerbe(f, (global_position + Vector3(0, 1, 0) - f).normalized() + Vector3(0, 0.5, 0), Color("bfeee6"), 9, 9.0, 24.0, 0.13, 0.7)
	if _folle > 0.0:
		_folle -= dt
		_bruit.pitch_scale += dt * 0.7
		_region.joueur.secouer(0.12)
		if _folle <= 0.0:
			_exploser()


func _exploser() -> void:
	var c := global_position + Vector3(0, 2.4, 0)
	epave()
	Sons.jouer("explose", 3.0, 0.75)
	Sons.jouer("crash", 0.0, 0.8)
	_region.joueur.secouer(1.2)
	var e := Effets.ici(self)
	for i in 5:
		var d := Vector3(randf_range(-1, 1), randf_range(0.3, 1), randf_range(-1, 1)).normalized()
		Etincelles.creer(get_parent(), c + d * 1.4, Color("ffb347") if i % 2 else Color("ff7a3a"), 40, 14.0, 0.24)
		e.debris(c + d, d, Color(0.45, 0.22, 0.12), 12, 11.0, 0.3)
		e.fumee(c + d * 1.5, d, 6, 1.6, 3.0, 2.6)
	e.eclairer(c, Color("ffb060"), 3.0, 26.0)
	for g in ["pirates", "drones"]:
		for n in get_tree().get_nodes_in_group(g):
			if n.has_method("toucher") and n.global_position.distance_to(global_position) < 8.5:
				n.toucher(60.0, c)
	var j := _region.joueur
	if j.global_position.distance_to(global_position) < 5.0:
		j.pousser((j.global_position - global_position).normalized() * 9.0 + Vector3(0, 5, 0), 12.0)
	cedee.emit()
