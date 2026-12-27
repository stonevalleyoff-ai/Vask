@tool
class_name Aiguille
extends StaticBody3D
## Pointe d'obsidienne : un éclat taillé, jamais deux fois le même. Change la hauteur et le rayon dans l'inspecteur.

@export var hauteur := 14.0:
	set(v):
		hauteur = v
		_refaire()
@export var rayon := 2.0:
	set(v):
		rayon = v
		_refaire()
var _dessin: MeshInstance3D
var _forme: CollisionShape3D


func _ready() -> void:
	_refaire()


func _refaire() -> void:
	if not is_inside_tree():
		return
	if _dessin == null:
		_dessin = MeshInstance3D.new()
		add_child(_dessin)
		_forme = CollisionShape3D.new()
		add_child(_forme)
	var r := RandomNumberGenerator.new()
	r.seed = hash(Vector2(hauteur, rayon)) + int(position.x * 7.0) + int(position.z * 13.0)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var corps := _eclat(st, r, Vector3.ZERO, hauteur, rayon, 0.10)
	# de plus petits éclats serrés au pied, sur les grandes pointes
	if hauteur > 5.0:
		for i in r.randi_range(2, 4):
			var a := r.randf() * TAU
			_eclat(st, r, Vector3(cos(a), 0, sin(a)) * rayon * r.randf_range(0.45, 0.75), hauteur * r.randf_range(0.16, 0.42), rayon * r.randf_range(0.28, 0.48), 0.42)
	st.generate_normals()
	_dessin.mesh = st.commit()
	_dessin.material_override = Bloc.materiau(Bloc.Matiere.VERRE)
	var f := ConvexPolygonShape3D.new()
	f.points = corps
	_forme.shape = f


## Un éclat à facettes : cinq à sept pans, une épaule cassée, une pointe déportée. Rend ses points pour la collision.
static func _eclat(st: SurfaceTool, r: RandomNumberGenerator, o: Vector3, h: float, ray: float, penche: float) -> PackedVector3Array:
	var n := r.randi_range(5, 7)
	var axe := Vector3(o.x, 0, o.z).normalized() * penche if o != Vector3.ZERO else Vector3(r.randf_range(-1, 1), 0, r.randf_range(-1, 1)) * penche * 0.6
	var angles: Array[float] = []
	for i in n:
		angles.append(TAU * (i + r.randf_range(-0.28, 0.28)) / n)
	var anneaux: Array[PackedVector3Array] = []
	var tous := PackedVector3Array()
	for e in [[-0.04, 1.0], [r.randf_range(0.16, 0.30), r.randf_range(0.74, 0.88)], [r.randf_range(0.58, 0.74), r.randf_range(0.34, 0.48)]]:
		var a := PackedVector3Array()
		for i in n:
			var y: float = h * e[0] * (1.0 + (r.randf_range(-0.22, 0.22) if e[0] > 0.0 else 0.0))
			var q: float = ray * e[1] * r.randf_range(0.82, 1.08)
			a.append(o + Vector3(cos(angles[i]) * q, y, sin(angles[i]) * q) + axe * y)
		anneaux.append(a)
		tous.append_array(a)
	var bout := o + axe * h + Vector3(r.randf_range(-0.10, 0.10) * ray, h * 0.97, r.randf_range(-0.10, 0.10) * ray)
	tous.append(bout)
	st.set_smooth_group(-1)
	for k in 2:
		for i in n:
			var i2 := (i + 1) % n
			var a := anneaux[k][i]
			var b := anneaux[k][i2]
			var c := anneaux[k + 1][i]
			var d := anneaux[k + 1][i2]
			for v in ([a, c, b, b, c, d] if (i + k) % 2 == 0 else [a, c, d, a, d, b]):
				st.add_vertex(v)
	for i in n:
		for v in [anneaux[2][i], bout, anneaux[2][(i + 1) % n]]:
			st.add_vertex(v)
	return tous
