class_name Rai
extends MeshInstance3D
## Rai de lumière qui tombe du plafond.

@export var rayon := 4.0
@export var hauteur := 30.0
@export var force := 0.18
@export var teinte := Color(0.75, 1.0, 0.62)


func _ready() -> void:
	var c := CylinderMesh.new()
	c.top_radius = rayon * 0.62
	c.bottom_radius = rayon * 1.35
	c.height = hauteur
	c.radial_segments = 20
	c.rings = 1
	c.cap_top = false
	c.cap_bottom = false
	mesh = c
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/rai.gdshader")
	m.set_shader_parameter("force", force)
	m.set_shader_parameter("teinte", Vector3(teinte.r, teinte.g, teinte.b))
	m.set_shader_parameter("grain", load("res://modeles/grain_grotte.png"))
	m.set_shader_parameter("hauteur", hauteur)
	material_override = m
	add_child(Poussiere.rai(rayon * 0.95, hauteur, teinte, clampf(force * 5.5, 0.4, 1.4)))
