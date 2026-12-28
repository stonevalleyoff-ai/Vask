extends SceneTree
## Ce qui se voit et ce qui arrête, là où vivent les pirates : sort les triangles dessinés et les triangles solides, pour outils/regard.py.
## godot -s outils/regard.gd -- dunes_region aqueduc temple   (avec affichage : sans lui, les objets semés n'ont pas de place)
## écrit /tmp/regard_<zone>.json et .bin

const SANS := ["Joueur", "HUD", "Libres", "Pirates", "Faune", "Objets", "Lampe", "Ciel", "Lointain", "Portails"]
var _h: FileAccess
var _d := {}
var _aires: Array[AABB] = []


var _zones: Array = []
var _n: Node
var _f := 0


func _initialize() -> void:
	RenderingServer.render_loop_enabled = false
	_zones = Array(OS.get_cmdline_user_args())


func _process(_dt: float) -> bool:
	if _n == null:
		if _zones.is_empty():
			return true
		_n = load("res://scenes/region/%s.tscn" % _zones[0]).instantiate()
		_n.sauvegarde = ""
		_n.avec_pirates = false
		root.add_child(_n)
		current_scene = _n
		_f = 0
	_f += 1
	if _f == 8:
		_sortir(_n, _zones.pop_front())
		_n.free()
		_n = null
	return false


func _sortir(n: Node, zone: String) -> void:
	_h = FileAccess.open("/tmp/regard_%s.bin" % zone, FileAccess.WRITE)
	_d = {"aires": [], "vus": [], "solides": []}
	_aires.clear()
	for z in load("res://scenes/region/carte_%s.res" % zone).zones:
		_d.aires.append({"nom": z.nom, "x": z.x, "z": z.z, "l": z.l, "h": z.h, "y": z.y})
		_aires.append(AABB(Vector3(z.x - 1, z.y - 0.3, z.z - 1), Vector3(z.l + 2, 2.9, z.h + 2)))
	_voir(n, n)
	_h.close()
	FileAccess.open("/tmp/regard_%s.json" % zone, FileAccess.WRITE).store_string(JSON.stringify(_d))
	print(zone, " : ", _d.vus.size(), " dessins, ", _d.solides.size(), " solides")


func _voir(n: Node, o: Node) -> void:
	if String(o.name) in SANS or o.has_meta("cassable") or o.is_in_group("cassables") or o is CharacterBody3D or o is RigidBody3D or o is AnimatableBody3D or o is GPUParticles3D or o is CPUParticles3D or o is SubViewport:
		return
	var t := Transform3D()
	if o is Node3D:
		t = o.global_transform
	if o is CollisionObject3D and o.collision_layer & 1 and not o is Area3D:
		for i in o.get_shape_owners():
			if not o.is_shape_owner_disabled(i):
				for k in o.shape_owner_get_shape_count(i):
					_poser("solides", String(n.get_path_to(o)), "", t * o.shape_owner_get_transform(i), _faces(o.shape_owner_get_shape(i, k)))
	if o is VisualInstance3D and not o.visible or o is Area3D:
		return
	if o is MeshInstance3D and o.mesh:
		_poser("vus", String(n.get_path_to(o)), _matiere(o), t, o.mesh.get_faces())
	elif o is MultiMeshInstance3D and o.multimesh:
		var f: PackedVector3Array = o.multimesh.mesh.get_faces()
		for i in o.multimesh.instance_count:
			_poser("vus", String(n.get_path_to(o)), _matiere(o), t * o.multimesh.get_instance_transform(i), f)
	for c in o.get_children():
		_voir(n, c)


func _faces(s: Shape3D) -> PackedVector3Array:
	if s is ConcavePolygonShape3D:
		return s.get_faces()
	if s is WorldBoundaryShape3D or s == null:
		return PackedVector3Array()
	if s is BoxShape3D:
		var b := BoxMesh.new()
		b.size = s.size
		return b.get_faces()
	if s is CylinderShape3D:
		var c := CylinderMesh.new()
		c.top_radius = s.radius
		c.bottom_radius = s.radius
		c.height = s.height
		return c.get_faces()
	if s is ConvexPolygonShape3D:
		var l := PackedVector3Array()
		var h := s.get_debug_mesh()
		l.append_array(h.get_faces())
		return l
	return PackedVector3Array()


func _matiere(o: GeometryInstance3D) -> String:
	var m: Material = o.material_override
	if m == null and o is MeshInstance3D and o.mesh.get_surface_count() > 0:
		m = o.get_active_material(0)
	if m == null and o is MultiMeshInstance3D:
		m = o.multimesh.mesh.surface_get_material(0)
	if m is ShaderMaterial and m.shader:
		return m.shader.resource_path.get_file().get_basename()
	if m is BaseMaterial3D:
		return "simple" if m.transparency == 0 else "transparent"
	return ""


func _poser(liste: String, nom: String, matiere: String, x: Transform3D, f: PackedVector3Array) -> void:
	var l := PackedVector3Array()
	for i in range(0, f.size() - 2, 3):
		var a := x * f[i]
		var b := x * f[i + 1]
		var c := x * f[i + 2]
		var bo := AABB(a, Vector3.ZERO).expand(b).expand(c).grow(0.001)
		for z in _aires:
			if z.intersects(bo):
				l.append(a)
				l.append(b)
				l.append(c)
				break
	if l.is_empty():
		return
	_d[liste].append({"nom": nom, "matiere": matiere, "o": _h.get_position(), "n": l.size() / 3})
	_h.store_buffer(l.to_byte_array())
