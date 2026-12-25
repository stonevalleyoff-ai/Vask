class_name ArcElectrique
extends MeshInstance3D
## Éclair bref entre deux points, en rubans tournés vers la caméra.

static var _mat: StandardMaterial3D
var _reste := 0.25


static func creer(parent: Node, a: Vector3, b: Vector3, traits := 3, ecart := 0.3, duree := 0.25, epais := 0.035) -> void:
	if _mat == null:
		_mat = StandardMaterial3D.new()
		_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		_mat.albedo_color = Color("d6f8ff")
	var cam := parent.get_viewport().get_camera_3d()
	var oeil := cam.global_position if cam else a + Vector3(0, 0, 5)
	var im := ImmediateMesh.new()
	im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in traits:
		var p := a
		for i in range(1, 9):
			var q := a.lerp(b, i / 8.0)
			if i < 8:
				q += Vector3(randf_range(-ecart, ecart), randf_range(-ecart, ecart), randf_range(-ecart, ecart))
			var c := (q - p).cross(oeil - p).normalized() * epais * (0.5 + randf() * 0.8)
			for v in [p - c, p + c, q + c, p - c, q + c, q - c]:
				im.surface_add_vertex(v)
			p = q
	im.surface_end()
	var m := ArcElectrique.new()
	m.mesh = im
	m.material_override = _mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.top_level = true
	m._reste = duree
	parent.add_child(m)
	m.global_transform = Transform3D.IDENTITY
	m.reset_physics_interpolation()


func _process(dt: float) -> void:
	_reste -= dt
	visible = randf() > 0.12
	if _reste <= 0.0:
		queue_free()
