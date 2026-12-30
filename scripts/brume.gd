class_name Brume
extends MeshInstance3D
## Une nappe de brume à plat, à une hauteur du gouffre. Elle cache l'étage d'en dessous sans le boucher.

@export var rayon := 32.0
@export var force := 0.6
@export var seuil := 0.46
@export var clair := Vector3(0.90, 0.95, 0.97)
@export var creux := Vector3(0.66, 0.77, 0.84)


func _ready() -> void:
	var p := PlaneMesh.new()
	p.size = Vector2.ONE * rayon * 2.0
	mesh = p
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/brume.gdshader")
	for k in ["rayon", "force", "seuil", "clair", "creux"]:
		m.set_shader_parameter(k, get(k))
	material_override = m
