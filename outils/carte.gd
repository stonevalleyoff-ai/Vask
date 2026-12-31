extends SceneTree
## Dresse la carte des pirates : cases libres et abris. À refaire quand la scène d'une région change.
## Usage : godot --headless -s outils/carte.gd            (toutes les zones), ou  -- chantier  (une seule)
const ZONES := {"dunes_region": [["epaves", 185, -42, 67, 53, 0.05], ["passerelle", 184, -88, 32, 18, 41.4], ["camp", 206, -190, 136, 62, 0.05]],
	"aqueduc": [["station", -118, -15, 25, 44, -49.98]], "chutes": [["chantier", -122, 14, 26, 15, -0.5]], "temple": [["cellier", -163, -122, 37, 36, -72.95]],
	"chantier": [["camp", -39, -4, 34, 40, 0.05], ["feu", 8, -9, 31, 43, 0.05], ["fond", -30, -36, 68, 62, -13.95]],
	"vide": [["treuil", -30, 2, 32, 24, 3.05]], "prise": [["pompe", 1, 3, 17, 15, 14.45]]}
var _n: Node3D
var _f := 0
var _nom := ""
var _reste: Array = ZONES.keys().filter(func(z): return OS.get_cmdline_user_args().is_empty() or z in OS.get_cmdline_user_args())


func _physics_process(_d: float) -> bool:
	_f += 1
	if _n == null:
		if _reste.is_empty():
			return true
		_nom = _reste.pop_front()
		_n = load("res://scenes/region/%s.tscn" % _nom).instantiate()
		_n.avec_pirates = false
		_n.sauvegarde = ""
		root.add_child(_n)
		_f = 0
	elif _f == 6:
		_dresser()
		_n.queue_free()
		_n = null
	return false


func _rayon(a: Vector3, b: Vector3) -> Dictionary:
	return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1))


func _dresser() -> void:
	var carte: Resource = load("res://scripts/carte_tactique.gd").new()
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = CylinderShape3D.new()
	q.shape.radius = 0.46
	q.shape.height = 1.2
	q.collision_mask = 1
	for z in ZONES[_nom]:
		var l: int = z[3]
		var h: int = z[4]
		var y: float = z[5]
		var libre := PackedByteArray()
		libre.resize(l * h)
		for i in l * h:
			var p := Vector3(z[1] + i % l + 0.5, y, z[2] + i / l + 0.5)
			q.transform = Transform3D(Basis(), p + Vector3(0, 0.95, 0))
			var s := _rayon(p + Vector3(0, 0.6, 0), p - Vector3(0, 0.5, 0))
			libre[i] = 1 if not s.is_empty() and root.world_3d.direct_space_state.intersect_shape(q, 1).is_empty() else 0
		# un vide étroit entre deux sols se saute : 2
		var saut := libre.duplicate()
		for i in l * h:
			if libre[i]:
				continue
			var p := Vector3(z[1] + i % l + 0.5, y + 0.95, z[2] + i / l + 0.5)
			q.transform = Transform3D(Basis(), p)
			if not root.world_3d.direct_space_state.intersect_shape(q, 1).is_empty():
				continue
			for d in [1, l]:
				var a := 0
				var b := 0
				for k in range(1, 6):
					var u: int = i - d * k
					var v: int = i + d * k
					if a == 0 and u >= 0 and (d != 1 or u / l == i / l) and libre[u]:
						a = k
					if b == 0 and v < l * h and (d != 1 or v / l == i / l) and libre[v]:
						b = k
				if a > 0 and b > 0 and a + b <= 6 and _rayon(p - Vector3(0, 0, 0), p - Vector3(0, 1.4, 0)).is_empty():
					saut[i] = 2
		libre = saut
		# on ne garde que ce qui est relié aux postes des pirates
		var vu := PackedByteArray()
		vu.resize(l * h)
		var file: Array[Vector2i] = []
		for a in _n.get_node("Pirates").get_children():
			if a.genre in ["rodeur", "ferrailleur"] and absf(a.position.y - y) < 1.0:
				var c := Vector2i(floori(a.position.x) - z[1], floori(a.position.z) - z[2])
				if c.x >= 0 and c.y >= 0 and c.x < l and c.y < h:
					file.append(c)
					if libre[c.y * l + c.x] == 0:
						print("  poste sur une case prise : ", a.name, " ", a.position)
		while not file.is_empty():
			var c: Vector2i = file.pop_back()
			if c.x < 0 or c.y < 0 or c.x >= l or c.y >= h or vu[c.y * l + c.x] or not libre[c.y * l + c.x]:
				continue
			vu[c.y * l + c.x] = libre[c.y * l + c.x]
			for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				file.append(c + d)
		var abris := []
		for i in l * h:
			if vu[i] != 1:
				continue
			var c := Vector3(z[1] + i % l + 0.5, y, z[2] + i / l + 0.5)
			for d: Vector3 in [Vector3.RIGHT, Vector3.LEFT, Vector3.BACK, Vector3.FORWARD]:
				var t := _rayon(c + Vector3(0, 0.6, 0), c + Vector3(0, 0.6, 0) + d * 1.35)
				if t.is_empty() or absf((t.normal as Vector3).dot(d)) < 0.8:
					continue
				var p: Vector3 = t.position - d * 0.62
				p.y = y
				var bas := _rayon(p + Vector3(0, 1.32, 0), p + Vector3(0, 1.32, 0) + d * 2.4).is_empty()
				var cote := Vector3(d.z, 0, -d.x)          # à sa gauche quand il regarde vers d
				var ok := [false, false]
				for k in 2:
					var s := cote * (1.0 if k == 0 else -1.0)
					var u := p + s * 1.05
					var x := floori(u.x) - int(z[1])
					var w := floori(u.z) - int(z[2])
					if x < 0 or w < 0 or x >= l or w >= h or vu[w * l + x] != 1:
						continue
					ok[k] = _rayon(u + Vector3(0, 1.4, 0), u + Vector3(0, 1.4, 0) + d * 5.0).is_empty() and _rayon(p + Vector3(0, 1.0, 0), u + Vector3(0, 1.0, 0)).is_empty()
				if not bas and not ok[0] and not ok[1]:
					continue
				var double := false
				for a in abris:
					if a.dir == d and a.p.distance_to(p) < 1.3:
						# à choisir, on garde celui d'où l'on voit
						double = true
				if not double:
					abris.append({"p": p, "dir": d, "bas": bas, "g": ok[0], "d": ok[1]})
		var e := {"nom": z[0], "x": z[1], "z": z[2], "l": l, "h": h, "y": y, "libre": vu, "abris": abris}
		carte.zones.append(e)
		print(_nom, " ", z[0], " : ", Array(vu).count(1), " cases, ", Array(vu).count(2), " à sauter, ", abris.size(), " abris dont ", abris.filter(func(a): return a.bas).size(), " bas")
	print(ResourceSaver.save(carte, "res://scenes/region/carte_%s.res" % _nom, ResourceSaver.FLAG_COMPRESS))
