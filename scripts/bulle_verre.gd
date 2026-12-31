class_name BulleVerre
extends BlocChute
## Une bulle de verre pleine de braise. Un tir, un choc, et elle éclate ; elle emporte alors toutes celles qui sont assez près.
## fixe : pendue dans la forêt, une autre se reforme à sa place. Sinon elle monte (sortie d'une bouche) ou elle file (soufflée par la bête) :
## celle-là, l'Ancre la fige en l'air, et elle porte Soren.

signal partie(b: BulleVerre)

const CHAINE := 5.2                   # d'une bulle à l'autre, l'explosion saute cette distance
@export var fixe := true
@export var grosseur := 1.1
@export var repousse := 14.0
@export var degats := 12.0
var vive := Vector3.ZERO              # sa vitesse, quand elle est libre
var plafond := INF                    # au-dessus, elle se défait toute seule
var age := 0.0
var duree := 0.0                      # sa vie, en secondes ; 0 : tant qu'elle veut
var tendre := false                   # elle éclate au contact de Soren
var poursuit := 0.0                   # de combien elle tourne vers lui, par seconde
var eclatee := false
var part := 1.0                       # sa taille, de 0 à 1, quand elle se reforme
## Combien ont éclaté d'affilée, et quand la dernière est partie : le sceau de la forêt s'en sert.
static var suite := 0
static var ligne := 0                 # parmi elles, celles qui pendaient : le sceau ne compte que celles-là
static var dernier := -10.0
static var _peau: ShaderMaterial
var _meche := -1.0
var _retour := 0.0
var _peau_ici: MeshInstance3D
var _coeur: MeshInstance3D
var _cible: Cible
var _phase := randf() * TAU


## Ce que les tirs touchent tant qu'elle flotte.
class Cible:
	extends Area3D
	var bulle: BulleVerre

	func toucher_tir(tir: String, p: Vector3, dir: Vector3) -> Vector3:
		return bulle.toucher_tir(tir, p, dir)

	func toucher(n: float, p: Vector3) -> void:
		bulle.toucher(n, p)


func _ready() -> void:
	add_to_group("bulles")
	if not fixe:
		add_to_group("ancrables")
	taille = Vector3.ONE * grosseur * 1.7
	rayon = grosseur
	collision_layer = 0
	collision_mask = 0
	sync_to_physics = false
	_base = position
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = grosseur * 0.92
	f.shape.height = grosseur * 1.72
	add_child(f)
	if _peau == null:
		_peau = ShaderMaterial.new()
		_peau.shader = load("res://shaders/bulle.gdshader")
	_peau_ici = MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = grosseur
	s.height = grosseur * 2.0
	s.radial_segments = 16
	s.rings = 8
	_peau_ici.mesh = s
	_peau_ici.material_override = _peau
	_peau_ici.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_peau_ici)
	_coeur = MeshInstance3D.new()
	_coeur.mesh = load(ArbreVerre.DOSSIER % "braise")
	_coeur.material_override = Bloc.peint()
	_coeur.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_coeur.scale = Vector3.ONE * grosseur * 0.40
	add_child(_coeur)
	_halo = MeshInstance3D.new()
	_halo.mesh = TorusMesh.new()
	_halo.mesh.inner_radius = grosseur * 1.28
	_halo.mesh.outer_radius = grosseur * 1.34
	_halo.mesh.rings = 32
	_halo.mesh.ring_segments = 5
	_halo.material_override = Portail._lueur(Lisere.FIGE)
	_halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_halo.visible = false
	add_child(_halo)
	_cible = Cible.new()
	_cible.bulle = self
	_cible.collision_layer = 4
	_cible.collision_mask = 0
	_cible.monitoring = false
	var g := CollisionShape3D.new()
	g.shape = SphereShape3D.new()
	g.shape.radius = grosseur
	_cible.add_child(g)
	add_child(_cible)


func centre() -> Vector3:
	return global_position


func ancrer(t: float) -> void:
	super(t)
	_peau_ici.set_instance_shader_parameter("fige", 1.0)


func lacher() -> void:
	super()
	_peau_ici.set_instance_shader_parameter("fige", 0.0)


func remise() -> void:
	pass


func toucher_tir(_tir: String, _p: Vector3, _dir: Vector3) -> Vector3:
	exploser(0.0)
	return Vector3.ZERO


func toucher(_n: float, _p: Vector3) -> void:
	exploser(0.0)


static func maintenant() -> float:
	return float(Engine.get_physics_frames()) / Engine.physics_ticks_per_second


## Elle va éclater, dans tant de secondes.
func exploser(dans: float) -> void:
	if eclatee or part < 0.5:
		return
	if _meche < 0.0 or dans < _meche:
		_meche = dans


func _process(_dt: float) -> void:
	pass


func _physics_process(dt: float) -> void:
	age += dt
	if eclatee:
		_retour -= dt
		if _retour <= 0.0:
			_renaitre()
		return
	if part < 1.0:
		part = minf(1.0, part + dt / 2.4)
		_peau_ici.scale = Vector3.ONE * part
		_coeur.scale = Vector3.ONE * grosseur * 0.40 * part
	_coeur.rotation.y += dt * 0.9
	if _meche >= 0.0:
		_meche -= dt
		_peau_ici.set_instance_shader_parameter("chaud", 1.0)
		if _meche <= 0.0:
			_eclater()
		return
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if ancre:
		reste -= dt
		if reste <= 0.0:
			lacher()
		elif collision_layer == 0 and (j == null or not Lisere.touche(j, global_position, taille)):
			collision_layer = 1
		return
	if fixe:
		position = _base + Vector3(0, sin(age * 0.9 + _phase) * 0.10, 0)
		return
	if poursuit > 0.0 and j and vive.length() > 0.1:
		var d := (j.global_position + Vector3(0, 0.9, 0) - global_position).normalized()
		vive = vive.normalized().slerp(d, minf(1.0, poursuit * dt)).normalized() * vive.length()
	position += vive * dt + Vector3(sin(age * 1.3 + _phase), 0, cos(age * 1.1 + _phase)) * 0.12 * dt
	if position.y > plafond:
		_se_defaire()
		return
	if duree > 0.0 and age > duree - 0.5:
		exploser(0.5)
	if tendre and j and j.global_position.distance_to(global_position - Vector3(0, 0.9, 0)) < grosseur + 0.75:
		exploser(0.0)
	elif tendre and age > 0.6:
		# un mur, une colonne : elle éclate dessus
		var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(global_position, global_position + vive.normalized() * (grosseur * 0.8), 1))
		if not r.is_empty():
			exploser(0.0)


func _eclater() -> void:
	eclatee = true
	_meche = -1.0
	if ancre:
		super.lacher()
	var p := global_position
	# le temps du jeu, pas celui de la montre : une image lente ne doit pas couper la chaîne
	var t := maintenant()
	if t - dernier > 1.0:
		suite = 0
		ligne = 0
	suite += 1
	if fixe:
		ligne += 1
	dernier = t
	_montrer(false)
	remove_from_group("ancrables")
	var force := 1.0 + minf(suite, 26) * 0.035
	ExplosionFigee.souffler(get_parent(), p, 1.9 * grosseur * force)
	Etincelles.creer(get_parent(), p, Color(0.66, 0.95, 0.82), 16, 11.0, 0.15)
	Etincelles.creer(get_parent(), p, Color("ffb44a"), 10, 8.0, 0.12)
	Sons.jouer_ici("explose", p, 1.0 + 2.0 * (force - 1.0), randf_range(0.95, 1.2) / force)
	Sons.jouer_ici("casse_verre1", p, 0.0, randf_range(0.8, 1.1))
	for b: BulleVerre in get_tree().get_nodes_in_group("bulles"):
		if b != self and not b.eclatee and b.global_position.distance_to(p) < CHAINE:
			b.exploser(0.17)
	for s in get_tree().get_nodes_in_group("souffles"):
		s.recevoir_souffle(p, force, self)
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j:
		var d := j.global_position + Vector3(0, 0.9, 0) - p
		j.secouer(clampf(0.75 - d.length() * 0.03, 0.05, 0.6))
		var l := 2.4 + grosseur
		if d.length() < l and j.invulnerable <= 0.0:
			j.blesser(degats * lerpf(1.0, 0.45, d.length() / l), p, p)
			j.pousser(d.normalized() * 8.0 + Vector3(0, 4.0, 0))
	partie.emit(self)
	if fixe:
		_retour = repousse
	else:
		get_tree().create_timer(0.1).timeout.connect(queue_free)


func _montrer(oui: bool) -> void:
	visible = oui
	_cible.collision_layer = 4 if oui else 0
	if not oui:
		collision_layer = 0


## La branche en souffle une autre, au même endroit.
func _renaitre() -> void:
	eclatee = false
	part = 0.02
	_peau_ici.scale = Vector3.ONE * part
	_peau_ici.set_instance_shader_parameter("chaud", 0.0)
	_montrer(true)


## Montée trop haut : le verre se fend sans bruit, la braise s'éteint.
func _se_defaire() -> void:
	eclatee = true
	_montrer(false)
	remove_from_group("ancrables")
	Etincelles.creer(get_parent(), global_position, Color(0.66, 0.95, 0.82), 7, 2.5, 0.09)
	Sons.jouer_ici("tesson%d" % (1 + randi() % 3), global_position, -12.0, 1.3)
	partie.emit(self)
	get_tree().create_timer(0.1).timeout.connect(queue_free)
