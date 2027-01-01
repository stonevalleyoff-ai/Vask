class_name PorteTimbres
extends AnimatableBody3D
## Une dalle qui monte quand tous ses timbres ont sonné. Une lampe par timbre, au-dessus. Origine : au milieu de la dalle fermée ; elle regarde vers +z.

@export var timbres: Array[NodePath] = []
@export var taille := Vector3(3.2, 4.2, 0.5)
@export var fait := ""
## Sans timbre : elle attend seulement que ce fait arrive.
@export var attend := ""
@export_multiline var refus := ""
## Ouverte, elle est sous le linteau : hauteur de sa course.
@export var course := 4.0
var _l: Array[Timbre] = []
var _lampes: Array[StandardMaterial3D] = []
var _k := 0.0
var _base := Vector3.ZERO
var _region: Region
var _dit := 0.0


func _ready() -> void:
	_base = position
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = taille
	add_child(f)
	var d := MeshInstance3D.new()
	d.mesh = _dalle()
	d.material_override = Ville.matiere if Ville.matiere else Bloc.peint()
	d.layers = 2
	d.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(d)
	var deja := fait != "" and _region != null and _region.fait(fait) or attend != "" and _region != null and _region.fait(attend)
	for i in timbres.size():
		var t: Timbre = get_node(timbres[i])
		_l.append(t)
		if deja:
			t.allumer()
		var m := MeshInstance3D.new()
		m.mesh = SphereMesh.new()
		m.mesh.radius = 0.15
		m.mesh.height = 0.3
		m.mesh.radial_segments = 10
		m.mesh.rings = 5
		var s := StandardMaterial3D.new()
		s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.material_override = s
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.top_level = true
		add_child(m)
		m.global_position = global_position + global_basis * Vector3((i - (timbres.size() - 1) * 0.5) * 0.6, taille.y * 0.5 + 0.32, taille.z * 0.5 + 0.28)
		_lampes.append(s)
	if deja:
		_k = 1.0
		position = _base + Vector3(0, course, 0)


func _dalle() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var boite := func(c: Vector3, d: Vector3, col: Color, sorte: float) -> void:
		for a in 3:
			for s in [-1.0, 1.0]:
				var n := Vector3.ZERO
				n[a] = s
				var u := Vector3.ZERO
				u[(a + 1) % 3] = 1.0
				var v := Vector3.ZERO
				v[(a + 2) % 3] = 1.0
				var q: Array[Vector3] = []
				for e in [[-1, -1], [1, -1], [1, 1], [-1, 1]]:
					q.append(c + n * d[a] + u * d[(a + 1) % 3] * e[0] + v * d[(a + 2) % 3] * e[1])
				if s > 0.0:
					q.reverse()
				st.set_color(Color(col.r, col.g, col.b, sorte / 5.0))
				st.set_normal(n)
				for i in [0, 1, 2, 0, 2, 3]:
					st.add_vertex(q[i])
	var h := taille * 0.5
	boite.call(Vector3.ZERO, h, Color("5d6b92"), 4.0)
	for x in [-0.72, 0.0, 0.72]:
		boite.call(Vector3(x * h.x, 0, 0), Vector3(0.07, h.y * 0.92, h.z + 0.05), Color("c89a48"), 2.0)
	for y in [-0.62, 0.62]:
		boite.call(Vector3(0, y * h.y, 0), Vector3(h.x * 0.95, 0.08, h.z + 0.07), Color("a9adc4"), 4.0)
	return st.commit()


func _physics_process(dt: float) -> void:
	var n := 0
	for i in _l.size():
		var on := _l[i].sonne
		n += 1 if on else 0
		_lampes[i].albedo_color = Color("ffb84a") if on else Color(0.42, 0.13, 0.12)
	if n >= _l.size() and _k < 1.0 and (attend == "" or _region.fait(attend)):
		if _k == 0.0:
			Sons.jouer_ici("porte", global_position, 2.0, 0.8)
			if fait != "" and _region:
				_region.faire(fait)
			for t in _l:
				t.duree = 0.0
		_k = minf(1.0, _k + dt * 0.7)
		position = _base + Vector3(0, course * smoothstep(0.0, 1.0, _k), 0)
	_dit -= dt
	if _k == 0.0 and _dit <= 0.0 and refus != "" and _region and _region.joueur.global_position.distance_to(global_position) < 5.0:
		_dit = 16.0
		_region.hud.dire(refus, 4.5)
