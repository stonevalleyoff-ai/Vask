class_name Eau
extends MeshInstance3D
## Bassin des grottes. On y patauge : pas de collision.

@export var taille := Vector2(10, 10)
@export var fond := Vector3(0.02, 0.15, 0.19)
@export var reflet := Vector3(0.45, 1.0, 0.85)
## Style « réaliste cartoon » : une eau bleue et pleine, un bord net, quelques reflets larges.
@export var dessin := false


func _ready() -> void:
	var p := PlaneMesh.new()
	p.size = taille
	mesh = p
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/eau.gdshader")
	m.set_shader_parameter("grain", load("res://modeles/grain_grotte.png"))
	m.set_shader_parameter("fond", fond)
	m.set_shader_parameter("reflet", reflet)
	m.set_shader_parameter("dessin", dessin)
	material_override = m
