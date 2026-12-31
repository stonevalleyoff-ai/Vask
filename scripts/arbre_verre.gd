class_name ArbreVerre
extends StaticBody3D
## Un arbre, une branche ou une pousse des Profondeurs : du verre soufflé (outils/profondeurs_pieces.py), dans sa matière à lui.

@export var forme := ""               # nom de la pièce, dans scenes/region/profondeurs_pieces
@export var solide := true
const DOSSIER := "res://scenes/region/profondeurs_pieces/%s.res"
static var _matiere: ShaderMaterial


## La même matière pour tout le verre soufflé : la forêt entière s'allume d'un seul réglage.
static func matiere() -> ShaderMaterial:
	if _matiere == null:
		_matiere = ShaderMaterial.new()
		_matiere.shader = load("res://shaders/verre_souffle.gdshader")
	return _matiere


static func dessin(n: String) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.name = "Dessin"
	m.mesh = load(DOSSIER % n)
	m.material_override = matiere()
	return m


func _ready() -> void:
	var m := dessin(forme)
	add_child(m)
	if solide:
		Voisinage.solidifier(self, m.mesh)
	else:
		collision_layer = 0
