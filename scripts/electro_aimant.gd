class_name ElectroAimant
extends StaticBody3D
## Une plaque de fer qui n'attire que par moments : ses anneaux d'or s'allument, puis vacillent, puis s'éteignent, et tout ce qui y pendait tombe.
## Le Frein allonge chaque temps. L'origine est au milieu de la face du dessous, celle où l'on marche. Enfants : Dessin, Lueur.

@export var allume := 2.8
@export var eteint := 1.5
## Où elle en est au départ, en secondes.
@export var decalage := 0.0
const PREVIENT := 0.7
var marge_frein := 2.0
var _t := 0.0
var _frein := 0.0
var _on := true


func _ready() -> void:
	add_to_group("freinable")
	add_to_group("lisse")
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = 1.5
	f.shape.height = 0.3
	f.position.y = 0.15
	add_child(f)
	_t = decalage
	_regler(fposmod(_t, allume + eteint) < allume, false)


func freiner(t: float) -> void:
	_frein = t


func ralentie() -> bool:
	return _frein > 0.0


func centre() -> Vector3:
	return global_position


func _regler(on: bool, bruit := true) -> void:
	_on = on
	if on:
		add_to_group("aimant")
	else:
		remove_from_group("aimant")
	$Lueur.visible = on
	if bruit:
		Sons.jouer_ici("verrou", global_position, -4.0 if on else -9.0, 1.7 if on else 1.1)


func _physics_process(dt: float) -> void:
	_frein -= dt
	_t += dt * (0.25 if _frein > 0.0 else 1.0)
	var u := fposmod(_t, allume + eteint)
	if (u < allume) != _on:
		_regler(u < allume)
	if _on:
		$Lueur.visible = u < allume - PREVIENT or fmod(u, 0.16) < 0.09
