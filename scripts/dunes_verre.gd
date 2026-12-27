@tool
extends MeshInstance3D
## Mer de dunes en verre noir, sous le parcours. Décor seulement : ce qui est posé dessus vient de outils/zone_essai.py.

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
	var u: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	u.fill(Vector2.ZERO)                 # pas de coulée lisse ici
	a[Mesh.ARRAY_TEX_UV] = u
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	st = SurfaceTool.new()
	st.create_from(m, 0)
	st.generate_normals()
	mesh = st.commit()
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
