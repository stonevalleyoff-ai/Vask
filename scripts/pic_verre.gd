class_name PicVerre
extends Node3D
## Éclat arraché au dos du Colosse et lancé sur Soren.

static var _maille: Mesh
static var _mat: ShaderMaterial
var _v := Vector3.ZERO
var _vie := 3.0
var _degats := 12.0
var _plante := false


## Un éclat d'obsidienne : pied sombre, pointe claire, un ton par facette. Haut de 1, centré.
static func maille() -> Mesh:
	if _maille == null:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var rangs := [[-0.5, 0.15], [-0.12, 0.185], [0.10, 0.13], [0.12, 0.125], [0.5, 0.0]]
		var tons := [Color("1c2a38"), Color("2f4557"), Color("4b6b7c"), Color("bfe2ea")]
		for i in 5:
			var a := TAU * i / 5.0 + 0.3 * sin(i * 2.4)
			var b := TAU * (i + 1) / 5.0 + 0.3 * sin((i + 1) % 5 * 2.4)
			for k in 4:
				var c: Color = tons[k]
				st.set_color((c.lightened(0.16) if i % 2 == 0 else c.darkened(0.10)).srgb_to_linear())
				var p := []
				for q in [[a, k], [b, k], [b, k + 1], [a, k + 1]]:
					var g: Array = rangs[q[1]]
					p.append(Vector3(cos(q[0]) * g[1], g[0], sin(q[0]) * g[1]))
				for t in [0, 2, 1, 0, 3, 2]:
					st.add_vertex(p[t])
		st.set_smooth_group(-1)
		st.generate_normals()
		_maille = st.commit()
	return _maille


static func matiere() -> ShaderMaterial:
	if _mat == null:
		_mat = ShaderMaterial.new()
		_mat.shader = load("res://shaders/bete.gdshader")
		_mat.set_shader_parameter("points", true)
		_mat.set_shader_parameter("lueur", 0.22)
	return _mat


func lancer(o: Vector3, dir: Vector3, vitesse: float, degats: float) -> void:
	var m := MeshInstance3D.new()
	m.mesh = maille()
	m.material_override = matiere()
	m.scale = Vector3(1.2, 1.5, 1.2)
	m.rotation.x = -PI / 2.0
	add_child(m)
	global_position = o
	look_at(o + dir, Vector3.UP if absf(dir.y) < 0.98 else Vector3.RIGHT)
	reset_physics_interpolation()
	_v = dir * vitesse
	_degats = degats


func _physics_process(dt: float) -> void:
	_vie -= dt
	if _vie <= 0.0:
		Etincelles.creer(get_parent(), global_position, Color("9fe8d8"), 10, 5.0, 0.12)
		queue_free()
		return
	if _plante:
		return
	var b := global_position + _v * dt
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j:
		var d := b - j.global_position
		if Vector2(d.x, d.z).length() < 0.7 and d.y > -0.2 and d.y < (1.1 if j.bas else 1.95):
			j.blesser(_degats, global_position - _v)
			_vie = 0.0
			return
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(global_position, b, 1))
	if not r.is_empty():
		global_position = r.position
		_plante = true
		_vie = 1.6
		Etincelles.creer(get_parent(), r.position, Color("9fe8d8"), 8, 6.0, 0.1)
		Sons.jouer("bulle", -10.0, 1.6)
		return
	global_position = b
