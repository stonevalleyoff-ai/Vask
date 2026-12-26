class_name Coyote
extends CharacterBody3D
## Un chasseur de la meute. Il ne décide pas seul : la Meute lui donne une place, un rôle, et le signal de l'attaque.
## Il sait se cacher quand on le vise, sauter de côté quand on tire, et ne mord que s'il est hors de vue.

signal tombe(c: Coyote)

enum Etat { PLACE, CACHE, FEINTE, APPROCHE, TAPI, BOND, DEGAGE, ECART, FUITE, MORT }

const MODELE := preload("res://modeles/coyote.glb")
@export var vie := 3.0
@export var vitesse := 10.5
@export var degats := 8.0

var etat := Etat.PLACE
var meute: Meute
var but := Vector3.ZERO           # la place donnée par la meute
var presse := false               # courir vers sa place plutôt que trotter
var adresse := 0.65               # chance d'esquiver un tir vu venir
var aide_max := 0.06              # petit et vif : l'aide à la visée accroche moins

var _t := 0.0
var _dir := Vector3.FORWARD
var _attente_ecart := 0.0
var _attente_abri := 0.0
var _abri := Vector3.INF
var _frein := 0.0
var _flash := 0.0
var _mordu := false
var _coince := 0.0
var _contourne := 0.0
var _courbe := 0.0
var _arret := false               # posté : il ne repart que si sa place s'est vraiment éloignée
var _pause := 0.0
# --- le corps
var _v := 0.0                     # vitesse, toujours dans l'axe du corps
var _omega := 0.0                 # vitesse de rotation
var _derape := Vector3.ZERO       # élan de côté : écart, recul
var _vol := false
var _v_avant := 0.0
var _haut := Vector3.UP
var _modele: Node3D
var _anime: AnimeOs
var _pattes: Pattes
var _dessins: Array
var _voile_mal := AnimeOs.voile(Color(1.0, 0.3, 0.12, 0.5))
var _voile_gel := AnimeOs.voile(Color(0.56, 0.91, 1.0, 0.3))
# --- gestes, tous amortis
var _tapi := 0.0
var _assis := 0.0
var _regard := Vector2.ZERO
var _roulis := 0.0
var _elan := 0.0
var _choc := 0.0                  # ressort vertical
var _choc_v := 0.0
var _secoue := Vector2.ZERO       # coup reçu
var _secoue_v := Vector2.ZERO
var _queue := [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO]
var _gueule := 0.0
var _gueule_t := 0.0
var _fatigue := 0.0
var _mort_t := 0.0
var _mort_cote := 1.0
var _h := randf() * 20.0
# --- la voix : une seule gorge, qui suit la bête
var _timbre := randf_range(0.93, 1.1)
var _voix: AudioStreamPlayer3D
var _souffle: AudioStreamPlayer3D
var _pas: AudioStreamPlayer3D


func _ready() -> void:
	add_to_group("scannables")
	collision_layer = 4
	collision_mask = 1
	floor_max_angle = deg_to_rad(58.0)
	floor_snap_length = 0.7
	add_to_group("cibles")
	add_to_group("freinable")
	var f := CollisionShape3D.new()
	var s := CapsuleShape3D.new()
	s.radius = 0.34
	s.height = 1.0
	f.shape = s
	f.position.y = 0.52
	add_child(f)
	_modele = MODELE.instantiate()
	_modele.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(_modele)
	_anime = AnimeOs.new(_modele)
	_dessins = _anime.dessins()
	_anime.teinter("coyote", Color.WHITE, 0.5, true)
	_pattes = Pattes.new(_anime, ["bassin", "ventre", "buste"], func(a, b): return meute.rayon(a, b))
	# départ de l'appui de chaque patte dans le cycle : au pas, au trot, au galop
	for c in [["G", 1.0, 0.0], ["D", -1.0, 0.5]]:
		var g: bool = c[0] == "G"
		_pattes.ajouter("hautR" + c[0], "basR" + c[0], "piedR" + c[0], "bassin", Vector3(0.13 * c[1], 0, -0.446), true, [c[2], 0.0 if g else 0.5, 0.0 if g else 0.09])
		_pattes.ajouter("hautM" + c[0], "basM" + c[0], "piedM" + c[0], "ventre", Vector3(0.135 * c[1], 0, 0.032), false, [fposmod(c[2] + 0.33, 1.0), 0.5 if g else 0.0, 0.33 if g else 0.41])
		_pattes.ajouter("hautA" + c[0], "basA" + c[0], "piedA" + c[0], "buste", Vector3(0.119 * c[1], 0, 0.392), false, [fposmod(c[2] + 0.66, 1.0), 0.0 if g else 0.5, 0.60 if g else 0.71])
	_pattes.pose.connect(_poser_patte)
	_voix = _haut_parleur(10.0, 0.9)
	_souffle = _haut_parleur(3.2, 0.9)
	_souffle.stream = Sons.boucle("souffle")
	_souffle.volume_db = -60.0
	_souffle.pitch_scale = _timbre
	_pas = _haut_parleur(3.0, 0.05)
	_pas.stream = Sons.son("patte")
	_pas.max_polyphony = 4
	(func(): _pattes.replacer(global_transform); _souffle.play(randf() * 2.0)).call_deferred()


func _haut_parleur(taille: float, y: float) -> AudioStreamPlayer3D:
	var a := AudioStreamPlayer3D.new()
	a.bus = &"Effets"
	a.unit_size = taille
	a.max_distance = 120.0
	a.attenuation_filter_db = -10.0
	a.position.y = y
	add_child(a)
	return a


## Il donne de la voix. ouvert : combien de temps la gueule reste ouverte.
func dire(nom: String, db: float, ouvert: float, hauteur := 1.0) -> void:
	_voix.stream = Sons.son(nom)
	_voix.volume_db = db
	_voix.pitch_scale = _timbre * hauteur * randf_range(0.97, 1.03)
	_voix.play()
	_gueule_t = ouvert


func parle() -> bool:
	return _voix.playing


func _poser_patte(p: Vector3) -> void:
	if _v < 1.0 or p.distance_squared_to(meute.joueur.global_position) > 400.0:
		return
	_pas.volume_db = -20.0 + 8.0 * _pattes.galop
	_pas.pitch_scale = randf_range(0.8, 1.25)
	_pas.play()


func centre() -> Vector3:
	return global_position + Vector3(0, 0.62 - _tapi * 0.2, 0)


func freiner(t: float) -> void:
	_frein = t
	Etincelles.creer(get_parent(), centre(), Color("8fe9ff"), 10, 3.0)


func occupe() -> bool:
	return etat in [Etat.FEINTE, Etat.APPROCHE, Etat.TAPI, Etat.BOND, Etat.DEGAGE, Etat.ECART, Etat.FUITE, Etat.MORT]


func toucher(n: float, p: Vector3) -> void:
	if etat == Etat.MORT:
		return
	vie -= n
	_flash = 0.14
	Sons.jouer("impact", -10.0, 1.2)
	Etincelles.creer(get_parent(), p, Color("9fe8d8"), 8, 6.0, 0.08)
	if vie <= 0.0:
		_mourir()
		return
	dire("plainte%d" % randi_range(1, 2), 2.0, 0.6)
	_dir = ((global_position - meute.joueur.global_position) * Vector3(1, 0, 1)).normalized()
	# le coup le déporte et lui coupe les pattes un instant
	_v *= 0.35
	_derape += _dir * 4.0
	_choc_v -= 1.6
	var l := global_basis.inverse() * _dir
	_secoue_v += Vector2(l.x * 7.0, -l.z * 4.0)
	_partir(1.4)


func _mourir() -> void:
	_passer(Etat.MORT, 4.6)
	collision_layer = 0
	remove_from_group("cibles")
	remove_from_group("freinable")
	dire("agonie", 4.0, 1.4)
	_mort_cote = 1.0 if randf() < 0.5 else -1.0
	Etincelles.creer(get_parent(), centre(), Color("9fe8d8"), 26, 8.0, 0.12)
	tombe.emit(self)


func _passer(e: Etat, t: float) -> void:
	etat = e
	_t = t


# --- ordres de la meute ----------------------------------------------------------
func attaquer() -> void:
	_mordu = false
	_passer(Etat.APPROCHE, 3.0)


## Il fonce de face pour attirer le regard, puis se dérobe. L'attaque, la vraie, vient d'ailleurs.
func feinter() -> void:
	_passer(Etat.FEINTE, 1.5)
	dire("jappe%d" % randi_range(1, 4), 4.0, 0.4)


func fuir() -> void:
	_passer(Etat.FUITE, 9.0)


# --- déplacement -------------------------------------------------------------------
## S'éloigner en décrivant une courbe, qui le ramène vers le cercle de la meute.
func _partir(t: float) -> void:
	_courbe = randf_range(0.5, 1.0) * (1.0 if randf() < 0.5 else -1.0)
	_passer(Etat.DEGAGE, t)


func _physics_process(dt_reel: float) -> void:
	_frein -= dt_reel
	_flash -= dt_reel
	var lent := 0.14 if _frein > 0.0 else 1.0
	var dt := dt_reel * lent
	_t -= dt
	if etat == Etat.MORT:
		velocity = Vector3(velocity.x * 0.965, velocity.y - 22.0 * dt_reel, velocity.z * 0.965)
		move_and_slide()
		if _t <= 0.0:
			queue_free()
		return
	_attente_ecart -= dt
	_attente_abri -= dt
	_contourne -= dt
	_pause -= dt
	var j := meute.joueur
	var vers := (j.global_position - global_position) * Vector3(1, 0, 1)
	var dist := vers.length()
	var n := vers / maxf(dist, 0.01)
	var v := Vector3.ZERO
	var regard := n
	match etat:
		Etat.PLACE:
			var d := (but - global_position) * Vector3(1, 0, 1)
			var l := d.length()
			if meute.hurle == self:
				_arret = true
			elif meute.vise(self) and dist > 6.0 and _attente_abri <= 0.0:
				_se_derober(n)
			elif _arret:
				# posté, il observe ; il ne repart que si sa place s'est éloignée
				if l > (3.4 if presse else 5.0) and _pause <= 0.0:
					_arret = false
			elif l < 1.4:
				_arret = true
				_pause = randf_range(0.3, 1.1)
			else:
				var allure := 1.0 if l > 8.0 or presse and l > 4.5 else 0.5 if l > 3.0 else 0.28
				v = d.normalized() * vitesse * allure
		Etat.CACHE:
			var d := (_abri - global_position) * Vector3(1, 0, 1)
			if d.length() > 0.9:
				v = d.normalized() * vitesse * (1.0 if d.length() > 2.5 else 0.4)
			if _t <= 0.0:
				_passer(Etat.PLACE, 0.0)
		Etat.FEINTE:
			v = n * vitesse * 1.05
			if dist < 5.2 or _t <= 0.0:
				_ecarter(n, 0.42)
		Etat.APPROCHE:
			var p := j.global_position + Vector3(j.velocity.x, 0, j.velocity.z) * 0.25
			v = ((p - global_position) * Vector3(1, 0, 1)).normalized() * vitesse * 1.1
			# repéré trop tôt : il se ravise
			if dist > 6.5 and meute.ecart_regard(global_position) < 0.42 and meute.nombreux():
				_ecarter(n, 0.35)
			elif dist < 4.8:
				_passer(Etat.TAPI, 0.38)
				dire("attaque%d" % randi_range(1, 2), 6.0, 1.0)
			elif _t <= 0.0:
				_passer(Etat.PLACE, 0.0)
		Etat.TAPI:
			if _t <= 0.0:
				var p := j.global_position + Vector3(j.velocity.x, 0, j.velocity.z) * 0.22
				_dir = (p - global_position) * Vector3(1, 0, 1)
				_dir = _dir.normalized() * clampf(_dir.length() / 0.42 + 1.5, 6.0, 14.0)
				velocity.y = clampf(4.4 + (j.global_position.y - global_position.y) * 1.6, 3.6, 7.5)
				_vol = true
				_choc_v += 1.2
				_passer(Etat.BOND, 0.55)
		Etat.BOND:
			regard = _dir.normalized()
			var haut := global_position.y - j.global_position.y
			if not _mordu and dist < 1.25 and haut > -0.9 and haut < 1.7:
				_mordu = true
				j.blesser(degats, global_position)
				Sons.jouer("morsure", -3.0)
				# il prend appui sur l'armure pour se rejeter en arrière
				_dir = -n.rotated(Vector3.UP, randf_range(-0.5, 0.5)) * 5.0
				velocity.y = 3.4
			if _t <= 0.0 and is_on_floor():
				_derape = _dir * 0.6
				_dir = n.rotated(Vector3.UP, randf_range(-0.8, 0.8)) if not _mordu and dist > 1.5 and randf() < 0.5 else -n.rotated(Vector3.UP, randf_range(-0.9, 0.9))
				_partir(randf_range(1.0, 1.4))
		Etat.DEGAGE:
			v = _dir.normalized().rotated(Vector3.UP, _courbe * (1.2 - _t)) * vitesse * 1.05
			if _t <= 0.0:
				_passer(Etat.PLACE, 0.0)
		Etat.ECART:
			if _t <= 0.0 and is_on_floor():
				_passer(Etat.PLACE, 0.0)
		Etat.FUITE:
			v = -n.rotated(Vector3.UP, sin(_t * 1.6) * 0.45) * vitesse * 1.25
			if dist > 34.0 and (_t <= 0.0 or meute.ecart_regard(global_position) > 0.9 or not _vu()) or _t <= -4.0:
				meute.parti(self)
				queue_free()
				return
	if etat in [Etat.PLACE, Etat.CACHE, Etat.FEINTE, Etat.APPROCHE]:
		_esquiver_tirs()
		if v.length() > 0.5:
			v += meute.separation(self) * 4.0
		if etat != Etat.FEINTE and v.length() > 1.0:
			v = meute.contourner_frein(self, v)
	if v.length() > 0.5 and etat != Etat.BOND:
		v = _eviter(v)
	_bouger(v, regard, dt, dt_reel, lent)
	if v.length() > 4.0 and _v < 1.6 and get_real_velocity().length() < 1.2 * lent:
		_coince += dt
		if _coince > 0.6:
			_coince = 0.0
			_contourne = 0.8
			_dir = v.normalized().rotated(Vector3.UP, PI * 0.5 * (1.0 if randf() < 0.5 else -1.0))
	else:
		_coince = 0.0
	if global_position.y < meute.fond:
		global_position = meute.point_libre(14.0, 22.0)
		velocity = Vector3.ZERO
		reset_physics_interpolation()


## Une bête va où pointe son corps : elle tourne, elle ralentit dans les virages serrés, elle prend de l'élan.
## Seuls les bonds la déplacent de côté.
func _bouger(v: Vector3, regard: Vector3, dt: float, dt_reel: float, lent: float) -> void:
	var sol := is_on_floor()
	if _vol and sol and velocity.y <= 0.1 and not (etat == Etat.BOND and _t > 0.3):
		# réception
		_vol = false
		_choc_v -= 2.4
		if etat == Etat.BOND or etat == Etat.ECART:
			_v = maxf(0.0, Vector3(velocity.x, 0, velocity.z).dot(global_basis.z))
	var veut := v.length()
	var cap := v if veut > 0.6 else regard
	var a := wrapf(atan2(cap.x, cap.z) - rotation.y, -PI, PI)
	# à l'arrêt, il ne se retourne que si Soren sort de son champ de vision : la tête suit d'abord
	if veut <= 0.6 and absf(a) < 0.55 and etat != Etat.TAPI:
		a = 0.0
	var wmax := lerpf(5.5 if veut > 0.6 else 3.6, 4.4, clampf(_v / 10.0, 0.0, 1.0))
	_omega = move_toward(_omega, clampf(a * 7.0, -wmax, wmax) * (0.35 if _vol else 1.0), 42.0 * dt)
	rotation.y += _omega * dt
	var cible := veut * clampf((cos(a) + 0.3) / 1.15, 0.1, 1.0)
	_v = move_toward(_v, cible, (19.0 if cible > _v else 26.0) * dt)
	var h: Vector3
	if etat == Etat.BOND:
		h = _dir
	elif _vol:
		h = _derape
	else:
		_derape = _derape.lerp(Vector3.ZERO, 1.0 - exp(-6.0 * dt))
		h = global_basis.z * _v + _derape
	var k := 1.0 - exp(-30.0 * dt_reel)
	velocity.x = lerpf(velocity.x, h.x * lent, k)
	velocity.z = lerpf(velocity.z, h.z * lent, k)
	velocity.y -= 22.0 * dt_reel * (lent if _vol else 1.0)
	move_and_slide()
	_haut = _haut.lerp(get_floor_normal() if is_on_floor() else Vector3.UP, 1.0 - exp(-9.0 * dt)).normalized()


## Visé : derrière une aiguille ou une dune s'il y en a une, sinon un bond de côté.
func _se_derober(n: Vector3) -> void:
	_attente_abri = randf_range(0.9, 1.7)
	var p := meute.abri(self)
	if p != Vector3.INF:
		_abri = p
		_passer(Etat.CACHE, randf_range(1.6, 2.8))
	else:
		_ecarter(n, 0.3)


func _ecarter(n: Vector3, t: float) -> void:
	var cote := n.cross(Vector3.UP) * (1.0 if randf() < 0.5 else -1.0)
	if not _passe(cote):
		cote = -cote
	_dir = cote.rotated(Vector3.UP, randf_range(-0.3, 0.3))
	# un vrai bond de côté, les six pattes décollées
	_derape = _dir * 11.0
	velocity.y = 2.7
	_vol = true
	_choc_v += 0.8
	_passer(Etat.ECART, t)


## Un tir arrive sur lui, il l'a vu partir : une fois sur deux ou trois, il n'est plus là.
func _esquiver_tirs() -> void:
	if _attente_ecart > 0.0:
		return
	for p in get_tree().get_nodes_in_group("tirs"):
		var d: Vector3 = centre() - p.global_position
		var dir: Vector3 = p.direction()
		var long := d.dot(dir)
		if long < 0.5 or long > 24.0 or (d - dir * long).length() > 1.1:
			continue
		_attente_ecart = 1.25
		var face := (Basis(Vector3.UP, rotation.y) * Vector3.BACK).dot(-dir)
		if randf() < adresse * (1.0 if face > 0.2 else 0.35):
			_ecarter(dir * Vector3(1, 0, 1), 0.28)
		return


func _vu() -> bool:
	return meute.libre(meute.oeil(), centre())


func _passe(d: Vector3) -> bool:
	var o := global_position + Vector3(0, 0.6, 0)
	return meute.libre(o, o + d.normalized() * 2.4)


func _eviter(v: Vector3) -> Vector3:
	if _contourne > 0.0:
		return _dir.normalized() * v.length()
	var o := global_position + Vector3(0, 0.6, 0)
	var r := meute.rayon(o, o + v.normalized() * 2.6)
	if r.is_empty() or (r.normal as Vector3).y > 0.5:
		return v
	var m: Vector3 = r.normal * Vector3(1, 0, 1)
	var t := m.normalized().cross(Vector3.UP)
	return t * signf(t.dot(v) + 0.001) * v.length()


# --- animation ------------------------------------------------------------------------
const VOL_BOND := {"hautAG": Vector3(0.12, 0.42, 0.98), "hautAD": Vector3(-0.12, 0.42, 0.98), "hautMG": Vector3(0.17, 0.20, 0.22), "hautMD": Vector3(-0.17, 0.20, 0.22), "hautRG": Vector3(0.13, 0.14, -0.95), "hautRD": Vector3(-0.13, 0.14, -0.95)}
const VOL_ECART := {"hautAG": Vector3(0.17, 0.16, 0.42), "hautAD": Vector3(-0.17, 0.16, 0.42), "hautMG": Vector3(0.21, 0.14, 0.02), "hautMD": Vector3(-0.21, 0.14, 0.02), "hautRG": Vector3(0.18, 0.12, -0.42), "hautRD": Vector3(-0.18, 0.12, -0.42)}


func _process(dt_reel: float) -> void:
	for d in _dessins:
		d.material_overlay = _voile_mal if _flash > 0.0 else (_voile_gel if _frein > 0.0 and etat != Etat.MORT else null)
	var dt := minf(dt_reel, 0.05) * (0.14 if _frein > 0.0 else 1.0)
	_h += dt
	var base := get_global_transform_interpolated()
	var h := (base.basis.inverse() * _haut).normalized()
	var pente := Basis(Vector3.RIGHT, atan2(h.z, h.y) * 0.9) * Basis(Vector3.BACK, -atan2(h.x, h.y) * 0.8)
	_ressorts(dt)
	if etat == Etat.MORT:
		_mourir_anime(dt, base, pente)
		return
	var g := _pattes.galop
	var tr := _pattes.trot * (1.0 - g)
	var ph := TAU * _pattes.phase
	var pas := clampf(_v / 2.0, 0.0, 1.0)
	var traque := 1.0 if etat in [Etat.APPROCHE, Etat.CACHE] else 0.5 if meute.phase == Meute.Phase.CHASSE else 0.0
	_tapi = lerpf(_tapi, 1.0 if etat == Etat.TAPI else traque * 0.4 * (1.0 - g), 1.0 - exp(-11.0 * dt))
	_assis = lerpf(_assis, 1.0 if meute.hurle == self and _v < 0.5 else 0.0, 1.0 - exp(-4.0 * dt))
	_fatigue = lerpf(_fatigue, clampf(_v / 8.0, 0.0, 1.0), 1.0 - exp(-0.35 * dt))
	_roulis = lerpf(_roulis, clampf(-_omega * _v * 0.012, -0.34, 0.34), 1.0 - exp(-8.0 * dt))
	_elan = lerpf(_elan, clampf((_v - _v_avant) / maxf(dt, 0.001) * 0.012, -0.2, 0.16), 1.0 - exp(-7.0 * dt))
	_v_avant = _v
	# --- le tronc
	var a := {}
	var souffle := sin(_h * lerpf(2.1, 11.0, _fatigue)) * lerpf(0.010, 0.022, _fatigue)
	var plie := cos(ph) * g                                     # au galop, le dos se plie puis se détend
	var bond := 1.0 if _vol and etat == Etat.BOND else 0.0
	a.bassin = Vector3(-0.26 * plie + 0.10 * _tapi - 0.12 * bond, -_omega * 0.030, sin(ph) * 0.05 * pas * (1.0 - g))
	a.ventre = Vector3(0.20 * plie - 0.05 * _tapi + 0.06 * bond + souffle, _omega * 0.035, -sin(ph) * 0.03 * pas * (1.0 - g))
	a.buste = Vector3(0.22 * plie - 0.02 * _tapi + 0.05 * bond - souffle * 0.6, _omega * 0.035 + _secoue.x * 0.10, -sin(ph) * 0.04 * pas * (1.0 - g))
	# --- la tête : elle regarde Soren avant que le corps ne tourne, et reste stable quand le corps balance
	var oeil := meute.oeil() if is_instance_valid(meute.joueur) else base * Vector3(0, 1, 5)
	var vers := base.affine_inverse() * oeil - Vector3(0, 0.95, 0.5)
	var lacet := clampf(atan2(vers.x, vers.z), -1.25, 1.25)
	var but := Vector2(lacet * lerpf(1.0, 0.35, g), clampf(-vers.y / maxf(3.0, vers.length()) * 0.8, -0.4, 0.4))
	if _v > 1.5:
		but.x = lerpf(but.x, clampf(_omega * 0.16, -0.6, 0.6), 0.55)
	_regard = _regard.lerp(but, 1.0 - exp(-7.0 * dt))
	var baisse := maxf(maxf(traque * 0.62, g * 0.62), _tapi * 0.85) * (1.0 - _assis)
	var tangue := 0.26 * plie - 0.22 * plie                       # ce que le tronc donne au cou
	a.cou = Vector3(baisse - 0.62 * _assis - 0.35 * bond - tangue + _choc * 0.9, _regard.x * 0.5, _secoue.x * 0.25)
	a.tete = Vector3(-baisse * 0.72 - 0.62 * _assis + 0.18 * bond + _regard.y - plie * 0.06, _regard.x * 0.5, sin(_h * 0.6) * 0.07 * (1.0 - g) * (1.0 - _tapi) + _secoue.x * 0.2)
	_gueule_t -= dt
	var ouvre := 0.05 + 0.13 * _fatigue * (0.6 + 0.4 * sin(_h * 11.0))
	if etat == Etat.BOND and not _mordu:
		ouvre = 0.75
	elif _gueule_t > 0.0:
		ouvre = 0.42 + 0.08 * sin(_h * 23.0)
	_gueule = lerpf(_gueule, ouvre, 1.0 - exp(-22.0 * dt))
	a.machoire = Vector3(_gueule, 0, 0)
	# --- la queue traîne derrière le mouvement, maillon après maillon
	var tire := Vector2(-_omega * 0.13 + sin(_h * 2.3) * 0.14 * (1.0 - pas), 0.05 + 0.34 * g - 0.12 * _tapi + 0.1 * _assis - velocity.y * 0.05 * (1.0 if _vol else 0.0) - 0.12 * plie)
	for i in 3:
		_queue[i] = (_queue[i] as Vector2).lerp(tire, 1.0 - exp(-(11.0 - 3.0 * i) * dt))
		tire = _queue[i]
		a["queue%d" % (i + 1)] = Vector3(tire.y * (1.0 if i == 0 else 0.6), tire.x * (0.8 + 0.5 * i), 0)
	_anime.poser(a, 1.0 - exp(-26.0 * dt))
	# --- le corps entier : il s'abaisse, cogne, bascule, penche dans les virages
	var y := _choc - 0.21 * _tapi - 0.045 * g - 0.05 * _assis
	y += 0.012 * pas * (1.0 - g) * sin(ph * 2.0) + 0.018 * tr * absf(sin(ph)) + 0.075 * g * sin(ph - 1.2)
	var tangage := -_elan + 0.10 * g * sin(ph + 0.5) - 0.30 * _assis + _secoue.y * 0.12 + 0.07 * _tapi
	if _vol:
		tangage += clampf(-velocity.y * 0.055, -0.35, 0.35) * bond
	var corps := Transform3D(base.basis * pente, base.origin)
	_modele.transform = Transform3D(pente * Basis.from_euler(Vector3(tangage, 0, _roulis + _secoue.x * 0.14)), Vector3(0, y, 0))
	var vit := velocity / (0.14 if _frein > 0.0 else 1.0)
	_pattes.avancer(dt, corps, base * _modele.transform, Vector3(vit.x, 0, vit.z), _omega, (VOL_BOND if etat == Etat.BOND else VOL_ECART) if _vol else {})
	# --- le souffle s'entend quand il est tout près
	_souffle.volume_db = lerpf(_souffle.volume_db, -2.0 if _fatigue > 0.25 and not _voix.playing else -26.0, 1.0 - exp(-5.0 * dt))


func _ressorts(dt: float) -> void:
	_choc_v += (-_choc * 260.0 - _choc_v * 20.0) * dt
	_choc = clampf(_choc + _choc_v * dt, -0.22, 0.12)
	_secoue_v += (-_secoue * 150.0 - _secoue_v * 13.0) * dt
	_secoue = (_secoue + _secoue_v * dt).limit_length(1.6)


## Il s'effondre sur sa lancée, roule sur le flanc, puis le sable le reprend.
func _mourir_anime(dt: float, base: Transform3D, pente: Basis) -> void:
	_mort_t += dt
	var t := _mort_t
	var tombe_ := smoothstep(0.0, 0.42, t)
	var rebond := sin(clampf((t - 0.42) / 0.3, 0.0, 1.0) * PI) * 0.12
	var a := {}
	a.cou = Vector3(lerpf(0.5, 0.15, tombe_), 0.25 * _mort_cote, 0.3 * _mort_cote * tombe_)
	a.tete = Vector3(0.25, 0.15 * _mort_cote, 0)
	a.machoire = Vector3(0.32, 0, 0)
	a.bassin = Vector3(-0.10 * tombe_, 0, 0)
	a.buste = Vector3(0.16 * tombe_ + 0.03 * sin(t * 5.0) * exp(-t), 0, 0)
	for i in 3:
		a["queue%d" % (i + 1)] = Vector3(-0.12, 0.2 * _mort_cote, 0)
	_anime.poser(a, 1.0 - exp(-9.0 * dt))
	var couche := (1.46 - rebond) * tombe_ * _mort_cote
	var corps := Transform3D(base.basis * pente, base.origin)
	_modele.transform = Transform3D(pente * Basis.from_euler(Vector3(0.22 * sin(tombe_ * PI), 0, couche)), Vector3(0, 0.16 * tombe_ - 0.12 * sin(tombe_ * PI), 0))
	_modele.position.y -= smoothstep(2.9, 4.4, t) * 0.75
	# les pattes se replient, avec un dernier sursaut
	var mou := {}
	var s := 0.10 * sin(t * 17.0) * exp(-t * 2.4)
	for q in _pattes.liste:
		mou[q.haut] = Vector3(q.bout.x * 1.1, 0.20 + s * q.cote, q.bout.z + (0.10 if q.bout.z > -0.2 else 0.16) + s)
	_pattes.avancer(dt, corps, base * _modele.transform, Vector3.ZERO, 0.0, mou)
	_souffle.volume_db = -60.0


func fiche() -> Array:
	return ["coyote", "Coyote de verre", "Chasseur en meute, six pattes. Celui que tu regardes n'est pas celui qui attaque."]
