class_name Nichee
extends Node3D
## Les bêtes de la falaise, vivantes. Chacune a son petit cerveau : elle se repose sur un perchoir, fait sa toilette, surveille Soren quand il approche,
## se gonfle, puis s'envole. Un tir en fait partir plusieurs. Elles tournent au-dessus du vide, et reviennent se poser quand la place est calme.
## Les petits restent au nid : ils réclament, et se cachent si on vient trop près. Aucune n'attaque : c'est leur falaise, pas la nôtre.

## Où elles se posent, et vers où elles regardent alors.
@export var perchoirs := PackedVector3Array()
@export var lacets := PackedFloat32Array()
## Où sont les petits : x, y, z, puis leur angle.
@export var petits := PackedFloat32Array()
## Les aiguilles de pierre à contourner : x, z, rayon, hauteur.
@export var dents := PackedFloat32Array()
@export var nombre := 13
@export var milieu := Vector3(0, 33, -4)
@export var rayon := 21.0
enum Etat { REPOS, GUET, GONFLE, VOL, RETOUR }
const POSES := ["vol_0", "vol_1", "vol_2", "vol_3", "perche_0", "perche_1", "perche_2", "perche_3"]
## L'ordre des poses dans un battement d'ailes.
const BATTEMENT := [3, 2, 1, 0, 1, 2]
const VITESSE := 9.0
const JOUR := Color(0.36, 0.33, 0.28)
var _mm: Array[MultiMesh] = []
var _pp: Array[MultiMesh] = []
var _b: Array[Dictionary] = []
var _q: Array[Dictionary] = []
var _j: Joueur
var _alarme := -1.0


func _ready() -> void:
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/flore.gdshader")
	for n: String in POSES:
		_mm.append(_semer(n, nombre, mat))
	for n: String in ["petit_0", "petit_1"]:
		_pp.append(_semer(n, petits.size() / 4, mat))
	for k in nombre:
		# la première est la mère du grand nid : trois fois plus grosse que les autres
		var pose := k < perchoirs.size() and (k == 0 or k % 4 != 3)
		var a := randf() * TAU
		_b.append({"etat": Etat.REPOS if pose else Etat.VOL, "perchoir": k if pose else -1, "p": perchoirs[k] if pose else milieu + Vector3(cos(a) * rayon, randf_range(-3, 8), sin(a) * rayon),
			"v": Vector3(-sin(a), 0, cos(a)) * VITESSE, "lacet": lacets[k] if pose else 0.0, "t": randf_range(1.0, 7.0), "aile": randf() * 6.0, "bat": 0.0, "e": 2.7 if k == 0 else randf_range(0.95, 1.35),
			"sens": 1.0 if k % 3 else -1.0, "r": rayon * randf_range(0.6, 1.15), "h": randf_range(-5.0, 9.0), "pose": 0, "peur": -1.0, "roulis": 0.0, "ennui": randf_range(6.0, 40.0)})
	for i in petits.size() / 4:
		_q.append({"p": Vector3(petits[i * 4], petits[i * 4 + 1], petits[i * 4 + 2]), "a": petits[i * 4 + 3], "t": randf() * 5.0, "sort": 1.0, "bec": 0, "cache": 0.0, "e": randf_range(0.9, 1.25)})


func _semer(n: String, combien: int, mat: Material) -> MultiMesh:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = load("res://scenes/region/nids_pieces/%s.res" % n)
	mm.instance_count = combien
	for k in combien:
		mm.set_instance_color(k, Color.WHITE)
	mm.visible_instance_count = 0
	var i := MultiMeshInstance3D.new()
	i.multimesh = mm
	i.material_override = mat
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	i.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	# elles bougent : on donne d'avance la place qu'elles occupent, pour qu'on ne les perde pas de vue
	i.custom_aabb = AABB(Vector3(-70, 0, -70), Vector3(140, 70, 140))
	add_child(i)
	return mm


## Combien se reposent, combien volent : pour les essais.
func compte() -> Dictionary:
	var d := {"posees": 0, "en_vol": 0}
	for b in _b:
		d["posees" if b.etat < Etat.VOL else "en_vol"] += 1
	return d


func _process(dt: float) -> void:
	if _j == null:
		_j = get_tree().get_first_node_in_group("joueur")
		if _j == null:
			return
	var soren := _j.global_position + Vector3(0, 1.2, 0)
	# un coup de canon : tout ce qui est perché autour prend peur, les plus proches d'abord
	if _j.bruit > 0.0 and _alarme <= 0.0:
		_alarme = 2.5
		for b in _b:
			var d := soren.distance_to(b.p)
			if b.etat < Etat.VOL and d < 46.0 and randf() < 0.85:
				b.peur = 0.05 + d * 0.022 + randf() * 0.3
	_alarme -= dt
	for mm in _mm + _pp:
		mm.visible_instance_count = 0
	for k in _b.size():
		var b := _b[k]
		if b.etat < Etat.VOL:
			_perchee(b, dt, soren)
		else:
			_voler(b, dt, soren)
		_montrer(k, b)
	for i in _q.size():
		_petit(i, _q[i], dt, soren)


# --- posée -----------------------------------------------------------------------------
func _perchee(b: Dictionary, dt: float, soren: Vector3) -> void:
	b.t -= dt
	var d: float = soren.distance_to(b.p + Vector3(0, b.e, 0))
	var large: float = 1.0 + 0.45 * (b.e - 1.0)
	if b.peur > 0.0:
		b.peur -= dt
		if b.peur <= 0.0:
			_envoler(b, soren)
			return
	# de temps en temps, elle repart faire un tour, sans raison
	b.ennui -= dt
	if d < 5.5 * large or b.ennui <= 0.0 or b.etat == Etat.GONFLE and b.t <= 0.0:
		_envoler(b, soren)
		return
	if d < 9.0 * large:
		if b.etat != Etat.GONFLE:
			b.etat = Etat.GONFLE
			b.t = randf_range(0.7, 1.6)
			Sons.jouer_ici("paille", b.p, -6.0, 0.8)
	elif d < 19.0 * large:
		if b.etat != Etat.GUET:
			b.etat = Etat.GUET
	elif b.etat != Etat.REPOS:
		b.etat = Etat.REPOS
		b.t = randf_range(1.0, 4.0)
	if b.etat == Etat.REPOS:
		if b.t <= 0.0:
			# elle dort debout, elle se lisse les plumes, elle change un peu de côté
			b.pose = 7 if b.pose != 7 and randf() < 0.45 else 4
			b.t = randf_range(1.5, 5.0)
			if randf() < 0.4:
				b.lacet += randf_range(-0.5, 0.5)
	else:
		var v: Vector3 = soren - b.p
		b.lacet = lerp_angle(b.lacet, atan2(v.x, v.z), 1.0 - exp(-dt * 4.0))
		b.pose = 5 if b.etat == Etat.GUET else 6


func _envoler(b: Dictionary, soren: Vector3) -> void:
	b.etat = Etat.VOL
	b.perchoir = -1
	b.peur = -1.0
	b.t = randf_range(14.0, 34.0)
	b.ennui = randf_range(14.0, 45.0)
	b.bat = 1.6
	var fuite: Vector3 = b.p - soren
	fuite.y = 0.0
	# vers le vide, et à l'opposé de Soren
	var vide: Vector3 = (milieu - b.p) * Vector3(1, 0, 1)
	b.v = (fuite.normalized() + vide.normalized() * 1.4).normalized() * VITESSE * 0.7 + Vector3(0, 4.5, 0)
	b.p += Vector3(0, 0.9 * b.e, 0)
	if soren.distance_to(b.p) < 30.0:
		Sons.jouer_ici("paille", b.p, -2.0, 1.1 / sqrt(b.e))
		Sons.jouer_ici("passe", b.p, -12.0, 0.75 / sqrt(b.e))


# --- en vol ----------------------------------------------------------------------------
func _voler(b: Dictionary, dt: float, soren: Vector3) -> void:
	b.t -= dt
	var p: Vector3 = b.p
	var veut: Vector3
	if b.etat == Etat.VOL:
		var o := (p - milieu) * Vector3(1, 0, 1)
		var r := maxf(o.length(), 0.1)
		o /= r
		# un cercle autour du vide : la tangente, et de quoi revenir sur le bon rayon
		veut = o.cross(Vector3.UP) * b.sens + o * clampf((b.r - r) * 0.16, -1.0, 1.0)
		veut.y = clampf((milieu.y + b.h - p.y) * 0.12, -0.45, 0.5)
		if b.t <= 0.0:
			b.t = 2.0
			var i := _libre(b, soren)
			if i >= 0:
				b.etat = Etat.RETOUR
				b.perchoir = i
	else:
		var but: Vector3 = perchoirs[b.perchoir] + Vector3(0, 0.75 * b.e, 0)
		var d := but - p
		if soren.distance_to(but) < 13.0:
			# quelqu'un est là : elle remonte
			b.etat = Etat.VOL
			b.perchoir = -1
			b.t = randf_range(5.0, 11.0)
			b.bat = 1.5
			return
		if d.length() < 0.7:
			b.etat = Etat.REPOS
			b.p = perchoirs[b.perchoir]
			b.lacet = atan2(b.v.x, b.v.z)
			b.t = 1.0
			b.pose = 5
			return
		# elle arrive par-dessus, et ralentit
		var haut := clampf(Vector2(d.x, d.z).length() * 0.22, 0.0, 3.5)
		veut = (d + Vector3(0, haut, 0)).normalized()
	# les aiguilles : on passe à côté
	var i := 0
	while i + 3 < dents.size():
		var e := Vector2(p.x - dents[i], p.z - dents[i + 1])
		var l := e.length()
		var g: float = dents[i + 2] + 1.8 * b.e
		if p.y < dents[i + 3] + 1.0 and l < g + 3.5 and (b.perchoir < 0 or Vector2(perchoirs[b.perchoir].x - dents[i], perchoirs[b.perchoir].z - dents[i + 1]).length() > dents[i + 2] + 0.5):
			var f := clampf((g + 3.5 - l) / 3.5, 0.0, 1.0) * 1.8
			veut += Vector3(e.x / maxf(l, 0.1), 0.25, e.y / maxf(l, 0.1)) * f
		i += 4
	var vite := VITESSE * (1.15 if b.e > 2.0 else 1.0)
	if b.etat == Etat.RETOUR:
		vite *= clampf(p.distance_to(perchoirs[b.perchoir]) * 0.14, 0.30, 1.0)
	var avant: Vector3 = b.v
	b.v = b.v.lerp(veut.normalized() * vite, 1.0 - exp(-dt * (1.5 if b.etat == Etat.VOL else 2.6)))
	b.p += b.v * dt
	# elle bat des ailes pour monter et pour se poser, sinon elle plane
	b.bat -= dt
	if b.v.y > 1.0 or b.etat == Etat.RETOUR and vite < VITESSE * 0.75:
		b.bat = maxf(b.bat, 0.4)
	elif b.bat < -b.r * 0.22:
		b.bat = randf_range(0.7, 1.4)
	if b.bat > 0.0:
		b.aile = fposmod(b.aile + dt * 15.0 / sqrt(b.e), 6.0)
		b.pose = BATTEMENT[int(b.aile)]
	else:
		b.pose = 1
	var tour := Vector2(avant.x, avant.z).angle_to(Vector2(b.v.x, b.v.z)) / maxf(dt, 0.001)
	b.roulis = lerpf(b.roulis, clampf(tour * 0.75, -0.8, 0.8), 1.0 - exp(-dt * 3.0))


## Un perchoir vide, loin de Soren. La mère ne se pose que chez elle.
func _libre(b: Dictionary, soren: Vector3) -> int:
	if b.e > 2.0:
		return 0 if soren.distance_to(perchoirs[0]) > 26.0 else -1
	var pris := [0]
	for o in _b:
		pris.append(o.perchoir)
	var mieux := -1
	var note := 1e9
	for i in perchoirs.size():
		if i in pris or soren.distance_to(perchoirs[i]) < 17.0:
			continue
		var n: float = b.p.distance_to(perchoirs[i]) * randf_range(0.6, 1.4)
		if n < note:
			note = n
			mieux = i
	return mieux


func _montrer(k: int, b: Dictionary) -> void:
	var t: Transform3D
	if b.etat < Etat.VOL:
		var gonfle := 1.0 + 0.012 * sin(Time.get_ticks_msec() * 0.003 + k)
		t = Transform3D(Basis(Vector3.UP, b.lacet).scaled(Vector3(b.e, b.e * gonfle, b.e)), b.p)
	else:
		var av: Vector3 = (b.v as Vector3).normalized()
		if b.etat == Etat.RETOUR:
			# elle se cabre pour se poser
			av = (av + Vector3(0, 0.6 * (1.0 - clampf(b.v.length() / VITESSE, 0.0, 1.0)), 0)).normalized()
		var cote := Vector3.UP.cross(av).normalized()
		var haut := av.cross(cote)
		var c2: Vector3 = cote * cos(b.roulis) + haut * sin(b.roulis)
		t = Transform3D(Basis(c2 * b.e, av.cross(c2) * b.e, av * b.e), b.p + Vector3(0, 0.05 * sin(b.aile * 1.047) * b.e, 0))
	_poser(_mm[b.pose], t, k)


## Chaque pose a son maillage : on n'y range que les bêtes qui la prennent en ce moment.
func _poser(mm: MultiMesh, t: Transform3D, k: int) -> void:
	var i := mm.visible_instance_count
	mm.set_instance_transform(i, t)
	mm.set_instance_custom_data(i, Color(JOUR.r, JOUR.g, JOUR.b, fmod(k * 0.37, 1.0)))
	mm.visible_instance_count = i + 1


# --- les petits --------------------------------------------------------------------------
func _petit(i: int, q: Dictionary, dt: float, soren: Vector3) -> void:
	var d := soren.distance_to(q.p)
	q.t -= dt
	q.cache -= dt
	if d < 4.2 or _alarme > 1.0 and d < 20.0:
		q.cache = randf_range(2.0, 4.0)
	# de loin ils réclament ; quand Soren vient, ils se taisent, puis ils plongent au fond du nid
	if q.t <= 0.0:
		q.bec = 0 if q.bec == 1 or d < 8.0 else 1
		q.t = randf_range(0.12, 0.35) if q.bec == 1 or randf() < 0.75 else randf_range(1.0, 4.0)
	q.sort = move_toward(q.sort, 0.0 if q.cache > 0.0 else 1.0, dt * (6.0 if q.cache > 0.0 else 1.2))
	if d < 14.0:
		var v: Vector3 = soren - q.p
		q.a = lerp_angle(q.a, atan2(v.x, v.z), 1.0 - exp(-dt * 3.0))
	var e: float = q.e
	var t := Transform3D(Basis(Vector3.UP, q.a).scaled(Vector3.ONE * e), q.p + Vector3(0, -0.62 * (1.0 - q.sort) * e + 0.03 * absf(sin(Time.get_ticks_msec() * 0.006 + i * 2.0)) * q.bec, 0))
	_poser(_pp[q.bec], t, i)


## Un grand bruit : toute la falaise s'envole.
func effrayer() -> void:
	_alarme = 4.0
	for b in _b:
		if b.etat < Etat.VOL:
			b.peur = randf_range(0.1, 1.3)
