class_name Ascenseur
extends Node3D
## Ascenseur oumé : un plateau qui monte et descend bien trop vite le long de la falaise.
## Le Frein le ralentira. L'étage du haut (l'observatoire) n'est pas encore construit.

@export var haut := 11.5
var _t := 0.0
var _frein := 0.0
var _plateau: Node3D
var _rouage: Node3D


func _ready() -> void:
	add_to_group("freinable")
	_plateau = Node3D.new()
	add_child(_plateau)
	for m in [[Vector3(6.0, 0.4, 3.0), Vector3.ZERO, Bloc.Matiere.PALE], [Vector3(6.2, 0.12, 3.2), Vector3(0, 0.12, 0), Bloc.Matiere.DORE]]:
		var o := MeshInstance3D.new()
		o.mesh = BoxMesh.new()
		o.mesh.size = m[0]
		o.position = m[1]
		o.material_override = Bloc.materiau(m[2])
		_plateau.add_child(o)
	_rouage = get_parent().get_node_or_null("Rouage")


func centre() -> Vector3:
	return _plateau.global_position


func freiner(t: float) -> void:
	_frein = t


func _physics_process(dt: float) -> void:
	_frein -= dt
	var v := 0.12 if _frein > 0.0 else 1.0
	_t += dt * v
	_plateau.position.y = 0.3 + (0.5 - 0.5 * cos(_t * 9.0)) * haut
	if _rouage:
		_rouage.rotation.z += dt * v * 14.0
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or not j.actif:
		return
	var l := to_local(j.global_position)
	if absf(l.x) < 3.4 and absf(l.z) < 1.9 and l.y < 3.0:
		j.pousser(global_basis * Vector3(0, 4.0, 11.0), 6.0)
		j.message.emit("Beaucoup trop rapide.", 2.0)
