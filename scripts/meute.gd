class_name Meute
extends Node3D
## La tête de la meute : elle sait où est Soren, où il regarde, qui il vise.
## Elle encercle, envoie un leurre de face, et fait mordre celui qui est dans son dos.
## Elle se replie quand elle perd un des siens. Le dernier s'enfuit, et les meutes suivantes sont plus méfiantes.

enum Phase { ABSENTE, GUET, CHASSE, REPLI, SIEGE, FINIE }

@export var code_salle := "d5"
@export var nombre := 3
## Demi-largeur du territoire, autour de ce nœud.
@export var demi_zone := Vector2(22, 22)
@export var fond := -30.0
## Secondes avant qu'une meute vaincue soit remplacée.
@export var retour := 150.0

## Ce que les coyotes ont appris : chaque fuyard prévient les autres.
static var mefiance := 0

var joueur: Joueur
var phase := Phase.ABSENTE
var hurle: Coyote
var _betes: Array[Coyote] = []
var _t := 0.0
var _attaque := 2.0
var _sans_dos := 0.0
var _perche := 0.0
var _hors := 0.0
var _absence := 999.0
var _regard := Vector3.FORWARD
var _visee: Coyote
var _t_visee := 0.0
var _tic := 0.0
var _tour := 0.0
var _rayon_ronde := 13.0
var _depart := 0
var _cause := 3.0                  # prochain échange de voix dans la meute


func _ready() -> void:
	joueur = get_parent().get_node_or_null("Joueur")
	if joueur:
		joueur.mort.connect(_souffler)


## Soren est tombé : la meute recule et lui laisse le temps de se relever.
func _souffler() -> void:
	if phase in [Phase.GUET, Phase.CHASSE, Phase.SIEGE]:
		phase = Phase.REPLI
		_t = 3.5


# --- ce que la meute perçoit -----------------------------------------------------
func oeil() -> Vector3:
	return joueur.global_position + Vector3(0, 0.8 if joueur.bas else 1.55, 0)


## Angle entre le regard de Soren et ce point, en radians.
func ecart_regard(p: Vector3) -> float:
	var d := (p - joueur.global_position) * Vector3(1, 0, 1)
	var f := -joueur.camera.global_basis.z * Vector3(1, 0, 1)
	return f.angle_to(d) if d.length() > 0.1 and f.length() > 0.05 else 0.0


func vise(c: Coyote) -> bool:
	return _visee == c and _t_visee > (0.45 if joueur.charge < 0.3 and phase == Phase.CHASSE else 0.15)


func nombreux() -> bool:
	return _betes.size() > 1


func rayon(a: Vector3, b: Vector3) -> Dictionary:
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1))


func libre(a: Vector3, b: Vector3) -> bool:
	return rayon(a, b).is_empty()


func _dedans(p: Vector3, marge := 0.0) -> bool:
	var d := (p - global_position).abs()
	return d.x < demi_zone.x + marge and d.z < demi_zone.y + marge


## Le sable sous ce point, s'il est praticable.
func _sable(x: float, z: float) -> Vector3:
	var r := rayon(Vector3(x, 60, z), Vector3(x, -30, z))
	if r.is_empty() or (r.normal as Vector3).y < 0.72 or r.collider.name != "Desert":
		return Vector3.INF
	return r.position


func point_libre(rmin: float, rmax: float, cache := false) -> Vector3:
	var secours := Vector3.INF
	for i in 40:
		var a := randf() * TAU
		var r := randf_range(rmin, rmax)
		var p := _sable(joueur.global_position.x + cos(a) * r, joueur.global_position.z + sin(a) * r)
		if p == Vector3.INF or not _dedans(p) or absf(p.y - joueur.global_position.y) > 9.0:
			continue
		if secours == Vector3.INF or ecart_regard(p) > ecart_regard(secours):
			secours = p
		if not cache or ecart_regard(p) > 1.1 or not libre(oeil(), p + Vector3(0, 0.9, 0)):
			return p
	return secours if secours != Vector3.INF else global_position


## Un endroit proche que Soren ne voit pas.
func abri(c: Coyote) -> Vector3:
	var mieux := Vector3.INF
	var dmin := 99.0
	for i in 12:
		var a := i * TAU / 12.0 + randf() * 0.4
		var r := 4.0 + (i % 3) * 3.5
		var p := _sable(c.global_position.x + cos(a) * r, c.global_position.z + sin(a) * r)
		if p == Vector3.INF or not _dedans(p, 3.0) or p.distance_to(joueur.global_position) < 6.0 or r > dmin:
			continue
		if not libre(oeil(), p + Vector3(0, 0.95, 0)):
			mieux = p
			dmin = r
	return mieux


func separation(c: Coyote) -> Vector3:
	var s := Vector3.ZERO
	for o in _betes:
		if o == c:
			continue
		var d := (c.global_position - o.global_position) * Vector3(1, 0, 1)
		if d.length() < 2.6:
			s += d.normalized() * (1.0 - d.length() / 2.6)
	return s


## Personne n'entre de lui-même dans une bulle de Frein.
func contourner_frein(c: Coyote, v: Vector3) -> Vector3:
	for b in get_tree().get_nodes_in_group("bulles_frein"):
		var d: Vector3 = (b.global_position - c.global_position) * Vector3(1, 0, 1)
		if d.length() < 10.5 and d.length() > 1.0 and d.dot(v) > 0.0:
			var t := d.normalized().cross(Vector3.UP)
			return (t * signf(t.dot(v) + 0.01) - d.normalized() * 0.4).normalized() * v.length()
	return v


# --- vie de la meute ------------------------------------------------------------------
func _physics_process(dt: float) -> void:
	if joueur == null:
		return
	var r := get_parent() as Region
	var dedans: bool = r != null and r.salle != null and r.salle.code == code_salle and joueur.actif
	if phase in [Phase.ABSENTE, Phase.FINIE]:
		_absence += dt
		if dedans and _absence > retour:
			_arriver(r)
		return
	_hors = 0.0 if dedans else _hors + dt
	if _hors > 25.0:
		_dissoudre()
		return
	_t -= dt
	_attaque -= dt
	var f := -joueur.camera.global_basis.z * Vector3(1, 0, 1)
	if f.length() > 0.05:
		_regard = _regard.slerp(f.normalized(), 1.0 - exp(-2.2 * dt)).normalized() if _regard.dot(f.normalized()) > -0.99 else f.normalized()
	_qui_est_vise(dt)
	_tic -= dt
	if _tic <= 0.0:
		_tic = 0.12
		_penser(0.12, _hors > 1.5)


func _arriver(r: Region) -> void:
	if not joueur.au_sol():
		return
	phase = Phase.GUET
	_t = 4.5
	_attaque = 2.0
	_hors = 0.0
	_regard = (-joueur.camera.global_basis.z * Vector3(1, 0, 1)).normalized()
	_depart = nombre
	for i in nombre:
		var c := Coyote.new()
		c.meute = self
		c.adresse = minf(0.85, 0.6 + 0.08 * mefiance)
		c.tombe.connect(_perdu)
		var p := point_libre(17.0, 26.0, true)
		get_parent().add_child(c)
		c.global_position = p + Vector3(0, 0.1, 0)
		c.reset_physics_interpolation()
		c.but = p
		_betes.append(c)
	_hurler()
	r.hud.objectif("Une meute\nSurveille ton dos")


func _dissoudre() -> void:
	for c in _betes:
		c.queue_free()
	_betes.clear()
	phase = Phase.ABSENTE
	# partie sans être vaincue : elle sera là au prochain passage
	_absence = retour - 10.0


func _hurler() -> void:
	if _betes.is_empty():
		return
	hurle = _betes.pick_random()
	hurle.dire("hurle%d" % randi_range(1, 2), 8.0, 3.4)
	await get_tree().create_timer(3.8).timeout
	hurle = null


func _qui_est_vise(dt: float) -> void:
	var f := -joueur.camera.global_basis.z
	var mieux: Coyote = null
	var amin := 0.13
	for c in _betes:
		var a := f.angle_to(c.centre() - oeil())
		if a < amin:
			amin = a
			mieux = c
	_t_visee = _t_visee + dt if mieux == _visee and mieux != null else 0.0
	_visee = mieux


func _penser(dt: float, parti: bool) -> void:
	# Soren s'est perché : inutile de rester au pied à se faire tirer dessus
	var bas := 99.0
	for c in _betes:
		bas = minf(bas, c.global_position.y)
	var r := rayon(joueur.global_position + Vector3(0, 0.3, 0), joueur.global_position - Vector3(0, 30, 0))
	var sur_sable: bool = not r.is_empty() and r.collider.name == "Desert"
	_perche = _perche + dt if joueur.global_position.y > bas + 2.2 and not sur_sable else 0.0
	if phase == Phase.CHASSE and not _betes.is_empty():
		_causer(dt)
	match phase:
		Phase.GUET:
			_garder_distance(20.0, false)
			if _t <= 0.0 or _proche() < 9.0:
				phase = Phase.CHASSE
		Phase.CHASSE:
			if parti:
				_garder_distance(22.0, false)
			elif _perche > 1.2:
				phase = Phase.SIEGE
				_t = 0.0
			else:
				_encercler(dt)
		Phase.REPLI:
			_garder_distance(21.0, true)
			if _t <= 0.0:
				phase = Phase.CHASSE
				_attaque = 1.2
				if randf() < 0.6:
					_hurler()
		Phase.SIEGE:
			_assieger()
			if _perche <= 0.0:
				phase = Phase.CHASSE
				_attaque = randf_range(0.6, 1.2)


## Ils se parlent : un grognement sourd quand l'un d'eux est tout près, un jappement pour se situer sinon.
func _causer(dt: float) -> void:
	_cause -= dt
	if _cause > 0.0:
		return
	_cause = randf_range(3.5, 12.0)
	var c: Coyote = _betes.pick_random()
	if c.occupe() or c.parle():
		return
	if c.global_position.distance_to(joueur.global_position) < 11.0:
		c.dire("grogne%d" % randi_range(1, 2), -1.0, 0.9)
	else:
		c.dire("jappe%d" % randi_range(1, 4), -4.0, 0.35, 1.06)


func _proche() -> float:
	var d := 99.0
	for c in _betes:
		d = minf(d, c.global_position.distance_to(joueur.global_position))
	return d


func _placer(c: Coyote, p: Vector3, presse: bool) -> void:
	p.x = clampf(p.x, global_position.x - demi_zone.x, global_position.x + demi_zone.x)
	p.z = clampf(p.z, global_position.z - demi_zone.y, global_position.z + demi_zone.y)
	c.but = p
	c.presse = presse


func _garder_distance(d: float, presse: bool) -> void:
	for i in _betes.size():
		var c := _betes[i]
		var n := ((c.global_position - joueur.global_position) * Vector3(1, 0, 1)).normalized()
		_placer(c, joueur.global_position + n.rotated(Vector3.UP, 0.25 * (1.0 if i % 2 == 0 else -1.0)) * d, presse)


## Le plus proche du regard sert de leurre. Les autres se partagent le dos de Soren.
func _encercler(dt: float) -> void:
	_tour += dt * 0.25
	_rayon_ronde = move_toward(_rayon_ronde, 9.0, dt * 0.8)
	var jp := joueur.global_position
	var angle := func(c: Coyote) -> float:
		return fposmod(_regard.signed_angle_to((c.global_position - jp) * Vector3(1, 0, 1), Vector3.UP), TAU)
	var ordre := _betes.duplicate()
	ordre.sort_custom(func(a, b): return angle.call(a) < angle.call(b))
	var leurre: Coyote = null
	var amin := 9.0
	for c in ordre:
		var a: float = angle.call(c)
		a = minf(a, TAU - a)
		if a < amin:
			amin = a
			leurre = c
	if ordre.size() > 1:
		ordre.erase(leurre)
		var s := 1.0 if angle.call(leurre) < PI else -1.0
		_placer(leurre, jp + _regard.rotated(Vector3.UP, s * (0.45 + 0.2 * sin(_tour * 3.0))) * (_rayon_ronde + 3.0), false)
	for i in ordre.size():
		var u := 0.5 if ordre.size() == 1 else float(i) / (ordre.size() - 1)
		var a := lerpf(1.95, TAU - 1.95, u) + 0.15 * sin(_tour * 2.0 + i)
		_placer(ordre[i], jp + _regard.rotated(Vector3.UP, a) * _rayon_ronde, true)
	_lancer_attaque(dt, leurre if _betes.size() > 1 else null)


func _lancer_attaque(dt: float, leurre: Coyote) -> void:
	var en_cours := 0
	for c in _betes:
		if c.etat in [Coyote.Etat.APPROCHE, Coyote.Etat.TAPI, Coyote.Etat.BOND]:
			en_cours += 1
	var place := 2 if _betes.size() >= 4 and (joueur.energie < joueur.energie_max * 0.45 or mefiance > 1) else 1
	if _attaque > 0.0 or en_cours >= place:
		return
	_sans_dos += dt
	var choix: Coyote = null
	var note := -99.0
	for c in _betes:
		if c.occupe() or c == leurre and _betes.size() > 2:
			continue
		var d := c.global_position.distance_to(joueur.global_position)
		var a := ecart_regard(c.global_position)
		# il attend d'être hors de vue, sauf si Soren tourne sur lui-même depuis trop longtemps
		if d > 16.0 or (a < 1.15 and _sans_dos < 3.5):
			continue
		var k := a * 2.0 - d * 0.12 + (0.8 if joueur.charge > 0.2 else 0.0)
		if k > note:
			note = k
			choix = c
	if choix == null:
		return
	_sans_dos = 0.0
	choix.attaquer()
	if leurre and leurre != choix and not leurre.occupe():
		leurre.feinter()
	_attaque = randf_range(1.5, 2.6) - 0.12 * mini(mefiance, 4)
	_rayon_ronde = randf_range(11.0, 14.0)


func _assieger() -> void:
	if _t > 0.0:
		return
	_t = 1.6
	for c in _betes:
		if c.occupe() or (c.global_position.distance_to(joueur.global_position) > 8.0 and not libre(oeil(), c.centre())):
			continue
		var p := abri(c)
		var n := ((c.global_position - joueur.global_position) * Vector3(1, 0, 1)).normalized()
		_placer(c, p if p != Vector3.INF else joueur.global_position + n * 24.0, true)


func _perdu(c: Coyote) -> void:
	_betes.erase(c)
	if hurle == c:
		hurle = null
	joueur.energie = minf(joueur.energie_max, joueur.energie + 8.0)
	if _betes.is_empty():
		_finir("Meute vaincue.")
	elif _betes.size() == 1 and _depart >= 3:
		_betes[0].fuir()
	else:
		phase = Phase.REPLI
		_t = randf_range(1.8, 3.0)


func parti(c: Coyote) -> void:
	_betes.erase(c)
	if _betes.is_empty():
		mefiance += 1
		_finir("Le dernier s'est enfui. Il préviendra les autres.")


func _finir(texte: String) -> void:
	phase = Phase.FINIE
	_absence = 0.0
	joueur.message.emit(texte, 3.0)
	var r := get_parent() as Region
	if r and r.salle:
		r._objectif()
