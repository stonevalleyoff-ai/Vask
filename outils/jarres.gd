extends SceneTree
## Relève les jarres, pots, livres et coffres semés dans une zone creusée, pour que les tirs puissent les casser.
## godot -s outils/jarres.gd -- grottes aqueduc temple   (avec affichage : sans lui, les objets semés n'ont pas de place)
## -> scenes/region/<zone>_jarres.res, lu par scripts/cassables.gd. À refaire dès que la zone est refaite.
const GENRES := ["jarre", "jarre_cassee", "pot", "pot_bleu", "pile", "coffre"]


func _initialize() -> void:
	for zone in OS.get_cmdline_user_args():
		var t := FileAccess.get_file_as_string("res://scenes/region/%s.tscn" % zone)
		var r := RegEx.create_from_string("\\[node name=\"([^\"]+)\" type=\"MultiMeshInstance3D\" parent=\"([^\"]+)\"")
		var l := []
		var n := 0
		for m in r.search_all(t):
			var f := "res://scenes/region/%s/%s.res" % [zone, m.get_string(1)]
			if not ("jarre" in f or "pot" in f or "pile" in f or "coffre" in f) or not ResourceLoader.exists(f):
				continue
			var mm: MultiMesh = load(f)
			var g := mm.mesh.resource_path.get_file().get_basename()
			if not g in GENRES:
				print("  autre : ", f, " ", g)
				continue
			var p := PackedFloat32Array()
			for i in mm.instance_count:
				var q := mm.get_instance_transform(i)
				var c := mm.get_instance_custom_data(i)
				p.append_array(PackedFloat32Array([q.basis.x.x, q.basis.x.y, q.basis.x.z, q.basis.y.x, q.basis.y.y, q.basis.y.z, q.basis.z.x, q.basis.z.y, q.basis.z.z, q.origin.x, q.origin.y, q.origin.z, c.r, c.g, c.b, c.a]))
			n += mm.instance_count
			l.append([g, m.get_string(2) + "/" + m.get_string(1), p])
		var o := Resource.new()
		o.set_meta("jarres", l)
		print(zone, " ", l.size(), " groupes, ", n, " objets ", ResourceSaver.save(o, "res://scenes/region/%s_jarres.res" % zone))
	quit()
