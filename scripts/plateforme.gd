extends AnimatableBody3D
## Plateforme qui va et vient. Le Frein la ralentit, et elle transporte le joueur.

@export var amplitude := 10.0
@export var vitesse := 4.2
@export var vitesse_lente := 0.35
@export var marge_frein := 8.0
var _phase := 0.0
var _frein := 0.0
var _x0 := 0.0


func _ready() -> void:
	_x0 = position.x
	$Dessin.mesh = Bloc.boite(Vector3(5.5, 1.2, 7), Bloc.Matiere.DORE)
	$Dessin.material_override = Bloc.peint()


func freiner(t: float) -> void:
	_frein = t + 1.0


func ralentie() -> bool:
	return _frein > 0.0


func _physics_process(dt: float) -> void:
	_frein -= dt
	_phase += dt * (vitesse_lente if ralentie() else vitesse)
	position.x = _x0 + sin(_phase) * amplitude
