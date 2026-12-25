class_name Coyote
extends CharacterBody3D
## Un chasseur de la meute. Il ne décide pas seul : la Meute lui donne une place, un rôle, et le signal de l'attaque.
## Il sait se cacher quand on le vise, sauter de côté quand on tire, et ne mord que s'il est hors de vue.

signal tombe(c: Coyote)

enum Etat { PLACE, CACHE, FEINTE, APPROCHE, TAPI, BOND, DEGAGE, ECART, FUITE, MORT }

const MODELE := preload("res://modeles/coyote.glb")
const PATTES := [["A", "G", 0.0], ["A", "D", 0.14], ["M", "D", 0.36], ["M", "G", 0.50], ["R", "G", 0.66], ["R", "D", 0.80]]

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
var _phase := randf() * TAU
var _allure := 0.0
var _tapi := 0.0
var _tete := Vector2.ZERO
var _haut := Vector3.UP
var _modele: Node3D
var _anime: AnimeOs
var _dessins: Array
var _voile_mal := AnimeOs.voile(Color(1.0, 0.3, 0.12, 0.5))
var _voile_gel := AnimeOs.voile(Color(0.56, 0.91, 1.0, 0.3))


func _ready() -> void:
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
	add_child(_modele)
	_anime = AnimeOs.new(_modele)
	_dessins = _anime.dessins()
	_anime.teinter("coyote", Color.WHITE, 0.5)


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
	Sons.jouer_ici("jappe", global_position, 4.0, 1.25)
	_dir = (global_position - meute.joueur.global_position) * Vector3(1, 0, 1)
	_passer(Etat.DEGAGE, 1.3)


func _mourir() -> void:
	_passer(Etat.MORT, 3.2)
	collision_layer = 0
	remove_from_group("cibles")
	remove_from_group("freinable")
	Sons.jouer_ici("jappe", global_position, 7.0, 0.75)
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
	Sons.jouer_ici("jappe", global_position, 6.0)


func fuir() -> void:
	_passer(Etat.FUITE, 9.0)


# --- déplacement -------------------------------------------------------------------
func _physics_process(dt_reel: float) -> void:
	_frein -= dt_reel
	_flash -= dt_reel
	var lent := 0.14 if _frein > 0.0 else 1.0
	var dt := dt_reel * lent
	_t -= dt
	if etat == Etat.MORT:
		velocity = Vector3(velocity.x * 0.96, velocity.y - 22.0 * dt_reel, velocity.z * 0.96)
		move_and_slide()
		if _t <= 0.0:
			queue_free()
		return
	_attente_ecart -= dt
	_attente_abri -= dt
	_contourne -= dt
	var j := meute.joueur
	var vers := (j.global_position - global_position) * Vector3(1, 0, 1)
	var dist := vers.length()
	var n := vers / maxf(dist, 0.01)
	var v := Vector3.ZERO
	var regard := n
	match etat:
		Etat.PLACE:
			var d := (but - global_position) * Vector3(1, 0, 1)
			if meute.vise(self) and dist > 6.0 and _attente_abri <= 0.0:
				_se_derober(n)
			elif d.length() > 1.2:
				v = d.normalized() * (vitesse if presse or d.length() > 7.0 else vitesse * 0.5)
				regard = v.normalized() if d.length() > 4.0 else n
		Etat.CACHE:
			var d := (_abri - global_position) * Vector3(1, 0, 1)
			if d.length() > 0.9:
				v = d.normalized() * vitesse
				regard = v.normalized()
			if _t <= 0.0:
				_passer(Etat.PLACE, 0.0)
		Etat.FEINTE:
			v = n * vitesse * 1.05
			if dist < 5.2 or _t <= 0.0:
				_ecarter(n, 0.42)
		Etat.APPROCHE:
			var p := j.global_position + Vector3(j.velocity.x, 0, j.velocity.z) * 0.25
			v = ((p - global_position) * Vector3(1, 0, 1)).normalized() * vitesse * 1.1
			regard = v.normalized()
			# repéré trop tôt : il se ravise
			if dist > 6.5 and meute.ecart_regard(global_position) < 0.42 and meute.nombreux():
				_ecarter(n, 0.35)
			elif dist < 4.6:
				_passer(Etat.TAPI, 0.36)
				Sons.jouer_ici("grogne", global_position, 8.0)
			elif _t <= 0.0:
				_passer(Etat.PLACE, 0.0)
		Etat.TAPI:
			if _t <= 0.0:
				var p := j.global_position + Vector3(j.velocity.x, 0, j.velocity.z) * 0.22
				_dir = (p - global_position) * Vector3(1, 0, 1)
				_dir = _dir.normalized() * clampf(_dir.length() / 0.42 + 1.5, 6.0, 14.0)
				velocity.y = clampf(4.4 + (j.global_position.y - global_position.y) * 1.6, 3.6, 7.5)
				_passer(Etat.BOND, 0.55)
				Sons.jouer_ici("jappe", global_position, 5.0, 0.85)
		Etat.BOND:
			v = _dir
			regard = _dir.normalized()
			var haut := global_position.y - j.global_position.y
			if not _mordu and dist < 1.25 and haut > -0.9 and haut < 1.7:
				_mordu = true
				j.blesser(degats, global_position)
				Sons.jouer("lame", -6.0, 1.3)
			if _t <= 0.0 and is_on_floor():
				_dir = n.rotated(Vector3.UP, randf_range(-0.8, 0.8)) if not _mordu and dist > 1.5 and randf() < 0.5 else -n.rotated(Vector3.UP, randf_range(-0.9, 0.9))
				_passer(Etat.DEGAGE, randf_range(0.9, 1.3))
		Etat.DEGAGE:
			# il s'éloigne en zigzag
			v = _dir.normalized().rotated(Vector3.UP, sin(_t * 9.0) * 0.55) * vitesse * 1.1
			regard = v.normalized()
			if _t <= 0.0:
				_passer(Etat.PLACE, 0.0)
		Etat.ECART:
			v = _dir * 12.5
			if _t <= 0.0:
				_passer(Etat.PLACE, 0.0)
		Etat.FUITE:
			v = -n.rotated(Vector3.UP, sin(_t * 4.0) * 0.3) * vitesse * 1.25
			regard = v.normalized()
			if dist > 34.0 and (_t <= 0.0 or meute.ecart_regard(global_position) > 0.9 or not _vu()) or _t <= -4.0:
				meute.parti(self)
				queue_free()
				return
	if etat in [Etat.PLACE, Etat.CACHE, Etat.FEINTE, Etat.APPROCHE]:
		_esquiver_tirs()
		v += meute.separation(self) * 4.0
		if etat != Etat.FEINTE and v.length() > 1.0:
			v = meute.contourner_frein(self, v)
	if v.length() > 0.5 and etat != Etat.BOND:
		v = _eviter(v)
	var acc := 90.0 if etat in [Etat.ECART, Etat.BOND] else 34.0
	velocity.x = move_toward(velocity.x, v.x * lent, acc * dt_reel)
	velocity.z = move_toward(velocity.z, v.z * lent, acc * dt_reel)
	velocity.y = velocity.y - 22.0 * dt_reel * (lent if etat == Etat.BOND else 1.0)
	move_and_slide()
	_allure = Vector2(velocity.x, velocity.z).length() / lent
	if v.length() > 4.0 and _allure < 1.2:
		_coince += dt
		if _coince > 0.5:
			_coince = 0.0
			_contourne = 0.8
			_dir = v.normalized().rotated(Vector3.UP, PI * 0.5 * (1.0 if randf() < 0.5 else -1.0))
	else:
		_coince = 0.0
	rotation.y = lerp_angle(rotation.y, atan2(regard.x, regard.z), 1.0 - exp(-10.0 * dt))
	_haut = _haut.slerp(get_floor_normal() if is_on_floor() else Vector3.UP, 1.0 - exp(-9.0 * dt)).normalized()
	if global_position.y < meute.fond:
		global_position = meute.point_libre(14.0, 22.0)
		velocity = Vector3.ZERO
		reset_physics_interpolation()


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
			velocity.y = 2.6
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
func _process(dt_reel: float) -> void:
	for d in _dessins:
		d.material_overlay = _voile_mal if _flash > 0.0 else (_voile_gel if _frein > 0.0 and etat != Etat.MORT else null)
	var dt := dt_reel * (0.14 if _frein > 0.0 else 1.0)
	var a := {}
	var t := Time.get_ticks_msec() / 1000.0 + _phase
	if etat == Etat.MORT:
		# il bascule sur le flanc
		_modele.rotation.z = lerpf(_modele.rotation.z, 1.5, 1.0 - exp(-7.0 * dt))
		_modele.position.y = lerpf(_modele.position.y, 0.12, 1.0 - exp(-7.0 * dt))
		if _t < 0.7:
			_modele.scale = Vector3.ONE * maxf(0.02, _t / 0.7)
		for q in PATTES:
			a["haut" + q[0] + q[1]] = Vector3(-0.35 if q[0] != "R" else 0.35, 0, 0)
			a["bas" + q[0] + q[1]] = Vector3(0.4 if q[0] != "R" else -0.2, 0, 0)
		a.cou = Vector3(0.5, 0.2, 0)
		a.machoire = Vector3(0.3, 0, 0)
		_anime.poser(a, 1.0 - exp(-9.0 * dt))
		return
	var galop := clampf((_allure - 3.0) / 5.0, 0.0, 1.0)
	var marche := clampf(_allure / 2.5, 0.0, 1.0)
	_phase += dt * lerpf(5.0 + _allure * 1.5, 13.0 + _allure * 0.35, galop)
	var traque := 1.0 if etat in [Etat.APPROCHE, Etat.TAPI, Etat.CACHE] else 0.45 if meute.phase == Meute.Phase.CHASSE else 0.0
	_tapi = lerpf(_tapi, 1.0 if etat == Etat.TAPI else traque * 0.35, 1.0 - exp(-12.0 * dt))
	var ampl := lerpf(0.42, 0.78, galop) * marche
	for q in PATTES:
		# au trot, trois pattes à la fois ; au galop, une vague de l'avant vers l'arrière
		var trois := 0.0 if (q[0] == "M") == (q[1] == "D") else 0.5
		var ph := _phase + TAU * lerpf(trois, q[2], galop)
		var s := sin(ph)
		var leve := maxf(0.0, cos(ph)) * marche
		if q[0] == "R":
			a["haut" + q[0] + q[1]] = Vector3(-s * ampl - 0.5 * _tapi, 0, 0)
			a["bas" + q[0] + q[1]] = Vector3(leve * 0.8 + 1.0 * _tapi, 0, 0)
			a["pied" + q[0] + q[1]] = Vector3(-leve * 0.6 - 0.5 * _tapi, 0, 0)
		else:
			a["haut" + q[0] + q[1]] = Vector3(-s * ampl + 0.55 * _tapi, 0, 0)
			a["bas" + q[0] + q[1]] = Vector3(-leve * 0.9 - 1.0 * _tapi, 0, 0)
			a["pied" + q[0] + q[1]] = Vector3(leve * 0.7 + 0.45 * _tapi, 0, 0)
	if etat == Etat.BOND or (not is_on_floor() and velocity.y > 1.0):
		for c in ["G", "D"]:
			a["hautA" + c] = Vector3(-1.1, 0, 0)
			a["basA" + c] = Vector3(-0.2, 0, 0)
			a["hautM" + c] = Vector3(-0.5, 0, 0)
			a["hautR" + c] = Vector3(0.9, 0, 0)
			a["basR" + c] = Vector3(-0.4, 0, 0)
	var dos := sin(_phase) * 0.14 * galop
	a.bassin = Vector3(dos, 0, 0)
	a.ventre = Vector3(-dos * 0.6, 0, 0)
	a.buste = Vector3(-dos * 0.8 + 0.1 * _tapi, 0, 0)
	# la tête suit Soren, et s'abaisse en traque
	var vers := _modele.global_transform.affine_inverse() * (meute.oeil() if is_instance_valid(meute.joueur) else Vector3.ZERO)
	_tete = _tete.lerp(Vector2(clampf(atan2(vers.x, vers.z), -1.1, 1.1), clampf(-vers.y / maxf(3.0, vers.length()) * 0.8, -0.4, 0.4)), 1.0 - exp(-6.0 * dt))
	var baisse := maxf(traque * 0.75, galop * 0.55)
	a.cou = Vector3(baisse + sin(t * 1.7) * 0.03, _tete.x * 0.5, 0)
	a.tete = Vector3(-baisse * 0.7 + _tete.y, _tete.x * 0.5, sin(t * 0.6) * 0.05 * (1.0 - galop))
	a.machoire = Vector3(0.55 if etat == Etat.BOND else 0.28 if etat in [Etat.TAPI, Etat.FEINTE] else 0.05 + 0.04 * sin(t * 7.0), 0, 0)
	var q_ := sin(t * 2.2) * 0.12
	for i in 3:
		a["queue%d" % (i + 1)] = Vector3(-0.25 * galop - 0.1, q_ * (i + 1) * 0.7, 0)
	if meute.hurle == self:
		a.cou = Vector3(-0.55, 0, 0)
		a.tete = Vector3(-0.75, 0, 0)
		a.machoire = Vector3(0.4, 0, 0)
	_anime.poser(a, 1.0 - exp(-18.0 * dt))
	# le corps épouse la pente
	var h := (global_basis.inverse() * _haut).normalized()
	_modele.rotation = Vector3(atan2(h.z, h.y), 0, -atan2(h.x, h.y)) * 0.85
	_modele.position.y = -0.17 * _tapi + absf(sin(_phase)) * 0.09 * galop
