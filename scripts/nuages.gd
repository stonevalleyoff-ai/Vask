class_name Nuages
extends MeshInstance3D
## La mer de nuages : une grande nappe ronde, serrée au milieu, lâche au loin. Le relief et les couleurs sont dans shaders/nuages.gdshader.

@export var rayon := 460.0
@export var etoile := Vector3(0.67, 0.72, -0.17)


func _ready() -> void:
	var r: Array[float] = [0.0]
	while r[-1] < 66.0:
		r.append(r[-1] + 2.2)
	while r[-1] < rayon:
		r.append(r[-1] * 1.13)
	var n := 88
	var v := PackedVector3Array()
	var f := PackedInt32Array()
	for q in r:
		for i in n:
			var a := TAU * i / n
			v.append(Vector3(cos(a) * q, 0, sin(a) * q))
	for k in r.size() - 1:
		for i in n:
			var a := k * n + i
			var b := k * n + (i + 1) % n
			f.append_array([a, b, a + n, b, b + n, a + n])
	var t := []
	t.resize(Mesh.ARRAY_MAX)
	t[Mesh.ARRAY_VERTEX] = v
	t[Mesh.ARRAY_INDEX] = f
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, t)
	mesh = m
	custom_aabb = AABB(Vector3(-rayon, -6, -rayon), Vector3(rayon * 2, 12, rayon * 2))
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var s := ShaderMaterial.new()
	s.shader = load("res://shaders/nuages.gdshader")
	s.set_shader_parameter("etoile", etoile)
	material_override = s
