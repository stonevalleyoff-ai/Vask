extends SceneTree
## Sort ce qu'il faut pour la carte holographique (outils/plan.py) : les solides de chaque zone, ses salles et ses passages.
## godot --headless -s outils/plan.gd     écrit /tmp/plan_<zone>.json et .bin
const ZONES := ["dunes_region", "grottes", "aqueduc", "temple", "arene", "chutes", "cite", "chantier", "nids", "vide", "prise", "trone", "observatoire", "profondeurs", "gare", "faubourgs", "marche", "jardins", "conservatoire", "memoire", "cadran", "archives", "grande_porte", "forges", "marteaux", "fleuve", "repaire", "forage", "plafonds"]
## Ce qui s'ouvre, tombe ou bouge n'est pas un mur : la carte passe au travers.
const PASSANTS := ["Porte", "Barriere", "Raccourci", "Battants", "BlocChute", "PorteOumee", "Rideau", "Effondrement", "Illusion", "Descente", "Hangar", "PortePont", "PorteTimbres", "PorteForge", "HerseForge", "MarteauOume", "CreusetMobile", "Braisin", "ClocheForge", "Traqueuse", "CascadeVive", "TrappeCamp"]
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
	var d := {"salles": [], "genres": {}}
	for b in _n.find_children("*", "StaticBody3D", true, false):
		if b is AnimatableBody3D:
			continue
		var g := _genre(b)
		var q: Node = b
		var passe := false
		while q and q != _n:
			if _genre(q) in PASSANTS:
				passe = true
			q = q.get_parent()
		for o in b.get_shape_owners():
			if b.is_shape_owner_disabled(o):
				continue
			var x: Transform3D = b.global_transform * b.shape_owner_get_transform(o)
			for k in b.shape_owner_get_shape_count(o):
				var s: Shape3D = b.shape_owner_get_shape(o, k)
				var f: PackedVector3Array = s.get_faces() if s is ConcavePolygonShape3D else s.get_debug_mesh().get_faces()
				if s is BoxShape3D:
					var m := BoxMesh.new()
					m.size = s.size
					f = m.get_faces()
				var e: Array = d.genres.get(g, [0, 0, passe])
				d.genres[g] = [e[0] + 1, e[1] + f.size() / 3, passe]
				if not passe:
					for v in f:
						tri.append(x * v)
					# au plafond, Soren marche la tête en bas : une copie de la plaque, retournée, à la hauteur de sa tête
					if b.is_in_group("aimant"):
						for i in range(0, f.size() - 2, 3):
							var c := [x * f[i], x * f[i + 1], x * f[i + 2]]
							if (c[1] - c[0]).cross(c[2] - c[0]).y > 0.0:
								c.reverse()
							for v: Vector3 in c:
								tri.append(v - Vector3(0, 1.8, 0))
	for s in _n.get_node("Salles").get_children():
		if _genre(s) == "Salle":
			d.salles.append({"code": s.code, "nom": s.nom, "o": _l(s.global_position), "t": _l(s.taille), "depart": _l(s.depart), "secret": s.secret})
	# les endroits sûrs qu'on n'atteint qu'au bout d'un fil : la carte part aussi de là
	d.reprises = []
	if _n.has_node("Reprises"):
		for m in _n.get_node("Reprises").get_children():
			d.reprises.append(_l(m.global_position))
	d.tri = tri.size() / 3
	FileAccess.open("/tmp/plan_%s.bin" % zone, FileAccess.WRITE).store_buffer(tri.to_byte_array())
	FileAccess.open("/tmp/plan_%s.json" % zone, FileAccess.WRITE).store_string(JSON.stringify(d))
	print(zone, " triangles ", d.tri, " genres ", d.genres)


func _l(v: Vector3) -> Array:
	return [v.x, v.y, v.z]


## Le nom de sa classe. (Un script lancé par -s ne peut pas nommer les classes du jeu : elles ne sont pas encore prêtes.)
func _genre(n: Node) -> String:
	return "" if n.get_script() == null else String(n.get_script().get_global_name())
