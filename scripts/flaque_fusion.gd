class_name FlaqueFusion
extends Node3D
## Le métal blanc de la Fusion, là où il est tombé : il colle, il refroidit, et il brûle les pirates qui marchent dedans.
var _t := 0.0
var _duree := 2.6
var _rayon := 1.1
var _mat: StandardMaterial3D
var _brule := 0.0
static var _nb := 0


static func poser(par: Node, p: Vector3, n: Vector3, forte: bool, sur: Object) -> void:
	if _nb > 14 or sur is CharacterBody3D:
		return
	var f := FlaqueFusion.new()
	f._duree = 4.2 if forte else 2.6
	f._rayon = 2.0 if forte else 1.1
	par.add_child(f)
	f.global_position = p + n * 0.03
	var x := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT).normalized()
	f.global_basis = Basis(x, n, x.cross(n))


func _ready() -> void:
	_nb += 1
	_mat = StandardMaterial3D.new()
	_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	var t := SurfaceTool.new()
	t.begin(Mesh.PRIMITIVE_TRIANGLES)
	var g := randf() * 9.0
	var b := []
	for i in 13:
		var a := i * TAU / 13.0
		b.append(Vector3(cos(a), 0, sin(a)) * _rayon * (0.42 + 0.16 * sin(a * 3.0 + g) + 0.10 * sin(a * 5.0 - g)))
	for i in 13:
		t.add_vertex(Vector3(0, 0.05, 0))
		t.add_vertex(b[i])
		t.add_vertex(b[(i + 1) % 13])
	var m := MeshInstance3D.new()
	m.mesh = t.commit()
	m.material_override = _mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)
	scale = Vector3.ONE * 0.2


func _exit_tree() -> void:
	_nb -= 1


func _physics_process(dt: float) -> void:
	_t += dt
	var k := _t / _duree
	var e := minf(1.0, _t * 6.0)
	scale = Vector3(e, 1.0, e)
	_mat.albedo_color = Color("fff3cf").lerp(Color("ff8a2c"), smoothstep(0.1, 0.45, k)).lerp(Color("7a1c10"), smoothstep(0.45, 0.8, k)).lerp(Color("1d1519"), smoothstep(0.8, 1.0, k))
	_brule -= dt
	if _brule <= 0.0 and k < 0.7:
		_brule = 0.35
		for p in get_tree().get_nodes_in_group("pirates"):
			if p is Pirate and p.global_position.distance_to(global_position) < _rayon * 0.9 + 0.4:
				p.toucher(0.6, global_position)
	if _t > _duree + 3.0:
		queue_free()
