class_name Descente
extends Node3D
## La grande descente : repères de reprise le long de la piste, et vagues de drones qui poursuivent Soren.
## Le tracé (un point tous les 3 m) vient de outils/descente.py.

@export var trace := PackedVector3Array()
@export var vides := PackedVector2Array()
@export var code_salle := "k0"

const G := Drone.Modele.GUETTEUR
const C := Drone.Modele.CRECELLE
const K := Drone.Modele.COGNEUR
## Distance parcourue, puis drones qui arrivent.
const VAGUES := [[40.0, [G]], [120.0, [K]], [196.0, [G, C]], [276.0, [K, K]], [340.0, [C]], [385.0, [G, K]]]

var progres := 0.0
var _i := 0
var _vague := 0
var _drones: Array[Drone] = []
var _reperes := PackedFloat32Array([0.0])
var _bas := 0.0
var _arrive := false
var _dedans := false

@onready var region: Region = get_parent()
@onready var joueur: Joueur = get_parent().get_node("Joueur")


func _ready() -> void:
	for v in vides:
		_reperes.append(v.y + 5.0)
	_reperes.append(276.0)
	_reperes.sort()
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
	for q in _reperes:
		if q <= progres + 0.5:
			r = q
	return r


func _physics_process(dt: float) -> void:
	_dedans = region.salle != null and region.salle.code == code_salle and joueur.actif
	if not _dedans:
		if region.salle != null and region.salle.code != code_salle and not _drones.is_empty() and not region.salle.secret:
			# arrivés au camp, les drones restent sur place et donnent l'alerte
			for d in _drones:
				if is_instance_valid(d):
					d.se_poser()
			_drones.clear()
			_vague = VAGUES.size()
		return
	var p := joueur.global_position
	var mieux := 1e9
	var n := _i
	for k in range(maxi(0, _i - 12), mini(trace.size(), _i + 14)):
		var e := trace[k].distance_squared_to(p)
		if e < mieux:
			mieux = e
			n = k
	if mieux > 900.0:
		for k in trace.size():
			var e := trace[k].distance_squared_to(p)
			if e < mieux:
				mieux = e
				n = k
	_i = n
	progres = n * 3.0
	var s := _repere()
	joueur.reprise = point(s) + Vector3(0, 0.4, 0)
	var h := cap(s)
	joueur.reprise_lacet = atan2(-h.x, -h.z)
	# tombé dans les dunes : retour au dernier repère
	_bas = _bas + dt if joueur.au_sol() and not joueur.surfe() and _sur_le_sable() and progres < longueur() - 40.0 else 0.0
	if _bas > 0.25 or p.y < point(progres).y - 16.0:
		_bas = 0.0
		joueur.energie = maxf(1.0, joueur.energie - 8.0)
		joueur.reapparaitre()
		return
	while _vague < VAGUES.size() and progres >= VAGUES[_vague][0]:
		if region.avec_pirates:
			_lacher(VAGUES[_vague][1])
		_vague += 1
	for d in _drones:
		if is_instance_valid(d) and d.global_position.distance_to(p) > 60.0:
			d.queue_free()
	_drones = _drones.filter(func(d): return is_instance_valid(d) and not d.is_queued_for_deletion())


func _sur_le_sable() -> bool:
	var r := joueur._rayon(joueur.global_position + Vector3(0, 0.4, 0), joueur.global_position - Vector3(0, 0.6, 0))
	return not r.is_empty() and r.collider is Terrain and not r.collider.is_in_group("piste")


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
