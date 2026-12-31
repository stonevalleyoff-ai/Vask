extends SceneTree
## Range l'habillage calculé par outils/habillage.py dans une seule scène Godot.
## godot --headless -s outils/habits.gd -- nom   (lit /tmp/<nom>_habits.*, écrit scenes/region/<nom>_habits.scn)
func _demi(b: PackedByteArray, m: Dictionary) -> float:
	var p := b.slice(int(m.v), int(m.v) + int(m.n) * 12).to_vector3_array()
	var a := AABB(p[0], Vector3.ZERO)
	for q in p:
		a = a.expand(q)
	return a.size.length() * 0.5


func _initialize() -> void:
	var nom := OS.get_cmdline_user_args()[0]
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("/tmp/%s_habits.json" % nom))
	var d: Dictionary = j.mailles
	var b := FileAccess.get_file_as_bytes("/tmp/%s_habits.bin" % nom)
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/decor.gdshader")
	mat.set_shader_parameter("grain", load("res://modeles/grain_grotte.png"))
	mat.set_shader_parameter("facettes", load("res://modeles/facettes.png"))
	var racine := Node3D.new()
	racine.name = "Habits"
	# les objets que les tirs cassent, relus par scripts/cassables.gd : genre -> 12 nombres de placement et 4 de couleur chacun
	var casse := {}
	for o in j.casse:
		if not casse.has(o[0]):
			casse[o[0]] = PackedFloat32Array()
		casse[o[0]].append_array(PackedFloat32Array(o[1]))
		casse[o[0]].append_array(PackedFloat32Array([o[2][0], o[2][1], o[2][2], 1.0]))
	racine.set_meta("casse", casse)
	for n in d:
		var m: Dictionary = d[n]
		var k := int(m.n)
		var t := []
		t.resize(Mesh.ARRAY_MAX)
		t[Mesh.ARRAY_VERTEX] = b.slice(int(m.v), int(m.v) + k * 12).to_vector3_array()
		t[Mesh.ARRAY_NORMAL] = b.slice(int(m.n_), int(m.n_) + k * 12).to_vector3_array()
		t[Mesh.ARRAY_COLOR] = b.slice(int(m.c), int(m.c) + k * 16).to_color_array()
		t[Mesh.ARRAY_TEX_UV] = b.slice(int(m.u), int(m.u) + k * 8).to_vector2_array()
		t[Mesh.ARRAY_TEX_UV2] = b.slice(int(m.w), int(m.w) + k * 8).to_vector2_array()
		t[Mesh.ARRAY_INDEX] = b.slice(int(m.f), int(m.f) + int(m.nf) * 12).to_int32_array()
		var r := ArrayMesh.new()
		r.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, t, [], {}, Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
		r.surface_set_material(0, mat)
		var i := MeshInstance3D.new()
		i.name = n
		i.mesh = r
		# les ombres viennent d'un maillage à part, tout simple (« ombre_ ») : le téléphone les calcule plusieurs fois par image
		i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if n.begins_with("ombre") else (GeometryInstance3D.SHADOW_CASTING_SETTING_ON if n.begins_with("grand") else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
		# trois distances : les boulons tout près, les objets un peu plus loin, et des murs simplifiés au fond
		var demi := r.get_aabb().size.length() * 0.5
		if n.begins_with("menu"):
			i.visibility_range_end = 15.0 + demi
		elif n.begins_with("maison"):
			i.visibility_range_end = 40.0 + demi
		elif n.begins_with("detail"):
			i.visibility_range_end = 24.0 + demi
		elif n.begins_with("coque"):
			i.visibility_range_end = 26.0 + demi
		elif n.begins_with("loin") and d.has(n.replace("loin_", "coque_")):
			i.visibility_range_begin = 26.0 + _demi(b, d[n.replace("loin_", "coque_")])
		racine.add_child(i)
		i.owner = racine
	var s := PackedScene.new()
	s.pack(racine)
	print("habits ", nom, " ", d.size(), " ", ResourceSaver.save(s, "res://scenes/region/%s_habits.scn" % nom, ResourceSaver.FLAG_COMPRESS))
	quit()
