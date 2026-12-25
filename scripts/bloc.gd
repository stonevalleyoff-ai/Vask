@tool
class_name Bloc
extends StaticBody3D
## Brique de niveau. Change la taille et la matière dans l'inspecteur : le dessin et la collision suivent.

enum Matiere { ROCHE, PALE, DORE, SOMBRE, COQUE, ROUILLE, VERRE, FERME }
const COULEURS := {
	Matiere.ROCHE: [Color("3f7f80"), Color("28595d"), 0.5, 0.0, 0.0],
	Matiere.PALE: [Color("e6d9bd"), Color("b9a684"), 0.7, 0.0, 0.0],
	Matiere.DORE: [Color("f0cf4c"), Color("c79b2c"), 0.5, 0.1, 0.16],
	Matiere.SOMBRE: [Color("33383f"), Color("191c21"), 0.42, 0.45, 0.0],
	Matiere.COQUE: [Color("8d7a6e"), Color("4a3d38"), 0.6, 0.25, 0.0],
	Matiere.ROUILLE: [Color("b8623a"), Color("6b3423"), 0.7, 0.15, 0.0],
	Matiere.VERRE: [Color("4f9f93"), Color("9fe0cf"), 0.3, 0.0, 0.06],
	Matiere.FERME: [Color("7a2f2a"), Color("ff7a59"), 0.5, 0.2, 0.12],
}
static var _materiaux := {}

@export var taille := Vector3(4, 1, 4):
	set(v):
		taille = v
		_refaire()
@export var matiere := Matiere.ROCHE:
	set(v):
		matiere = v
		_refaire()

var _dessin: MeshInstance3D
var _forme: CollisionShape3D


func _ready() -> void:
	_refaire()


static func materiau(m: Matiere) -> ShaderMaterial:
	if not _materiaux.has(m):
		var c: Array = COULEURS[m]
		var s := ShaderMaterial.new()
		s.shader = load("res://shaders/panneau.gdshader")
		s.set_shader_parameter("couleur", c[0])
		s.set_shader_parameter("joint", c[1])
		s.set_shader_parameter("rugosite", c[2])
		s.set_shader_parameter("metal", c[3])
		s.set_shader_parameter("lueur", c[4])
		_materiaux[m] = s
	return _materiaux[m]


func _refaire() -> void:
	if not is_inside_tree():
		return
	if _dessin == null:
		_dessin = MeshInstance3D.new()
		_dessin.mesh = BoxMesh.new()
		add_child(_dessin)
		_forme = CollisionShape3D.new()
		_forme.shape = BoxShape3D.new()
		add_child(_forme)
	(_dessin.mesh as BoxMesh).size = taille
	(_forme.shape as BoxShape3D).size = taille
	_dessin.material_override = materiau(matiere)
	# les petits blocs ne se dessinent que de près
	var l := taille.length()
	_dessin.visibility_range_end = 24.0 + l * 16.0 if l < 5.0 else 0.0


## Fait disparaître le bloc (portes).
func ouvrir() -> void:
	visible = false
	_forme.set_deferred("disabled", true)


func fermer() -> void:
	visible = true
	_forme.set_deferred("disabled", false)
