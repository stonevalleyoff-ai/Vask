class_name Harde
extends Node3D
## Les ourambles de la grande caverne, et la boucle qu'ils suivent.

@export var chemin := PackedVector3Array()
@export var nombre := 3
var longueur := 1.0
var betes: Array[Ouramble] = []
var corps: Array[RID] = []
var _cumul := PackedFloat32Array()
var _j: Joueur


func _ready() -> void:
	_cumul.resize(chemin.size() + 1)
	for i in chemin.size():
		_cumul[i + 1] = _cumul[i] + chemin[i].distance_to(chemin[(i + 1) % chemin.size()])
	longueur = _cumul[chemin.size()]
	for i in nombre:
		var b := Ouramble.new()
		b.name = "Ouramble%d" % (i + 1)
		b.harde = self
		add_child(b)
		betes.append(b)
		corps.append(b.get_rid())
	await get_tree().physics_frame
	await get_tree().physics_frame
	if is_inside_tree():
		for i in nombre:
			betes[i].placer(longueur * i / nombre + 6.0)


func joueur() -> Joueur:
	if _j == null:
		_j = get_tree().get_first_node_in_group("joueur")
	return _j


func _segment(s: float) -> int:
	s = fposmod(s, longueur)
	return clampi(_cumul.bsearch(s) - 1, 0, chemin.size() - 1)


func point(s: float) -> Vector3:
	s = fposmod(s, longueur)
	var i := _segment(s)
	return chemin[i].lerp(chemin[(i + 1) % chemin.size()], (s - _cumul[i]) / maxf(0.01, _cumul[i + 1] - _cumul[i]))


func sens(s: float) -> Vector3:
	return (point(s + 1.5) - point(s - 1.5)).normalized()


func sol(p: Vector3, secours: float) -> float:
	var q := PhysicsRayQueryParameters3D.create(Vector3(p.x, secours + 3.0, p.z), Vector3(p.x, secours - 5.0, p.z), 1)
	q.exclude = corps
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	return r.position.y if not r.is_empty() else secours


## Une autre bête juste devant, ou Soren debout sur le sentier : on attend.
func gene(b: Ouramble) -> bool:
	for o in betes:
		if o != b and fposmod(o.s - b.s, longueur) < 11.0:
			return true
	var j := joueur()
	if j == null:
		return false
	var c := b.to_local(j.global_position)
	return c.z > 2.5 and c.z < 7.5 and absf(c.x) < 1.5 and c.y < 2.5
