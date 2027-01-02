class_name ChariotAimant
extends AnimatableBody3D
## Le chariot du pont roulant : une plaque de fer pendue à ses rails, qui porte Soren la tête en bas. Il va d'un bout à l'autre, attend, et repart. Le Frein le ralentit.
## L'origine est au milieu de la face du dessous, celle où l'on marche. Le même, tout droit, fait un monte-charge. Enfant : Dessin.

@export var vers := Vector3(20, 0, 0)
@export var allure := 4.0
@export var attente := 2.4
var marge_frein := 2.5
var _o := Vector3.ZERO
var _u := 0.0
var _sens := 1.0
var _a := 0.0
var _v := 0.0
var _frein := 0.0


func _ready() -> void:
	sync_to_physics = false
	add_to_group("freinable")
	add_to_group("lisse")
	add_to_group("aimant")
	_o = position
	_a = attente
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = Vector3(3.55, 0.28, 3.25)
	f.position.y = 0.14
	add_child(f)


func freiner(t: float) -> void:
	_frein = t


func ralentie() -> bool:
	return _frein > 0.0


func centre() -> Vector3:
	return global_position


func _physics_process(dt: float) -> void:
	_frein -= dt
	if _frein > 0.0:
		dt *= 0.25
	_a -= dt
	if _a > 0.0:
		_v = 0.0
		return
	var l := vers.length()
	var reste := (1.0 - _u if _sens > 0.0 else _u) * l
	_v = move_toward(_v, minf(allure, 0.35 + reste * 1.2), dt * 3.0)
	_u = clampf(_u + _sens * _v * dt / l, 0.0, 1.0)
	position = _o + vers * _u
	if _u >= 1.0 and _sens > 0.0 or _u <= 0.0 and _sens < 0.0:
		_sens = -_sens
		_a = attente
		Sons.jouer_ici("chaine", global_position, -6.0, 0.7)
