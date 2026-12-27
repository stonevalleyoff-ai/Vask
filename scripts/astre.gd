class_name Astre
extends Node3D
## La grande mécanique du hall : les mondes tournent autour d'un Oumé. Elle ralentit avec le Frein.

const VITESSES := [0.52, -0.31, 0.19, -0.12]
const PENCHES := [Vector3(0.22, 0, 0.10), Vector3(-0.16, 0, 0.24), Vector3(0.10, 0, -0.20), Vector3(-0.30, 0, -0.08)]
var marge_frein := 6.0
var _lent := 0.0
var _k := 1.0
var _roues: Array[Node3D] = []


func _ready() -> void:
	add_to_group("freinable")
	var mat := Temple.matiere(Vector3(1.0, 0.92, 0.76))
	for n in ["astre_tige", "astre_centre", "astre_1", "astre_2", "astre_3", "astre_4"]:
		var p := Node3D.new()
		var m := MeshInstance3D.new()
		m.mesh = Temple.forme(n)
		m.material_override = mat
		p.add_child(m)
		add_child(p)
		if n == "astre_tige":
			p.position.y = 1.0
		elif n != "astre_centre":
			p.rotation = PENCHES[_roues.size()]
			m.rotation.y = _roues.size() * 1.9
			_roues.append(m)


func centre() -> Vector3:
	return global_position


func freiner(t: float) -> void:
	_lent = t


func _process(dt: float) -> void:
	_lent -= dt
	_k = move_toward(_k, 0.08 if _lent > 0.0 else 1.0, dt * 1.5)
	for i in _roues.size():
		_roues[i].rotate_y(VITESSES[i] * _k * dt)
