class_name Traqueuse
extends AnimatableBody3D
## La Couveuse, chez elle. Personne ne la bat : les tirs glissent sur elle, le Frein la tient à peine une seconde.
## Elle n'y voit presque rien, mais elle entend : les pas pressés, les sauts, les tirs. Elle nage sous la braise jusqu'au bruit, sort, et écoute. Si Soren ne bouge plus, elle s'en va. S'il fait du bruit, elle mord.
## Un gong l'appelle toujours plus fort que lui. Dans le canyon, elle le suit : il n'y a plus qu'à courir.
## L'origine est au niveau de la braise, sous elle ; l'avant est vers +z. Le dessin est le nœud « couveuse » (outils/forges_bete.py, shaders/couveuse.gdshader).

enum Etat { DORT, SECOUE, REVEIL, NAGE, VIENT, SORT, ECOUTE, MORD, PLONGE, FUITE, COINCE }
const ECH := 1.25
const AVANT := 20.0               # de son milieu à sa gueule
const ALLONGE := 4.3              # à combien de mètres de la gueule on est mordu
const EVEIL := "fl_eveil"
const FUI := "fl_fuite"
const LENT := 6.0
const VITE := 15.0
@export var niveau := -36.0
## Où elle peut nager : une grille de cases, 1 si la braise est libre.
@export var origine := Vector2.ZERO
@export var grille := Vector2i(10, 10)
@export var pas := 3.0
@export var cases := PackedByteArray()
## Arrivé là, Soren l'a traversée sans la réveiller : elle ouvre l'œil.
@export var ilot := Vector3.ZERO
@export var debut_fuite := Vector3.ZERO
@export var porte := Vector3.ZERO
@export var abri := Vector3.ZERO
## Dans la base des pirates, elle est déjà réveillée.
@export var reveillee := false
var etat := Etat.DORT
var _t := 0.0
var _p := Vector2.ZERO
var _lacet := 0.0
var _fond := -1.1                 # hauteur de son corps par rapport à la braise
var _penche := 0.0
var _recul := 0.0
var _ouie := 0.0
var _cible := Vector3.ZERO
var _pour_gong := false
var _poste := Vector2.ZERO
var _route := PackedVector2Array()
var _trace := 0.0
var _oeil := 0.0
var _colere := 0.0
var _gueule := 0.0
var _tete := Vector2.ZERO
var _pattes := Vector2.ZERO
var _souffle := 0.0
var _frein := 0.0
var _mordu := false
var _repos := 0.0
var _air := false
var _vy := 0.0
var _dit_tir := false
var _prete := false
var _sent := false
var _soren := true                 # le dernier bruit venait de lui
var _corne := false                # un gong, elle l'écoute ; une corne, elle la fait taire
var _suivante := Vector3.ZERO
var _festin := 0                   # combien de fois elle a remordu sans replonger
var _rage := []                    # les cornes qui hurlent, à faire taire une par une
var _lit := Transform3D.IDENTITY
var _grille := AStarGrid2D.new()
var _dos: StaticBody3D
var _mat: ShaderMaterial
var _lac: ShaderMaterial
var _region: Region
var _nage_bruit: AudioStreamPlayer3D


func _ready() -> void:
	_region = get_parent()
	sync_to_physics = false
	collision_layer = 4
	collision_mask = 0
	add_to_group("traqueuse")
	add_to_group("oreilles")
	add_to_group("freinable")
	add_to_group("scannables")
	_lit = global_transform
	_mat = $couveuse.material_override
	_lac = _region.get_node("Decor/feu_lac").material_override
	for q in [[Vector3(0, 3.2, 16.5), 3.9], [Vector3(0, 2.5, 3.0), 7.0], [Vector3(0, 2.0, -7.0), 7.5]]:
		var f := CollisionShape3D.new()
		f.shape = SphereShape3D.new()
		f.shape.radius = q[1]
		f.position = q[0]
		add_child(f)
	# endormie, on marche sur son dos : sa vraie forme, immobile
	_dos = StaticBody3D.new()
	_dos.top_level = true
	var g := CollisionShape3D.new()
	var s := ConcavePolygonShape3D.new()
	var tri: PackedVector3Array = $couveuse.mesh.get_faces()
	for i in tri.size():
		tri[i] *= ECH
	s.set_faces(tri)
	s.backface_collision = true
	g.shape = s
	_dos.add_child(g)
	add_child(_dos)
	_dos.global_transform = _lit
	_grille.region = Rect2i(Vector2i.ZERO, grille)
	_grille.cell_size = Vector2(pas, pas)
	_grille.offset = origine + Vector2(pas, pas) * 0.5
	_grille.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	_grille.update()
	for i in cases.size():
		if cases[i] == 0:
			_grille.set_point_solid(Vector2i(i % grille.x, i / grille.x), true)
	_nage_bruit = AudioStreamPlayer3D.new()
	_nage_bruit.stream = Sons.boucle("fournaise")
	_nage_bruit.pitch_scale = 0.6
	_nage_bruit.unit_size = 12.0
	_nage_bruit.max_distance = 70.0
	_nage_bruit.volume_db = -60.0
	add_child(_nage_bruit)
	_nage_bruit.play.call_deferred()
	(_region.get_node("Joueur") as Joueur).mort.connect(_apres_mort)
	_poser_lit()


func _eveillee() -> bool:
	return reveillee or _region.fait(EVEIL)


func _poser_lit() -> void:
	_p = Vector2(_lit.origin.x, _lit.origin.z)
	_lacet = _lit.basis.get_euler().y
	_fond = -1.1
	_penche = 0.0
	_passer(Etat.DORT, 0.0)
	collision_layer = 0
	_dos.process_mode = Node.PROCESS_MODE_INHERIT
	_dos.collision_layer = 1
	_ouie = 0.0


## Réveillée pour de bon : elle rôde au fond du lac.
func _partir() -> void:
	_dos.collision_layer = 0
	_fond = -16.0
	_ouie = 0.0
	var j := _region.joueur.global_position
	var loin := 0.0
	for i in 40:
		var c := _libre(Vector2(j.x, j.z) + Vector2.from_angle(i * 2.4) * 46.0)
		var d := c.distance_to(Vector2(j.x, j.z))
		if d > loin and d < 70.0:
			loin = d
			_p = c
	_passer(Etat.NAGE, 0.0)


func _apres_mort() -> void:
	_ouie = 0.0
	if not _eveillee():
		if etat != Etat.DORT:
			_poser_lit()
	elif etat != Etat.DORT:
		_partir()


func _passer(e: Etat, t: float) -> void:
	etat = e
	_t = t


# ------------------------------------------------------------------ ce qu'elle entend

## La visière montre ce nombre : de 0, elle n'entend rien, à 1, elle arrive.
func alerte() -> float:
	return 1.0 if etat in [Etat.VIENT, Etat.SORT, Etat.MORD, Etat.FUITE, Etat.SECOUE] else clampf(_ouie, 0.0, 1.0)


func entendre(p: Vector3, force: float) -> void:
	if force >= 0.95 or p.distance_to(global_position) > 110.0:
		return
	_ouie += force * 0.95
	if not _pour_gong:
		_cible = p
		_soren = p.distance_to(_region.joueur.global_position) < 3.0


## Un pirate qui tire, qui court ou qui crie : elle s'en moque, de savoir qui c'est.
func entendre_autre(p: Vector3, force: float) -> void:
	if etat == Etat.DORT or _pour_gong or p.distance_to(global_position) > 110.0:
		return
	_ouie += force
	_cible = p
	_soren = false


## Toutes les cornes en même temps : elle va les faire taire, l'une après l'autre, et casse tout sur son passage.
func rager(l: Array) -> void:
	_rage = l.duplicate()
	_ouie = 0.0


## Un gong : elle laisse tout.
func appeler(p: Vector3, mord := false) -> void:
	if etat in [Etat.DORT, Etat.SECOUE, Etat.REVEIL, Etat.FUITE, Etat.COINCE, Etat.MORD]:
		return
	_pour_gong = true
	_corne = mord
	_cible = p
	_ouie = 0.0
	_aller(p)


func _ecouter(dt: float) -> void:
	var j := _region.joueur
	_entendre_courir(dt)
	_ouie = clampf(_ouie - dt * 0.15, 0.0, 1.5)
	if not j.actif or j.invulnerable > 0.6:
		return
	var v := Vector2(j.velocity.x, j.velocity.z).length()
	if etat == Etat.DORT:
		# endormie, elle sent surtout ce qui marche sur elle
		var touche := false
		for i in j.get_slide_collision_count():
			touche = touche or j.get_slide_collision(i).get_collider() == _dos
		dt *= 1.6 if touche else 0.4
		_sent = touche
	var croute: bool = j.global_position.y < niveau + 0.6
	if j.au_sol():
		if _air and _vy < -5.0:
			_soren = true
			_ouie += 0.26 * (1.6 if croute else 1.0) * (0.35 if etat == Etat.DORT and not _sent else 1.0)
			_cible = j.global_position
		if v > 8.6:
			_ouie += dt * 0.62
		elif v > 5.2:
			_ouie += dt * (0.55 if croute else 0.17)
		if v > 5.2 and not _pour_gong:
			_cible = j.global_position
			_soren = true
		_air = false
	else:
		_air = true
		_vy = j.velocity.y


## Les pirates marchent sans bruit. Ceux qui courent, non.
func _entendre_courir(dt: float) -> void:
	if etat == Etat.DORT or _pour_gong and etat != Etat.MORD:
		return
	for p in get_tree().get_nodes_in_group("pirates"):
		if p is Pirate and Vector2(p.velocity.x, p.velocity.z).length() > 3.1 and p.global_position.distance_to(global_position) < 70.0:
			_ouie += dt * 0.34
			_suivante = p.global_position
			if etat != Etat.MORD:
				_cible = _suivante
				_soren = false


## Elle sort : ceux qui la voient perdent la tête, et les planches autour d'elle coulent.
func _surgir() -> void:
	for p in get_tree().get_nodes_in_group("pirates"):
		if p is Pirate and p.global_position.distance_to(gueule()) < 32.0:
			p.fuir_la_bete(gueule())
	_ecraser(11.0)


func _ecraser(r: float) -> void:
	var a := to_global(Vector3(0, 0, -9))
	var b := to_global(Vector3(0, 0, 17))
	for q: DalleBraise in get_tree().get_nodes_in_group("dalles_braise"):
		if q.boite != Vector3.ZERO:
			var c := Geometry3D.get_closest_point_to_segment(q.global_position, a, b)
			if Vector2(c.x - q.global_position.x, c.z - q.global_position.z).length() < r * 0.72:
				q.couler()


# ------------------------------------------------------------------ nager

func _case(p: Vector2) -> Vector2i:
	return Vector2i(((p - origine) / pas).floor()).clamp(Vector2i.ZERO, grille - Vector2i.ONE)


## La case libre la plus proche.
func _libre(p: Vector2) -> Vector2:
	var c := _case(p)
	if not _grille.is_point_solid(c):
		return _grille.get_point_position(c)
	for r in range(1, 14):
		var mieux := Vector2.INF
		for x in range(-r, r + 1):
			for y in range(-r, r + 1):
				if maxi(absi(x), absi(y)) != r:
					continue
				var q := c + Vector2i(x, y)
				if _grille.is_in_boundsv(q) and not _grille.is_point_solid(q):
					var w := _grille.get_point_position(q)
					if mieux == Vector2.INF or w.distance_to(p) < mieux.distance_to(p):
						mieux = w
		if mieux != Vector2.INF:
			return mieux
	return _p


## D'où elle peut atteindre ce point : à peu près sa longueur, de la braise libre jusque-là.
func _choisir_poste(p: Vector3) -> Vector2:
	var c := Vector2(p.x, p.z)
	var mieux := Vector2.INF
	var note := 1e9
	for i in 28:
		var a := i * TAU / 28.0
		for r: float in [27.0, 30.0, 23.0]:
			var q := c + Vector2.from_angle(a) * r
			var k := _case(q)
			if _grille.is_point_solid(k) or _grille.get_point_position(k).distance_to(q) > pas:
				continue
			var bouche := 0
			for s in range(1, 5):
				if _grille.is_point_solid(_case(c.lerp(q, s / 5.0))):
					bouche += 1
			var n := q.distance_to(_p) * 0.35 + absf(r - 27.0) * 1.2 + bouche * bouche * 2.5
			if n < note:
				note = n
				mieux = q
	return mieux if mieux != Vector2.INF else _libre(c)


func _aller(p: Vector3) -> void:
	_poste = _choisir_poste(p)
	_trace = 0.0
	_passer(Etat.VIENT, 14.0)


func _nager(but: Vector2, allure: float, vire: float, dt: float) -> float:
	_trace -= dt
	if _trace <= 0.0:
		_trace = 0.45
		_route = _grille.get_point_path(_case(_libre(_p)), _case(_libre(but)))
	var vers := but
	for i in _route.size():
		if _route[i].distance_to(_p) > 6.5:
			vers = _route[i]
			if i > 2 or _route[i].distance_to(_p) > 9.0:
				break
	var d := vers - _p
	if d.length() > 0.5:
		var ecart := angle_difference(_lacet, atan2(d.x, d.y))
		_lacet += clampf(ecart, -vire * dt, vire * dt)
		allure *= clampf(1.15 - absf(ecart) * 0.75, 0.18, 1.0)
	_p += Vector2(sin(_lacet), cos(_lacet)) * minf(allure * dt, _p.distance_to(but))
	return _p.distance_to(but)


func _tourner(vers: Vector3, vire: float, dt: float) -> float:
	var d := Vector2(vers.x, vers.z) - _p
	var ecart := angle_difference(_lacet, atan2(d.x, d.y))
	_lacet += clampf(ecart, -vire * dt, vire * dt)
	return absf(ecart)


func gueule() -> Vector3:
	return to_global(Vector3(0, 2.0 + _tete.y * 9.0, AVANT - 1.0))


func centre() -> Vector3:
	return to_global(Vector3(0, 3.5, 12.0))


# ------------------------------------------------------------------ vivre

func _physics_process(dt: float) -> void:
	if not _prete:
		# la partie vient d'être relue : dort-elle encore ?
		_prete = true
		if not reveillee and _region.fait("fb_alerte"):
			# elle a suivi les cornes : le lac est vide
			_dos.collision_layer = 0
			_lac.set_shader_parameter("bete", Vector3.ZERO)
			queue_free()
			return
		if _eveillee():
			_partir()
	_frein -= dt
	var d := dt * (0.3 if _frein > 0.0 else 1.0)
	_t -= d
	_repos -= d
	var j := _region.joueur
	var jp := j.global_position
	_ecouter(dt)
	var oeil := 1.0
	var colere := 0.35
	var bouche := 0.0
	var fond := -10.4
	var penche := 0.0
	var tete := Vector2.ZERO
	var regarde := to_local(Vector3(_cible.x, _cible.y + 1.0, _cible.z))
	var vise := Vector2(clampf(atan2(regarde.x, maxf(regarde.z - 7.5, 2.0)), -0.55, 0.55), clampf(atan2(regarde.y - 3.4, maxf(regarde.z - 8.0, 4.0)), -0.2, 0.5))
	match etat:
		Etat.DORT:
			oeil = 0.0
			colere = clampf(_ouie, 0.0, 1.0) * 0.8
			fond = -1.1
			var dessus := Vector2(jp.x - _p.x, jp.z - _p.y).length() < 27.0 and jp.y < niveau + 22.0
			if not dessus:
				_ouie = minf(_ouie, 0.4)
			elif _ouie > 0.62:
				oeil = 0.35
			if _ouie >= 1.0 and dessus:
				_passer(Etat.SECOUE, 1.5)
				Sons.jouer("couveuse_cri", 0.0, 1.0)
				j.secouer(0.6)
				_region.hud.dire("Elle t'a entendu.", 3.0)
			elif jp.distance_to(ilot) < 5.0 and not _region.fait(EVEIL):
				_region.faire(EVEIL)
				_passer(Etat.REVEIL, 6.4)
		Etat.SECOUE:
			colere = 1.6
			fond = -1.1 + 0.8 * sin(_t * 17.0) * smoothstep(0.0, 0.6, _t)
			if _t < 0.7:
				_dos.collision_layer = 0
				fond = -16.0
			if _t <= 0.0:
				_plouf()
				_passer(Etat.PLONGE, 9.0)
		Etat.REVEIL:
			# il est passé : elle ouvre l'œil, le cherche, et s'en va sans bruit
			fond = -1.1 if _t > 2.2 else -16.0
			colere = 0.8
			_cible = jp
			if _t < 4.6 and _t > 2.0:
				tete = Vector2(clampf(vise.x * 1.5, -0.5, 0.5), 0.16)
			if _t + d > 4.6 and _t <= 4.6:
				Sons.jouer_ici("couveuse", centre(), 8.0, 0.8)
			if _t + d > 2.2 and _t <= 2.2:
				_dos.collision_layer = 0
				_plouf()
			if _t <= 0.0:
				_region.hud.dire("Le rocher est parti. Il t'écoute, maintenant.", 5.0)
				_passer(Etat.NAGE, 0.0)
		Etat.NAGE:
			if not _rage.is_empty():
				var c: Vector3 = _rage.pop_front()
				_pour_gong = true
				_corne = true
				_cible = c
				_ouie = 0.0
				_aller(c)
			if _t <= 0.0 or _nager(_poste, LENT, 0.55, d) < 5.0:
				_t = randf_range(12.0, 20.0)
				_poste = _libre(Vector2(jp.x, jp.z) + Vector2.from_angle(randf() * TAU) * randf_range(26.0, 48.0))
			if _ouie >= 1.0:
				_ouie = 0.25
				_pour_gong = false
				Sons.jouer_ici("couveuse", centre(), 6.0, 1.15)
				_aller(_cible)
			_fuite(jp)
		Etat.VIENT:
			colere = 0.9
			fond = -8.8
			var reste := _nager(_poste, VITE, 1.7, d)
			if not _pour_gong and _cible.distance_to(Vector3(_poste.x, _cible.y, _poste.y)) > 34.0:
				_poste = _choisir_poste(_cible)
			if reste < 4.0 or _t <= 0.0:
				if _tourner(_cible, 2.0, d) < 0.14 or _t <= -3.0:
					_passer(Etat.SORT, 1.1)
					_plouf()
			_fuite(jp)
		Etat.SORT:
			fond = -0.2
			penche = -0.15
			colere = 1.0
			tete = vise
			_tourner(_cible, 0.9, d)
			if _t <= 0.0:
				_ouie = 0.0
				_mordu = false
				_festin = 0
				_surgir()
				_passer(Etat.ECOUTE, 9.0 if _pour_gong else 4.6)
				Sons.jouer_ici("couveuse", gueule(), 8.0, 0.9)
		Etat.ECOUTE:
			fond = -0.2 + 0.25 * sin(_t * 1.6)
			penche = -0.15
			tete = vise + Vector2(0.16 * sin(_t * 1.25), 0.05 * sin(_t * 2.1))
			if _pour_gong:
				# elle écoute, la tête basse, l'œil à demi fermé
				tete = Vector2(vise.x + 0.06 * sin(_t * 0.8), vise.y - 0.12)
				oeil = 0.45
				colere = 0.1
			elif _ouie > 0.16:
				if _soren:
					_cible = jp
				_passer(Etat.MORD, 1.55)
				Sons.jouer_ici("couveuse_cri", gueule(), 6.0, 1.25)
			if _pour_gong and _corne and _t < 6.6:
				# cette corne-là, elle la fait taire
				_soren = false
				_passer(Etat.MORD, 1.55)
				Sons.jouer_ici("couveuse_cri", gueule(), 6.0, 1.1)
			elif _t <= 0.0:
				_pour_gong = false
				_ouie = 0.0
				_passer(Etat.PLONGE, 1.8)
				_plouf()
			elif _pour_gong and _ouie > 1.1:
				_pour_gong = false
				_ouie = 0.3
				_aller(jp)
		Etat.MORD:
			fond = 1.2
			penche = -0.20
			colere = 1.5
			tete = vise
			_mordre(jp, d, 1.55, 0.95, 0.72)
			if _t <= 0.0 and not _soren and _festin < 3 and _ouie > 0.25 and Vector2(_suivante.x - _p.x, _suivante.z - _p.y).length() < 36.0:
				# ça court encore autour d'elle : elle remord
				_festin += 1
				_cible = _suivante
				_ouie = 0.0
				_mordu = false
				_pour_gong = false
				_passer(Etat.MORD, 1.75)
				Sons.jouer_ici("couveuse_cri", gueule(), 4.0, 1.35)
			elif _t <= 0.0:
				_ouie = 0.0
				_pour_gong = false
				_passer(Etat.PLONGE, 2.0)
				_plouf()
		Etat.PLONGE:
			fond = -16.0
			_recul = move_toward(_recul, 0.0, d * 6.0)
			_p -= Vector2(sin(_lacet), cos(_lacet)) * d * 3.0
			if _t <= 0.0:
				if _eveillee():
					_passer(Etat.NAGE, 0.0)
				elif jp.distance_to(_lit.origin) > 30.0 or jp.y > niveau + 2.5 and absf(jp.x - _lit.origin.x) > 19.0:
					_p = Vector2(_lit.origin.x, _lit.origin.z)
					_lacet = _lit.basis.get_euler().y
					_ouie = 0.0
					_passer(Etat.DORT, 0.0)
					_dos.collision_layer = 1
				else:
					_t = 1.0
		Etat.FUITE:
			# elle le suit à la trace : jamais loin, jamais tout de suite dessus
			_cible = jp
			fond = -2.0
			penche = -0.09
			colere = 1.3
			tete = vise
			bouche = 0.25 + 0.2 * sin(Time.get_ticks_msec() * 0.006)
			var loin := gueule().distance_to(jp)
			if _repos <= 0.0 and loin < 8.5 and _t <= 0.0:
				_t = 1.05
				_mordu = false
				Sons.jouer_ici("couveuse_cri", gueule(), 4.0, 1.4)
			if _t > 0.0:
				_mordre(jp, d, 1.05, 0.55, 0.36)
				_nager(Vector2(jp.x, jp.z), 4.0, 1.6, d)
				if _t - d <= 0.0:
					_repos = 1.7
			else:
				_nager(Vector2(jp.x, jp.z), clampf(loin * 0.72, 6.2, 14.5) if _repos <= 0.0 else 5.0, 2.0, d)
			if Engine.get_physics_frames() % 15 == 0:
				# tout ce qu'elle laisse derrière elle coule
				for q: DalleBraise in get_tree().get_nodes_in_group("dalles_braise"):
					if q.casse and q.global_position.distance_to(global_position) < 13.0 and q.global_position.distance_to(jp) > 5.0:
						q.couler()
			if jp.distance_to(abri) < 9.5 or jp.x > porte.x + 3.0 and jp.distance_to(abri) < 24.0:
				_region.faire(FUI)
				_passer(Etat.COINCE, 11.0)
				_mordu = false
		Etat.COINCE:
			# la fente est trop étroite : elle cogne, elle regarde, elle renonce
			_cible = jp
			var q := Vector2(porte.x - 23.5, porte.z + 0.5)
			if _t > 9.0:
				_nager(q, 13.0, 2.4, d)
				_tourner(porte, 1.6, d)
				fond = -1.2
				_t = maxf(_t, 9.0) if _p.distance_to(q) > 4.5 and _t < 9.3 and not _mordu else _t
			else:
				if not _mordu:
					_mordu = true
					Sons.jouer("couveuse_cri", 3.0, 0.95)
					Sons.jouer_ici("presse", porte, 8.0, 0.4)
					j.secouer(0.9)
					Etincelles.creer(_region, porte + Vector3(-3, 3, 0), Color("6a5a60"), 40, 9.0, 0.28)
				_p = _p.move_toward(q, d * 4.0)
				_tourner(porte, 1.6, d)
				fond = -0.9
				penche = -0.05
				colere = lerpf(0.2, 1.5, smoothstep(3.0, 8.0, _t))
				bouche = 0.55 * smoothstep(7.0, 8.4, _t)
				tete = Vector2(vise.x * 0.8 + 0.1 * sin(_t * 1.1), vise.y)
				if _t <= 1.6:
					fond = -16.0
					if _t + d > 1.6:
						_plouf()
						_region.hud.dire("Trop étroit pour elle. Elle attend un peu, puis elle s'en va.", 5.0)
			if _t <= 0.0:
				_ouie = 0.0
				_passer(Etat.NAGE, 0.0)
	# ------------------------------------------------------------ le corps suit
	var k := 1.0 - exp(-d * (3.4 if fond > _fond else 1.9))
	_fond = lerpf(_fond, fond, k)
	_penche = lerpf(_penche, penche, 1.0 - exp(-d * 4.0))
	_oeil = move_toward(_oeil, oeil, d * 1.8)
	_colere = move_toward(_colere, colere, d * 2.2)
	if etat != Etat.MORD and not (etat == Etat.FUITE and _t > 0.0):
		_gueule = move_toward(_gueule, bouche, d * 3.0)
		_recul = move_toward(_recul, 0.0, d * 5.0)
		_pattes = _pattes.move_toward(Vector2.ZERO, d * 2.0)
	_tete = _tete.lerp(tete, 1.0 - exp(-d * 4.5))
	if etat in [Etat.NAGE, Etat.VIENT, Etat.FUITE, Etat.PLONGE]:
		# elle brasse, une patte après l'autre
		var b := Time.get_ticks_msec() * 0.001 * (5.0 if etat != Etat.NAGE else 2.0)
		_pattes = Vector2(maxf(0.0, sin(b)), maxf(0.0, -sin(b))) * 0.5
	var av := Vector2(sin(_lacet), cos(_lacet)) * _recul
	collision_layer = 4 if _fond > -5.0 and etat != Etat.DORT else 0
	global_transform = Transform3D(Basis(Vector3.UP, _lacet) * Basis(Vector3.RIGHT, _penche), Vector3(_p.x + av.x, niveau + _fond, _p.y + av.y))


## La morsure : elle recule en ouvrant la gueule (jusqu'à « part »), se jette, et referme (à « ferme »).
func _mordre(jp: Vector3, d: float, duree: float, part: float, ferme: float) -> void:
	if _t > part:
		_gueule = move_toward(_gueule, 1.0, d * 3.6)
		_recul = move_toward(_recul, -2.2, d * 7.0)
		_pattes = _pattes.move_toward(Vector2(0.9, 0.9), d * 4.0)
		if etat == Etat.MORD:
			if _soren:
				_cible = _cible.lerp(jp, minf(1.0, d * 3.0))
			_tourner(_cible, 0.8 if _soren else 1.7, d)
	elif _t > ferme:
		_recul = move_toward(_recul, 7.5, d * 46.0)
		_pattes = _pattes.move_toward(Vector2(-0.15, -0.15), d * 12.0)
	else:
		_gueule = move_toward(_gueule, 0.0, d * 12.0)
		if not _mordu:
			_mordu = true
			_claquer(jp)
		if _t < ferme - 0.3:
			_recul = move_toward(_recul, 0.0, d * 9.0)


func _claquer(jp: Vector3) -> void:
	var g := gueule()
	Sons.jouer_ici("couveuse_mord", g, 8.0, 1.0)
	_region.joueur.secouer(0.55)
	Etincelles.creer(_region, g, Color("ff9a3c"), 34, 11.0, 0.2)
	for q: DalleBraise in get_tree().get_nodes_in_group("dalles_braise"):
		if Vector2(q.global_position.x - g.x, q.global_position.z - g.z).length() < 6.0:
			q.couler()
	_ecraser(9.0)
	for c: CorneBrume in get_tree().get_nodes_in_group("cornes"):
		if c.global_position.distance_to(g) < 7.0:
			c.casser()
	for p in get_tree().get_nodes_in_group("pirates"):
		if p is Pirate and p.global_position.distance_to(g) < 6.0:
			p.toucher(60.0, g)
	if jp.distance_to(g) < ALLONGE and _region.joueur.actif:
		_region.joueur.invulnerable = 0.0
		_region.joueur.blesser(30.0)
		_region.joueur.reapparaitre("Elle n'y voit rien. Elle t'a entendu." if etat != Etat.FUITE else "Ne t'arrête pas.")


func _plouf() -> void:
	Sons.jouer_ici("braise_plonge", global_position, 6.0, 0.9)
	var d := _region.joueur.global_position.distance_to(global_position)
	_region.joueur.secouer(0.4 * clampf(1.4 - d / 45.0, 0.0, 1.0))
	for i in 4:
		Etincelles.creer(_region, Vector3(_p.x + randf_range(-8, 8), niveau + 1.0, _p.y + randf_range(-8, 8)), Color("ff8a2c"), 22, 13.0, 0.3)


## Le long canyon : elle sort derrière lui, et la course commence.
func _fuite(jp: Vector3) -> void:
	if debut_fuite == Vector3.ZERO or _region.fait(FUI) or not _region.joueur.a_blindage or Vector2(jp.x - debut_fuite.x, jp.z - debut_fuite.z).length() > 9.0:
		return
	_p = _libre(Vector2(debut_fuite.x + 34.0, debut_fuite.z - 4.0))
	_lacet = atan2(jp.x - _p.x, jp.z - _p.y)
	_fond = -12.0
	_repos = 1.6
	_pour_gong = false
	_passer(Etat.FUITE, 0.0)
	Sons.jouer("couveuse_cri", 4.0, 0.9)
	_region.joueur.secouer(0.8)
	_plouf()
	_region.hud.dire("Cours.", 2.5)


func toucher(_n: float, p: Vector3) -> void:
	Sons.jouer_ici("ricoche", p, 0.0, 0.55)
	Etincelles.creer(_region, p, Color("ffcf8a"), 8, 6.0, 0.06)
	_ouie += 0.3
	if not _dit_tir:
		_dit_tir = true
		_region.hud.dire("Le tir n'a même pas laissé de trace.", 3.5)


func freiner(_duree: float) -> void:
	_frein = 0.9


func fiche() -> Array:
	return ["couveuse", "Couveuse", "Elle couvait bien avant les Forges. Rien ne l'entame, et le Frein la tient à peine. Elle n'y voit presque rien : elle écoute. Un gong la fait toujours venir."]


func _process(dt: float) -> void:
	var c := fmod(Time.get_ticks_msec() * 0.001 * (0.55 + 0.5 * _oeil), TAU)
	_souffle = sin(c) if c < PI * 0.5 else (1.0 if c < PI * 0.8 else cos((c - PI * 0.8) / 1.2))
	_mat.set_shader_parameter("souffle", _souffle * (0.4 if etat == Etat.DORT else 1.0))
	_mat.set_shader_parameter("ouvert", _oeil * (0.0 if fmod(Time.get_ticks_msec() * 0.001, 7.0) < 0.12 else 1.0))
	_mat.set_shader_parameter("colere", _colere)
	_mat.set_shader_parameter("gueule", _gueule)
	_mat.set_shader_parameter("tete", _tete)
	_mat.set_shader_parameter("pattes", _pattes)
	# la croûte se casse au-dessus d'elle : c'est comme ça qu'on la suit des yeux
	_lac.set_shader_parameter("bete", Vector3(_p.x, _p.y, 18.0 if _fond > -5.0 else 13.0))
	_nage_bruit.volume_db = lerpf(_nage_bruit.volume_db, 2.0 if etat in [Etat.VIENT, Etat.FUITE] else (-10.0 if etat == Etat.NAGE else -40.0), minf(1.0, dt * 2.0))
