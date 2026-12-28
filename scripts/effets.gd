class_name Effets
extends Node3D
## Tout ce qu'un tir laisse dans le monde : débris qui rebondissent, étincelles, ondes, marques brûlantes, lueur.
## Un seul nœud par scène, avec des réserves toutes prêtes : rien n'est créé pendant le combat.

const DEBRIS := 84
const IMPACTS := 12
const GERBES := 12
const FUMEES := 5
const PESANTEUR := 19.0
## Dernière lueur vive : les parois des grottes s'en servent pour s'éclairer.
static var lueur := Vector4(0, -999, 0, 0)
static var lueur_teinte := Vector3.ONE
var _d: Array = []
var _k := 0
var _mm: MultiMesh
var _impacts: Array = []
var _i := 0
var _gerbes: Array = []
var _g := 0
var _fumees: Array = []
var _f := 0
var _lampe: OmniLight3D
var _douilles: Array = []
var _force := 0.0
var _chauffe := 5
var _vivants := 0
var _pair := false


class Bout:
	var p := Vector3.ZERO
	var v := Vector3.ZERO
	var axe := Vector3.UP
	var w := 0.0
	var a := 0.0
	var e := 0.1
	var vie := 0.0
	var pose := false
	var c := Color.WHITE


class Choc:
	var noeud: Node3D
	var flash: MeshInstance3D
	var halo: MeshInstance3D                    # la lueur qui se répand dans l'air, bien plus large que l'étoile
	var onde: MeshInstance3D
	var marque: MeshInstance3D
	var t := 99.0
	var gros := 1.0


static func ici(n: Node) -> Effets:
	var e := n.get_tree().get_first_node_in_group("effets") as Effets
	if e == null or e.is_queued_for_deletion():
		e = Effets.new()
		e.add_to_group("effets")
		var s := n.get_tree().current_scene
		(s if s else n.get_tree().root.get_child(n.get_tree().root.get_child_count() - 1)).add_child(e)
	return e


static func carre(genre: int, face: bool, teinte := Vector3(1, 0.76, 0.3)) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = QuadMesh.new()
	m.mesh.size = Vector2.ONE
	var s := ShaderMaterial.new()
	s.shader = load("res://shaders/eclat.gdshader")
	s.set_shader_parameter("genre", genre)
	s.set_shader_parameter("face", face)
	s.set_shader_parameter("teinte", teinte)
	m.material_override = s
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m


func _ready() -> void:
	top_level = true
	global_transform = Transform3D.IDENTITY
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	# --- débris : un éclat de pierre à facettes, tiré à 84 exemplaires
	_mm = MultiMesh.new()
	_mm.transform_format = MultiMesh.TRANSFORM_3D
	_mm.use_colors = true
	var b := PrismMesh.new()
	b.size = Vector3(1.0, 0.8, 0.7)
	b.left_to_right = 0.3
	_mm.mesh = b
	_mm.instance_count = DEBRIS
	for i in DEBRIS:
		_d.append(Bout.new())
		_mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3(0, -900, 0)))
		_mm.set_instance_color(i, Color.WHITE)
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = _mm
	mi.custom_aabb = AABB(Vector3.ONE * -2000, Vector3.ONE * 4000)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.roughness = 0.75
	m.emission_enabled = true
	m.emission = Color(0.10, 0.10, 0.10)
	mi.material_override = m
	add_child(mi)
	for i in IMPACTS:
		var c := Choc.new()
		c.noeud = Node3D.new()
		c.flash = carre(0, true)
		c.halo = carre(2, true)
		for q in [c.flash, c.halo]:
			q.material_override.set_shader_parameter("avance", 0.55)
		c.onde = carre(1, false)
		c.marque = carre(3, false)
		for q in [c.flash, c.halo, c.onde, c.marque]:
			c.noeud.add_child(q)
		c.noeud.visible = false
		add_child(c.noeud)
		_impacts.append(c)
	for i in GERBES:
		_gerbes.append(_gerbe_neuve())
	for i in FUMEES:
		_fumees.append(_fumee_neuve())
	_lampe = OmniLight3D.new()
	_lampe.omni_range = 9.0
	_lampe.omni_attenuation = 1.3
	_lampe.light_energy = 0.0
	_lampe.visible = false
	add_child(_lampe)


func _gerbe_neuve() -> CPUParticles3D:
	var e := CPUParticles3D.new()
	var q := BoxMesh.new()
	q.size = Vector3(0.075, 1.0, 0.075)
	e.mesh = q
	e.particle_flag_align_y = true
	e.one_shot = true
	e.emitting = false
	e.explosiveness = 1.0
	e.local_coords = false
	e.damping_min = 1.0
	e.damping_max = 4.0
	var c := Curve.new()
	c.add_point(Vector2(0, 1))
	c.add_point(Vector2(0.5, 0.65))
	c.add_point(Vector2(1, 0))
	e.scale_amount_curve = c
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.disable_fog = true
	m.vertex_color_use_as_albedo = true
	m.vertex_color_is_srgb = true
	e.material_override = m
	var g := Gradient.new()
	g.set_color(0, Color(1.0, 0.96, 0.85))
	g.set_color(1, Color(0.55, 0.10, 0.05))
	g.add_point(0.4, Color(0.92, 0.66, 0.42))
	e.color_ramp = g
	add_child(e)
	return e


func _fumee_neuve() -> CPUParticles3D:
	var e := CPUParticles3D.new()
	e.mesh = QuadMesh.new()
	e.one_shot = true
	e.emitting = false
	e.explosiveness = 0.8
	e.local_coords = false
	e.lifetime = 1.0
	e.gravity = Vector3(0, 1.1, 0)
	e.damping_min = 1.5
	e.damping_max = 2.5
	e.angle_max = 360.0
	e.angular_velocity_min = -50.0
	e.angular_velocity_max = 50.0
	var c := Curve.new()
	c.add_point(Vector2(0, 0.35))
	c.add_point(Vector2(1, 1.0))
	e.scale_amount_curve = c
	var g := Gradient.new()
	g.set_color(0, Color(0.85, 0.85, 0.88, 0.34))
	g.set_color(1, Color(0.6, 0.62, 0.66, 0.0))
	e.color_ramp = g
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.billboard_keep_scale = true
	m.vertex_color_use_as_albedo = true
	m.albedo_texture = _flou()
	e.material_override = m
	add_child(e)
	return e


static var _tache: ImageTexture


static func _flou() -> ImageTexture:
	if _tache == null:
		var i := Image.create_empty(64, 64, false, Image.FORMAT_RGBA8)
		var b := FastNoiseLite.new()
		b.frequency = 0.07
		for x in 64:
			for y in 64:
				var r := Vector2(x - 31.5, y - 31.5).length() / 31.5
				i.set_pixel(x, y, Color(1, 1, 1, clampf((1.0 - r) * 1.5 + b.get_noise_2d(x, y) * 0.6 * (1.0 - r), 0.0, 1.0) * clampf(3.0 * (1.0 - r), 0.0, 1.0)))
		_tache = ImageTexture.create_from_image(i)
	return _tache


## Étincelles étirées dans leur course. dir : axe de la gerbe, angle : ouverture en degrés.
func gerbe(p: Vector3, dir: Vector3, teinte: Color, nombre := 10, vitesse := 9.0, angle := 35.0, taille := 0.10, duree := 0.45) -> void:
	var e: CPUParticles3D = _gerbes[_g]
	_g = (_g + 1) % GERBES
	e.emitting = false
	e.amount = nombre
	e.lifetime = duree
	e.direction = dir
	e.spread = angle
	e.initial_velocity_min = vitesse * 0.35
	e.initial_velocity_max = vitesse
	e.gravity = Vector3(0, -PESANTEUR, 0)
	e.scale_amount_min = taille * 0.6
	e.scale_amount_max = taille * 1.8
	e.color = teinte
	e.global_position = p
	e.restart()


func fumee(p: Vector3, dir: Vector3, nombre := 5, taille := 0.35, vitesse := 1.6, duree := 1.0, teinte := Color.WHITE) -> void:
	var e: CPUParticles3D = _fumees[_f]
	_f = (_f + 1) % FUMEES
	e.emitting = false
	e.color = Color(teinte, 1.0)
	e.amount = nombre
	e.lifetime = duree
	e.direction = dir
	e.spread = 28.0
	e.initial_velocity_min = vitesse * 0.4
	e.initial_velocity_max = vitesse
	e.scale_amount_min = taille * 0.6
	e.scale_amount_max = taille * 1.3
	e.global_position = p
	e.restart()


## Cellule d'énergie vidée : un petit objet physique, brûlant, qui tinte en touchant le sol.
func douille(p: Vector3, v: Vector3, teinte: Color) -> void:
	var o: RigidBody3D
	if _douilles.size() < 3:
		o = RigidBody3D.new()
		o.collision_layer = 0
		o.collision_mask = 1
		o.mass = 0.2
		o.contact_monitor = true
		o.max_contacts_reported = 1
		o.continuous_cd = true
		o.physics_material_override = PhysicsMaterial.new()
		o.physics_material_override.bounce = 0.45
		var f := CollisionShape3D.new()
		f.shape = CapsuleShape3D.new()
		f.shape.radius = 0.022
		f.shape.height = 0.10
		o.add_child(f)
		var piv := Node3D.new()
		o.add_child(piv)
		for q in [[0.018, 0.075, 0.0], [0.022, 0.014, 0.038], [0.022, 0.014, -0.038]]:
			var m := MeshInstance3D.new()
			m.mesh = CylinderMesh.new()
			m.mesh.top_radius = q[0]
			m.mesh.bottom_radius = q[0]
			m.mesh.height = q[1]
			m.mesh.radial_segments = 12
			m.mesh.rings = 0
			m.position.y = q[2]
			var s := StandardMaterial3D.new()
			s.emission_enabled = q[2] == 0.0
			s.albedo_color = Color(0.15, 0.10, 0.07) if q[2] == 0.0 else Color(0.72, 0.36, 0.14)
			s.metallic = 0.0 if q[2] == 0.0 else 0.8
			s.roughness = 0.35
			m.material_override = s
			piv.add_child(m)
		o.body_entered.connect(func(_b):
			if o.linear_velocity.length() > 0.9:
				Sons.jouer_ici("toc", o.global_position, -10.0, 2.6))
		add_child(o)
		_douilles.append(o)
	else:
		o = _douilles.pop_front()
		_douilles.append(o)
	o.global_position = p
	o.linear_velocity = v
	o.angular_velocity = Vector3(randf_range(-14, 14), randf_range(-14, 14), randf_range(-14, 14))
	o.reset_physics_interpolation()
	o.sleeping = false
	var c: StandardMaterial3D = o.get_child(1).get_child(0).material_override
	# près de l'œil elle est à l'échelle du bras ; par terre, à sa vraie taille
	o.get_child(1).scale = Vector3.ONE * 0.42
	create_tween().tween_property(o.get_child(1), "scale", Vector3.ONE * 1.1, 0.5)
	c.emission = teinte
	c.emission_energy_multiplier = 2.2
	create_tween().tween_property(c, "emission_energy_multiplier", 0.0, 2.5)


## Une lampe brève. Une plus forte garde la main.
func eclairer(p: Vector3, teinte: Color, force: float, portee := 9.0) -> void:
	if force < _force * 0.8:
		return
	_force = force
	_lampe.global_position = p
	_lampe.light_color = teinte
	_lampe.omni_range = portee
	lueur_teinte = Vector3(teinte.r, teinte.g, teinte.b)


## Éclats arrachés à la surface touchée : ils volent, rebondissent, roulent et s'immobilisent.
func debris(p: Vector3, n: Vector3, couleur: Color, nombre: int, vitesse := 5.0, taille := 0.07) -> void:
	_vivants += nombre
	for q in nombre:
		var b: Bout = _d[_k]
		_k = (_k + 1) % DEBRIS
		var cote := Vector3(randfn(0, 1), randfn(0, 1), randfn(0, 1)).normalized()
		b.p = p + n * 0.06
		b.v = (n * randf_range(0.5, 1.1) + cote * randf_range(0.2, 0.75) + Vector3(0, 0.35, 0)) * vitesse
		b.axe = Vector3(randfn(0, 1), randfn(0, 1), randfn(0, 1)).normalized()
		b.w = randf_range(-22.0, 22.0)
		b.e = taille * randf_range(0.5, 1.6)
		b.vie = randf_range(1.8, 3.2)
		b.pose = false
		b.c = couleur.lightened(randf() * 0.2).darkened(randf() * 0.35)


## L'impact d'un tir. n : normale de la surface, matiere : couleur des débris (alpha 0 : aucun).
func impact(p: Vector3, n: Vector3, teinte: Color, gros := 1.0, matiere := Color(0, 0, 0, 0), marque := true) -> void:
	var c: Choc = _impacts[_i]
	_i = (_i + 1) % IMPACTS
	c.t = 0.0
	c.gros = gros
	c.noeud.visible = true
	c.noeud.global_position = p + n * 0.03
	var x := n.cross(Vector3.UP if absf(n.y) < 0.95 else Vector3.RIGHT).normalized()
	c.noeud.global_basis = Basis(x, n.cross(x), n).orthonormalized()
	c.marque.visible = marque
	var t := Vector3(teinte.r, teinte.g, teinte.b)
	for q in [c.flash, c.halo, c.onde, c.marque]:
		q.material_override.set_shader_parameter("teinte", t)
		q.material_override.set_shader_parameter("graine", randf())
	c.onde.position.z = 0.05
	c.marque.scale = Vector3.ONE * (0.42 + 0.5 * gros)
	gerbe(p + n * 0.05, n, teinte.lightened(0.15), int(8 + 14 * gros), 6.0 + 5.0 * gros, 52.0, 0.055 + 0.035 * gros, 0.35 + 0.15 * gros)
	if matiere.a > 0.0:
		debris(p, n, matiere, int(3 + 7 * gros), 3.4 + 2.0 * gros, 0.045 + 0.030 * gros)
		if gros > 0.7:
			fumee(p + n * 0.2, n, 5, 0.7 * gros, 1.8)
	eclairer(p + n * 0.8, teinte, 2.4 + 2.8 * gros, 9.0 + 5.0 * gros)
	if gros > 0.9:
		souffler(p, 4.2, 7.5)


## Souffle d'explosion : il pousse les objets libres autour.
func souffler(p: Vector3, rayon: float, force: float) -> void:
	get_tree().call_group("cassables", "souffler", p, rayon * 0.6)
	for o in get_tree().get_nodes_in_group("agrippables"):
		var d: Vector3 = o.global_position - p
		if d.length() < rayon and not o.freeze:
			o.apply_impulse((d.normalized() + Vector3(0, 0.6, 0)) * force * o.mass * (1.0 - d.length() / rayon), Vector3(randf_range(-0.2, 0.2), 0.1, randf_range(-0.2, 0.2)))


func _physics_process(dt: float) -> void:
	# un pas sur deux suffit : soixante fois par seconde
	_pair = not _pair
	if _vivants == 0 or _pair:
		return
	dt *= 2.0
	var espace := get_world_3d().direct_space_state
	_vivants = 0
	for i in DEBRIS:
		var b: Bout = _d[i]
		if b.vie <= 0.0:
			continue
		b.vie -= dt
		_vivants += 1
		if not b.pose:
			b.v.y -= PESANTEUR * dt
			var s := b.p + b.v * dt
			var r := espace.intersect_ray(PhysicsRayQueryParameters3D.create(b.p, s + b.v.normalized() * b.e * 0.4, 1))
			if r.is_empty():
				b.p = s
			else:
				b.p = r.position + r.normal * b.e * 0.35
				b.v = b.v.bounce(r.normal) * randf_range(0.30, 0.48)
				b.w *= 0.6
				if b.v.length() < 0.9 and r.normal.y > 0.6:
					b.pose = true
			b.a += b.w * dt
		var e := b.e * clampf(b.vie * 2.5, 0.0, 1.0)
		_mm.set_instance_transform(i, Transform3D(Basis(b.axe, b.a).scaled(Vector3.ONE * maxf(e, 0.0001)), b.p) if b.vie > 0.0 else Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3(0, -900, 0)))
		_mm.set_instance_color(i, b.c)


func _process(dt: float) -> void:
	if _chauffe > 0:
		_prechauffer()
	for c: Choc in _impacts:
		if c.t > 2.4:
			continue
		c.t += dt
		var a := clampf(c.t / (0.10 + 0.06 * c.gros), 0.0, 1.0)
		var o := clampf(c.t / (0.22 + 0.14 * c.gros), 0.0, 1.0)
		c.flash.visible = a < 1.0
		c.onde.visible = o < 1.0
		var l := clampf(c.t / (0.30 + 0.15 * c.gros), 0.0, 1.0)
		c.halo.visible = l < 1.0
		c.halo.scale = Vector3.ONE * (2.2 + 3.6 * c.gros) * (0.75 + 0.35 * l)
		c.halo.material_override.set_shader_parameter("age", l)
		c.halo.material_override.set_shader_parameter("force", 0.42)
		c.flash.scale = Vector3.ONE * (0.6 + 1.7 * c.gros) * (0.7 + 0.5 * a)
		c.onde.scale = Vector3.ONE * (0.3 + 2.5 * c.gros)
		c.flash.material_override.set_shader_parameter("age", a)
		c.onde.material_override.set_shader_parameter("age", o)
		c.marque.material_override.set_shader_parameter("age", clampf(c.t / 2.3, 0.0, 1.0))
		if c.t > 2.4:
			c.noeud.visible = false
	_force = maxf(0.0, _force - (_force * 6.5 + 1.6) * dt)
	_lampe.visible = _force > 0.02
	_lampe.light_energy = _force
	var p := _lampe.global_position
	lueur = Vector4(p.x, p.y, p.z, _force)


## Les premières images dessinent chaque effet, invisible : le premier tir ne fait pas sauter l'affichage.
func _prechauffer() -> void:
	_chauffe -= 1
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var p := cam.global_position - cam.global_basis.z * 2.0
	var c: Choc = _impacts[_chauffe % IMPACTS]
	c.noeud.visible = _chauffe > 0
	c.noeud.global_position = p
	for q in [c.flash, c.onde, c.marque]:
		q.scale = Vector3.ONE * 0.01
		q.visible = true
		q.material_override.set_shader_parameter("age", 0.99)
	if _chauffe == 4:
		gerbe(p, Vector3.UP, Color.BLACK, 1, 0.1, 5, 0.001, 0.1)
		fumee(p, Vector3.UP, 1, 0.001, 0.1, 0.1)
	if _chauffe == 0:
		for i: Choc in _impacts:
			i.noeud.visible = i.t < 2.4
