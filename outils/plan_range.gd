extends SceneTree
## Range /tmp/plan.json (outils/plan.py) dans scenes/region/plan.res : des maillages prêts à dessiner.
## godot --headless -s outils/plan_range.gd


func _initialize() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("/tmp/plan.json"))
	var r: Resource = load("res://scripts/plan_monde.gd").new()
	var nt := 0
	for s in d.salles:
		var c := _v(s.centre)
		var bas := INF
		var haut := -INF
		# faces : COLOR.r = 0 sol, 1 mur ; COLOR.g = hauteur le long du mur
		var v := PackedVector3Array()
		var k := PackedColorArray()
		var i := PackedInt32Array()
		var tv := PackedVector3Array()
		var tk := PackedColorArray()
		var tb := PackedFloat32Array()
		var tu := PackedVector2Array()
		var ti := PackedInt32Array()
		for n in s.nappes:
			var o := v.size()
			for p in n.v:
				v.append(_v(p) - c)
				k.append(Color(0, 0, 0))
				bas = minf(bas, p[1])
				haut = maxf(haut, p[1] + n.mur)
			for t in n.t:
				for q in t:
					i.append(o + int(q))
			var h := Vector3(0, n.mur, 0)
			for b in n.b:
				var m: int = b.size()
				var depuis := 99.0
				for j in m:
					var p0 := _v(b[j]) - c
					var p1 := _v(b[(j + 1) % m]) - c
					var pa := _v(b[(j + m - 1) % m]) - c
					o = v.size()
					v.append_array([p0, p1, p1 + h, p0 + h])
					k.append_array([Color(1, 0, 0), Color(1, 0, 0), Color(1, 1, 0), Color(1, 1, 0)])
					i.append_array([o, o + 1, o + 2, o, o + 2, o + 3])
					_trait(tv, tk, tb, tu, ti, p0, p1, 1.0)
					_trait(tv, tk, tb, tu, ti, p0 + h, p1 + h, 0.62)
					# un montant à chaque angle marqué, et de loin en loin sur les courbes
					depuis += p0.distance_to(pa)
					var angle := Vector2(p1.x - p0.x, p1.z - p0.z).angle_to(Vector2(p0.x - pa.x, p0.z - pa.z))
					if absf(angle) > 0.7 and depuis > 2.0 or depuis > 14.0:
						_trait(tv, tk, tb, tu, ti, p0, p0 + h, 0.42)
						depuis = 0.0
		var f := ArrayMesh.new()
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = v
		a[Mesh.ARRAY_COLOR] = k
		a[Mesh.ARRAY_INDEX] = i
		f.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		var g := ArrayMesh.new()
		a = []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = tv
		a[Mesh.ARRAY_COLOR] = tk
		a[Mesh.ARRAY_TEX_UV] = tu
		a[Mesh.ARRAY_CUSTOM0] = tb
		a[Mesh.ARRAY_INDEX] = ti
		g.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		nt += (i.size() + ti.size()) / 3
		r.salles.append({"code": s.code, "nom": s.nom, "zone": s.zone, "secret": s.secret, "centre": c, "bas": bas, "haut": haut, "faces": f, "traits": g})
	for p in d.passages:
		r.passages.append({"a": p[0], "b": p[1], "p": _v(p[2])})
	for l in d.liaisons:
		r.liaisons.append({"a": l[0], "b": l[1], "haut": _v(l[2]), "bas": _v(l[3]), "porte": l[4] if l.size() > 4 else ""})
	ResourceSaver.save(r, "res://scenes/region/plan.res", ResourceSaver.FLAG_COMPRESS)
	print("plan : ", r.salles.size(), " salles, ", nt, " triangles, ", FileAccess.get_file_as_bytes("res://scenes/region/plan.res").size() / 1024, " Ko")
	quit()


## Un ruban de a vers b ; le shader lui donne son épaisseur à l'écran.
func _trait(v: PackedVector3Array, k: PackedColorArray, b_: PackedFloat32Array, u: PackedVector2Array, i: PackedInt32Array, a: Vector3, b: Vector3, force: float) -> void:
	var o := v.size()
	for bout in 2:
		for cote in 2:
			v.append(a if bout == 0 else b)
			var q := b if bout == 0 else a
			b_.append_array([q.x, q.y, q.z])
			u.append(Vector2(cote, bout))
			k.append(Color(force, 0, 0))
	i.append_array([o, o + 1, o + 2, o + 1, o + 3, o + 2])


func _v(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])
