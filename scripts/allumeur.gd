class_name Allumeur
extends Node3D
## L'Allumeur : un petit automate qui fait encore sa ronde, lanterne après lanterne. Il est seul dans la ville depuis mille ans.
## Il ne craint pas Soren. S'il l'approche, il s'arrête et le regarde ; si on le bouscule d'un tir, il file un peu plus loin.

const PIECES := "res://scenes/region/faubourgs/piece_%s.res"
@export var ronde := PackedVector3Array()
@export var depart := 0.0
const PAS := 1.25
var _s := 0.0                     # où il en est, en mètres
var _long := PackedFloat32Array()
var _corps: Node3D
var _tete: Node3D
var _bras: Node3D
var _jambes: Array[Node3D] = []
var _feu: OmniLight3D
var _t := 0.0
var _halte := 0.0
var _depuis := 0.0                # mètres depuis la dernière halte
var _regarde := 0.0
var _vu := 0.0
var _file := 0.0
var _region: Region
var _pas := 0.0


func _ready() -> void:
	add_to_group("scannables")
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	var l := 0.0
	_long.append(0.0)
	for i in range(1, ronde.size()):
		l += ronde[i].distance_to(ronde[i - 1])
		_long.append(l)
	_s = fposmod(depart, maxf(l, 1.0))
	_corps = Node3D.new()
	add_child(_corps)
	_corps.add_child(Ville.piece(PIECES % "allumeur_corps"))
	_tete = Node3D.new()
	_tete.position = Vector3(0, 1.02, 0)
	_corps.add_child(_tete)
	_tete.add_child(Ville.piece(PIECES % "allumeur_tete"))
	_bras = Node3D.new()
	_bras.position = Vector3(0.36, 0.86, 0)
	_corps.add_child(_bras)
	_bras.add_child(Ville.piece(PIECES % "allumeur_bras"))
	for x in [-0.17, 0.17]:
		var j := Node3D.new()
		j.position = Vector3(x, 0.42, 0)
		add_child(j)
		j.add_child(Ville.piece(PIECES % "allumeur_jambe"))
		_jambes.append(j)
	_feu = OmniLight3D.new()
	_feu.light_color = Color(1.0, 0.72, 0.36)
	_feu.light_energy = 1.6
	_feu.omni_range = 7.5
	_feu.omni_attenuation = 1.2
	_feu.position = Vector3(0, 1.75, -0.45)
	_bras.add_child(_feu)
	var t := Touche.new().poser(0.45, 1.5, 0.75)
	t.touche.connect(func():
		_file = 5.0
		_halte = 0.0
		_regarde = 0.0
		Sons.jouer_ici("servo", centre(), -4.0, 1.9))
	add_child(t)
	_poser()


func centre() -> Vector3:
	return global_position + Vector3(0, 0.95, 0)


func fiche() -> Array:
	return ["allumeur", "L'ALLUMEUR", "Automate oumé, encore en marche. Il fait le tour des lanternes. On ne lui a jamais dit que c'était fini."]


func _ou(s: float) -> Array:
	var i := 1
	while i < _long.size() - 1 and _long[i] < s:
		i += 1
	var k := (s - _long[i - 1]) / maxf(_long[i] - _long[i - 1], 0.001)
	return [ronde[i - 1].lerp(ronde[i], clampf(k, 0.0, 1.0)), (ronde[i] - ronde[i - 1]).normalized()]


func _poser() -> void:
	var o := _ou(_s)
	position = o[0]
	rotation.y = atan2(-o[1].x, -o[1].z)


func _physics_process(dt: float) -> void:
	if ronde.size() < 2 or _region == null:
		return
	_t += dt
	var j := _region.joueur
	var d := j.global_position.distance_to(global_position)
	if d > 90.0:
		_s = fposmod(_s + PAS * dt, _long[_long.size() - 1])      # hors de vue, il continue sa ronde, sans qu'on calcule le reste
		_poser()
		return
	_vu = maxf(0.0, _vu - dt)
	_file = maxf(0.0, _file - dt)
	if _file <= 0.0 and _vu <= 0.0 and d < 3.6:
		_regarde = 3.4
		_vu = 16.0
		Sons.jouer_ici("servo", centre(), -12.0, 1.5)
	_regarde = maxf(0.0, _regarde - dt)
	_halte = maxf(0.0, _halte - dt)
	var marche := _regarde <= 0.0 and _halte <= 0.0
	# il ne passe pas à travers Soren : il attend qu'on le laisse passer
	if marche and d < 1.15 and (j.global_position - global_position).dot(-global_basis.z) > 0.0:
		marche = false
	if marche:
		var v := PAS * (2.4 if _file > 0.0 else 1.0)
		_s += v * dt
		_depuis += v * dt
		if _s >= _long[_long.size() - 1]:
			_s = 0.0
		_pas += v * dt * 5.2
		if _depuis > 11.0:
			_depuis = 0.0
			_halte = 2.6
			Sons.jouer_ici("allume", _bras.global_position + Vector3(0, 2, 0), -9.0, randf_range(0.95, 1.1))
	var o := _ou(_s)
	position = o[0]
	rotation.y = lerp_angle(rotation.y, atan2(-o[1].x, -o[1].z), minf(1.0, dt * 3.0))
	for i in 2:
		_jambes[i].rotation.x = sin(_pas + i * PI) * (0.55 if marche else 0.0)
	_corps.position.y = absf(sin(_pas)) * 0.045 if marche else sin(_t * 1.6) * 0.008
	_corps.rotation.z = sin(_pas) * 0.05 if marche else 0.0
	# la perche : basse en marchant, levée vers la lanterne pendant la halte
	var but := -0.15
	if _halte > 0.0:
		but = 0.35 * sin(clampf((2.6 - _halte) / 2.6, 0.0, 1.0) * PI)
	_bras.rotation.x = lerpf(_bras.rotation.x, but, minf(1.0, dt * 4.0))
	var vers := 0.0
	var haut := 0.0
	if _regarde > 0.0:
		var l := to_local(j.camera.global_position) - Vector3(0, 1.2, 0)
		vers = clampf(atan2(-l.x, -l.z), -1.5, 1.5)
		haut = clampf(atan2(l.y, Vector2(l.x, l.z).length()), -0.4, 0.6)
	elif _halte > 0.0:
		haut = 0.45
	_tete.rotation.y = lerp_angle(_tete.rotation.y, vers, minf(1.0, dt * 5.0))
	_tete.rotation.x = lerpf(_tete.rotation.x, haut, minf(1.0, dt * 5.0))
	_feu.light_energy = 1.6 + 0.25 * sin(_t * 9.0) * sin(_t * 5.3)
