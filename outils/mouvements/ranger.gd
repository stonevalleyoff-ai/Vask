extends SceneTree
## Range les mouvements adaptés dans modeles/. Usage : godot --headless -s outils/mouvements/ranger.gd -- /tmp/mouv.json
func _initialize() -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	for p in d.pirates:
		var r: Resource = load("res://scripts/mouvements.gd").new()
		var e: Dictionary = d.pirates[p]
		r.ips = d.ips
		r.bouche = Vector3(e.bouche[0], e.bouche[1], e.bouche[2])
		r.lame = Vector3(e.lame[0], e.lame[1], e.lame[2])
		for n in e.clips:
			var c: Dictionary = e.clips[n]
			var q := PackedVector4Array()
			for i in range(0, c.q.size(), 4):
				q.append(Vector4(c.q[i], c.q[i + 1], c.q[i + 2], c.q[i + 3]))
			r.clips[n] = {"n": int(c.n), "boucle": bool(c.boucle), "vit": Vector2(c.vit[0], c.vit[1]).length(), "q": q, "h": _v3(c.h), "r": _v3(c.r)}
		print(p, " ", ResourceSaver.save(r, "res://modeles/mouvements_%s.res" % p, ResourceSaver.FLAG_COMPRESS), " ", FileAccess.get_file_as_bytes("res://modeles/mouvements_%s.res" % p).size() / 1024, " Ko")
	quit()


func _v3(a: Array) -> PackedVector3Array:
	var r := PackedVector3Array()
	for i in range(0, a.size(), 3):
		r.append(Vector3(a[i], a[i + 1], a[i + 2]))
	return r
