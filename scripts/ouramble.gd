class_name Ouramble
extends AnimatableBody3D
## Grand brouteur des grottes. Il suit toujours le même sentier, sans se soucier de Soren : son dos est un pont.

const MODELE := preload("res://modeles/ouramble.glb")
const E := 3.0                                # taille en jeu / taille du modèle
const DOS := 4.12                             # hauteur du dos
const LENT := 0.55                            # une bête de six tonnes prend son temps
var rayon_cible := 2.6             # pour le ciblage au doigt
var harde: Harde
var s := 0.0                                  # distance parcourue sur le sentier
var allure := 1.0
var _vit := 0.0
var _yaw := 0.0
var _omega := 0.0
var _pause := 0.0
var _prochaine := 9.0
var _y := 0.0
var _tang := 0.0
var _t := randf() * 9.0
var _leve := 0.0                              # tête dressée : il a entendu quelque chose
var _modele: Node3D
var _anime: AnimeOs
var _pattes: Pattes
var _voix: AudioStreamPlayer3D


func _ready() -> void:
	sync_to_physics = false
	add_to_group("scannables")
	add_to_group("lisse")
	for f in [[Vector3(2.5, 0.9, 4.9), Vector3(0, DOS - 0.45, 0)], [Vector3(2.4, 1.3, 4.4), Vector3(0, 2.75, -0.1)], [Vector3(1.5, 1.2, 1.7), Vector3(0, 2.9, 3.0)]]:
		var c := CollisionShape3D.new()
		c.shape = BoxShape3D.new()
		c.shape.size = f[0]
		c.position = f[1]
		add_child(c)
	_modele = MODELE.instantiate()
	add_child(_modele)
	_anime = AnimeOs.new(_modele)
	_anime.teinter("ouramble", Color.WHITE, 0.9, Color(0.40, 0.72, 0.80), 0.34)
	_pattes = Pattes.new(_anime, ["bassin", "ventre", "buste"], _rayon)
	for c in [["G", 1.0, 0.0], ["D", -1.0, 0.5]]:
		_pattes.ajouter("hautR" + c[0], "basR" + c[0], "piedR" + c[0], "bassin", Vector3(0.365 * c[1], 0, -0.70), true, [c[2], c[2], 0.0])
		_pattes.ajouter("hautM" + c[0], "basM" + c[0], "piedM" + c[0], "ventre", Vector3(0.39 * c[1], 0, -0.05), false, [fposmod(c[2] + 0.33, 1.0), c[2], 0.3])
		_pattes.ajouter("hautA" + c[0], "basA" + c[0], "piedA" + c[0], "buste", Vector3(0.365 * c[1], 0, 0.58), false, [fposmod(c[2] + 0.66, 1.0), c[2], 0.6])
	_pattes.pose.connect(func(_p): Sons.pas_lourd(global_position))
	_voix = _hp(16.0)


func _hp(portee: float) -> AudioStreamPlayer3D:
	var a := AudioStreamPlayer3D.new()
	a.bus = &"Effets"
	a.unit_size = portee
	a.max_distance = 90.0
	a.position.y = 2.0
	add_child(a)
	return a


## Les pattes raisonnent à la taille du modèle : le monde est réduit d'autant.
func _rayon(a: Vector3, b: Vector3) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(a * E, b * E, 1)
	q.exclude = harde.corps
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	if not r.is_empty():
		r.position /= E
	return r


func placer(dist: float) -> void:
	s = dist
	var p := harde.point(s)
	var d := harde.sens(s)
	_yaw = atan2(d.x, d.z)
	_y = harde.sol(p, p.y)
	global_position = Vector3(p.x, _y, p.z)
	rotation.y = _yaw
	_pattes.replacer(Transform3D(Basis(Vector3.UP, _yaw), global_position / E))
	reset_physics_interpolation()


func centre() -> Vector3:
	return global_transform * Vector3(0, 3.0, 1.2)


func fiche() -> Array:
	return ["ouramble", "Ouramble", "Brouteur, six tonnes. Il suit le même sentier depuis des siècles et ne craint rien d'aussi petit que toi. Son dos porte sans effort."]


func _physics_process(dt: float) -> void:
	_t += dt
	_prochaine -= dt
	_pause -= dt
	_leve = maxf(0.0, _leve - dt)
	var j := harde.joueur()
	if j and j.bruit > 0.0 and j.global_position.distance_to(global_position) < 26.0 and _leve <= 0.0:
		# un tir : il s'arrête, dresse la tête, se plaint
		_leve = 4.0
		_pause = maxf(_pause, 3.0)
		if Sons.peut_crier("ouramble", global_position, true, 26.0):
			_crier("mugit_peur", -5.0)
	if _prochaine <= 0.0:
		_prochaine = randf_range(20.0, 75.0)
		_pause = randf_range(3.0, 7.0)
		if Sons.peut_crier("ouramble", global_position, false, 38.0):
			_crier("ebroue" if randf() < 0.4 else "mugit%d" % randi_range(1, 3), -9.0)
	var but := 0.0 if _pause > 0.0 or harde.gene(self) else 1.55 * allure
	_vit = move_toward(_vit, but, 0.8 * dt)
	s = fposmod(s + _vit * dt, harde.longueur)
	var p := harde.point(s)
	var d := harde.sens(s)
	var avant := _yaw
	_yaw = lerp_angle(_yaw, atan2(d.x, d.z), 1.0 - exp(-1.4 * dt))
	_omega = lerpf(_omega, wrapf(_yaw - avant, -PI, PI) / dt, 0.1)
	var av := Vector3(sin(_yaw), 0, cos(_yaw))
	var ya := harde.sol(p + av * 2.0, _y)
	var yr := harde.sol(p - av * 2.0, _y)
	_y = lerpf(_y, (ya + yr) * 0.5, 1.0 - exp(-3.0 * dt))
	_tang = lerpf(_tang, atan2(yr - ya, 4.0), 1.0 - exp(-2.0 * dt))
	global_transform = Transform3D(Basis(Vector3.UP, _yaw) * Basis(Vector3.RIGHT, _tang), Vector3(p.x, _y, p.z))
	var marche := clampf(_vit / 1.5, 0.0, 1.0)
	var tour := _pattes.phase * TAU
	var bal := Vector3(sin(tour) * 0.018, 0, sin(tour * 0.5) * 0.02) * marche
	var corps := Transform3D(global_transform.basis, global_position / E)
	var sq := corps * Transform3D(Basis.from_euler(Vector3(0, 0, bal.z)), Vector3(0, sin(tour * 2.0) * 0.012 * marche + sin(_t * 0.9) * 0.006, 0))
	var broute := 1.0 - marche if _leve <= 0.0 else 0.0
	var l := clampf(_leve, 0.0, 1.0)
	var regard := 0.0
	if j and l > 0.0:
		var c := to_local(j.global_position)
		regard = clampf(atan2(c.x, c.z), -0.7, 0.7) * l
	_anime.poser({
		"cou": Vector3(0.42 * broute - 0.30 * l + sin(tour + 0.6) * 0.03 * marche, regard * 0.5 + sin(_t * 0.31) * 0.12, 0),
		"tete": Vector3(0.18 * broute - 0.18 * l + sin(_t * 0.7) * 0.03, regard * 0.6 + sin(_t * 0.43) * 0.10, 0),
		"machoire": Vector3((0.5 + 0.5 * sin(_t * 5.0)) * 0.16 * broute + (0.3 if _voix.playing else 0.0), 0, 0),
		"queue1": Vector3(0, sin(_t * 0.8) * 0.18, 0), "queue2": Vector3(0, sin(_t * 0.8 - 0.7) * 0.25, 0), "queue3": Vector3(0, sin(_t * 0.8 - 1.4) * 0.3, 0),
	}, 1.0 - exp(-3.0 * dt))
	_pattes.avancer(dt * LENT, corps, sq, av * (_vit / E / LENT), _omega / LENT, {})
	_modele.global_transform = Transform3D(sq.basis * E, sq.origin * E)


func _crier(nom: String, db: float) -> void:
	_voix.stream = Sons.son(nom)
	_voix.pitch_scale = randf_range(0.88, 1.08)
	_voix.volume_db = db
	_voix.play()
