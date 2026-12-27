class_name Terminal
extends Node3D
## Terminal oumé : on se tient devant, son cercle se remplit, et il répond.

signal active
@export var texte := ""
@export var delai := 1.1
@export var etiquette := ""          # son nom, écrit au-dessus
@export var epreuve := ""             # le pouvoir de la salle où il mène
@export var balise := false           # un filet de lumière au-dessus, pour le voir de loin
var _t := 0.0
var _part := 0.0
var _fini := false
var _anneau: MeshInstance3D
var _mat: ShaderMaterial


func _ready() -> void:
	var s := StaticBody3D.new()
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = 0.55
	f.shape.height = 1.2
	f.position.y = 0.6
	s.add_child(f)
	add_child(s)
	var pied := MeshInstance3D.new()
	pied.mesh = _tourne([[0.62, 0.0], [0.58, 0.14], [0.30, 0.30], [0.24, 0.80], [0.40, 0.98], [0.52, 1.06], [0.48, 1.16], [0.0, 1.18]])
	pied.material_override = Bloc.materiau(Bloc.Matiere.PALE)
	add_child(pied)
	var or_ := MeshInstance3D.new()
	or_.mesh = _tourne([[0.31, 0.44], [0.345, 0.47], [0.33, 0.56], [0.28, 0.60]])
	or_.material_override = Bloc.materiau(Bloc.Matiere.DORE)
	add_child(or_)
	_anneau = MeshInstance3D.new()
	_anneau.mesh = QuadMesh.new()
	_anneau.mesh.size = Vector2(1.5, 1.5)
	_anneau.position.y = 1.95
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/terminal.gdshader")
	_anneau.material_override = _mat
	_anneau.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_anneau)
	if etiquette != "":
		var l := Label3D.new()
		l.text = etiquette
		l.font_size = 72
		l.pixel_size = 0.0052
		l.outline_size = 18
		l.modulate = Color("fdf8dc")
		l.outline_modulate = Color("0b1f27")
		l.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
		l.position.y = 3.0
		add_child(l)
	if balise:
		var b := MeshInstance3D.new()
		b.mesh = CylinderMesh.new()
		b.mesh.top_radius = 0.0
		b.mesh.bottom_radius = 0.07
		b.mesh.height = 11.0
		b.mesh.radial_segments = 8
		b.mesh.rings = 1
		b.position.y = 9.3
		b.material_override = Portail._lueur(Color("2fd9c6"))
		b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(b)


static func _tourne(p: Array) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 14
	for k in p.size() - 1:
		for i in n:
			var a := TAU * i / n
			var b := TAU * (i + 1) / n
			var q := [Vector3(cos(a) * p[k][0], p[k][1], sin(a) * p[k][0]), Vector3(cos(b) * p[k][0], p[k][1], sin(b) * p[k][0]), Vector3(cos(b) * p[k + 1][0], p[k + 1][1], sin(b) * p[k + 1][0]), Vector3(cos(a) * p[k + 1][0], p[k + 1][1], sin(a) * p[k + 1][0])]
			for t in [0, 1, 2, 0, 2, 3]:
				st.set_smooth_group(k)
				st.add_vertex(q[t])
	st.index()
	st.generate_normals()
	return st.commit()


func _process(dt: float) -> void:
	_t += dt
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null:
		return
	var d := j.global_position.distance_to(global_position)
	var la := d < 2.3 and j.actif and absf(j.global_position.y - global_position.y) < 1.5
	if la and _part == 0.0 and texte != "":
		j.message.emit(texte, 3.0)
	_part = clampf(_part + (dt / delai if la else -dt * 2.0), 0.0, 1.0)
	_mat.set_shader_parameter("part", _part)
	_mat.set_shader_parameter("presence", smoothstep(14.0, 5.0, d))
	var v := j.camera.global_position - _anneau.global_position
	_anneau.rotation.y = atan2(v.x, v.z) - global_rotation.y
	if _part >= 1.0 and not _fini:
		_fini = true
		Sons.jouer("energie", -5.0, 0.9)
		active.emit()
	elif _part <= 0.0:
		_fini = false
