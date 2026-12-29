extends SceneTree
## Range ce que outils/casse.py a dessiné : modeles/casse.res, lu par scripts/cassables.gd.
## godot --headless -s outils/casse_range.gd            (ou : -- halte , pour outils/halte.py et modeles/halte.res)


func _initialize() -> void:
	var nom := "casse" if OS.get_cmdline_user_args().is_empty() else OS.get_cmdline_user_args()[0]
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("/tmp/%s.json" % nom))
	var b := FileAccess.get_file_as_bytes("/tmp/%s.bin" % nom)
	var mailles := {}
	for n in j.mailles:
		var m: Dictionary = j.mailles[n]
		var k := int(m.n)
		var t := []
		t.resize(Mesh.ARRAY_MAX)
		t[Mesh.ARRAY_VERTEX] = b.slice(int(m.v), int(m.v) + k * 12).to_vector3_array()
		t[Mesh.ARRAY_NORMAL] = b.slice(int(m.n_), int(m.n_) + k * 12).to_vector3_array()
		t[Mesh.ARRAY_COLOR] = b.slice(int(m.c), int(m.c) + k * 16).to_color_array()
		t[Mesh.ARRAY_TEX_UV] = b.slice(int(m.u), int(m.u) + k * 8).to_vector2_array()
		t[Mesh.ARRAY_INDEX] = b.slice(int(m.f), int(m.f) + int(m.nf) * 12).to_int32_array()
		var r := ArrayMesh.new()
		r.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, t)
		mailles[n] = r
	var o := Resource.new()
	o.set_meta("mailles", mailles)
	o.set_meta("genres", j.genres)
	print(nom, " ", mailles.size(), " ", ResourceSaver.save(o, "res://modeles/%s.res" % nom, ResourceSaver.FLAG_COMPRESS))
	quit()
