class_name ObjetLibre
extends RigidBody3D
## Caisse, bidon ou pierre : les tirs le bousculent, les pinces du canon l'attrapent, et Tir le lance.

## Vissé quelque part, il vient de lâcher : arraché par les pinces, ou sauté sous les tirs.
signal arrache

@export_enum("caisse", "bidon", "roche", "boitier") var genre := "caisse"
@export var taille := 1.0
const VIES := {"caisse": 3.0, "bidon": 5.0, "roche": 9999.0, "boitier": 5.0}
const MATIERES := {"caisse": Color(0.55, 0.36, 0.22), "bidon": Color(0.62, 0.26, 0.12), "roche": Color(0.34, 0.36, 0.44), "boitier": Color(0.56, 0.24, 0.16)}
## Couche à part : les ennemis et Soren ne butent pas dessus, ils les bousculent.
const COUCHE := 8
const MASQUE := 1 | 2 | 4 | 8
## Encore vissé à son mur.
var fixe := false
var rayon := 0.4
var _main := 0.0
var _avant := Vector3.ZERO
var _decal := Vector3.ZERO
var vers: Node3D = null          # l'ennemi visé : l'objet s'infléchit un peu vers lui
var vie := 3.0
var tenu := false
var _lance := 0.0
var _choc := 0.0
var _depart := Vector3.ZERO
var _dessin: Node3D
var _grand := Vector3.ONE


func _ready() -> void:
	_depart = global_position
	collision_layer = COUCHE
	collision_mask = MASQUE
	add_to_group("agrippables")
	set_process(false)
	contact_monitor = true
	max_contacts_reported = 3
	continuous_cd = true
	physics_material_override = PhysicsMaterial.new()
	physics_material_override.bounce = 0.22
	physics_material_override.friction = 0.8
	vie = VIES[genre]
	var f := CollisionShape3D.new()
	var d: Node3D
	match genre:
		"caisse":
			d = load("res://modeles/d_caisse.glb").instantiate()
			d.scale = Vector3.ONE * 0.31 * taille
			f.shape = BoxShape3D.new()
			f.shape.size = Vector3(0.42, 0.32, 0.35) * taille
			rayon = 0.22 * taille
			mass = 6.0 * taille
		"bidon":
			d = load("res://modeles/bidon.glb").instantiate()
			d.scale = Vector3.ONE * 0.68 * taille
			f.shape = CylinderShape3D.new()
			f.shape.radius = 0.182 * taille
			f.shape.height = 0.55 * taille
			rayon = 0.24 * taille
			mass = 8.0 * taille
		"boitier":
			d = Node3D.new()
			var q := MeshInstance3D.new()
			q.mesh = load("res://scenes/region/portes/pirate_boitier.res")
			q.material_override = Bloc.peint()
			q.rotation.y = -PI / 2.0          # l'emblème devant : c'est ce côté-là que Soren verra dans ses pinces
			d.add_child(q)
			f.shape = BoxShape3D.new()
			f.shape.size = Vector3(0.80, 1.04, 0.30)
			rayon = 0.45
			mass = 9.0
		_:
			d = MeshInstance3D.new()
			var c := _caillou(hash(name))
			d.mesh = c[0]
			d.scale = Vector3.ONE * taille
			var m := StandardMaterial3D.new()
			m.albedo_color = MATIERES.roche
			m.roughness = 0.9
			d.material_override = m
			f.shape = _galet(c[1], taille)
			rayon = 0.30 * taille
			mass = 9.0 * taille
			angular_damp = 2.5
	_grand = d.scale
	_dessin = d
	add_child(d)
	add_child(f)
	body_entered.connect(_heurte)
	if fixe:
		freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
		freeze = true


## Une demi-douzaine de pierres suffit : les tailler une par une coûtait une seconde à chaque chargement.
const CAILLOUX := 7
static var _cailloux := {}


static func _caillou(graine: int) -> Array:
	var i := posmod(graine, CAILLOUX)
	if not _cailloux.has(i):
		var m := _pierre(i * 7919 + 13, 0.30)
		_cailloux[i] = [m, (m.create_convex_shape(true, true) as ConvexPolygonShape3D).points]
	return _cailloux[i]


static func _galet(p: PackedVector3Array, t: float) -> ConvexPolygonShape3D:
	var f := ConvexPolygonShape3D.new()
	f.points = Transform3D(Basis.from_scale(Vector3.ONE * t), Vector3.ZERO) * p
	return f


## Pierre à facettes : une sphère grossière, cabossée.
static func _pierre(graine: int, r0: float) -> ArrayMesh:
	var r := RandomNumberGenerator.new()
	r.seed = graine
	var s := SphereMesh.new()
	s.radius = r0
	s.height = r0 * 1.8
	s.radial_segments = 8
	s.rings = 4
	var t := SurfaceTool.new()
	t.create_from(s, 0)
	var o := MeshDataTool.new()
	o.create_from_surface(t.commit(), 0)
	var deja := {}
	for i in o.get_vertex_count():
		var v := o.get_vertex(i)
		var k := v.snapped(Vector3.ONE * 0.01)
		if not deja.has(k):
			deja[k] = r.randf_range(0.78, 1.18)
		o.set_vertex(i, v * deja[k])
	var a := ArrayMesh.new()
	o.commit_to_surface(a)
	t = SurfaceTool.new()
	t.create_from(a, 0)
	t.deindex()
	t.set_smooth_group(-1)
	t.generate_normals()
	return t.commit()


func centre() -> Vector3:
	return global_position


func saisir() -> void:
	_devisser()
	tenu = true
	freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
	freeze = true
	collision_layer = 0
	collision_mask = 0
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF


func _devisser() -> void:
	if fixe:
		fixe = false
		freeze = false
		arrache.emit()


## Le bras de Soren est dessiné en réduction, tout près de l'œil : l'objet tenu l'est aussi.
func reduire(k: float) -> void:
	_dessin.scale = _grand * k


func lacher(v: Vector3, lance := false) -> void:
	tenu = false
	freeze = false
	vers = null
	reduire(1.0)
	collision_layer = COUCHE
	# pas de heurt avec Soren au moment où il quitte sa main
	collision_mask = MASQUE & ~2
	_main = 0.4
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_INHERIT
	reset_physics_interpolation()
	_avant = global_position
	linear_velocity = v
	angular_velocity = Vector3(randf_range(-5, 5), randf_range(-5, 5), randf_range(-5, 5))
	_lance = 2.5 if lance else 0.0


var _rebonds := 0


## Le dessin part de la main et rejoint le corps en vol.
func decaler(d: Vector3) -> void:
	_decal = d
	set_process(true)


func _process(dt: float) -> void:
	_decal *= exp(-11.0 * dt)
	if _decal.length() < 0.01:
		_decal = Vector3.ZERO
		set_process(false)
	_dessin.position = global_basis.inverse() * _decal


func toucher(n: float, _p: Vector3) -> void:
	vie -= n
	if vie <= 0.0:
		casser()
	elif fixe:
		Sons.jouer_ici("boite", global_position, -8.0, 0.7)


func _heurte(b: Node) -> void:
	vers = null
	var v := linear_velocity.length()
	if _lance > 0.0:
		_rebonds = 0
	if _choc <= 0.0 and v > 2.0:
		_choc = 0.12
		# calé dans un creux, il tressauterait sans fin : au bout de quelques rebonds, il s'endort
		_rebonds += 1
		if _rebonds > 9:
			linear_velocity = Vector3.ZERO
			angular_velocity = Vector3.ZERO
			set_deferred("sleeping", true)
			return
		Ouie.faire(self, global_position, clampf(v / 16.0, 0.2, 0.9))
		Sons.jouer_ici("bidon" if genre == "bidon" else "impact" if genre == "roche" else "boite", global_position, clampf(-20.0 + v, -18.0, -2.0), 0.9)
	if _lance <= 0.0:
		return
	if b.has_method("toucher") and not b is ObjetLibre:
		_lance = 0.0
		b.toucher(5.0 if genre == "roche" else 4.0, global_position)
		Effets.ici(self).impact(global_position, Vector3.UP, Color(1, 0.8, 0.5), 0.9, MATIERES[genre], false)
		if genre != "roche":
			casser()
	elif v > 9.0 and genre == "caisse":
		casser()


## Lancé, il touche aussi ce qu'il frôle.
func _froler() -> void:
	# les grosses bêtes ont des zones à viser : plaques, point faible
	if _avant.distance_to(global_position) < 3.0:
		var q := PhysicsRayQueryParameters3D.create(_avant, global_position + linear_velocity.normalized() * rayon, 4)
		q.collide_with_areas = true
		q.collide_with_bodies = false
		var r := get_world_3d().direct_space_state.intersect_ray(q)
		if not r.is_empty() and r.collider.has_method("toucher_tir"):
			_lance = 0.0
			var n: Vector3 = r.collider.toucher_tir("charge", r.position, linear_velocity.normalized())
			Effets.ici(self).impact(r.position, r.normal, Color(1, 0.8, 0.5), 1.0, MATIERES[genre], false)
			if genre != "roche":
				casser()
			else:
				linear_velocity = linear_velocity.bounce(n if n != Vector3.ZERO else r.normal) * 0.4
			return
	for c in get_tree().get_nodes_in_group("cibles"):
		if c.has_method("toucher") and c.is_visible_in_tree() and c.centre().distance_to(global_position) < rayon + 0.55:
			_heurte(c)
			return


func casser() -> void:
	if is_queued_for_deletion():
		return
	_devisser()
	var e := Effets.ici(self)
	e.debris(global_position, Vector3.UP, MATIERES[genre], 16, 5.0, 0.12 * taille)
	e.fumee(global_position, Vector3.UP, 5, 0.7, 1.4)
	Sons.jouer_ici("explose" if genre == "bidon" else "boite", global_position, -4.0, 0.8)
	Goutte.creer(get_parent(), global_position + Vector3(0, 0.3, 0), 2)
	queue_free()


func _physics_process(dt: float) -> void:
	_lance -= dt
	_choc -= dt
	if _main > 0.0 and not tenu:
		_main -= dt
		if _main <= 0.0:
			collision_mask = MASQUE
	if vers and is_instance_valid(vers) and _lance > 1.7:
		var d: Vector3 = vers.centre() - global_position
		var t := maxf(0.05, d.length() / 25.0)
		linear_velocity = linear_velocity.lerp(d / t + Vector3(0, 4.9 * t, 0), 1.0 - exp(-7.0 * dt))
	if _lance > 0.0 and not tenu:
		_froler()
	_avant = global_position
	if global_position.y < _depart.y - 60.0 and not tenu:
		global_position = _depart + Vector3(0, 1, 0)
		linear_velocity = Vector3.ZERO
		reset_physics_interpolation()
