class_name Ascenseur
extends Node3D
## Ascenseur oumé : un plateau qui monte et descend bien trop vite le long de la falaise.
## Le Frein le ralentit : on y monte, et il emmène Soren jusqu'à la falaise de l'Observatoire (zone « observatoire »).

@export var haut := 11.5
const VITESSE := 3.4                  # avec Soren dessus, en mètres par seconde
var _t := 0.0
var _frein := 0.0
var _plateau: AnimatableBody3D
var _forme: CollisionShape3D
var _rouage: Node3D
var _porte := false                   # Soren est dessus : il monte d'une traite, sans se presser
var _parti := false


func _ready() -> void:
	add_to_group("freinable")
	_plateau = AnimatableBody3D.new()
	_plateau.sync_to_physics = false
	add_child(_plateau)
	_forme = CollisionShape3D.new()
	_forme.shape = BoxShape3D.new()
	_forme.shape.size = Vector3(6.0, 0.5, 3.0)
	_forme.position.y = -0.07
	_forme.disabled = true
	_plateau.add_child(_forme)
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
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	var l := to_local(j.global_position) if j else Vector3(99, 0, 0)
	var dessus := absf(l.x) < 3.2 and absf(l.z) < 1.8 and l.y > _plateau.position.y - 0.1 and l.y < _plateau.position.y + 2.2
	if _porte:
		_plateau.position.y = minf(haut, _plateau.position.y + VITESSE * dt)
		if _rouage:
			_rouage.rotation.z += dt * 2.0
		if not dessus and not _parti:
			_porte = false                     # descendu en route : le plateau reprend sa course folle
			_forme.disabled = true
			_t = acos(clampf(1.0 - 2.0 * (_plateau.position.y - 0.3) / haut, -1.0, 1.0)) / 9.0
		elif _plateau.position.y > haut - 2.6 and not _parti:
			_partir()
		return
	var lent := _frein > 0.0
	_forme.disabled = not lent
	var v := 0.12 if lent else 1.0
	_t += dt * v
	_plateau.position.y = 0.3 + (0.5 - 0.5 * cos(_t * 9.0)) * haut
	if _rouage:
		_rouage.rotation.z += dt * v * 14.0
	if j == null or not j.actif:
		return
	if lent:
		if dessus and j.au_sol():
			_porte = true
			Sons.jouer("porte", -4.0, 0.7)
		return
	if absf(l.x) < 3.4 and absf(l.z) < 1.9 and l.y < 3.0:
		j.pousser(global_basis * Vector3(0, 4.0, 11.0), 6.0)
		j.indice("Beaucoup trop rapide.", 2.0)


func _partir() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	if p == null or (p as Region).en_route:
		return
	_parti = true
	(p as Region).aller("observatoire", "ob1", "falaise")
