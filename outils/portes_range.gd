extends SceneTree
## Range les portes fabriquées par outils/portes.py dans scenes/region/portes/.
## godot --headless -s outils/portes_range.gd


func _initialize() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("/tmp/portes.json"))
	var b := FileAccess.get_file_as_bytes("/tmp/portes.bin")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://scenes/region/portes"))
	for n in d:
		var m: Dictionary = d[n]
		var k := int(m.n)
		var t := []
		t.resize(Mesh.ARRAY_MAX)
		t[Mesh.ARRAY_VERTEX] = b.slice(int(m.v), int(m.v) + k * 12).to_vector3_array()
		t[Mesh.ARRAY_NORMAL] = b.slice(int(m.nr), int(m.nr) + k * 12).to_vector3_array()
		t[Mesh.ARRAY_COLOR] = b.slice(int(m.c), int(m.c) + k * 16).to_color_array()
		t[Mesh.ARRAY_TEX_UV] = b.slice(int(m.u), int(m.u) + k * 8).to_vector2_array()
		if m.has("w"):
			t[Mesh.ARRAY_TEX_UV2] = b.slice(int(m.w), int(m.w) + k * 8).to_vector2_array()
		t[Mesh.ARRAY_INDEX] = b.slice(int(m.f), int(m.f) + int(m.nf) * 12).to_int32_array()
		var r := ArrayMesh.new()
		r.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, t, [], {}, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
		ResourceSaver.save(r, "res://scenes/region/portes/%s.res" % n, ResourceSaver.FLAG_COMPRESS)
	print("portes : ", d.size(), " pièces")
	quit()
