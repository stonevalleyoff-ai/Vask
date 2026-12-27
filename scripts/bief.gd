class_name Bief
extends Node3D
## Une retenue d'eau : son niveau monte et descend. Le nœud est au centre, taille en mètres.

@export var taille := Vector2(40, 40)
@export var fond := -86.0
@export var bas := -84.4
@export var haut := -73.6
## Mètres par seconde.
@export var montee := 0.45
@export var descente := 1.1
@export var couleur := Vector3(0.03, 0.19, 0.34)
@export var reflet := Vector3(0.16, 0.50, 0.66)
@export var rond := false
var niveau := -99.0
var _voulu := -99.0
var _plan: Eau


func _ready() -> void:
	_plan = Eau.new()
	_plan.taille = taille
	_plan.fond = couleur
	_plan.reflet = reflet
	_plan.dessin = true
	add_child(_plan)
	(_plan.material_override as ShaderMaterial).set_shader_parameter("rond", rond)
	_plan.top_level = true
	_poser()


func viser(h: float, tout_de_suite := false) -> void:
	_voulu = h
	if tout_de_suite:
		niveau = h
	elif niveau < fond:
		niveau = fond
	_poser()


func _poser() -> void:
	if _plan:
		_plan.visible = niveau > fond + 0.03
		_plan.global_position = Vector3(global_position.x, niveau, global_position.z)


func _physics_process(dt: float) -> void:
	if niveau == _voulu:
		return
	niveau = move_toward(niveau, _voulu, (montee if _voulu > niveau else descente) * dt)
	_poser()


## Mètres d'eau au-dessus d'un point.
func hauteur(p: Vector3) -> float:
	if absf(p.x - global_position.x) > taille.x * 0.5 or absf(p.z - global_position.z) > taille.y * 0.5 or p.y < fond - 6.0:
		return 0.0
	if rond and Vector2(p.x - global_position.x, p.z - global_position.z).length() > taille.x * 0.48:
		return 0.0
	return maxf(0.0, niveau - p.y)
