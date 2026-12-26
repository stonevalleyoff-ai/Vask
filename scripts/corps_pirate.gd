class_name CorpsPirate
extends RefCounted
## Le corps d'un pirate : mélange les mouvements captés, vise, encaisse les coups et tombe pour de vrai.
## Ordre : allure des jambes, geste du corps, geste du haut, passage en douceur, inertie, visée, regard, coups.

const NOMS: Array[String] = ["bassin", "buste", "brasD", "avantD", "mainD", "brasG", "avantG", "mainG", "tete", "cuisseD", "tibiaD", "piedD", "cuisseG", "tibiaG", "piedG"]
const PARENT := [-1, 0, 1, 2, 3, 1, 5, 6, 1, 0, 9, 10, 0, 12, 13]
const BASSIN := 0
const BUSTE := 1
const BRAS_D := 2
const MAIN_D := 4
const BRAS_G := 5
const MAIN_G := 7
const TETE := 8
## Parties du corps qu'un geste peut prendre pour lui seul.
const HAUT := [1, 2, 3, 4, 5, 6, 7, 8]
const DROITE := [2, 3, 4]
const GAUCHE := [5, 6, 7]

static var _m := {}

var m: Mouvements
var sq: Skeleton3D
var base: Node3D                      # le nœud Modele : pieds au sol, regarde vers +Z
var grand := false

# --- demandes du pirate, à chaque image
var vitesse := Vector3.ZERO           # déplacement réel, dans le monde
var viser := false
var cible := Vector3.ZERO             # ce qu'il vise ou regarde
var regarder := false
var tremble := 0.0                    # 0 calme, 1 terrorisé
var accroupi := false
var penche := 0.0                     # se penche hors d'un abri : -1 à gauche, 1 à droite
var allure := ""                      # allure imposée (prudent, blesse, furtif...)
var pose := "garde"                   # pose debout quand il ne bouge pas
var bras_libre := false               # la main gauche ne tient pas l'arme

# --- geste en cours
var geste := ""
var _g_t := 0.0
var _g_v := 1.0
var _g_os: Array = []
var _g_fin := 0.0
var _g_tenir := false
var haut := ""                        # geste du haut du corps, par-dessus les jambes
var _h_t := 0.0
var _h_v := 1.0
var _h_os: Array = []
var _h_p := 0.0

var _phase := randf()
var _local := Vector3.ZERO
var _accel := Vector3.ZERO
var _hanche := 0.0
var _arriere := false
var _q: Array[Quaternion] = []        # dernière pose mélangée, sans la visée
var _sortie: Array[Quaternion] = []
var _ecart: Array[Quaternion] = []    # passage en douceur : ce qui reste de l'ancienne pose
var _ecart_h := Vector3.ZERO
var _ecart_t := 1.0
var _ecart_d := 0.18
var _hb := Vector3.ZERO
var _cle := ""
var _vise_p := 0.0
var _regard_p := 0.0
var _regard := Vector2.ZERO
var _t := randf() * 10.0
var _rot := PackedVector3Array()      # secousses : bassin, buste, tête, bras droit, bras gauche
var _rotv := PackedVector3Array()
var _recul := 0.0
var _avant: Array[Quaternion] = []    # repos local, pour repasser aux os de Godot
var _fin: Array[Quaternion] = []
var _o := PackedVector3Array()        # articulations au repos, dans les axes du modèle
var _os := PackedInt32Array()
var _d: Array[Quaternion] = []        # rotation de chaque os dans le modèle
var _p := PackedVector3Array()
var _coudes := [Vector3.RIGHT, Vector3.RIGHT, Vector3.RIGHT, Vector3.RIGHT]

# --- chute
var au_sol := false
var _pt := PackedVector3Array()
var _pa := PackedVector3Array()
var _lien := []
var _rayons := PackedFloat32Array()
var _chute_t := 0.0
var _calme := 0.0
var _ferme := 1.0


func _init(modele: Node3D, ferrailleur: bool) -> void:
	base = modele
	grand = ferrailleur
	var nom := "ferrailleur" if ferrailleur else "rodeur"
	if not _m.has(nom):
		_m[nom] = load("res://modeles/mouvements_%s.res" % nom)
	m = _m[nom]
	sq = modele.find_children("*", "Skeleton3D", true, false)[0]
	for a in modele.find_children("*", "AnimationPlayer", true, false):
		a.queue_free()
	for i in NOMS.size():
		var b := sq.find_bone(NOMS[i])
		var r := sq.get_bone_global_rest(b)
		_os.append(b)
		_o.append(r.origin)
		var g := r.basis.get_rotation_quaternion()
		_avant.append(sq.get_bone_rest(b).basis.get_rotation_quaternion() * g.inverse())
		_fin.append(g)
		_q.append(Quaternion.IDENTITY)
		_sortie.append(Quaternion.IDENTITY)
		_ecart.append(Quaternion.IDENTITY)
		_d.append(Quaternion.IDENTITY)
		_p.append(r.origin)
	_rot.resize(5)
	_rotv.resize(5)


# --- gestes ------------------------------------------------------------------------------
func duree(nom: String) -> float:
	return m.clips[nom].n / m.ips


## Un geste de tout le corps. tenir : il garde la dernière image. Rend sa durée.
func jouer(nom: String, v := 1.0, fondu := 0.14, tenir := false, debut := 0.0) -> float:
	geste = nom
	_g_t = debut
	_g_v = v
	_g_tenir = tenir
	_passer(fondu)
	return (duree(nom) - debut) / v


func arreter(fondu := 0.2) -> void:
	if geste != "":
		geste = ""
		_passer(fondu)


## Un geste du haut du corps, pendant que les jambes continuent.
func geste_haut(nom: String, v := 1.0, os: Array = HAUT, debut := 0.0) -> float:
	haut = nom
	_h_t = debut
	_h_v = v
	_h_os = os
	_passer(0.12)
	return (duree(nom) - debut) / v


func arreter_haut() -> void:
	if haut != "":
		haut = ""
		_passer(0.18)


## Où en est le geste, de 0 à 1.
func avancee() -> float:
	return clampf(_g_t / duree(geste), 0.0, 1.0) if geste != "" else 1.0


func _passer(t: float) -> void:
	_ecart_t = 0.0
	_ecart_d = maxf(t, 0.02)
	_cle = "?"


## Avancée au sol d'un geste (roulade, bond) entre deux instants, dans les axes du modèle.
func pas_au_sol(dt: float) -> Vector3:
	if geste == "":
		return Vector3.ZERO
	var c: Dictionary = m.clips[geste]
	if c.r.is_empty():
		return Vector3.ZERO
	return _piste(c, _g_t + dt * _g_v) - _piste(c, _g_t)


func _piste(c: Dictionary, t: float) -> Vector3:
	var f := clampf(t * m.ips, 0.0, c.n - 1.0)
	var i := int(f)
	return c.r[i].lerp(c.r[mini(i + 1, c.n - 1)], f - i)


# --- mélange -------------------------------------------------------------------------------
func _image(c: Dictionary, t: float) -> Vector3:
	var f := t * m.ips
	if c.boucle:
		f = fposmod(f, c.n - 1.0)
	else:
		f = clampf(f, 0.0, c.n - 1.0)
	var i := int(f)
	return Vector3(i, mini(i + 1, c.n - 1), f - i)


func _os_a(c: Dictionary, f: Vector3, b: int) -> Quaternion:
	var u: Vector4 = c.q[int(f.x) * 15 + b]
	var v: Vector4 = c.q[int(f.y) * 15 + b]
	var w := u.lerp(v, f.z) if u.dot(v) >= 0.0 else u.lerp(-v, f.z)
	return Quaternion(w.x, w.y, w.z, w.w).normalized()


func _haut_a(c: Dictionary, f: Vector3) -> Vector3:
	return c.h[int(f.x)].lerp(c.h[int(f.y)], f.z)


## Toute la pose voulue, avant la visée. Rend le décalage du bassin.
func _melanger(dt: float) -> Vector3:
	var h := Vector3.ZERO
	var allure_ := Vector2(_local.x, _local.z).length()
	var cle := ""
	if geste != "":
		var c: Dictionary = m.clips[geste]
		_g_t += dt * _g_v
		var f := _image(c, _g_t)
		for b in 15:
			_q[b] = _os_a(c, f, b)
		h = _haut_a(c, f)
		cle = geste
		if not c.boucle and not _g_tenir and _g_t >= duree(geste) - 0.05:
			geste = ""
			_passer(0.22)
	elif allure_ > 0.35:
		cle = "bouge"
		h = _courir(dt, allure_)
	else:
		var n := "accroupi" if accroupi else pose
		cle = n
		var c: Dictionary = m.clips[n]
		var f := _image(c, _t)
		for b in 15:
			_q[b] = _os_a(c, f, b)
		h = _haut_a(c, f)
	if haut != "":
		var c: Dictionary = m.clips[haut]
		_h_t += dt * _h_v
		if not c.boucle and _h_t >= duree(haut) - 0.05:
			haut = ""
			_passer(0.18)
		else:
			var f := _image(c, _h_t)
			for b in _h_os:
				_q[b] = _os_a(c, f, b)
	if cle != _cle:
		if _cle != "?" and _ecart_t >= _ecart_d * 0.5:
			_ecart_d = 0.2
			_ecart_t = 0.0
			_cle = "?"
		if _ecart_t <= 0.0:
			# passage en douceur : on garde l'écart avec l'ancienne pose, et on le résorbe
			for b in 15:
				_ecart[b] = _sortie[b] * _q[b].inverse()
			_ecart_h = _hb - h
		_cle = cle
	return h


## Marche, trot, course : la longueur du pas vient de la cadence, les pieds ne glissent pas.
func _courir(dt: float, v: float) -> Vector3:
	var a := atan2(_local.x, _local.z)
	# de face ou à reculons, avec une marge pour ne pas hésiter
	if absf(a) > (1.75 if not _arriere else 1.35):
		_arriere = true
	elif absf(a) < 1.35:
		_arriere = false
	var dir := a
	if _arriere:
		dir = wrapf(a + PI, -PI, PI)
	_hanche = lerp_angle(_hanche, clampf(dir, -1.25, 1.25), 1.0 - exp(-12.0 * dt))
	var lent := "marche"
	var vite := "trot"
	if accroupi:
		lent = "accroupi_marche"
		vite = "furtif"
	elif allure != "":
		lent = allure
	if v > 5.6 and not accroupi:
		vite = "sprint"
	var c1: Dictionary = m.clips[lent]
	var c2: Dictionary = m.clips[vite]
	var l1: float = c1.vit * (c1.n - 1) / m.ips
	var l2: float = c2.vit * (c2.n - 1) / m.ips
	var cad := (0.72 + 0.17 * v) if grand else (0.80 + 0.15 * v)
	var p := clampf((v / cad - l1) / (l2 - l1), 0.0, 1.0)
	cad = v / lerpf(l1, l2, p)
	_phase = fposmod(_phase + (-cad if _arriere else cad) * dt, 1.0)
	var f1 := _image(c1, _phase * (c1.n - 1) / m.ips)
	var f2 := _image(c2, _phase * (c2.n - 1) / m.ips)
	for b in 15:
		_q[b] = _os_a(c1, f1, b).slerp(_os_a(c2, f2, b), p) if p > 0.01 else _os_a(c1, f1, b)
	# le bassin s'oriente vers la course, le buste reste vers l'avant
	var r := Quaternion(Vector3.UP, _hanche)
	_q[BASSIN] = r * _q[BASSIN]
	_q[BUSTE] = _q[BASSIN].inverse() * (Quaternion(Vector3.UP, -_hanche * 0.85) * (_q[BASSIN] * _q[BUSTE]))
	var h: Vector3 = _haut_a(c1, f1).lerp(_haut_a(c2, f2), p)
	return r * h


func _pose_haut(os: Array, nom: String) -> void:
	var c: Dictionary = m.clips[nom]
	var f := _image(c, _t)
	for b in os:
		_q[b] = _q[b].slerp(_os_a(c, f, b), _vise_p)


func _chaine(h: Vector3) -> void:
	_p[0] = _o[0] + h
	_d[0] = _sortie[0]
	for b in range(1, 15):
		var a: int = PARENT[b]
		_p[b] = _p[a] + _d[a] * (_o[b] - _o[a])
		_d[b] = _d[a] * _sortie[b]


func _suite(b: int) -> void:
	# recalcule un os et ce qui pend au bout
	for c in range(b, 15):
		var a: int = PARENT[c]
		if c == b or a >= b and a < c and _pend(c, b):
			_p[c] = _p[a] + _d[a] * (_o[c] - _o[a])
			_d[c] = _d[a] * _sortie[c]


func _pend(c: int, b: int) -> bool:
	while c > b:
		c = PARENT[c]
	return c == b


func image(dt: float) -> void:
	if au_sol:
		_tomber(dt)
		return
	_t += dt
	var inv := base.global_basis.inverse()
	var l := inv * vitesse
	l.y = 0.0
	_accel = _accel.lerp((l - _local) / maxf(dt, 0.001), 1.0 - exp(-9.0 * dt))
	_local = _local.lerp(l, 1.0 - exp(-16.0 * dt))
	_vise_p = move_toward(_vise_p, 1.0 if viser and geste == "" else 0.0, dt * 6.5)
	var h := _melanger(dt)
	# l'arme se lève : bras droit tendu, main gauche en soutien ou couteau prêt
	if _vise_p > 0.0 and haut == "":
		_pose_haut(DROITE, "vise")
		if not bras_libre and Vector2(_local.x, _local.z).length() < 3.0:
			_pose_haut(GAUCHE, "vise")
	elif _vise_p > 0.0 and not 2 in _h_os:
		_pose_haut(DROITE, "vise")
	# fin du passage en douceur
	if _ecart_t < _ecart_d:
		_ecart_t += dt
		var w := 1.0 - smoothstep(0.0, _ecart_d, _ecart_t)
		for b in 15:
			_sortie[b] = Quaternion.IDENTITY.slerp(_ecart[b], w) * _q[b]
		h += _ecart_h * w
	else:
		for b in 15:
			_sortie[b] = _q[b]
	_hb = h
	var memoire := _sortie.duplicate()
	# inertie : il se couche dans ses départs et ses freinages
	var ac := _accel.limit_length(14.0) * (0.012 if geste == "" else 0.0)
	_sortie[0] = Quaternion(Vector3.RIGHT, ac.z) * Quaternion(Vector3.BACK, -ac.x) * _sortie[0]
	_secousses(dt)
	_sortie[0] = _tour(_rot[0]) * _sortie[0]
	_sortie[1] = _tour(_rot[1] + Vector3(0, 0, -penche * 0.42)) * _sortie[1]
	_chaine(h)
	_viser(dt)
	_tourner_tete(dt)
	for b in 15:
		sq.set_bone_pose_rotation(_os[b], _avant[b] * _sortie[b] * _fin[b])
	sq.set_bone_pose_position(_os[0], sq.get_bone_rest(_os[0]).origin + h)
	_sortie = memoire


func _tour(v: Vector3) -> Quaternion:
	var a := v.length()
	return Quaternion(v / a, a) if a > 0.0005 else Quaternion.IDENTITY


func _viser(dt: float) -> void:
	_recul = move_toward(_recul, 0.0, dt * 4.5)
	if _vise_p <= 0.01:
		return
	var but := base.global_transform.affine_inverse() * cible
	var ep := _p[BRAS_D]
	var v := (but - ep).normalized()
	# le buste fait une partie du chemin
	var lacet := clampf(atan2(v.x, v.z), -1.2, 1.2)
	var haut_ := clampf(asin(clampf(v.y, -1.0, 1.0)), -0.9, 0.9)
	var b := Quaternion(Vector3.UP, lacet * 0.55 * _vise_p) * Quaternion(Vector3.RIGHT, -haut_ * 0.45 * _vise_p)
	# le dos voûté se redresse pour tirer
	var dos := _d[BUSTE] * Vector3.UP
	var droit := Quaternion(dos, dos.slerp(Vector3.UP, 0.55 * _vise_p).normalized()) if dos.dot(Vector3.UP) < 0.9999 else Quaternion.IDENTITY
	_sortie[BUSTE] = _d[BASSIN].inverse() * (b * droit * _d[BUSTE])
	_suite(BUSTE)
	# puis l'épaule amène le canon pile sur la cible, avec la peur qui fait trembler
	var peur := Vector3(sin(_t * 31.0) + sin(_t * 47.0), sin(_t * 37.0 + 1.0) + sin(_t * 23.0), 0) * 0.018 * tremble
	var bouche_ := _p[MAIN_D] + _d[MAIN_D] * m.bouche
	var axe := _d[MAIN_D] * Vector3.BACK
	var vers := (but - bouche_).normalized() + peur + Vector3(0, _recul * 0.35, 0)
	if axe.dot(vers.normalized()) < 0.9999:
		var t := Quaternion.IDENTITY.slerp(Quaternion(axe, vers.normalized()), _vise_p)
		_sortie[BRAS_D] = _d[BUSTE].inverse() * (t * _d[BRAS_D])
		_suite(BRAS_D)


func _tourner_tete(dt: float) -> void:
	_regard_p = move_toward(_regard_p, 1.0 if (regarder or viser) and (geste == "" or regarder) else 0.0, dt * 4.0)
	# la tête se redresse toujours un peu : ce modèle a le dos voûté
	var but := Vector2.ZERO
	if _regard_p > 0.0:
		var v := (base.global_transform.affine_inverse() * cible) - _p[TETE]
		but = Vector2(clampf(atan2(v.x, v.z), -1.25, 1.25), clampf(atan2(v.y, Vector2(v.x, v.z).length()), -0.8, 0.8))
	_regard = _regard.lerp(but, 1.0 - exp(-10.0 * dt))
	var q := Quaternion(Vector3.UP, _regard.x) * Quaternion(Vector3.RIGHT, -_regard.y)
	var w := _regard_p * 0.92
	if geste == "" and _regard_p < 1.0 and Vector2(_local.x, _local.z).length() > 0.35:
		w = maxf(w, 0.6)
	_sortie[TETE] = _tour(_rot[2]) * (_d[BUSTE].inverse() * _d[TETE].slerp(q, w))
	if tremble > 0.4:
		_sortie[TETE] = Quaternion(Vector3.UP, sin(_t * 40.0) * 0.03 * tremble) * _sortie[TETE]
	_suite(TETE)


# --- coups ------------------------------------------------------------------------------------
## Un choc au point p, dans la direction f (monde). Le corps plie là où il est touché.
func choc(p: Vector3, f: Vector3) -> void:
	var t := base.global_transform.affine_inverse()
	var q := t * p
	var g := base.global_basis.inverse() * f
	_rotv[0] += (q - _p[0]).limit_length(0.5).cross(g) * 1.6
	_rotv[1] += (q - _p[1]).limit_length(0.6).cross(g) * 5.0
	if q.y > _p[TETE].y - 0.05:
		_rotv[2] += (Vector3(0, 0.25, 0.1)).cross(g) * 14.0
	else:
		_rotv[2] -= (Vector3(0, 0.25, 0.0)).cross(g) * 5.0


func recul(n: float) -> void:
	_recul = minf(_recul + n, 1.0)
	_rotv[1] += Vector3(-2.2 * n, 0.7 * n, 0)


func _secousses(dt: float) -> void:
	var h := minf(dt, 0.033)
	for i in 3:
		var a: Vector3 = _rot[i] * -170.0 - _rotv[i] * 15.0
		_rotv[i] = (_rotv[i] + a * h).limit_length(14.0)
		_rot[i] = (_rot[i] + _rotv[i] * h).limit_length(0.85)


## Où sont la bouche de l'arme et la main gauche, dans le monde.
func bouche() -> Vector3:
	return base.global_transform * (_p[MAIN_D] + _d[MAIN_D] * m.bouche)


func axe() -> Vector3:
	return (base.global_basis * (_d[MAIN_D] * Vector3.BACK)).normalized()


func main_gauche() -> Vector3:
	return base.global_transform * _p[MAIN_G]


func pointe() -> Vector3:
	return base.global_transform * (_p[MAIN_G] + _d[MAIN_G] * m.lame)


func tete() -> Vector3:
	return base.global_transform * (_p[TETE] + _d[TETE] * Vector3(0, 0.14, 0.04))


func pied(gauche: bool) -> Vector3:
	return base.global_transform * _p[14 if gauche else 11]


func phase() -> float:
	return _phase


# --- chute physique -----------------------------------------------------------------------------
## Points : 0 hanche D, 1 hanche G, 2 épaule D, 3 épaule G, 4 tête, 5 coude D, 6 main D, 7 coude G, 8 main G,
## 9 genou D, 10 cheville D, 11 genou G, 12 cheville G, 13 pointe D, 14 pointe G.
const PT_OS := [9, 12, 2, 5, 8, 3, 4, 6, 7, 10, 11, 13, 14]


func tomber(v: Vector3, p: Vector3, f: Vector3) -> void:
	if au_sol:
		return
	au_sol = true
	_chute_t = 0.0
	_calme = 0.0
	var t := base.global_transform
	_pt.clear()
	var g := grand
	for b in PT_OS:
		_pt.append(t * _p[b])
	_pt[4] = t * (_p[TETE] + _d[TETE] * Vector3(0, 0.16, 0.02))
	_pt.append(t * (_p[11] + _d[11] * Vector3(0, -0.10, 0.17)))
	_pt.append(t * (_p[14] + _d[14] * Vector3(0, -0.10, 0.17)))
	var k := 1.35 if g else 1.0
	_rayons = PackedFloat32Array([0.13 * k, 0.13 * k, 0.12 * k, 0.12 * k, 0.15 * k, 0.07, 0.07, 0.07, 0.07, 0.09, 0.08, 0.09, 0.08, 0.05, 0.05])
	_lien.clear()
	# longueurs vraies, prises au repos
	for e in [[0, 1], [2, 3], [0, 2], [1, 3], [0, 3], [1, 2], [2, 5], [5, 6], [3, 7], [7, 8], [0, 9], [9, 10], [1, 11], [11, 12], [2, 4], [3, 4]]:
		_lien.append([e[0], e[1], _repos_pt(e[0]).distance_to(_repos_pt(e[1])), 1.0, 0])
	for e in [[10, 13], [12, 14]]:
		_lien.append([e[0], e[1], 0.197, 1.0, 0])
	# articulations : une distance minimale empêche de se replier tout à fait
	for e in [[2, 6, 0.30], [3, 8, 0.30], [0, 10, 0.56], [1, 12, 0.56], [4, 0, 0.52], [4, 1, 0.52], [9, 11, 0.16], [10, 12, 0.20], [9, 13, 0.42], [11, 14, 0.42], [5, 0, 0.18], [7, 1, 0.18], [6, 0, 0.16], [8, 1, 0.16], [9, 2, 0.42], [11, 3, 0.42]]:
		_lien.append([e[0], e[1], e[2] * (1.12 if g else 1.0), 0.6, 1, _pt[e[0]].distance_to(_pt[e[1]]) * 0.99])
	_pa = _pt.duplicate()
	var pas := 1.0 / 60.0
	var milieu := (_pt[0] + _pt[1] + _pt[2] + _pt[3]) * 0.25
	var plat := Vector3(v.x, 0, v.z)
	_ferme = clampf(1.0 - (plat.length() - 5.0) / 8.0, 0.2, 1.0)
	var tour := Vector3.UP.cross(plat.normalized()) * -(1.0 - _ferme) * 7.0 + Vector3(0, (1.0 - _ferme) * randf_range(-5, 5), 0)
	for i in _pt.size():
		var d := _pt[i].distance_to(p)
		# projeté loin, il tournoie et les muscles lâchent tout de suite
		var u := v + f * exp(-d * d * 5.0) + tour.cross(_pt[i] - milieu) + Vector3(randf_range(-0.3, 0.3), 0, randf_range(-0.3, 0.3))
		_pa[i] = _pt[i] - u * pas


func _repos_pt(i: int) -> Vector3:
	return _o[PT_OS[i]] + (Vector3(0, 0.16, 0.02) if i == 4 else Vector3.ZERO)


## Une explosion ou un tir bouscule le corps à terre.
func pousser(p: Vector3, f: Vector3, rayon := 0.6) -> void:
	for i in _pt.size():
		var d := _pt[i].distance_to(p)
		_pa[i] -= f * exp(-d * d / (rayon * rayon)) / 60.0
	_calme = 0.0


var _reste := 0.0


func _tomber(dt: float) -> void:
	_chute_t += dt
	if _calme > 0.6 and _chute_t > 1.0:
		return
	_reste = minf(_reste + dt, 0.05)
	var espace := base.get_world_3d().direct_space_state
	while _reste >= 1.0 / 60.0:
		_reste -= 1.0 / 60.0
		_pas_de_chute(espace)
	_habiller()


func _pas_de_chute(espace: PhysicsDirectSpaceState3D) -> void:
	var bouge := 0.0
	var avant := _pt.duplicate()
	for i in _pt.size():
		var v := (_pt[i] - _pa[i]) * 0.993
		_pa[i] = _pt[i]
		_pt[i] += v.limit_length(0.65) + Vector3(0, -17.0 / 3600.0, 0)
	var mou := smoothstep(0.15 * _ferme, 0.85 * _ferme, _chute_t)
	for k in 7:
		for e in _lien:
			var d: Vector3 = _pt[e[1]] - _pt[e[0]]
			var l := maxf(d.length(), 0.0001)
			var but: float = e[2]
			if e[4] == 1:
				# les muscles lâchent peu à peu : il bascule d'abord, puis il s'affaisse
				but = lerpf(maxf(e[5], but), but, mou)
				if l >= but:
					continue
			d *= (l - but) / l * 0.5 * e[3]
			_pt[e[0]] += d
			_pt[e[1]] -= d
	var q := PhysicsRayQueryParameters3D.new()
	q.collision_mask = 1
	q.hit_from_inside = false
	for i in _pt.size():
		var r := _rayons[i]
		var d := _pt[i] - avant[i]
		var l := d.length()
		# on part d'un peu plus haut, pour ne jamais commencer sous le sol
		q.from = avant[i] + Vector3(0, 0.12, 0)
		q.to = _pt[i] + (d / l * r if l > 0.002 else Vector3.ZERO) - Vector3(0, r, 0)
		var t := espace.intersect_ray(q)
		if not t.is_empty() and t.normal != Vector3.ZERO:
			var n: Vector3 = t.normal
			var prof: float = r - (_pt[i] - t.position).dot(n)
			if prof > 0.0:
				_pt[i] += n * minf(prof, 0.3)
				# frottement au sol, petit rebond
				var v := _pt[i] - _pa[i]
				var vn := n * v.dot(n)
				_pa[i] = _pt[i] - (v - vn) * 0.62 + vn * 0.18
		bouge = maxf(bouge, _pt[i].distance_squared_to(avant[i]))
	_calme = _calme + 1.0 / 60.0 if bouge < 0.000016 else 0.0


func _cadre(a: Vector3, b: Vector3) -> Basis:
	a = a.normalized()
	var c := a.cross(b).normalized()
	return Basis(a, c.cross(a), c)


## Remet les os sur les points.
func _habiller() -> void:
	var inv := base.global_transform.affine_inverse()
	var x := PackedVector3Array()
	for i in _pt.size():
		x.append(inv * _pt[i])
	var r := func(i: int) -> Vector3: return _repos_pt(i)
	var bas := (x[0] + x[1]) * 0.5
	var hau := (x[2] + x[3]) * 0.5
	var bas0: Vector3 = (r.call(0) + r.call(1)) * 0.5
	var hau0: Vector3 = (r.call(2) + r.call(3)) * 0.5
	var db := _cadre(hau - bas, x[1] - x[0]) * _cadre(hau0 - bas0, r.call(1) - r.call(0)).inverse()
	var dt_ := _cadre(hau - bas, x[3] - x[2]) * _cadre(hau0 - bas0, r.call(3) - r.call(2)).inverse()
	_d[0] = db.get_rotation_quaternion()
	_d[1] = dt_.get_rotation_quaternion()
	_d[TETE] = (_cadre(x[4] - hau, x[3] - x[2]) * _cadre(r.call(4) - hau0, r.call(3) - r.call(2)).inverse()).get_rotation_quaternion()
	var k := 0
	for e in [[2, 5, 6, 2, 3, 4], [3, 7, 8, 5, 6, 7], [0, 9, 10, 9, 10, 11], [1, 11, 12, 12, 13, 14]]:
		var u := x[e[1]] - x[e[0]]
		var v := x[e[2]] - x[e[1]]
		var u0: Vector3 = _o[e[4]] - _o[e[3]]
		var v0: Vector3 = _o[e[5]] - _o[e[4]]
		var ch := u.normalized().cross(v.normalized())
		var parent := _d[0] if k >= 2 else _d[1]
		var ch0 := u0.cross(v0).normalized()
		# membre presque droit : on garde la charnière du corps
		var c := ch.normalized().lerp(parent * ch0, 1.0 - smoothstep(0.08, 0.3, ch.length()))
		if ch.dot(parent * ch0) < 0.0:
			c = parent * ch0
		_d[e[3]] = (_cadre(u, c) * _cadre(u0, ch0).inverse()).get_rotation_quaternion()
		_d[e[4]] = (_cadre(v, c) * _cadre(v0, ch0).inverse()).get_rotation_quaternion()
		if k >= 2:
			var pi := 13 if k == 2 else 14
			_d[e[5]] = (_cadre(x[pi] - x[e[2]], c) * _cadre(Vector3(0, -0.10, 0.17), ch0).inverse()).get_rotation_quaternion()
		else:
			_d[e[5]] = _d[e[4]]
		k += 1
	for b in 15:
		var q: Quaternion = _d[b] if PARENT[b] < 0 else _d[PARENT[b]].inverse() * _d[b]
		sq.set_bone_pose_rotation(_os[b], _avant[b] * q * _fin[b])
	var o := bas - _d[0] * (bas0 - _o[0])
	sq.set_bone_pose_position(_os[0], sq.get_bone_rest(_os[0]).origin + o - _o[0])
