class_name Halte
extends RefCounted
## Des lieux faits pour plusieurs, et vides. Les Oumé sont partis il y a mille ans : il reste leurs sièges de pierre,
## une table où les bols attendent encore, des rangs tournés vers une stèle que plus personne n'écoute.
## Essai de solitude, dans les grottes (voir Grottes._esseuler). Les meubles sont dessinés par outils/halte.py.

static var _boite: Resource
## Pour les essais : où les haltes ont été posées.
static var lieux := {}


static func poser(region: Node3D, flore: ShaderMaterial) -> void:
	for i in 3:
		await region.get_tree().physics_frame
		if not is_instance_valid(region) or not region.is_inside_tree():
			return
	lieux.clear()
	_table(region, flore, "g8", Vector3(80.0, -65.28, -31.0))
	_gradins(region, flore, "g9", region.get_node("G9_Cristaux/Stele").global_position)


static func _mailles() -> Dictionary:
	if _boite == null:
		_boite = load("res://modeles/halte.res")
	return _boite.get_meta("mailles")


static func _sol(region: Node3D, p: Vector3, haut := 3.0, bas := 6.0) -> Dictionary:
	return region.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, haut, 0), p - Vector3(0, bas, 0), 1))


## Un endroit plat et dégagé : rend son centre, ou INF.
static func _plat(region: Node3D, p: Vector3, rayon: float) -> Vector3:
	var s := _sol(region, p, 1.5, 4.0)
	if s.is_empty() or s.normal.y < 0.93:
		return Vector3.INF
	var c: Vector3 = s.position
	for k in 8:
		var q := _sol(region, c + Vector3(cos(k * TAU / 8.0), 0, sin(k * TAU / 8.0)) * rayon, 1.2, 1.2)
		if q.is_empty() or q.normal.y < 0.86 or absf(q.position.y - c.y) > 0.17:
			return Vector3.INF
	if not region.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(c + Vector3(0, 0.3, 0), c + Vector3(0, 2.6, 0), 1)).is_empty():
		return Vector3.INF
	return c


## La lumière du lieu, telle que les plantes d'à côté l'ont reçue.
static func _lumiere(salle: Node3D, p: Vector3) -> Color:
	var l := []
	for m: MultiMeshInstance3D in salle.find_children("*", "MultiMeshInstance3D", false, false):
		var mm := m.multimesh
		if mm == null or not mm.use_custom_data:
			continue
		for i in range(0, mm.instance_count, maxi(1, mm.instance_count / 60)):
			l.append([(m.global_transform * mm.get_instance_transform(i).origin).distance_to(p), mm.get_instance_custom_data(i)])
	l.sort_custom(func(a, b): return a[0] < b[0])
	var c := Color(0, 0, 0, 0)
	var n := mini(6, l.size())
	for i in n:
		c += l[i][1]
	return Color(c.r / maxf(n, 1), c.g / maxf(n, 1), c.b / maxf(n, 1), 0.3) if n > 0 else Color(0.12, 0.14, 0.18, 0.3)


static func _semer(salle: Node3D, flore: ShaderMaterial, nom: String, poses: Array, teinte: Color) -> void:
	if poses.is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = _mailles()[nom]
	mm.instance_count = poses.size()
	var boite := AABB(poses[0].origin, Vector3.ZERO)
	for i in poses.size():
		mm.set_instance_transform(i, poses[i])
		mm.set_instance_color(i, Color.WHITE)
		mm.set_instance_custom_data(i, teinte)
		boite = boite.expand(poses[i].origin)
	var mi := MultiMeshInstance3D.new()
	mi.name = "Halte_" + nom
	mi.multimesh = mm
	mi.material_override = flore
	mi.custom_aabb = boite.grow(1.0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.top_level = true
	salle.add_child(mi)


static func _pose(p: Vector3, lacet: float, penche := Vector3.ZERO, e := 1.0) -> Transform3D:
	return Transform3D(Basis.from_euler(Vector3(penche.x, lacet, penche.z)).scaled(Vector3.ONE * e), p)


## Au bord de la source chaude : une table basse, sept sièges autour. L'un est renversé, un autre repoussé.
static func _table(region: Node3D, flore: ShaderMaterial, code: String, eau: Vector3) -> void:
	var salle: Node3D = region.get_node("Vues/" + code)
	# pas au milieu d'un buisson : les plantes n'arrêtent pas les rayons, on regarde où elles sont
	var plantes := PackedVector3Array()
	for m: MultiMeshInstance3D in salle.find_children("*", "MultiMeshInstance3D", false, false):
		if m.multimesh and m.multimesh.mesh and m.multimesh.mesh.get_aabb().size.y > 0.35:
			for i in m.multimesh.instance_count:
				plantes.append(m.global_transform * m.multimesh.get_instance_transform(i).origin)
	var mieux := Vector3.INF
	var dm := INF
	for i in 25:
		for k in 25:
			var p := eau + Vector3(i - 12, 2.0, k - 12) * 1.1
			var c := _plat(region, p, 1.5)
			if c == Vector3.INF or c.y < eau.y + 0.12 or c.y > eau.y + 2.2:
				continue
			var libre := true
			for q in plantes:
				if Vector2(q.x - c.x, q.z - c.z).length() < 1.9 and absf(q.y - c.y) < 2.0:
					libre = false
					break
			if not libre:
				continue
			var d := Vector2(c.x - eau.x, c.z - eau.z).length()
			if d < dm:
				dm = d
				mieux = c
	if mieux == Vector3.INF:
		return
	lieux["table"] = mieux
	var teinte := _lumiere(salle, mieux)
	var r := RandomNumberGenerator.new()
	r.seed = 11
	var sieges := []
	for i in 7:
		var a := i * TAU / 7.0 + r.randf_range(-0.12, 0.12)
		var d := 1.02 + r.randf_range(-0.05, 0.08)
		if i == 2:
			d = 1.75                      # celui-là a été repoussé : quelqu'un s'est levé vite
		var s := _sol(region, mieux + Vector3(cos(a) * d, 0, sin(a) * d), 1.0, 1.5)
		if s.is_empty():
			continue
		if i == 5:
			# renversé, à côté de sa place
			sieges.append(_pose(s.position + Vector3(cos(a) * 0.25, 0.21, sin(a) * 0.25), a, Vector3(1.45, 0, 0.3)))
		else:
			sieges.append(_pose(s.position, r.randf() * TAU, Vector3(r.randf_range(-0.03, 0.03), 0, r.randf_range(-0.03, 0.03)), r.randf_range(0.94, 1.06)))
	_semer(salle, flore, "siege", sieges, teinte)
	_semer(salle, flore, "table", [_pose(mieux, 0.4)], teinte)
	var bols := []
	var gobelets := []
	for i in 6:
		var a := i * TAU / 7.0 + r.randf_range(-0.2, 0.2)
		bols.append(_pose(mieux + Vector3(cos(a) * 0.40, 0.449, sin(a) * 0.40), r.randf() * TAU))
		if i % 2 == 0:
			gobelets.append(_pose(mieux + Vector3(cos(a + 0.45) * 0.50, 0.449, sin(a + 0.45) * 0.50), r.randf() * TAU))
	# un bol est tombé, un gobelet a roulé
	var t := _sol(region, mieux + Vector3(1.15, 0, 0.55), 1.0, 1.5)
	if not t.is_empty():
		bols.append(_pose(t.position + Vector3(0, 0.05, 0), 1.0, Vector3(2.2, 0, 0.2)))
		gobelets.append(_pose(t.position + Vector3(0.32, 0.036, -0.2), 2.0, Vector3(PI / 2.0, 0, 0)))
	_semer(salle, flore, "bol", bols, teinte)
	_semer(salle, flore, "gobelet", gobelets, teinte)
	var corps := StaticBody3D.new()
	corps.name = "Halte_table"
	var f := CylinderShape3D.new()
	f.radius = 0.6
	f.height = 0.45
	var o := corps.create_shape_owner(corps)
	corps.shape_owner_add_shape(o, f)
	corps.top_level = true
	salle.add_child(corps)
	corps.global_position = mieux + Vector3(0, 0.225, 0)


## Devant la stèle : deux rangs de sièges tournés vers elle. Ils venaient l'écouter.
static func _gradins(region: Node3D, flore: ShaderMaterial, code: String, stele: Vector3) -> void:
	var pied := _sol(region, stele + Vector3(0, 0, -1.2), 1.0, 6.0)
	var salle: Node3D = region.get_node("Vues/" + code)
	var r := RandomNumberGenerator.new()
	r.seed = 5
	# le côté où le sol est le plus régulier
	var mieux := []
	for cap in 12:
		var l := []
		var y0 := INF
		for rang in 2:
			var n := 5 + rang
			for i in n:
				var a := cap * TAU / 12.0 + (i - (n - 1) * 0.5) * (0.36 - 0.07 * rang)
				var d := 3.0 + rang * 1.15
				var s := _sol(region, Vector3(stele.x + cos(a) * d, (pied.position.y if not pied.is_empty() else stele.y) , stele.z + sin(a) * d), 1.6, 2.4)
				if s.is_empty() or s.normal.y < 0.82:
					continue
				if y0 == INF:
					y0 = s.position.y
				if absf(s.position.y - y0) > 0.7:
					continue
				if not region.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(s.position + Vector3(0, 0.4, 0), Vector3(stele.x, s.position.y + 0.9, stele.z), 1)).is_empty() and s.position.distance_to(stele) > 6.0:
					continue
				l.append([s.position, a])
		if l.size() > mieux.size():
			mieux = l
	if mieux.size() < 5:
		return
	lieux["gradins"] = mieux[mieux.size() / 2][0]
	var sieges := []
	for i in mieux.size():
		var p: Vector3 = mieux[i][0]
		if i == 3:
			sieges.append(_pose(p + Vector3(0.2, 0.21, 0.1), mieux[i][1], Vector3(1.5, 0, 0.2)))
		elif i != 7:
			# une place est restée vide
			sieges.append(_pose(p, r.randf() * TAU, Vector3(r.randf_range(-0.03, 0.03), 0, r.randf_range(-0.03, 0.03)), r.randf_range(0.94, 1.06)))
	_semer(salle, flore, "siege", sieges, _lumiere(salle, lieux["gradins"]))
