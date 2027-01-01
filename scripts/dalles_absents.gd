class_name DallesAbsents
extends ChampDalles
## Le sol de la salle des absents : vingt-cinq dalles de pierre au-dessus du vide. Une seule suite tient ; un fantôme la connaît (voir ChampDalles).
## Ici, une dalle tombée revient après quelques secondes.


func _ready() -> void:
	add_to_group("remise")
	var c := randi() % colonnes
	for r in rangees:
		chemin.append(Vector2i(c, r))
		if r < rangees - 1:
			var s: int = [-1, 0, 1, 1, -1][randi() % 5]
			for k in 1 + randi() % 2:
				if s != 0 and c + s >= 0 and c + s < colonnes:
					c += s
					chemin.append(Vector2i(c, r))
	for q in chemin:
		sures[q] = true
	for r in rangees:
		for i in colonnes:
			var d := AnimatableBody3D.new()
			d.sync_to_physics = false
			var f := CollisionShape3D.new()
			f.shape = BoxShape3D.new()
			f.shape.size = Vector3(pas - 0.10, 0.32, pas - 0.10)
			f.position.y = -0.16
			d.add_child(f)
			d.position = place(Vector2i(i, r))
			d.add_child(Ville.piece("res://scenes/region/memoire/piece_dalle.res"))
			add_child(d)
			_dalles[Vector2i(i, r)] = d
	var o := PetitOume.new()
	o.vitesse = 3.4
	o.boucle = false
	o.paroles = PackedStringArray(["Comptez vos pas. Non, pas à voix haute.", "Mon grand-père s'est trompé une fois.", "Et voilà. Comme tous les matins."])
	var l := PackedVector3Array([place(chemin[0]) + Vector3(0, 0, pas * 0.9)])
	for q in chemin:
		l.append(place(q))
	l.append(place(chemin[-1]) - Vector3(0, 0, pas * 0.9))
	o.chemin = l
	add_child(o)


func remise() -> void:
	for q in _dalles:
		_relever(q)
	_chute.clear()


func _relever(q: Vector2i) -> void:
	var d: AnimatableBody3D = _dalles[q]
	d.position = place(q)
	d.collision_layer = 1
	d.visible = true


func _physics_process(dt: float) -> void:
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or j.global_position.distance_to(global_position) > 45.0:
		return
	var p := to_local(j.global_position)
	if j.au_sol():
		var q := Vector2i(roundi(p.x / pas + (colonnes - 1) * 0.5), floori(-p.z / pas))
		if _dalles.has(q) and absf(p.y) < 0.4 and not sures.has(q) and not _chute.has(q):
			_chute[q] = 0.0
			Sons.jouer("eboule", -8.0, 1.3)
	for q in _chute.keys():
		_chute[q] += dt
		var t: float = _chute[q]
		var d: AnimatableBody3D = _dalles[q]
		if t > 0.16 and t < 2.2:
			d.collision_layer = 0
			d.position.y = -11.0 * (t - 0.16) * (t - 0.16)
			d.visible = t < 1.4
		elif t <= 0.16:
			d.position.x = place(q).x + 0.03 * sin(t * 90.0)
		elif t > 6.0 and (absf(p.x - place(q).x) > pas * 0.7 or absf(p.z - place(q).z) > pas * 0.7):
			_relever(q)
			_chute.erase(q)
