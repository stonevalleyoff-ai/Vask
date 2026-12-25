class_name Descente
extends Node3D
## La descente vers le camp : reprise au dernier replat de sable, et drones dans la deuxième moitié.
## Le relief fait tout le reste.
## Le tracé (un point tous les 3 m) vient de outils/descente.py.

@export var trace := PackedVector3Array()
## Distances où l'on reprend après une chute : les replats de sable.
@export var reperes := PackedFloat32Array([0.0])
@export var crevasses := PackedVector2Array()
@export var rochers := PackedFloat32Array()
@export var code_salle := "k0"

const G := Drone.Modele.GUETTEUR
const C := Drone.Modele.CRECELLE
const K := Drone.Modele.COGNEUR
## Distance parcourue, puis drones qui arrivent. Rien avant la crevasse : on apprend d'abord à glisser.
const VAGUES := [[138.0, [G]], [172.0, [K]], [186.0, [G, C]]]

var progres := 0.0
var _i := 0
var _vague := 0
var _drones: Array[Drone] = []
var _dedans := false

@onready var region: Region = get_parent()
@onready var joueur: Joueur = get_parent().get_node("Joueur")


func _ready() -> void:
	joueur.mort.connect(_tombe)


func longueur() -> float:
	return (trace.size() - 1) * 3.0


func point(s: float) -> Vector3:
	var k := clampf(s / 3.0, 0.0, trace.size() - 1.001)
	return trace[int(k)].lerp(trace[int(k) + 1], k - int(k))


func cap(s: float) -> Vector3:
	var v := point(s + 3.0) - point(s - 3.0)
	v.y = 0.0
	return v.normalized()


func _tombe() -> void:
	if not _dedans:
		return
	for d in _drones:
		if is_instance_valid(d):
			d.queue_free()
	_drones.clear()
	var s := _repere()
	_vague = 0
	while _vague < VAGUES.size() and VAGUES[_vague][0] < s - 1.0:
		_vague += 1
	_i = int(s / 3.0)
	progres = s


func _repere() -> float:
	var r := 0.0
	for q in reperes:
		if q <= progres + 0.5:
			r = q
	return r


func _physics_process(dt: float) -> void:
	var avant := _dedans
	_dedans = region.salle != null and region.salle.code == code_salle and joueur.actif
	if not _dedans:
		if avant and joueur.actif and progres < longueur() - 60.0 and region.salle != null and region.salle.code == "k2":
			# passé par-dessus bord, jusqu'au pied du camp : ce serait tricher
			_ramener()
			return
		if region.salle != null and region.salle.code != code_salle and not _drones.is_empty() and not region.salle.secret:
			# arrivés au camp, les drones restent sur place et donnent l'alerte
			for d in _drones:
				if is_instance_valid(d):
					d.se_poser()
			_drones.clear()
			_vague = VAGUES.size()
		return
	var p := joueur.global_position
	if not avant and not region.salle.secret and (_i == 0 or p.distance_to(trace[_i]) > 30.0):
		# il arrive par le camp ou par la cour : on cherche partout
		var loin := 1e9
		for k in trace.size():
			if trace[k].distance_squared_to(p) < loin:
				loin = trace[k].distance_squared_to(p)
				_i = k
	var mieux := 1e9
	var n := _i
	for k in range(maxi(0, _i - 8), mini(trace.size(), _i + 9)):
		var e := Vector2(trace[k].x - p.x, trace[k].z - p.z).length_squared()
		if e < mieux:
			mieux = e
			n = k
	_i = n
	progres = n * 3.0
	var s := _repere()
	joueur.reprise = point(s) + Vector3(0, 0.6, 0)
	var h := cap(s)
	joueur.reprise_lacet = atan2(-h.x, -h.z)
	# au fond d'une crevasse, ou tombé d'un bord
	if p.y < point(progres).y - 7.8:
		_ramener()
		return
	while _vague < VAGUES.size() and progres >= VAGUES[_vague][0]:
		if region.avec_pirates:
			_lacher(VAGUES[_vague][1])
		_vague += 1
	for d in _drones:
		if is_instance_valid(d) and d.global_position.distance_to(p) > 60.0:
			d.queue_free()
	_drones = _drones.filter(func(d): return is_instance_valid(d) and not d.is_queued_for_deletion())


func _ramener() -> void:
	_dedans = false
	_i = int(_repere() / 3.0)
	joueur.reprise = point(_repere()) + Vector3(0, 0.6, 0)
	joueur.energie = maxf(1.0, joueur.energie - 8.0)
	joueur.reapparaitre()


func _lacher(modeles: Array) -> void:
	for i in modeles.size():
		var d := Drone.new()
		d.modele = modeles[i]
		d.escorte = true
		get_parent().add_child(d)
		var s := progres + 24.0
		var h := cap(s)
		var cote := h.cross(Vector3.UP) * (9.0 if (i + _vague) % 2 == 0 else -9.0)
		d.global_position = point(s) + cote + Vector3(0, 6.0, 0)
		d.reset_physics_interpolation()
		d.reperer(true)
		_drones.append(d)
