class_name Poussiere
extends RefCounted
## Fabrique des nuages de grains : un seul dessin par nuage, tout bouge dans shaders/poussiere.gdshader.


static func nuage(nombre: int, graine: int) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = QuadMesh.new()
	mm.mesh.size = Vector2(2, 2)
	mm.instance_count = nombre
	var r := RandomNumberGenerator.new()
	r.seed = graine
	for i in nombre:
		mm.set_instance_transform(i, Transform3D.IDENTITY)
		mm.set_instance_custom_data(i, Color(r.randf(), r.randf(), r.randf(), r.randf()))
	var m := MultiMeshInstance3D.new()
	m.multimesh = mm
	m.material_override = ShaderMaterial.new()
	m.material_override.shader = load("res://shaders/poussiere.gdshader")
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m


## Autour de Soren, visible seulement dans sa lampe.
static func faisceau() -> MultiMeshInstance3D:
	var m := nuage(150, 7)
	m.material_override.set_shader_parameter("autour", true)
	m.material_override.set_shader_parameter("teinte", Vector3(1.0, 0.94, 0.82))
	m.custom_aabb = AABB(Vector3.ONE * -40.0, Vector3.ONE * 80.0)
	return m


## Dans un rai qui tombe du plafond.
static func rai(rayon: float, hauteur: float, teinte: Color, force: float) -> MultiMeshInstance3D:
	var m := nuage(clampi(int(rayon * 16.0), 24, 90), int(rayon * 100.0 + hauteur))
	m.material_override.set_shader_parameter("rayon", rayon)
	m.material_override.set_shader_parameter("hauteur", hauteur)
	m.material_override.set_shader_parameter("teinte", Vector3(teinte.r, teinte.g, teinte.b))
	m.material_override.set_shader_parameter("force", force)
	m.custom_aabb = AABB(Vector3(-rayon * 1.4, -hauteur * 0.5, -rayon * 1.4), Vector3(rayon * 2.8, hauteur, rayon * 2.8))
	return m
