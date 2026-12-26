class_name Grenade
extends ObjetLibre
## Bidon trafiqué, lancé en cloche par un pirate. Il clignote de plus en plus vite.
## Les pinces du canon l'attrapent au sol ou en l'air : on a un instant pour le renvoyer.

const RAYON := 4.6
const DEGATS := 24.0
var _meche := 2.7
var _bip := 0.0
var _lanceur: Pirate = null
var _renvoyee := false
var _lampe: StandardMaterial3D
var _anneau: MeshInstance3D
var _finie := false


func _ready() -> void:
	genre = "bidon"
	taille = 0.42
	super()
	vie = 0.5
	mass = 3.0
	angular_damp = 1.5
	_lampe = StandardMaterial3D.new()
	_lampe.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_lampe.albedo_color = Color("ff3a1c")
	var m := MeshInstance3D.new()
	m.mesh = SphereMesh.new()
	m.mesh.radius = 0.06
	m.mesh.height = 0.12
	m.material_override = _lampe
	m.position.y = 0.14
	add_child(m)
	# au sol, un cercle montre jusqu'où ça souffle
	_anneau = MeshInstance3D.new()
	_anneau.top_level = true
	_anneau.mesh = TorusMesh.new()
	_anneau.mesh.inner_radius = RAYON - 0.10
	_anneau.mesh.outer_radius = RAYON
	_anneau.mesh.rings = 40
	_anneau.mesh.ring_segments = 3
	_anneau.material_override = AnimeOs.voile(Color(1.0, 0.25, 0.1, 0.55))
	_anneau.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_anneau.visible = false
	add_child(_anneau)
	add_to_group("grenades")


## Une cloche qui tombe sur p.
func envoyer(p: Vector3, par: Pirate) -> void:
	_lanceur = par
	reset_physics_interpolation()
	var d := p - global_position
	var t := clampf(Vector2(d.x, d.z).length() / 13.0, 0.75, 1.5)
	var g := float(ProjectSettings.get_setting("physics/3d/default_gravity")) * gravity_scale
	linear_velocity = Vector3(d.x / t, d.y / t + 0.5 * g * t, d.z / t) * Vector3(0.93, 1, 0.93)
	angular_velocity = Vector3(6, 3, 5)
	_meche = t + 1.7


func saisir() -> void:
	super()
	# le temps de comprendre et de viser
	_meche = maxf(_meche, 1.5)
	_renvoyee = true


func lacher(v: Vector3, lance := false) -> void:
	super(v, lance)
	if lance:
		_meche = maxf(_meche, 0.9)
		if vers is Pirate or vers == null:
			(func():
				var e := get_tree().get_first_node_in_group("pirates") as Pirate
				if e and e.escouade:
					e.escouade.alerte_grenade(vers.centre() if vers else global_position + v * 0.4, true)).call_deferred()


func _heurte(b: Node) -> void:
	if _renvoyee and _lance > 0.0 and b.is_in_group("cibles"):
		casser()
		return
	super(b)


func _physics_process(dt: float) -> void:
	super(dt)
	_meche -= dt
	_bip -= dt
	if _bip <= 0.0:
		_bip = clampf(_meche * 0.2, 0.06, 0.4)
		Sons.jouer_ici("bip", global_position, 0.0, 1.5)
		_lampe.albedo_color = Color("ffd070") if _lampe.albedo_color.g < 0.4 else Color("ff3a1c")
	_anneau.visible = not tenu and linear_velocity.length() < 7.0
	if _anneau.visible:
		_anneau.global_transform = Transform3D(Basis(), global_position - Vector3(0, 0.05, 0))
	if _meche <= 0.0:
		casser()


func casser() -> void:
	if _finie:
		return
	_finie = true
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	var p := global_position
	if tenu:
		p = j.camera.global_position - j.camera.global_basis.z * 0.8
		j.tenu = null
	var e := Effets.ici(self)
	e.impact(p, Vector3.UP, Color(1.0, 0.55, 0.2), 2.2, MATIERES.bidon, true)
	e.debris(p, Vector3.UP, MATIERES.bidon, 18, 8.0, 0.07)
	e.fumee(p, Vector3.UP, 7, 1.1, 2.2, 1.3)
	e.eclairer(p, Color(1.0, 0.6, 0.25), 5.0, 14.0)
	e.souffler(p, RAYON + 1.0, 8.0)
	Sons.jouer_ici("explose", p, 6.0, 1.1)
	var d := (j.global_position + Vector3(0, 0.9, 0)).distance_to(p)
	if d < 18.0:
		j.secouer(clampf(0.7 - d * 0.035, 0.05, 0.6))
	if d < RAYON and _libre(p, j.global_position + Vector3(0, 1.0, 0)):
		j.blesser(DEGATS * (1.0 - 0.6 * d / RAYON), p)
	for c in get_tree().get_nodes_in_group("cibles"):
		var a: float = c.centre().distance_to(p)
		if a < RAYON and c.has_method("toucher") and _libre(p, c.centre()):
			c.toucher(lerpf(6.0, 1.5, a / RAYON), p)
	for c in get_tree().get_nodes_in_group("corps"):
		if c.global_position.distance_to(p) < RAYON + 1.5:
			c.pousser(p, (c.global_position - p).normalized() * 7.0 + Vector3(0, 5, 0))
	queue_free()


func _libre(a: Vector3, b: Vector3) -> bool:
	var q := PhysicsRayQueryParameters3D.create(a + Vector3(0, 0.25, 0), b, 1)
	return get_world_3d().direct_space_state.intersect_ray(q).is_empty()
