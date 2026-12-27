class_name Lisere
extends Object
## Les filets de lumière d'une pierre oumée mobile : un cadre sur le dessus, une ceinture sur les côtés. Leur couleur dit son état.

const VIF := Color("5fe6da")          # elle bouge
const FIGE := Color("ffe27a")         # tenue par un pouvoir
const DORT := Color("7f9bd6")         # hors du temps
const DANGER := Color("ff4a2b")
const LENT := Color("8fe9ff")


static func maille(t: Vector3) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var h := t * 0.5
	var e := 0.05
	for s in [1.0, -1.0]:
		var y: float = s * (h.y + 0.012)
		for q in [[0.0, h.z - 0.28, h.x - 0.28, e], [0.0, -h.z + 0.28, h.x - 0.28, e], [h.x - 0.28, 0.0, e, h.z - 0.28], [-h.x + 0.28, 0.0, e, h.z - 0.28]]:
			_quad(st, Vector3(q[0], y, q[1]), Vector3(q[2], 0, 0), Vector3(0, 0, -q[3] * s), Vector3(0, s, 0))
	for s in [1.0, -1.0]:
		_quad(st, Vector3(0, 0, s * (h.z + 0.012)), Vector3(s * (h.x - 0.12), 0, 0), Vector3(0, e, 0), Vector3(0, 0, s))
		_quad(st, Vector3(s * (h.x + 0.012), 0, 0), Vector3(0, 0, -s * (h.z - 0.12)), Vector3(0, e, 0), Vector3(s, 0, 0))
	return st.commit()


static func _quad(st: SurfaceTool, o: Vector3, u: Vector3, v: Vector3, n: Vector3) -> void:
	for q in [o - u - v, o + u + v, o + u - v, o - u - v, o - u + v, o + u + v]:
		st.set_normal(n)
		st.add_vertex(q)


## Pose le dessin complet d'une pierre mobile sur n, et rend la matière de ses filets.
static func habiller(n: Node3D, t: Vector3, m := Bloc.Matiere.PALE) -> StandardMaterial3D:
	var a := MeshInstance3D.new()
	a.name = "Dessin"
	a.mesh = Bloc.boite(t, m)
	a.material_override = Bloc.peint()
	n.add_child(a)
	var b := MeshInstance3D.new()
	b.name = "Filets"
	b.mesh = maille(t)
	var c := Portail._lueur(VIF)
	b.material_override = c
	b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(b)
	return c


## Soren (debout ou accroupi) touche-t-il cette boîte centrée en p ?
static func touche(j: Joueur, p: Vector3, t: Vector3, marge := 0.0) -> bool:
	var d := (j.global_position - p).abs()
	var h := 0.95 if j.bas else 1.75
	return d.x < t.x * 0.5 + 0.36 + marge and d.z < t.z * 0.5 + 0.36 + marge and j.global_position.y < p.y + t.y * 0.5 - 0.03 and j.global_position.y + h > p.y - t.y * 0.5 + 0.03
