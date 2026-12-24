@tool
class_name Aiguille
extends StaticBody3D
## Pointe de verre fondu. Change la hauteur et le rayon dans l'inspecteur.

@export var hauteur := 14.0:
	set(v):
		hauteur = v
		_refaire()
@export var rayon := 2.0:
	set(v):
		rayon = v
		_refaire()
var _dessin: MeshInstance3D
var _forme: CollisionShape3D


func _ready() -> void:
	_refaire()


func _refaire() -> void:
	if not is_inside_tree():
		return
	if _dessin == null:
		_dessin = MeshInstance3D.new()
		add_child(_dessin)
		_forme = CollisionShape3D.new()
		add_child(_forme)
	var c := CylinderMesh.new()
	c.top_radius = rayon * 0.06
	c.bottom_radius = rayon
	c.height = hauteur
	c.radial_segments = 6
	c.rings = 1
	_dessin.mesh = c
	_dessin.material_override = Bloc.materiau(Bloc.Matiere.VERRE)
	_dessin.position.y = hauteur / 2.0 - 0.5
	_forme.shape = c.create_convex_shape()
	_forme.position = _dessin.position
