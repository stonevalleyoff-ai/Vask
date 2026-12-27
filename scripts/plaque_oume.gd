class_name PlaqueOume
extends Node3D
## Plaque à fouler : active tant que Soren ou son écho est dessus.

@export var rayon := 1.15
var _actif := false
var _dalle: Node3D
var _mat: StandardMaterial3D


func _ready() -> void:
	_mat = Portail._lueur(Lisere.DORT)
	_dalle = Node3D.new()
	add_child(_dalle)
	for q in [[[[rayon * 1.18, 0.0], [rayon * 1.18, 0.05], [rayon * 1.05, 0.09], [0.0, 0.09]], Bloc.materiau(Bloc.Matiere.PALE)], [[[rayon * 0.92, 0.095], [rayon * 0.80, 0.095]], _mat], [[[rayon * 0.42, 0.095], [rayon * 0.30, 0.095]], _mat]]:
		var m := MeshInstance3D.new()
		m.mesh = Terminal._tourne(q[0])
		m.material_override = q[1]
		_dalle.add_child(m)


func actif() -> bool:
	return _actif


func _physics_process(_dt: float) -> void:
	var a := false
	for c in get_tree().get_nodes_in_group("poids") + get_tree().get_nodes_in_group("joueur"):
		var d: Vector3 = c.global_position - global_position
		a = a or (Vector2(d.x, d.z).length() < rayon and absf(d.y) < 0.6)
	if a != _actif:
		_actif = a
		Sons.jouer("presse", -14.0, 1.6 if a else 1.2)
	_mat.albedo_color = Lisere.FIGE if a else Lisere.DORT
	_dalle.position.y = lerpf(_dalle.position.y, -0.05 if a else 0.0, 0.2)
