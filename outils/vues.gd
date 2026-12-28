extends SceneTree
## Sort la forme des salles d'une zone, pour outils/vues.py : les triangles de roche et de pierre, et la place de ce qui est posé dedans.
## godot --headless -s outils/vues.gd -- grottes     écrit /tmp/vues_grottes.json et .bin


func _initialize() -> void:
	for zone in OS.get_cmdline_user_args():
		_sortir(zone)
	quit()


func _sortir(zone: String) -> void:
	var n: Node = load("res://scenes/region/%s.tscn" % zone).instantiate()
	var h := FileAccess.open("/tmp/vues_%s.bin" % zone, FileAccess.WRITE)
	var d := {"salles": [], "vues": [], "pieces": n.PIECES, "visibles": n.VISIBLES}
	for s in n.get_node("Salles").get_children():
		if s is Salle:
			d.salles.append({"code": s.code, "o": _l(s.position), "t": _l(s.taille), "depart": _l(s.depart), "secret": s.secret})
	for v in n.get_node("Vues").get_children():
		var tri := PackedVector3Array()
		var objets := PackedVector3Array()
		for m in v.find_children("*", "", true, false):
			var x := Transform3D()
			var q: Node = m
			while q != n and q is Node3D:
				x = q.transform * x
				q = q.get_parent()
			if m is MeshInstance3D and m.name == "Dessin" and String(m.get_parent().name) in ["Roche", "Pierre"]:
				for p in m.mesh.get_faces():
					tri.append(x * p)
			elif m is MultiMeshInstance3D:
				var mm: MultiMesh = m.multimesh
				for i in mm.instance_count:
					objets.append(x * mm.get_instance_transform(i).origin)
			elif m is Node3D:
				objets.append(x.origin)
		d.vues.append({"nom": String(v.name), "tri": tri.size() / 3, "objets": objets.size()})
		h.store_buffer(tri.to_byte_array())
		h.store_buffer(objets.to_byte_array())
	h.close()
	FileAccess.open("/tmp/vues_%s.json" % zone, FileAccess.WRITE).store_string(JSON.stringify(d))
	print(zone, " : ", d.vues)


func _l(v: Vector3) -> Array:
	return [v.x, v.y, v.z]
