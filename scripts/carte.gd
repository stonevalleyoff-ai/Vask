class_name Carte
extends RefCounted
## Chemins et abris des pirates. Une case par mètre, lue dans scenes/region/carte_NOM.res.

static var _source := ""
static var _zones: Array[Dictionary] = []
## Les deux dernières zones lues : quand une porte est ouverte, les pirates des deux côtés cherchent leur chemin.
static var _lues := {}


static func _charger(n: Node) -> void:
	var r := n
	while r and not r is Region:
		r = r.get_parent()
	var f := "res://scenes/region/carte_%s.res" % (r.scene_file_path.get_file().get_basename() if r else "")
	if f == _source:
		return
	_source = f
	if _lues.has(f):
		_zones = _lues[f]
		return
	_zones = []
	if _lues.size() > 1:
		_lues.erase(_lues.keys()[0])
	_lues[f] = _zones
	if not ResourceLoader.exists(f):
		return
	for z: Dictionary in (load(f) as CarteTactique).zones:
		var g := AStarGrid2D.new()
		g.region = Rect2i(z.x, z.z, z.l, z.h)
		g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		g.update()
		for i in z.libre.size():
			if z.libre[i] == 0:
				g.set_point_solid(Vector2i(z.x + i % int(z.l), z.z + i / int(z.l)))
			elif z.libre[i] == 2:
				g.set_point_weight_scale(Vector2i(z.x + i % int(z.l), z.z + i / int(z.l)), 4.0)
		var e := z.duplicate()
		e.grille = g
		_zones.append(e)


static func zone(n: Node, p: Vector3) -> Dictionary:
	_charger(n)
	for z in _zones:
		if absf(p.y - z.y) < 2.2 and p.x >= z.x and p.x < z.x + z.l and p.z >= z.z and p.z < z.z + z.h:
			return z
	return {}


static func passe(z: Dictionary, x: float, zz: float) -> bool:
	var c := Vector2i(floori(x), floori(zz))
	return z.grille.is_in_boundsv(c) and not z.grille.is_point_solid(c)


## Une case où l'on peut se tenir (pas un vide à sauter).
static func sol(z: Dictionary, x: float, zz: float) -> bool:
	var c := Vector2i(floori(x) - int(z.x), floori(zz) - int(z.z))
	return c.x >= 0 and c.y >= 0 and c.x < int(z.l) and c.y < int(z.h) and z.libre[c.y * int(z.l) + c.x] == 1


## Ligne libre entre deux points de la carte, avec la largeur des épaules.
static func droit(z: Dictionary, a: Vector3, b: Vector3) -> bool:
	var d := Vector2(b.x - a.x, b.z - a.z)
	var n := ceili(d.length() / 0.4)
	for i in range(1, n + 1):
		var q := Vector2(a.x, a.z) + d * float(i) / n
		if not passe(z, q.x, q.y):
			return false
	return true


## Chemin de a à b. danger : un point et la direction où il regarde, à contourner. Vide si aucun.
static func chemin(n: Node, a: Vector3, b: Vector3, danger := Vector3.INF, regard := Vector3.ZERO) -> PackedVector3Array:
	var r := PackedVector3Array()
	var z := zone(n, a)
	if z.is_empty() or zone(n, b) != z:
		return r
	var g: AStarGrid2D = z.grille
	var peses: Array[Vector2i] = []
	if danger != Vector3.INF:
		# les cases devant Soren coûtent cher : le contournement passe dans son dos
		var c := Vector2i(floori(danger.x), floori(danger.z))
		for dx in range(-14, 15):
			for dz in range(-14, 15):
				var q := c + Vector2i(dx, dz)
				if not g.is_in_boundsv(q) or g.is_point_solid(q):
					continue
				var e := Vector2(dx, dz)
				var l := maxf(e.length(), 0.5)
				var f := (e.x * regard.x + e.y * regard.z) / l
				var w := 1.0 + maxf(0.0, f - 0.2) * 5.0 + maxf(0.0, 6.0 - l) * 1.2
				if w > 1.05 and g.get_point_weight_scale(q) < 1.5:
					g.set_point_weight_scale(q, w)
					peses.append(q)
	var l := g.get_id_path(_libre(g, a), _libre(g, b), true)
	for q in peses:
		g.set_point_weight_scale(q, 1.0)
	# on tend le fil : seulement les points où il faut tourner
	var ici := a
	var i := 0
	while i < l.size():
		var k := i
		if danger == Vector3.INF or i + 1 >= l.size():
			while k + 1 < l.size() and k - i < 24 and droit(z, ici, Vector3(l[k + 1].x + 0.5, 0, l[k + 1].y + 0.5)):
				k += 1
		else:
			k = mini(i + 2, l.size() - 1)
			while k > i and not droit(z, ici, Vector3(l[k].x + 0.5, 0, l[k].y + 0.5)):
				k -= 1
		ici = Vector3(l[k].x + 0.5, a.y, l[k].y + 0.5)
		r.append(ici)
		i = k + 1
	return r


static func _libre(g: AStarGrid2D, p: Vector3) -> Vector2i:
	var c := Vector2i(floori(p.x), floori(p.z))
	if g.is_in_boundsv(c) and not g.is_point_solid(c):
		return c
	for r in range(1, 5):
		var mieux := c
		var dm := 1e9
		for dx in range(-r, r + 1):
			for dz in range(-r, r + 1):
				var q := c + Vector2i(dx, dz)
				if g.is_in_boundsv(q) and not g.is_point_solid(q):
					var d := Vector2(q.x + 0.5 - p.x, q.y + 0.5 - p.z).length()
					if d < dm:
						dm = d
						mieux = q
		if dm < 1e8:
			return mieux
	return c


## Les abris à moins de rayon mètres.
static func abris(n: Node, p: Vector3, rayon: float) -> Array:
	var z := zone(n, p)
	if z.is_empty():
		return []
	return z.abris.filter(func(a): return Vector2(a.p.x - p.x, a.p.z - p.z).length() < rayon)
