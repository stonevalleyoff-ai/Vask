extends SceneTree
## Range les maillages calculés par grottes.py dans des ressources Godot légères.
## godot --headless -s outils/vers_godot.gd -- fichier.json fichier.bin dossier/ [début des noms à refaire]
func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(a[0]))
	var b := FileAccess.get_file_as_bytes(a[1])
	for n in d.maillages:
		if a.size() > 3 and not n.begins_with(a[3]):
			continue
		var m: Dictionary = d.maillages[n]
		var t := []
		t.resize(Mesh.ARRAY_MAX)
		t[Mesh.ARRAY_VERTEX] = _v3(b, m.v, m.n)
		t[Mesh.ARRAY_NORMAL] = _v3(b, m.nr, m.n)
		var c := b.slice(int(m.c), int(m.c) + int(m.n) * 16).to_float32_array()
		var cc := PackedColorArray()
		cc.resize(int(m.n))
		for i in int(m.n):
			cc[i] = Color(c[i * 4], c[i * 4 + 1], c[i * 4 + 2], c[i * 4 + 3])
		t[Mesh.ARRAY_COLOR] = cc
		var u := b.slice(int(m.u), int(m.u) + int(m.n) * 8).to_float32_array()
		var uu := PackedVector2Array()
		uu.resize(int(m.n))
		for i in int(m.n):
			uu[i] = Vector2(u[i * 2], u[i * 2 + 1])
		t[Mesh.ARRAY_TEX_UV] = uu
		t[Mesh.ARRAY_INDEX] = b.slice(int(m.f), int(m.f) + int(m.nf) * 12).to_int32_array()
		# la roche et la pierre gardent leurs positions exactes : arrondies salle par salle, elles laisseraient des fentes aux raccords
		var format := 0 if n.begins_with("roche_") or n.begins_with("pierre_") else int(Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
		if m.has("w"):
			# couleur propre et part vivante, un octet chacune ; part du jour à côté
			var nw := int(m.get("nw", 5))
			var w := b.slice(int(m.w), int(m.w) + int(m.n) * nw * 4).to_float32_array()
			var o := PackedByteArray()
			o.resize(int(m.n) * 4)
			var u2 := PackedVector2Array()
			u2.resize(int(m.n))
			for i in int(m.n):
				for k in 4:
					o[i * 4 + k] = clampi(roundi(w[i * nw + k] * 255.0), 0, 255)
				u2[i] = Vector2(w[i * nw + 4], w[i * nw + 5] if nw > 5 else 0.0)
			t[Mesh.ARRAY_CUSTOM0] = o
			t[Mesh.ARRAY_TEX_UV2] = u2
			format |= Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
		var r := ArrayMesh.new()
		r.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, t, [], {}, format)
		ResourceSaver.save(r, "res://" + a[2] + n + ".res", ResourceSaver.FLAG_COMPRESS)
	for n in d.semis:
		if a.size() > 3 and not n.begins_with(a[3]):
			continue
		var m: Dictionary = d.semis[n]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.use_custom_data = true
		mm.mesh = load("res://" + a[2] + m.plante + ".res")
		mm.instance_count = int(m.n)
		var f := b.slice(int(m.d), int(m.d) + int(m.n) * 64).to_float32_array()
		for i in int(m.n):
			var k := i * 16
			mm.set_instance_transform(i, Transform3D(Vector3(f[k], f[k + 1], f[k + 2]), Vector3(f[k + 3], f[k + 4], f[k + 5]), Vector3(f[k + 6], f[k + 7], f[k + 8]), Vector3(f[k + 9], f[k + 10], f[k + 11])))
			mm.set_instance_color(i, Color.WHITE)
			mm.set_instance_custom_data(i, Color(f[k + 12], f[k + 13], f[k + 14], f[k + 15]))
		ResourceSaver.save(mm, "res://" + a[2] + n + ".res", ResourceSaver.FLAG_COMPRESS)
	print("ressources : ", d.maillages.size(), " maillages, ", d.semis.size(), " semis")
	quit()


func _v3(b: PackedByteArray, o: float, n: float) -> PackedVector3Array:
	var f := b.slice(int(o), int(o) + int(n) * 12).to_float32_array()
	var r := PackedVector3Array()
	r.resize(int(n))
	for i in int(n):
		r[i] = Vector3(f[i * 3], f[i * 3 + 1], f[i * 3 + 2])
	return r
