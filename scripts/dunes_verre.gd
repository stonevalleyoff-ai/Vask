@tool
extends MeshInstance3D
## Mer de dunes vitrifiées et pics, sous le parcours. Décor seulement.

func _ready() -> void:
	var p := PlaneMesh.new()
	p.size = Vector2(900, 900)
	p.subdivide_width = 90
	p.subdivide_depth = 90
	var st := SurfaceTool.new()
	st.create_from(p, 0)
	var a := st.commit_to_arrays()
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	for i in v.size():
		var q := v[i]
		q.y = sin(q.x * 0.045 + q.z * 0.02) * 5.0 + sin(q.z * 0.06 - q.x * 0.013) * 4.0 + absf(sin(q.x * 0.012)) * maxf(0.0, absf(q.x) - 60.0) * 0.12
		v[i] = q
	a[Mesh.ARRAY_VERTEX] = v
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	st = SurfaceTool.new()
	st.create_from(m, 0)
	st.deindex()
	st.set_smooth_group(-1)
	st.generate_normals()
	mesh = st.commit()
	if get_child_count() > 0:
		return
	var h := RandomNumberGenerator.new()
	h.seed = 7
	for i in 60:
		var c := CylinderMesh.new()
		c.top_radius = 0.0
		c.bottom_radius = h.randf_range(2, 7)
		c.height = h.randf_range(14, 60)
		c.radial_segments = 5
		c.rings = 1
		var n := MeshInstance3D.new()
		n.mesh = c
		n.material_override = Bloc.materiau(Bloc.Matiere.ROCHE)
		n.position = Vector3((1 if i % 2 else -1) * h.randf_range(38, 170), c.height / 2.0 - 3.0, h.randf_range(-230, 160))
		n.rotation = Vector3(h.randf_range(-0.25, 0.25), h.randf() * 3.0, h.randf_range(-0.25, 0.25))
		add_child(n)
