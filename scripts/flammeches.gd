extends MultiMeshInstance3D
## Les flammèches au-dessus d'un lac de braise : tout le mouvement est dans shaders/etincelles.gdshader.
@export var nombre := 760


func _ready() -> void:
	var q := QuadMesh.new()
	q.size = Vector2(2, 2)
	var m := MultiMesh.new()
	m.transform_format = MultiMesh.TRANSFORM_3D
	m.use_custom_data = true
	m.mesh = q
	m.instance_count = nombre
	var r := RandomNumberGenerator.new()
	r.seed = 7
	for i in nombre:
		m.set_instance_transform(i, Transform3D.IDENTITY)
		m.set_instance_custom_data(i, Color(r.randf(), r.randf(), r.randf(), r.randf()))
	multimesh = m
	custom_aabb = AABB(Vector3(-52, 0, -52), Vector3(104, 56, 104))
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
