class_name Etincelles
extends CPUParticles3D
## Gerbe de particules à usage unique.

static var _forme: BoxMesh


static func creer(parent: Node, pos: Vector3, couleur: Color, nombre := 8, vitesse := 6.0, taille := 0.08) -> void:
	if _forme == null:
		_forme = BoxMesh.new()
		_forme.size = Vector3.ONE
	var e := Etincelles.new()
	e.mesh = _forme
	e.amount = nombre
	e.one_shot = true
	e.explosiveness = 1.0
	e.lifetime = 0.6
	e.direction = Vector3.UP
	e.spread = 180.0
	e.initial_velocity_min = vitesse * 0.3
	e.initial_velocity_max = vitesse
	e.gravity = Vector3(0, -14, 0)
	e.angular_velocity_max = 500.0
	e.scale_amount_min = taille * 0.5
	e.scale_amount_max = taille * 1.5
	var c := Curve.new()
	c.add_point(Vector2(0, 1))
	c.add_point(Vector2(1, 0))
	e.scale_amount_curve = c
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = couleur
	e.material_override = m
	parent.add_child(e)
	e.global_position = pos
	e.emitting = true
	e.finished.connect(e.queue_free)
