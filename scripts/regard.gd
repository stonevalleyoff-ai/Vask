class_name Regard
extends RefCounted
## Ce qui se met entre un œil et Soren. Tout objet du décor cache : les murs, mais aussi les caisses qu'on attrape, les vases,
## et les choses sans épaisseur pour les pas (tas de tôle, feuillages, machines), relevées d'avance par outils/regard.py.

## Couche à part, que seul le regard touche.
const COUCHE := 32
## Sol et murs, objets qu'on attrape (ObjetLibre), vases et caissettes (Cassables), et cette couche.
const MASQUE := 1 | 8 | 16 | 32
## Cinq points de Soren : hauteur, écart sur le côté, part de lui que ce point représente.
const DEBOUT := [[1.62, 0.0, 0.2], [1.2, 0.24, 0.22], [1.2, -0.24, 0.22], [0.75, 0.0, 0.2], [0.3, 0.0, 0.16]]
const BAISSE := [[0.86, 0.0, 0.2], [0.58, 0.26, 0.25], [0.58, -0.26, 0.25], [0.28, 0.0, 0.3]]

static var _clair := 1.0
static var _t_clair := -1000


## Pose les écrans d'une zone, s'il y en a.
static func poser(region: Node3D) -> void:
	var f := "res://scenes/region/%s_regard.res" % region.scene_file_path.get_file().get_basename()
	if not ResourceLoader.exists(f):
		return
	var l: PackedFloat32Array = load(f).get_meta("ecrans")
	var b := StaticBody3D.new()
	b.name = "Ecrans"
	b.collision_layer = COUCHE
	b.collision_mask = 0
	var formes := {}
	for i in range(0, l.size(), 6):
		var t := Vector3(l[i + 3], l[i + 4], l[i + 5])
		if not formes.has(t):
			var s := BoxShape3D.new()
			s.size = t
			formes[t] = s
		var o := b.create_shape_owner(b)
		b.shape_owner_add_shape(o, formes[t])
		b.shape_owner_set_transform(o, Transform3D(Basis(), Vector3(l[i], l[i + 1], l[i + 2]) + t * 0.5))
	region.add_child(b)


## Rien ne passe entre a et b.
static func bouche(n: Node3D, a: Vector3, b: Vector3) -> bool:
	return not n.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, MASQUE)).is_empty()


## Part de Soren visible depuis cet œil : 0 caché, 1 en entier.
static func part(n: Node3D, oeil: Vector3, j: Node3D) -> float:
	var d := j.global_position - oeil
	var x := Vector3(d.z, 0, -d.x).normalized()
	var s := 0.0
	for p: Array in (BAISSE if j.bas else DEBOUT):
		if not bouche(n, oeil, j.global_position + Vector3(0, p[0], 0) + x * float(p[1])):
			s += p[2]
	return s


## 1 en pleine lumière, moins à l'ombre. Sous terre, c'est sa lampe qui le trahit : l'éteindre le cache.
static func lumiere(j: Node3D) -> float:
	var t := Engine.get_physics_frames()
	if absi(t - _t_clair) < 30:
		return _clair
	_t_clair = t
	_clair = 1.0
	if j.lampe:
		_clair = 1.0 if j.lampe.allumee else 0.55
	else:
		var r: Node = j.get_parent()
		var soleil: Node3D = r.get_node_or_null("Etoile") if r else null
		if soleil:
			var p := j.global_position + Vector3(0, 0.8, 0)
			if not j.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p, p + soleil.global_basis.z * 70.0, 1)).is_empty():
				_clair = 0.7
	return _clair
