class_name Presse
extends AnimatableBody3D
## Presse oumée. Trop rapide pour passer : le Frein la ralentit. Solide même ralentie.

@export var decalage := 0.0
@export var course := 4.0
@export var vitesse_rapide := 15.0
@export var vitesse_lente := 1.5
@export var marge_frein := 2.0
@export var matiere := Bloc.Matiere.COQUE

var _phase := 0.0
var _frein := 0.0
var _base := 0.0
var _lisere: StandardMaterial3D


func _ready() -> void:
	_phase = decalage
	_base = position.y
	_lisere = $Lisere.material_override.duplicate()
	$Lisere.material_override = _lisere
	$Dessin.mesh = Bloc.boite(Vector3(6.9, 20, 3), matiere)
	$Dessin.material_override = Bloc.peint()


func freiner(t: float) -> void:
	_frein = t + 0.5


func ralentie() -> bool:
	return _frein > 0.0


func _physics_process(dt: float) -> void:
	_frein -= dt
	_phase += dt * (vitesse_lente if ralentie() else vitesse_rapide)
	position.y = _base + clampf((sin(_phase) - 0.25) * 3.0, 0.0, 1.0) * course
	_lisere.albedo_color = Color("8fe9ff") if ralentie() else Color("ff4a2b")
	_lisere.emission = _lisere.albedo_color
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or not j.actif:
		return
	var d := j.global_position - global_position
	var bas := global_position.y - 2.5
	if absf(d.z) > 1.5 + 0.34 or absf(d.x) > 3.8 or j.global_position.y > bas + 4.0 or j.global_position.y + (0.95 if j.bas else 1.75) < bas:
		return
	if not ralentie():
		j.blesser(20.0)
		j.reapparaitre("Trop rapide. Ralentis les presses avec le Frein.")
	elif bas - j.global_position.y > 0.97 and j.au_sol():
		j.bas = true
	else:
		var s := 1.0 if d.z > 0.0 else -1.0
		j.global_position.z = global_position.z + s * 1.95
		j.velocity = Vector3(0, 2, s * 7.0)
		j.bas = false
		j.invulnerable = 0.0
		j.blesser(12.0)
