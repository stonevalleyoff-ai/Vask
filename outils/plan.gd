extends SceneTree
## Sort ce qu'il faut pour la carte holographique (outils/plan.py) : les solides de chaque zone, ses salles et ses passages.
## godot --headless -s outils/plan.gd     écrit /tmp/plan_<zone>.json et .bin
const ZONES := ["dunes_region", "grottes", "aqueduc", "temple", "arene"]
## Ce qui s'ouvre, tombe ou bouge n'est pas un mur : la carte passe au travers.
const PASSANTS := ["Barriere", "Raccourci", "Battants", "BlocChute", "PorteOumee", "Rideau", "Effondrement", "Illusion", "Descente", "Hangar"]
var _i := 0
var _t := 0
var _n: Node


func _physics_process(_d: float) -> bool:
	if _n == null:
		if _i >= ZONES.size():
			return true
		load("res://scripts/region.gd").passage = {"etat": {"bottes": true, "tympane": true, "montecharge": true, "faits": ["embuscade", "gardien", "grande_porte", "fouisseuse"]}, "sauvegarde": "", "entree": "x", "energie": 100.0}
		_n = load("res://scenes/region/%s.tscn" % ZONES[_i]).instantiate()
		_n.sauvegarde = ""
		_n.avec_pirates = false
		root.add_child(_n)
		current_scene = _n
		_t = 0
	_t += 1
	if _t == 12:
		_sortir(ZONES[_i])
		_n.free()
		_n = null
		_i += 1
	return false


func _sortir(zone: String) -> void:
	var tri := PackedVector3Array()
	var d := {"salles": [], "passages": [], "genres": {}}
	for c in _n.find_children("*", "CollisionShape3D", true, false):
		var b: Node = c.get_parent()
		if not b is StaticBody3D or b is AnimatableBody3D or c.shape == null or c.disabled:
			continue
		var g := _genre(b)
		var q: Node = b
		var passe := false
		while q and q != _n:
			if _genre(q) in PASSANTS:
				passe = true
			q = q.get_parent()
		var f: PackedVector3Array = c.shape.get_faces() if c.shape is ConcavePolygonShape3D else c.shape.get_debug_mesh().get_faces()
		if c.shape is BoxShape3D:
			var m := BoxMesh.new()
			m.size = c.shape.size
			f = m.get_faces()
		var e: Array = d.genres.get(g, [0, 0, passe])
		d.genres[g] = [e[0] + 1, e[1] + f.size() / 3, passe]
		if passe:
			continue
		for p in f:
			tri.append(c.global_transform * p)
	for s in _n.get_node("Salles").get_children():
		if _genre(s) == "Salle":
			d.salles.append({"code": s.code, "nom": s.nom, "o": _l(s.position), "t": _l(s.taille), "depart": _l(s.depart), "secret": s.secret})
	for p in _n.find_children("*", "", true, false):
		if _genre(p) == "Passage":
			d.passages.append({"o": _l(p.global_position), "vers": p.vers, "code": p.code})
	d.tri = tri.size() / 3
	FileAccess.open("/tmp/plan_%s.bin" % zone, FileAccess.WRITE).store_buffer(tri.to_byte_array())
	FileAccess.open("/tmp/plan_%s.json" % zone, FileAccess.WRITE).store_string(JSON.stringify(d))
	print(zone, " triangles ", d.tri, " genres ", d.genres, " passages ", d.passages)


func _l(v: Vector3) -> Array:
	return [v.x, v.y, v.z]


## Le nom de sa classe. (Un script lancé par -s ne peut pas nommer les classes du jeu : elles ne sont pas encore prêtes.)
func _genre(n: Node) -> String:
	return "" if n.get_script() == null else String(n.get_script().get_global_name())
