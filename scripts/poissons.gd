class_name Poissons
extends MultiMeshInstance3D
## Un banc de petits poissons pâles, dans la citerne. Ils sortent quand elle est pleine, et s'ouvrent devant Soren.

@export var bief: NodePath
@export var nombre := 34
var _bief: Bief
var _j: Joueur
var _p := PackedVector3Array()
var _v := PackedVector3Array()
var _t := 0.0
var _la := 0.0                                # 0 : cachés


func _ready() -> void:
	_bief = get_node(bief)
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = _poisson()
	multimesh.instance_count = nombre
	top_level = true
	global_transform = Transform3D.IDENTITY
	custom_aabb = AABB(Vector3(-105, -88, -132), Vector3(56, 18, 58))
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.emission_enabled = true
	m.emission = Color(0.30, 0.55, 0.50)
	m.emission_energy_multiplier = 0.45
	m.roughness = 0.4
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	material_override = m
	var r := RandomNumberGenerator.new()
	r.seed = 21
	for i in nombre:
		_p.append(_centre(0.0) + Vector3(r.randf_range(-2.4, 2.4), r.randf_range(-1.2, 1.2), r.randf_range(-2.4, 2.4)))
		_v.append(Vector3(r.randf_range(-1, 1), 0, r.randf_range(-1, 1)))
	visible = false


## Un losange aplati et une queue en fourche, tournés vers -Z.
static func _poisson() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var dos := Color(0.34, 0.52, 0.50)
	var ventre := Color(0.92, 0.94, 0.84)
	var nez := Vector3(0, 0, -0.26)
	var fin := Vector3(0, 0, 0.20)
	var h := Vector3(0, 0.095, -0.04)
	var b := Vector3(0, -0.085, -0.02)
	for s in [-1.0, 1.0]:
		var c := Vector3(0.042 * s, 0.0, -0.05)
		for q in [[nez, h, c, dos], [h, fin, c, dos], [nez, c, b, ventre], [b, c, fin, ventre]]:
			st.set_color(q[3])
			for k in ([0, 1, 2] if s > 0.0 else [0, 2, 1]):
				st.add_vertex(q[k])
	for y in [0.10, -0.10]:
		st.set_color(dos)
		for p in [fin + Vector3(0, 0, -0.03), Vector3(0, y, 0.34), Vector3(0, y * 0.15, 0.25)]:
			st.add_vertex(p)
	st.generate_normals()
	return st.commit()


## Le banc se promène entre les colonnes, au milieu des travées.
func _centre(t: float) -> Vector3:
	return Vector3(-78.0 + 11.0 * sin(t * 0.11), -78.6 + 1.9 * sin(t * 0.17), -109.0 + 12.0 * sin(t * 0.083 + 1.0))


func _process(dt: float) -> void:
	dt = minf(dt, 0.05)
	_la = move_toward(_la, 1.0 if _bief.niveau > -76.2 else 0.0, dt * 0.4)
	visible = _la > 0.0
	if not visible:
		return
	if _j == null:
		_j = get_tree().get_first_node_in_group("joueur")
	_t += dt
	var c := _centre(_t)
	var js := _j.global_position + Vector3(0, 0.9, 0)
	for i in nombre:
		var a := (c - _p[i]) * 0.55 + Vector3(sin(_t * 1.3 + i * 1.7), 0.5 * sin(_t * 0.9 + i * 2.3), cos(_t * 1.1 + i * 2.9)) * 1.3
		# chacun garde ses distances avec son voisin de liste, et tous avec Soren
		var o := _p[i] - _p[(i + 1) % nombre]
		if o.length_squared() < 0.5:
			a += o * 4.0
		var l := _p[i] - js
		if l.length_squared() < 16.0:
			a += l.normalized() * (4.0 - l.length()) * 9.0
		_v[i] = (_v[i] + a * dt).limit_length(3.4 if l.length_squared() < 20.0 else 1.5)
		_p[i] += _v[i] * dt
		_p[i].y = clampf(_p[i].y, -85.0, _bief.niveau - 0.5)
		var d := _v[i].normalized()
		if absf(d.y) > 0.8 or d == Vector3.ZERO:
			d = Vector3(d.x, 0, d.z - 0.2).normalized()
		var b := Basis.looking_at(d.rotated(Vector3.UP, sin(_t * 13.0 + i) * 0.20), Vector3.UP)
		multimesh.set_instance_transform(i, Transform3D(b.scaled(Vector3.ONE * _la * (0.8 + 0.09 * (i % 6))), _p[i]))
