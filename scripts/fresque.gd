class_name Fresque
extends MeshInstance3D
## Une fresque oumée : on la lit avec la visière.

@export var titre := ""
@export_multiline var texte := ""
@export var image: Texture2D
var rayon_cible := 1.6
var repos_scan := 6.0


func _ready() -> void:
	add_to_group("scannables")
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/fresque.gdshader")
	m.set_shader_parameter("image", image)
	material_override = m
	Temple._mats.append(m)


func centre() -> Vector3:
	return global_transform * mesh.get_aabb().get_center()


func fiche() -> Array:
	return ["fresque_" + String(name).to_lower(), titre, texte]
