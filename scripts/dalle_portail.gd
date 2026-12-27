class_name DallePortail
extends StaticBody3D
## Pierre claire des Oumé : la seule matière qui accepte un portail. Sa face est tournée vers +Z, l'origine au milieu de la face.

@export var taille := Vector2(4, 3.6)
@export var epaisseur := 0.6
@export var au_sol := false            # le bas de la dalle touche le sol : on y entre de plain-pied
var portails: Array[Portail] = []     # ceux qui sont ouverts dessus


func _ready() -> void:
	add_to_group("dalles_portail")
	add_to_group("lisse")
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = Vector3(taille.x, taille.y, epaisseur)
	f.position.z = -epaisseur * 0.5
	add_child(f)


## La place d'un portail visé en p, gardée à l'intérieur de la dalle. haut : vers où il se dresse sur un sol ou un plafond.
func place(p: Vector3, haut: Vector3) -> Transform3D:
	var l := global_transform.affine_inverse() * p
	var n := global_basis.z.normalized()
	var y := Vector3.UP
	if absf(n.y) > 0.7:
		# au sol et au plafond, le portail suit le regard, d'un quart de tour à l'autre
		var h := global_basis.inverse() * haut
		y = global_basis * (Vector3(signf(h.x), 0, 0) if absf(h.x) > absf(h.y) else Vector3(0, signf(h.y) if h.y != 0.0 else 1.0, 0))
	else:
		y = (Vector3.UP - n * n.y).normalized()
	var x := y.cross(n).normalized()
	var ly := (global_basis.inverse() * y).abs()
	var demi := Vector2(Portail.TAILLE.x, Portail.TAILLE.y) * 0.5 if ly.y > 0.5 else Vector2(Portail.TAILLE.y, Portail.TAILLE.x) * 0.5
	var bord := Portail.COURONNE + 0.03
	l.x = clampf(l.x, -taille.x * 0.5 + demi.x + bord, taille.x * 0.5 - demi.x - bord)
	l.y = clampf(l.y, -taille.y * 0.5 + demi.y + bord, taille.y * 0.5 - demi.y - bord)
	# au bas d'un mur, le passage se pose : son seuil est à fleur du sol
	if au_sol and l.y - demi.y < -taille.y * 0.5 + 0.8:
		l.y = -taille.y * 0.5 + demi.y
	return Transform3D(Basis(x, y, n), global_transform * Vector3(l.x, l.y, 0.0))


## Un portail ouvert à cet endroit de la dalle ?
func portail_en(p: Vector3, marge := 0.0) -> Portail:
	for q in portails:
		if q.dedans(q.global_transform.affine_inverse() * p, marge):
			return q
	return null
