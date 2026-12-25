class_name Carte
extends RefCounted
## Plan du camp, une case par mètre, pour que les pirates contournent les conteneurs.
## Il se construit une fois, à la première demande.

const X0 := 206
const Z0 := -190
const L := 136
const H := 62

static var _grille: AStarGrid2D
static var _monde: RID


static func _preparer(n: Node3D) -> void:
	var espace := n.get_world_3d().direct_space_state
	_monde = n.get_world_3d().space
	_grille = AStarGrid2D.new()
	_grille.region = Rect2i(X0, Z0, L, H)
	_grille.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	_grille.update()
	var q := PhysicsShapeQueryParameters3D.new()
	var f := CylinderShape3D.new()
	f.radius = 0.55
	f.height = 1.0
	q.shape = f
	q.collision_mask = 1
	for x in range(X0, X0 + L):
		for z in range(Z0, Z0 + H):
			q.transform = Transform3D(Basis(), Vector3(x + 0.5, 1.0, z + 0.5))
			if not espace.intersect_shape(q, 1).is_empty():
				_grille.set_point_solid(Vector2i(x, z))


static func chemin(n: Node3D, a: Vector3, b: Vector3) -> PackedVector3Array:
	var r := PackedVector3Array()
	var zone := Rect2(X0, Z0, L, H)
	if absf(a.y) > 1.5 or absf(b.y) > 1.5 or not zone.has_point(Vector2(a.x, a.z)) or not zone.has_point(Vector2(b.x, b.z)):
		return r
	if _grille == null or _monde != n.get_world_3d().space:
		_preparer(n)
	var c := _libre(Vector2i(floori(a.x), floori(a.z)))
	var d := _libre(Vector2i(floori(b.x), floori(b.z)))
	var l := _grille.get_id_path(c, d, true)
	for i in range(1, l.size()):
		r.append(Vector3(l[i].x + 0.5, a.y, l[i].y + 0.5))
	return r


static func _libre(c: Vector2i) -> Vector2i:
	if not _grille.is_point_solid(c):
		return c
	for r in range(1, 5):
		for dx in range(-r, r + 1):
			for dz in range(-r, r + 1):
				var q := c + Vector2i(dx, dz)
				if _grille.is_in_boundsv(q) and not _grille.is_point_solid(q):
					return q
	return c
