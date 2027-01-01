class_name CreusetMobile
extends AnimatableBody3D
## Un creuset refroidi, pendu à son rail : il va d'un quai à l'autre, attend, et repart. Il porte Soren. Le Frein le ralentit.

@export var vers := Vector3(20, 0, 0)
@export var allure := 5.0
@export var attente := 2.6
@export var rayon := 2.0
## Où il en est au départ, de 0 à 1.
@export var decalage := 0.0
var _o := Vector3.ZERO
var _u := 0.0
var _sens := 1.0
var _a := 0.0
var _frein := 0.0
var _v := 0.0
var marge_frein := 2.0


func _ready() -> void:
	sync_to_physics = false
	add_to_group("freinable")
	add_to_group("lisse")
	_o = position
	_u = decalage
	_a = attente
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = rayon
	f.shape.height = 2.8
	f.position.y = -1.40
	add_child(f)
	position = _o + vers * _u


func freiner(t: float) -> void:
	_frein = t


func ralentie() -> bool:
	return _frein > 0.0


func centre() -> Vector3:
	return global_position + Vector3(0, -1.0, 0)


func _physics_process(dt: float) -> void:
	_frein -= dt
	if _frein > 0.0:
		dt *= 0.2
	_a -= dt
	if _a > 0.0:
		_v = 0.0
		return
	# il prend son élan, et freine avant le quai
	var l := vers.length()
	var reste := (1.0 - _u if _sens > 0.0 else _u) * l
	_v = move_toward(_v, minf(allure, 0.35 + reste * 1.3), dt * 4.0)
	_u = clampf(_u + _sens * _v * dt / l, 0.0, 1.0)
	position = _o + vers * _u
	if _u >= 1.0 and _sens > 0.0 or _u <= 0.0 and _sens < 0.0:
		_sens = -_sens
		_a = attente
		Sons.jouer_ici("chaine", global_position, -6.0, 0.7)
