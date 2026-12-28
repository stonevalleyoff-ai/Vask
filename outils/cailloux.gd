extends SceneTree
## Taille les pierres que Soren peut ramasser et lancer (scripts/objet_libre.gd) : sept formes, et leur collision.
## godot --headless -s outils/cailloux.gd   (écrit scenes/cailloux/)
func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute("res://scenes/cailloux")
	for i in 7:
		var m := _pierre(i * 7919 + 13, 0.30)
		var f := m.create_convex_shape(true, true)
		print("pierre ", i, " ", ResourceSaver.save(m, "res://scenes/cailloux/pierre_%d.res" % i, ResourceSaver.FLAG_COMPRESS), ResourceSaver.save(f, "res://scenes/cailloux/forme_%d.res" % i, ResourceSaver.FLAG_COMPRESS), " ", f.points.size(), " points")
	quit()


## Pierre à facettes : une sphère grossière, cabossée.
static func _pierre(graine: int, r0: float) -> ArrayMesh:
	var r := RandomNumberGenerator.new()
	r.seed = graine
	var s := SphereMesh.new()
	s.radius = r0
	s.height = r0 * 1.8
	s.radial_segments = 8
	s.rings = 4
	var t := SurfaceTool.new()
	t.create_from(s, 0)
	var o := MeshDataTool.new()
	o.create_from_surface(t.commit(), 0)
	var deja := {}
	for i in o.get_vertex_count():
		var v := o.get_vertex(i)
		var k := v.snapped(Vector3.ONE * 0.01)
		if not deja.has(k):
			deja[k] = r.randf_range(0.78, 1.18)
		o.set_vertex(i, v * deja[k])
	var a := ArrayMesh.new()
	o.commit_to_surface(a)
	t = SurfaceTool.new()
	t.create_from(a, 0)
	t.deindex()
	t.set_smooth_group(-1)
	t.generate_normals()
	return t.commit()
