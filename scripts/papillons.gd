class_name Papillons
extends MultiMeshInstance3D
## Les papillons de nuit. Ils tournent autour des lanternes les plus proches de Soren ; s'il court ou s'il tire près d'eux, ils s'écartent.

@export var lanternes := PackedVector3Array()
const PAR := 5
const NB := 7
var _t := 0.0
var _choix: Array[int] = []
var _tri := 0.0
var _ecart := PackedFloat32Array()
var _h := PackedFloat32Array()


func _ready() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s in [-1.0, 1.0]:
		for v in [Vector3(0, 0, -0.05), Vector3(s * 0.11, 0.0, -0.09), Vector3(s * 0.09, 0.0, 0.05), Vector3(0, 0, -0.05), Vector3(s * 0.09, 0.0, 0.05), Vector3(0, 0, 0.05)]:
			st.set_color(Color(0.90, 0.86, 0.74) if absf(v.x) > 0.0 else Color(0.36, 0.30, 0.34))
			st.add_vertex(v)
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = st.commit()
	multimesh.instance_count = PAR * NB
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.vertex_color_use_as_albedo = true
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	material_override = m
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	custom_aabb = AABB(Vector3(-400, -60, -400), Vector3(800, 200, 800))
	for i in PAR * NB:
		_ecart.append(0.0)
		_h.append(randf() * TAU)


func _physics_process(dt: float) -> void:
	_t += dt
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or lanternes.is_empty():
		return
	_tri -= dt
	if _tri <= 0.0:
		_tri = 0.8
		var l: Array = []
		for i in lanternes.size():
			var d := lanternes[i].distance_squared_to(j.global_position)
			if d < 1300.0:
				l.append([d, i])
		l.sort()
		var v: Array[int] = []
		for e in l.slice(0, NB):
			v.append(e[1])
		# une lanterne déjà peuplée garde sa place : rien ne saute sous les yeux
		var n: Array[int] = []
		n.resize(NB)
		n.fill(-1)
		for i in mini(_choix.size(), NB):
			if _choix[i] in v:
				n[i] = _choix[i]
				v.erase(_choix[i])
		for i in NB:
			if n[i] < 0 and not v.is_empty():
				n[i] = v.pop_back()
		_choix = n
	if _choix.is_empty():
		return
	var peur := j.velocity.length() > 9.0
	for i in NB:
		for k in PAR:
			var a := i * PAR + k
			if _choix[i] < 0:
				multimesh.set_instance_transform(a, Transform3D(Basis().scaled(Vector3.ZERO), Vector3.ZERO))
				continue
			var c := lanternes[_choix[i]]
			var pres := peur and c.distance_squared_to(j.global_position) < 20.0
			_ecart[a] = move_toward(_ecart[a], 1.0 if pres else 0.0, dt * (2.5 if pres else 0.25))
			var h := _h[a]
			var w := _t * (1.3 + 0.5 * sin(h * 7.0)) + h
			var r := 0.42 + 0.20 * sin(_t * 2.3 + h * 5.0) + 0.12 * k + _ecart[a] * 1.8
			var p := c + Vector3(cos(w) * r, 0.22 * sin(_t * 3.1 + h * 3.0) + 0.1 * k - 0.15 + _ecart[a] * 0.8, sin(w) * r)
			var b := Basis(Vector3.UP, -w + PI) * Basis(Vector3.RIGHT, 0.5 * sin(_t * 4.0 + h))
			multimesh.set_instance_transform(a, Transform3D(b * Basis.from_scale(Vector3(0.35 + 0.65 * absf(sin(_t * 17.0 + h * 9.0)), 1, 1)), p))
