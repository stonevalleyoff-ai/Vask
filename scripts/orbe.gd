class_name Orbe
extends Node3D
## Tir des pirates. Lent et lisible : il s'esquive, et le Frein le ralentit.

var _v := Vector3.ZERO
var _vie := 5.0
var _frein := 0.0
var degats := 9.0
var tireur: Pirate = null
var _frole := false


func lancer(o: Vector3, v: Vector3, d: float) -> void:
	global_position = o
	reset_physics_interpolation()
	_v = v
	degats = d
	# un trait de plasma sale, plus gros et plus lent que ceux de Soren : il se lit et s'esquive
	var y := v.normalized()
	var x := y.cross(Vector3.UP if absf(y.y) < 0.95 else Vector3.RIGHT).normalized()
	$Dessin.mesh = Projectile.fuseau()
	$Dessin.material_override = Projectile.plasma("pirate")
	$Dessin.basis = Basis(x * 0.13, y * 1.25, x.cross(y) * 0.13)
	var h := MeshInstance3D.new()
	h.mesh = QuadMesh.new()
	h.material_override = Projectile._materiau_halo("pirate")
	h.scale = Vector3.ONE * 0.85
	h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(h)


func freiner(t: float) -> void:
	_frein = t


func _physics_process(dt: float) -> void:
	_frein -= dt
	var k := dt * (0.14 if _frein > 0.0 else 1.0)
	_vie -= k
	var b := global_position + _v * k
	var q := PhysicsRayQueryParameters3D.create(global_position, b, 1 | Cassables.COUCHE)
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	if not r.is_empty() and r.collider is Cassables:
		# les tirs des pirates font voler les vases en passant, et continuent
		r.collider.frapper(r.rid, 1.0, r.position, _v.normalized())
		q.collision_mask = 1
		r = get_world_3d().direct_space_state.intersect_ray(q)
	global_position = b
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	var fini := not r.is_empty() or _vie <= 0.0
	if j:
		var d := b - j.global_position
		if Vector2(d.x, d.z).length() < 0.55 and d.y > -0.15 and d.y < (1.05 if j.bas else 1.85):
			var e := j.energie
			j.blesser(degats, Vector3.INF, j.global_position - _v)
			if j.energie < e and is_instance_valid(tireur) and tireur.escouade:
				tireur.escouade.il_saigne(tireur)
			fini = true
		elif not _frole and d.length() < 2.4 and Vector2(d.x, d.z).length() < 1.7 and _v.dot(d) > 0.0:
			# il passe tout près : on l'entend siffler
			_frole = true
			Sons.jouer_ici("passe", b, -9.0, 1.7)
	if fini:
		if r.is_empty():
			Etincelles.creer(get_parent(), b, Color("ff4a2b"), 5, 3.0)
		else:
			Effets.ici(self).impact(r.position, r.normal, Color(1.0, 0.36, 0.14), 0.3, Color(0.4, 0.34, 0.3), true)
		queue_free()
