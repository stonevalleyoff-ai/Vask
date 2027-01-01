class_name Couveuse
extends Node3D
## La bête qui couve sous les Forges. Tant que Soren est loin, c'est un rocher qui respire. Quand il passe au-dessus d'elle, elle ouvre un œil, et le feu lui monte sous la peau.
## À partir de quelle distance (à plat) elle le sent.
@export var portee := 34.0
var _mat: ShaderMaterial
var _t := 0.0
var _oeil := 0.0
var _veut := 0.0
var _avant := 0.0


func _ready() -> void:
	_mat = ($couveuse as MeshInstance3D).material_override


func _process(dt: float) -> void:
	_t += dt * (0.55 + 0.5 * _oeil)
	# une longue inspiration, un temps d'arrêt, un souffle court
	var c := fmod(_t, TAU)
	if c < _avant:
		# de près, on l'entend prendre son air
		Sons.jouer_ici("couveuse", to_global(Vector3(0, 3, 14)), 2.0, 1.0)
	_avant = c
	var s := sin(c) if c < PI * 0.5 else (1.0 if c < PI * 0.8 else cos((c - PI * 0.8) / 1.2))
	var r := get_tree().current_scene as Region
	if r and r.joueur:
		var d := r.joueur.global_position - global_position
		_veut = 1.0 - smoothstep(portee * 0.72, portee, Vector2(d.x, d.z).length())
	_oeil = move_toward(_oeil, _veut, dt * (0.35 if _veut > _oeil else 0.12))
	_mat.set_shader_parameter("souffle", s)
	_mat.set_shader_parameter("ouvert", _oeil * (0.0 if fmod(_t, 9.0) < 0.12 else 1.0))
	_mat.set_shader_parameter("colere", _oeil)
