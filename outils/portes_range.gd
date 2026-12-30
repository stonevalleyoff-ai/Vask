extends SceneTree
## Range les portes fabriquées par outils/portes.py dans scenes/region/portes/.
## godot --headless -s outils/portes_range.gd
## Avec deux mots en plus (la source et le dossier), il range autre chose : « -- explosifs pirates » lit /tmp/explosifs.* et écrit dans scenes/region/pirates/.


func _initialize() -> void:
	var mots := OS.get_cmdline_user_args()
	var quoi: String = mots[0] if mots.size() > 1 else "portes"
	var ou: String = mots[1] if mots.size() > 1 else "portes"
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("/tmp/%s.json" % quoi))
	var b := FileAccess.get_file_as_bytes("/tmp/%s.bin" % quoi)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://scenes/region/%s" % ou))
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
		ResourceSaver.save(r, "res://scenes/region/%s/%s.res" % [ou, n], ResourceSaver.FLAG_COMPRESS)
	print(quoi, " : ", d.size(), " pièces")
	quit()
