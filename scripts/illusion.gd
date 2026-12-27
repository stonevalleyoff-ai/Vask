@tool
class_name Illusion
extends Node3D
## Fausse paroi : elle ressemble à un mur, mais on passe à travers. Le scan la démasque.

@export var taille := Vector3(1, 2, 2)
@export var matiere := Bloc.Matiere.COQUE
var _mur: MeshInstance3D
var _trame: MeshInstance3D


func _ready() -> void:
	_mur = MeshInstance3D.new()
	_mur.mesh = Bloc.boite(taille, matiere)
	_mur.material_override = Bloc.peint()
	add_child(_mur)
	_trame = MeshInstance3D.new()
	_trame.mesh = BoxMesh.new()
	_trame.mesh.size = taille
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = Color(0.56, 0.91, 1.0, 0.28)
	_trame.material_override = m
	_trame.visible = false
	add_child(_trame)


func _process(_dt: float) -> void:
	if Engine.is_editor_hint():
		return
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	var vu := j != null and j.scan and j.global_position.distance_to(global_position) < 30.0
	_mur.visible = not vu
	_trame.visible = vu
