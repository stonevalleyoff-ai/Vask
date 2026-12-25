class_name Onde
extends Node3D
## Onde de choc qui court sur le sol. Elle se saute.

@export var vitesse := 13.0
@export var portee := 26.0
@export var degats := 14.0
var _r := 2.0
var _passee := false
var _anneau: MeshInstance3D
var _mat: StandardMaterial3D


func _ready() -> void:
	var t := TorusMesh.new()
	t.inner_radius = 0.93
	t.outer_radius = 1.0
	t.rings = 56
	t.ring_segments = 5
	_mat = StandardMaterial3D.new()
	_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_mat.albedo_color = Color("ff7a3a")
	_anneau = MeshInstance3D.new()
	_anneau.mesh = t
	_anneau.material_override = _mat
	_anneau.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_anneau)
	_anneau.scale = Vector3(_r, 6.0, _r)


func _physics_process(dt: float) -> void:
	_r += vitesse * dt
	_anneau.scale = Vector3(_r, 9.0, _r)
	_mat.albedo_color.a = clampf((portee - _r) / 6.0, 0.0, 1.0)
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j and not _passee:
		var d := Vector2(j.global_position.x - global_position.x, j.global_position.z - global_position.z).length()
		if d < _r:
			_passee = true
			if _r > 2.5 and j.global_position.y - global_position.y < 0.55:
				j.blesser(degats, global_position)
	if _r > portee:
		queue_free()
