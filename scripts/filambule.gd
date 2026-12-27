class_name Filambule
extends Node3D
## Échassier de pierre de la citerne : douze mètres de pattes cannelées comme des colonnes. Au moindre bruit il se fige,
## rassemble ses pattes et se confond avec elles. Aux hautes eaux, son dos affleure et l'on peut monter dessus.

const MODELE := preload("res://modeles/filambule.glb")
const CORPS := preload("res://scripts/filambule_corps.gd")
const E := 5.8                                # taille en jeu / taille du modèle
const DOS := 2.235                            # hauteur du dos, à la taille du modèle
const SOL := -86.0
const VITESSE := 1.15
const FOULEE := 3.3
const DUREE_PAS := 0.30                       # part du cycle où le pied est en l'air
## La boucle des deux marcheurs, au milieu des travées ; le troisième, le plus vieux, ne bouge plus.
const X := [-82.25, -73.75]
const Z := [-121.5, -105.25]
const R := 4.25
@export var numero := 0
var rayon_cible := 2.2
var s := 0.0
var _long := 0.0
var _region: Aqueduc
var _bief: Bief
var _modele: Node3D
var _anime: AnimeOs
var _pattes: Array = []
var _phase := 0.0
var _v := 0.0
var _pause := 0.0
var _prochaine := 14.0
var _peur := 14.0                             # secondes avant d'oser bouger ; ils dorment debout quand Soren arrive
var _fige := 1.0                              # 1 : une colonne
var _boit := 0.0
var _t := 0.0
var _souffle := 5.0
var _dos: Node3D
var _jambes: Node3D
var _formes: Array[CollisionShape3D] = []
var _tronc: CollisionShape3D                  # pattes rassemblées : une seule colonne pleine, où l'on ne peut pas se coincer
var _serre := true
var _plein := true
const TRONC := 1.75
var _voix: AudioStreamPlayer3D
var _base := Transform3D()


class Pied:
	var haut := ""
	var bas := ""
	var pied := ""
	var h := Vector3.ZERO
	var g := Vector3.ZERO
	var p := Vector3.ZERO                       # au repos
	var r1 := Basis()
	var r2 := Basis()
	var pole := Vector3.ZERO
	var decal := 0.0
	var ici := Vector3.ZERO                     # où il est posé, dans le monde
	var yaw := 0.0
	var de := Vector3.ZERO
	var vers := Vector3.ZERO
	var yde := 0.0
	var yvers := 0.0
	var u := 1.0                                # 1 : posé
	var duree := 1.0


func _ready() -> void:
	var p := get_parent()
	while p and not p is Aqueduc:
		p = p.get_parent()
	_region = p
	_bief = get_parent().get_node("Bief")
	_t = numero * 3.7
	add_to_group("habitants_aqueduc")
	_long = 2.0 * (Z[1] - Z[0] - 2.0 * R + X[1] - X[0] - 2.0 * R) + TAU * R
	s = _long * 0.5 * numero + 7.0
	_modele = MODELE.instantiate()
	_modele.scale = Vector3.ONE * E
	add_child(_modele)
	_anime = AnimeOs.new(_modele)
	_anime.teinter("filambule", Color(0.80, 0.88, 0.80), 0.9, Color(0.45, 0.80, 0.72), 0.30)
	for c in ["G", "D"]:
		for l in ["A", "R"]:
			var q := Pied.new()
			q.haut = "haut" + l + c
			q.bas = "bas" + l + c
			q.pied = "pied" + l + c
			q.h = _anime.origine(q.haut)
			q.g = _anime.origine(q.bas)
			q.p = _anime.origine(q.pied)
			q.pole = Vector3(0.12 if c == "G" else -0.12, 0, 1.0 if l == "A" else -1.0)
			q.r1 = _repere(q.g - q.h, q.pole).inverse()
			q.r2 = _repere(q.p - q.g, q.pole).inverse()
			q.decal = {"RG": 0.0, "AG": 0.25, "RD": 0.5, "AD": 0.75}[l + c]
			_pattes.append(q)
			for n in [q.haut, q.bas, q.pied]:
				_anime.exclus[n] = true
	_corps()
	_voix = AudioStreamPlayer3D.new()
	_voix.bus = &"Effets"
	_voix.unit_size = 15.0
	_voix.max_distance = 80.0
	_voix.position.y = 11.0
	add_child(_voix)
	_base = _place(s)
	for q: Pied in _pattes:
		_planter(q, _maison(q, _base, 1.0), _yaw(_base))
	_animer(1.0)
	reset_physics_interpolation()


func _corps() -> void:
	_dos = CORPS.new()
	_dos.maitre = self
	_dos.sync_to_physics = false
	_dos.top_level = true
	_dos.add_to_group("lisse")
	add_child(_dos)
	for f in [[Vector3(2.3, 1.2, 5.2), Vector3(0, DOS * E - 0.6, 0)], [Vector3(2.9, 1.6, 4.6), Vector3(0, DOS * E - 1.7, 0)], [Vector3(1.2, 1.3, 2.4), Vector3(0, DOS * E - 0.95, 3.7)]]:
		var c := CollisionShape3D.new()
		c.shape = BoxShape3D.new()
		c.shape.size = f[0]
		c.position = f[1]
		_dos.add_child(c)
	_jambes = CORPS.new()
	_jambes.maitre = self
	_jambes.sync_to_physics = false
	_jambes.top_level = true
	_jambes.add_to_group("lisse")
	add_child(_jambes)
	for i in 8:
		var c := CollisionShape3D.new()
		c.shape = CapsuleShape3D.new()
		c.shape.radius = 0.55
		c.shape.height = 5.6
		_jambes.add_child(c)
		_formes.append(c)
	_tronc = CollisionShape3D.new()
	_tronc.shape = CylinderShape3D.new()
	_tronc.shape.radius = TRONC
	_tronc.shape.height = 10.0
	_tronc.position.y = SOL + 5.0
	_jambes.add_child(_tronc)
	_dos.add_to_group("scannables")


func centre() -> Vector3:
	return _base * (Vector3(0, 1.95, 0.35) * E)


func fiche() -> Array:
	return ["filambule", "Filambule", "Il a pris la forme des colonnes, ou les Oumé ont copié ses pattes : personne ne sait. Il boit à la trompe et se fige au moindre bruit. Aux hautes eaux, il ne sent rien de ce qui marche sur son dos."]


## Un tir : il ne lui fait rien, mais il a très peur.
func surpris() -> void:
	if _peur < 6.0 or _fige < 0.5:
		_crier("longue%d" % randi_range(1, 2), true)
	_peur = 12.0


func _crier(nom: String, vif: bool) -> void:
	if _voix.playing or not Sons.peut_crier("filambule", centre(), vif, 45.0):
		return
	_voix.stream = Sons.son(nom)
	_voix.pitch_scale = randf_range(0.88, 1.06)
	_voix.volume_db = -6.0 if vif else -11.0
	_voix.play()


# --- son chemin ---------------------------------------------------------------------------------
## Un tour de boucle : quatre lignes droites et quatre quarts de cercle. Rend la place du corps.
func _place(d: float) -> Transform3D:
	if numero == 2:
		return Transform3D(Basis(Vector3.UP, 0.5), Vector3(-90.75, SOL, -113.0))
	d = fposmod(d, _long)
	var coins := [Vector3(X[0], SOL, Z[1]), Vector3(X[0], SOL, Z[0]), Vector3(X[1], SOL, Z[0]), Vector3(X[1], SOL, Z[1])]
	for i in 4:
		var a: Vector3 = coins[i]
		var b: Vector3 = coins[(i + 1) % 4]
		var c: Vector3 = coins[(i + 2) % 4]
		var u := (b - a).normalized()
		var w := (c - b).normalized()
		var l := a.distance_to(b) - 2.0 * R
		if d < l:
			return _tourne(a + u * (R + d), u)
		d -= l
		var arc := R * PI / 2.0
		if d < arc:
			var t := d / R
			return _tourne(b - u * R + w * R + u * R * sin(t) - w * R * cos(t), u * cos(t) + w * sin(t))
		d -= arc
	return _tourne(coins[0], Vector3.FORWARD)


func _tourne(p: Vector3, d: Vector3) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, atan2(d.x, d.z)), p)


func _yaw(b: Transform3D) -> float:
	return atan2(b.basis.z.x, b.basis.z.z)


## Où le pied se pose sous le corps ; f = 1 : pattes rassemblées, comme les cannelures d'une seule colonne.
func _maison(q: Pied, b: Transform3D, f: float) -> Vector3:
	var l := Vector3(q.p.x * lerpf(1.15, 0.62, f), 0, q.p.z * lerpf(1.0, 0.36, f)) * E
	return b * l


func _planter(q: Pied, p: Vector3, y: float) -> void:
	q.ici = Vector3(p.x, SOL, p.z)
	q.yaw = y
	q.u = 1.0


func _lever(q: Pied, p: Vector3, y: float, d: float) -> void:
	q.de = q.ici
	q.vers = Vector3(p.x, SOL, p.z)
	q.yde = q.yaw
	q.yvers = q.yde + wrapf(y - q.yde, -PI, PI)
	q.u = 0.0
	q.duree = d


# --- la vie -----------------------------------------------------------------------------------------
func dessus() -> bool:
	var l := _dos.global_transform.affine_inverse() * _region.joueur.global_position
	return absf(l.x) < 1.6 and absf(l.z) < 4.6 and l.y > DOS * E - 0.5 and l.y < DOS * E + 2.5


func _physics_process(dt: float) -> void:
	_t += dt
	_peur -= dt
	_souffle -= dt
	var j := _region.joueur
	var d := Vector2(j.global_position.x - _base.origin.x, j.global_position.z - _base.origin.z).length()
	var haute := _bief.niveau > -76.0
	var monte := haute and dessus()
	var allure := Vector2(j.velocity.x, j.velocity.z).length()
	if d < 40.0 and j.bruit > 0.0:
		_peur = maxf(_peur, 9.0)
	elif not monte and d < 20.0 and j.global_position.y < _bief.niveau + 0.5 and absf(j.global_position.y - SOL) < 9.0:
		# dans ses pattes : il suffit de courir, ou d'être trop près
		if allure > 5.2 or d < 5.0:
			_peur = maxf(_peur, 4.5)
	var peur := _peur > 0.0
	var f := _fige
	_fige = move_toward(_fige, 1.0 if peur else 0.0, dt * (1.5 if peur else 0.42))
	if f < 0.4 and _fige >= 0.4 and peur and d < 40.0:
		_crier("trompe", true)
	if f >= 0.6 and _fige < 0.6 and d < 45.0 and not "filambule" in _region.fiches and not _region.has_meta("filambule"):
		_region.set_meta("filambule", true)
		j.message.emit("Attends. Cette colonne vient de bouger.", 3.5)
	_prochaine -= dt
	if _prochaine <= 0.0:
		_prochaine = randf_range(22.0, 60.0)
		_pause = randf_range(5.0, 9.0)
		if not peur:
			_crier("trompe" if randf() < 0.6 else "longue%d" % randi_range(1, 2), false)
	_pause -= dt
	var boire := _pause > 0.0 and not peur
	_boit = move_toward(_boit, 1.0 if boire else 0.0, dt * 0.6)
	var but := 0.0 if peur or boire or _fige > 0.05 or numero == 2 or _gene() else VITESSE
	_v = move_toward(_v, but, (2.4 if peur else 0.55) * dt)
	s = fposmod(s + _v * dt, _long)
	_base = _place(s)
	_serrer(peur, d)
	_marcher(dt)
	_animer(dt)
	_laisser_passer(j, d)


## Il ne rassemble ses pattes que si Soren n'est pas au milieu.
func _serrer(peur: bool, d: float) -> void:
	if not peur or _fige < 0.02:
		_serre = false
	elif not _serre:
		_serre = d > 3.4
	elif not _plein and d < 2.8:
		_serre = false
	var plein := _serre and (_plein or d > TRONC + 0.6)
	if plein and not _plein:
		for q: Pied in _pattes:
			var m := _maison(q, _base, 1.0)
			plein = plein and q.u >= 1.0 and Vector2(m.x - q.ici.x, m.z - q.ici.z).length() < 0.45
	_plein = plein


## Une patte qui se pose sur Soren, ou qui le pousse contre un mur, le laisse passer au lieu de le coincer.
func _laisser_passer(j: Joueur, d: float) -> void:
	_tronc.position.x = _base.origin.x
	_tronc.position.z = _base.origin.z
	_tronc.disabled = not _plein or d < TRONC + 0.22
	var c := j.global_position + Vector3(0, 0.9, 0)
	for f in _formes:
		var a: Vector3 = f.position + f.basis.y * f.shape.height * 0.5
		var b: Vector3 = f.position - f.basis.y * f.shape.height * 0.5
		var e := Geometry3D.get_closest_point_to_segment(c, a, b).distance_to(c)
		f.disabled = _plein or e < (1.10 if f.disabled else 0.80)


## Un autre filambule marche juste devant.
func _gene() -> bool:
	for o in get_tree().get_nodes_in_group("habitants_aqueduc"):
		if o is Filambule and o != self and o.numero != 2 and fposmod(o.s - s, _long) < 15.0:
			return true
	return false


func _marcher(dt: float) -> void:
	if _v > 0.05:
		_phase = fposmod(_phase + _v * dt / FOULEE, 1.0)
	var y := _yaw(_base)
	for q: Pied in _pattes:
		if q.u < 1.0:
			q.u = minf(1.0, q.u + dt / q.duree)
			var e := smoothstep(0.0, 1.0, q.u)
			q.ici = q.de.lerp(q.vers, e) + Vector3(0, sin(q.u * PI) * minf(1.1, 0.25 + q.de.distance_to(q.vers) * 0.3), 0)
			q.yaw = lerpf(q.yde, q.yvers, e)
			if q.u >= 1.0:
				q.ici.y = SOL
				_poser_pied(q)
			continue
		if _v > 0.05:
			var c := fposmod(_phase + q.decal, 1.0)
			if c < 0.08:
				# il vise là où sera le corps au milieu de l'appui
				var loin := _place(s + FOULEE * (DUREE_PAS + (1.0 - DUREE_PAS) * 0.5))
				_lever(q, _maison(q, loin, 0.0), _yaw(loin), clampf(DUREE_PAS * FOULEE / _v, 0.5, 1.4))
		else:
			var m := _maison(q, _base, 1.0 if _serre else 0.0)
			var occupe := false
			for o: Pied in _pattes:
				occupe = occupe or o.u < 0.55
			if not occupe and Vector2(m.x - q.ici.x, m.z - q.ici.z).length() > 0.35:
				_lever(q, m, y, 0.42 if _peur > 0.0 else 0.95)


func _poser_pied(q: Pied) -> void:
	var n := _bief.niveau
	Sons.pas_lourd(q.ici, 17.0, n > SOL + 0.1 and n < SOL + 3.0)
	if n > SOL + 0.1 and n < SOL + 3.0:
		Etincelles.creer(_region, Vector3(q.ici.x, n, q.ici.z), Color("bfeee6"), 14, 3.4, 0.10)


func _animer(dt: float) -> void:
	var m := clampf(_v / VITESSE, 0.0, 1.0)
	var tour := _phase * TAU
	var haute := clampf((_bief.niveau + 79.0) / 4.0, 0.0, 1.0)
	var b := _boit * (1.0 - haute) * (1.0 - _fige)
	var h := haute * (1.0 - _fige)
	# le corps penche du côté qui porte, et s'abaisse un peu en marchant
	var haut := (-0.055 * m - 0.030 * (1.0 - m) * (1.0 - _fige) + sin(tour * 2.0) * 0.010 * m + sin(_t * 0.8) * 0.005 * (1.0 - _fige)) * E
	var corps := _base * Transform3D(Basis(Vector3.BACK, sin(tour) * 0.022 * m), Vector3(cos(tour) * 0.10 * m, haut, 0))
	_modele.global_transform = Transform3D(corps.basis * Basis.from_scale(Vector3.ONE * E), corps.origin)
	_dos.global_transform = corps
	var a := {}
	# l'encolure : dressée quand il se fige, basse quand il boit
	var ou := sin(_t * 0.23 + numero) * 0.22 * (1.0 - _fige)
	a["cou"] = Vector3(lerpf(0.05 + 0.10 * b + sin(tour * 2.0 + 0.5) * 0.03 * m, -0.62, _fige) - 0.18 * h, ou, 0)
	a["tete"] = Vector3(lerpf(0.02 + 0.10 * b, 0.42, _fige) - 0.12 * h, ou * 0.8, 0)
	# la trompe : pendue et droite, ou qui cherche l'eau, ou dressée en tuba quand la citerne est pleine
	for i in 7:
		var k := i / 6.0
		var onde := sin(_t * 1.1 - i * 0.55 + numero * 2.0)
		var libre := Vector3(onde * 0.075 + (0.10 if i < 2 else -0.04) * (1.0 - b), 0, cos(_t * 0.7 - i * 0.5) * 0.06)
		var bu := Vector3(0.02 + sin(_t * 5.0 - i * 1.1) * 0.02, 0, sin(_t * 0.5 - i * 0.4) * 0.025)
		var tuba := Vector3(-0.50 + 0.06 * sin(_t * 0.9 - i * 0.6) - (0.12 if i == 1 or i == 2 else 0.0) + 0.32 * k, 0, sin(_t * 0.6 - i * 0.5) * 0.05)
		var droite := Vector3([0.20, -0.04, -0.06, 0.0, 0.0, 0.0, 0.0][i], 0, 0)
		a["trompe%d" % (i + 1)] = libre.lerp(bu, b).lerp(tuba, h).lerp(droite, _fige)
	for i in 3:
		a["queue%d" % (i + 1)] = Vector3(0.05 * sin(_t * 0.9 - i), 0, sin(_t * 1.3 - i * 0.7) * 0.16 * (1.0 - _fige))
	_anime.poser(a, 1.0 - exp(-3.5 * dt) if dt < 0.5 else 1.0)
	var inv := _modele.global_transform.affine_inverse()
	for i in 4:
		_jambe(_pattes[i], inv, i)
	if h > 0.6 and _souffle <= 0.0:
		_souffle = randf_range(12.0, 40.0)
		var bout := _anime.sq.global_transform * _anime.sq.get_bone_global_pose(_anime.os["trompe7"]).origin
		if bout.y > _bief.niveau - 0.6:
			if Sons.peut_crier("filambule", bout, false, 30.0):
				Sons.jouer_ici("trompe", bout, -8.0, randf_range(0.9, 1.15))
			for k in 3:
				Etincelles.creer(_region, bout + Vector3(0, 0.6 + k * 0.35, 0), Color("d6f5ee"), 12, 4.5, 0.11)


func _jambe(q: Pied, inv: Transform3D, i: int) -> void:
	var but := inv * (q.ici + Vector3(0, q.p.y * E, 0))
	var a := q.h.distance_to(q.g)
	var b := q.g.distance_to(q.p)
	var v := but - q.h
	var l := clampf(v.length(), 0.3, (a + b) * 0.9995)
	v = v.normalized()
	var c := clampf((a * a + l * l - b * b) / (2.0 * a * l), -1.0, 1.0)
	var pli := (q.pole - v * q.pole.dot(v)).normalized()
	var genou := q.h + v * a * c + pli * a * sqrt(1.0 - c * c)
	var bout := q.h + v * l
	var d1 := (_repere(genou - q.h, q.pole) * q.r1).get_rotation_quaternion()
	var d2 := (_repere(bout - genou, q.pole) * q.r2).get_rotation_quaternion()
	var pied := (inv.basis.orthonormalized() * Basis(Vector3.UP, q.yaw)).get_rotation_quaternion()
	_anime.fixer(q.haut, d1)
	_anime.fixer(q.bas, d1.inverse() * d2)
	_anime.fixer(q.pied, d2.inverse() * pied)
	var m := _modele.global_transform
	_os(_formes[i * 2], m * q.h, m * genou)
	_os(_formes[i * 2 + 1], m * genou, m * bout - Vector3(0, 0.5, 0))


func _os(f: CollisionShape3D, a: Vector3, b: Vector3) -> void:
	f.shape.height = a.distance_to(b) + 0.5
	f.transform = Transform3D(_repere(b - a, Vector3(1, 0, 0.3)), (a + b) * 0.5)


static func _repere(d: Vector3, pole: Vector3) -> Basis:
	var y := -d.normalized()
	var x := y.cross(pole).normalized()
	return Basis(x, y, x.cross(y))
