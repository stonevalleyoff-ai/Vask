class_name PierreAnneau
extends BlocChute
## Une pierre qui tombe, avec un anneau d'or dessous. Tant qu'elle tombe, le fil n'y tient pas. Figée par l'Ancre, elle porte Soren au bout du Grappin.

var anneau: Anneau


func _ready() -> void:
	super()
	anneau = Anneau.new()
	anneau.libre = false
	anneau.position = Vector3(0, -taille.y * 0.5 - 1.5, 0)
	add_child(anneau)
	var c := MeshInstance3D.new()
	c.mesh = BoxMesh.new()
	c.mesh.size = Vector3(0.16, 0.9, 0.16)
	c.position.y = -taille.y * 0.5 - 0.4
	c.material_override = Bloc.materiau(Bloc.Matiere.PALE)
	add_child(c)


func ancrer(t: float) -> void:
	super(t)
	anneau.libre = true


func lacher() -> void:
	super()
	anneau.libre = false
