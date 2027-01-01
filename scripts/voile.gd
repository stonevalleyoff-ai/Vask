class_name LeVoile
extends Node3D
## Le Voilé : un lieutenant de la Main Noire, sous le grand voile de cérémonie des Oumé. Il a la troisième clé, et il répète qu'il n'y a personne.
## En haut : invisible sur les bornes, son viseur le trahit. Puis des draps vides tournent avec lui : un seul a des pieds. Puis il remet le Cadran en marche.
## La Mémoire aide : les draps vides n'ont pas de passé, et les aiguilles d'autrefois tournent encore. Le nœud est au milieu de la place, au sol.

signal vaincu

enum Etat { ABSENT, ENTREE, AFFUT, SAUTE, RONDE, RASSEMBLE, CHARGE, DASH, ESSOUFFLE, TOMBE, FIN, PARTI }

@export var bornes := PackedVector3Array()
@export var rayon := 23.0
@export var vie_max := 120.0
const MODELE := preload("res://modeles/rodeur.glb")
const DOSSIER := "res://scenes/region/cadran/piece_aig_%s.res"
const HAUT := 2.02
const NB := 6
const OR_ := Color("ffd27a")
var rayon_cible := 1.0
var marge_frein := 1.0
var vie := 120.0
var phase := 1
var etat := Etat.ABSENT
var _t := 0.0
var _temps := 0.0
var _region: Region
var _moi: Node3D                       # le lieutenant : ses pieds, il regarde vers +Z
var _corps: CorpsPirate
var _jambes: Node3D
var _voile: MeshInstance3D
var _mat: ShaderMaterial
var _zone: Zone
var _app := 0.0                        # ce qu'on voit de lui
var _flash := 0.0
var _cumul := 0.0                      # ce qu'il a pris depuis qu'il est posé
var _borne := -1
var _depart := Vector3.ZERO
var _but := Vector3.ZERO
var _sens := Vector3.FORWARD
var _tire := false
var _fil: MeshInstance3D
var _trace: MeshInstance3D
var _bande: MeshInstance3D
var _draps: Array[Drap] = []
var _tour := 0.0
var _place := 0
var _cadence := 2.0
var _charges := 0
var _vise := false
var _passe := false                    # la Mémoire est ouverte
var _aiguilles: Array[Node3D] = []
var _angles := [-PI / 2.0 + 4.0 * PI / 30.0, -PI / 2.0 + 11.0 * PI / 6.0]
var _vit := 0.0                        # vitesse du Cadran : 0 arrêté, 1 en marche
var _solides: Array[CollisionShape3D] = []
var _dit := {}
var _derniere := Vector3.ZERO
var _tic := 0.0
var _lent := 0.0
const LONG := [20.6, 13.6]
const LARGE := [0.95, 1.25]
const VITESSE := [0.62, -0.40]


## Un drap vide, tenu par rien.
class Drap:
	extends Node3D
	var corps: LeVoile
	var voile: MeshInstance3D
	var mat: ShaderMaterial
	var zone: Zone
	var place := 0
	var etat := 0                      # 0 tourne, 1 prévient, 2 fonce, 3 revient, 4 à plat
	var t := 0.0
	var coups := 0.0
	var vers := Vector3.ZERO
	var touche := false


## Ce que les tirs touchent.
class Zone:
	extends Area3D
	var corps: LeVoile
	var drap: Drap

	func preparer(c: LeVoile, d: Drap) -> Zone:
		corps = c
		drap = d
		collision_layer = 4
		collision_mask = 0
		monitoring = false
		var f := CollisionShape3D.new()
		f.shape = CapsuleShape3D.new()
		f.shape.radius = 0.58
		f.shape.height = 2.0
		f.position.y = 1.0
		add_child(f)
		return self

	func toucher(n: float, p: Vector3) -> void:
		corps.recevoir(self, n, p)

	func toucher_tir(tir: String, p: Vector3, _dir: Vector3) -> Vector3:
		corps.recevoir(self, {"charge": 5.0, "percuteur": 3.0, "percuteur_fort": 8.0, "eclats": 0.6, "eclats_forts": 0.9, "ricochet": 1.2, "ricochet_fort": 5.0}.get(tir, 1.0), p)
		return Vector3.ZERO


func _ready() -> void:
	vie = vie_max
	add_to_group("boss")
	add_to_group("freinable")
	add_to_group("scannables")
	add_to_group("souvenirs")
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	_moi = Node3D.new()
	add_child(_moi)
	_jambes = MODELE.instantiate()
	_moi.add_child(_jambes)
	_corps = CorpsPirate.new(_jambes, false)
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/voile_oume.gdshader")
	_voile = _tissu(_mat)
	_moi.add_child(_voile)
	_zone = Zone.new().preparer(self, null)
	_moi.add_child(_zone)
	_fil = _tube(0.028, Color(1.0, 0.25, 0.16, 0.75))
	_trace = _tube(0.07, Color(1.0, 0.85, 0.6, 0.9))
	_bande = MeshInstance3D.new()
	_bande.mesh = PlaneMesh.new()
	_bande.mesh.size = Vector2(1.7, 1.0)
	_bande.material_override = _clair(Color(1.0, 0.25, 0.16, 0.38))
	_bande.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_bande.visible = false
	add_child(_bande)
	for i in NB - 1:
		var d := Drap.new()
		d.corps = self
		d.place = i + 1
		d.mat = _mat.duplicate()
		d.voile = _tissu(d.mat)
		d.add_child(d.voile)
		d.zone = Zone.new().preparer(self, d)
		d.add_child(d.zone)
		d.visible = false
		d.zone.collision_layer = 0
		add_child(d)
		_draps.append(d)
	for i in 2:
		var n := Node3D.new()
		n.position.y = 0.16 + 0.02 * i
		add_child(n)
		n.add_child(Ville.piece(DOSSIER % ["grande", "petite"][i]))
		var s := StaticBody3D.new()
		var f := CollisionShape3D.new()
		f.shape = BoxShape3D.new()
		f.shape.size = Vector3(LONG[i] + 2.4, 0.5, LARGE[i] * 1.5)
		f.position = Vector3(LONG[i] * 0.5 - 1.2, 0.7, 0)
		s.add_child(f)
		n.add_child(s)
		_solides.append(f)
		_aiguilles.append(n)
	_tourner(0.0)
	(_region.get_node("Joueur") as Joueur).mort.connect(_tombe_soren)
	_cacher()
	if _region.fait("voile_battu"):
		_partir()
		# ce qu'il a laissé attend toujours au milieu de la place
		_laisser.call_deferred()


# --- le tissu -----------------------------------------------------------------------
static var _maille: ArrayMesh


## Un grand drap ivoire, brodé d'or : un visage oumé aux yeux fermés, cousu devant. Il est mis un peu de travers.
static func _drape() -> ArrayMesh:
	if _maille:
		return _maille
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 44
	var pr := [[0.0, 2.05], [0.13, 2.03], [0.225, 1.97], [0.28, 1.87], [0.305, 1.75], [0.32, 1.64], [0.34, 1.55], [0.41, 1.47], [0.47, 1.38], [0.51, 1.24], [0.525, 1.08], [0.54, 0.92], [0.57, 0.74], [0.61, 0.56], [0.65, 0.42], [0.67, 0.32]]
	var pt := func(i: int, k: int) -> Vector3:
		var a := TAU * k / n
		var r: float = pr[i][0]
		var y: float = pr[i][1]
		var f := clampf((1.5 - y) / 1.2, 0.0, 1.0)
		r += f * (0.075 * cos(a * 8.0 + 0.6) + 0.03 * cos(a * 13.0))
		y += f * f * 0.07 * sin(a * 4.0 + 1.0)
		# des épaules plus larges que profondes
		var o := clampf((1.62 - y) / 0.2, 0.0, 1.0)
		return Vector3(sin(a) * r * lerpf(1.0, 1.08, o), y, cos(a) * r * lerpf(1.22 if cos(a) > 0.0 else 1.06, 0.95, o))
	for i in pr.size() - 1:
		for k in n:
			var y: float = (pr[i][1] + pr[i + 1][1]) * 0.5
			var c := Color("efe6d2")
			if i >= 14 or i == 11:
				c = Color("d9a044")
			elif i == 7:
				c = Color("2f5b82")
			elif i > 11:
				c = Color("2f5b82") if (k / 2) % 2 == 0 else Color("efe6d2")
			elif k % 11 == 5 and i > 7:
				c = Color("d9c9a6")
			for q: Array in [[i, k], [i + 1, k + 1], [i + 1, k], [i, k], [i, k + 1], [i + 1, k + 1]]:
				s.set_color(c)
				s.set_smooth_group(0)
				s.add_vertex(pt.call(q[0], q[1]))
	s.generate_normals()
	# la broderie, posée juste devant : deux yeux fermés, un nez, une petite bouche pincée, et le disque
	var trait_ := func(p: Array, l: float, c: Color) -> void:
		for i in p.size() - 1:
			var a: Vector3 = p[i]
			var b: Vector3 = p[i + 1]
			var d := (b - a).normalized()
			var w := d.cross(Vector3(0, 0, 1)).normalized() * l
			for q: Vector3 in [a - w, b - w, b + w, a - w, b + w, a + w]:
				s.set_color(c)
				s.set_normal(Vector3(0, 0, 1))
				s.add_vertex(q)
	var pose := func(x: float, y: float) -> Vector3: return Vector3(x, y, (0.378 + 0.12 * (1.86 - y)) - 1.9 * x * x)
	var brun := Color("7a4a1c")
	for i in 9:                     # un rang d'or sur le front
		var x := (i - 4) * 0.032
		trait_.call([pose.call(x, 1.93 - 0.35 * absf(x)), pose.call(x, 1.915 - 0.35 * absf(x))], 0.009, Color("d9a044"))
	for g: float in [-1.0, 1.0]:
		var oeil := []
		trait_.call([pose.call(g * 0.045, 1.868), pose.call(g * 0.10, 1.885), pose.call(g * 0.155, 1.862)], 0.007, Color("d9a044"))
		for i in 7:
			var u := i / 6.0 * 2.0 - 1.0
			oeil.append(pose.call(g * 0.10 + u * 0.066, 1.815 - 0.034 * (1.0 - u * u)))
		trait_.call(oeil, 0.011, brun)
	trait_.call([pose.call(0.0, 1.79), pose.call(-0.016, 1.735), pose.call(0.008, 1.73)], 0.008, Color("b8742c"))
	trait_.call([pose.call(-0.030, 1.690), pose.call(0.0, 1.697), pose.call(0.034, 1.688)], 0.009, brun)
	_maille = s.commit()
	# le disque d'or, derrière la tête, de travers
	var t := SurfaceTool.new()
	t.begin(Mesh.PRIMITIVE_TRIANGLES)
	var b := Basis(Vector3.BACK, 0.22) * Basis(Vector3.RIGHT, -0.18)
	var anneau := func(r0: float, r1: float, c: Color, z: float) -> void:
		for k in 30:
			var a := TAU * k / 30.0
			var e := TAU * (k + 1) / 30.0
			for q: Vector2 in [Vector2(r0, a), Vector2(r1, e), Vector2(r1, a), Vector2(r0, a), Vector2(r0, e), Vector2(r1, e)]:
				t.set_color(c)
				t.set_normal(b * Vector3(0, 0, 1))
				t.add_vertex(Vector3(0.02, 1.84, -0.30) + b * Vector3(cos(q.y) * q.x, sin(q.y) * q.x, z))
	anneau.call(0.34, 0.46, Color("d9a044"), 0.0)
	anneau.call(0.48, 0.50, Color("f2c96a"), 0.0)
	for k in 8:
		var a := TAU * (k + 0.5) / 8.0
		var u := Vector3(cos(a), sin(a), 0)
		var w := Vector3(-sin(a), cos(a), 0) * 0.035
		for q: Vector3 in [u * 0.50 + w, u * 0.62, u * 0.50 - w]:
			t.set_color(Color("f2c96a"))
			t.set_normal(b * Vector3(0, 0, 1))
			t.add_vertex(Vector3(0.02, 1.84, -0.30) + b * q)
	t.commit(_maille)
	return _maille


func _tissu(m: ShaderMaterial) -> MeshInstance3D:
	var v := MeshInstance3D.new()
	v.mesh = _drape()
	v.material_override = m
	v.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	v.extra_cull_margin = 2.0
	return v


static func _clair(c: Color) -> StandardMaterial3D:
	var t := StandardMaterial3D.new()
	t.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	t.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	t.cull_mode = BaseMaterial3D.CULL_DISABLED
	t.albedo_color = c
	return t


func _tube(r: float, c: Color) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = CylinderMesh.new()
	m.mesh.top_radius = r
	m.mesh.bottom_radius = r
	m.mesh.height = 1.0
	m.mesh.radial_segments = 6
	m.mesh.rings = 1
	m.material_override = _clair(c)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.visible = false
	add_child(m)
	return m


func _tendre(m: MeshInstance3D, a: Vector3, b: Vector3) -> void:
	var y := b - a
	var l := maxf(y.length(), 0.05)
	y /= l
	var x := y.cross(Vector3.UP if absf(y.y) < 0.95 else Vector3.RIGHT).normalized()
	m.global_transform = Transform3D(Basis(x, y * l, x.cross(y)), (a + b) * 0.5)


# --- ce que voient les autres scripts -------------------------------------------------
func en_combat() -> bool:
	return etat > Etat.ENTREE and etat < Etat.FIN


func ralentie() -> bool:
	return _lent > 0.0


func freiner(t: float) -> void:
	_lent = t
	Etincelles.creer(_region, centre(), Color("8fe9ff"), 18, 4.0)


## L'aide à la visée ne sait pas où il est quand on ne le voit pas. Parmi les draps, elle prend celui qu'on regarde.
func centre() -> Vector3:
	var c: Camera3D = _region.joueur.camera
	var mieux := _moi.global_position + Vector3(0, 1.2, 0)
	if etat == Etat.RONDE and not _passe:
		var a := _angle(c, mieux)
		for d in _draps:
			var p := d.global_position + Vector3(0, 1.2, 0)
			if d.etat != 4 and _angle(c, p) < a:
				a = _angle(c, p)
				mieux = p
	elif _app < 0.3:
		return global_position + Vector3(0, -40, 0)
	return mieux


func _angle(c: Camera3D, p: Vector3) -> float:
	return (p - c.global_position).angle_to(-c.global_basis.z)


func fiche() -> Array:
	if etat == Etat.ABSENT or etat == Etat.PARTI:
		return ["cadran_place", "LA PLACE DU CADRAN", "Un cadran couché, grand comme un jardin. Douze bornes, deux aiguilles arrêtées à onze heures quatre."]
	return ["voile", "LE VOILÉ", "Un lieutenant de la Main Noire sous un voile de cérémonie oumé. Le voile cache tout, sauf son viseur, ses pieds, et son besoin de parler."]


func _dire(cle: String, t: String, d := 3.6) -> void:
	if _dit.has(cle):
		return
	_dit[cle] = true
	_region.hud.dire(t, d)


func _aller(e: Etat) -> void:
	etat = e
	_t = 0.0
	_tire = false
	_fil.visible = false
	_bande.visible = false
	_vise = false


func _cacher() -> void:
	_moi.visible = false
	_zone.collision_layer = 0
	for d in _draps:
		d.visible = false
		d.zone.collision_layer = 0


func _partir() -> void:
	_cacher()
	etat = Etat.PARTI
	remove_from_group("boss")
	remove_from_group("cibles")


## Le sol sous un point de la place.
func _sol(p: Vector3) -> Vector3:
	return Vector3(p.x, global_position.y + 0.02, p.z)


func _plat(v: Vector3) -> Vector3:
	return Vector3(v.x, 0, v.z)


## Soren est tombé : le Voilé retrouve la vie du début de la phase, et il se cache de nouveau.
func _tombe_soren() -> void:
	if etat == Etat.ABSENT or etat >= Etat.FIN:
		return
	vie = vie_max * (4 - phase) / 3.0
	_aller(Etat.ABSENT)
	_cacher()
	_trace.visible = false
	remove_from_group("cibles")


## La Mémoire s'ouvre, ou se referme : les aiguilles d'autrefois tournent, et un drap vide n'a pas de passé.
func epoque(passe: bool) -> void:
	_passe = passe
	if etat == Etat.RONDE and passe:
		_dire("memoire", "Les draps vides n'ont pas de passé. Lui, si.", 3.4)
		Sons.jouer_ici("passe", _moi.global_position, 2.0, 1.2)


# --- les coups ------------------------------------------------------------------------
func recevoir(z: Zone, n: float, p: Vector3) -> void:
	if not en_combat():
		return
	if z.drap:
		var d := z.drap
		d.coups += n
		Effets.ici(self).gerbe(p, Vector3.UP, Color("efe6d2"), 4, 3.0, 60.0, 0.06, 0.4)
		if d.coups >= 2.0 and d.etat != 4:
			d.etat = 4
			d.t = 0.0
			d.zone.collision_layer = 0
			Sons.jouer_ici("claque", d.global_position, -2.0, 0.7)
			_dire("vide", "Rien dessous. Un drap vide n'a pas de pieds.", 3.2)
		return
	n *= 1.5 if etat == Etat.TOMBE else (1.25 if etat == Etat.ESSOUFFLE else 1.0)
	vie -= n
	_cumul += n
	_flash = 1.0
	Sons.jouer_ici("impact", p, 1.0, 1.2)
	Effets.ici(self).gerbe(p, (p - _moi.global_position - Vector3(0, 1, 0)).normalized(), Color("ffd27a"), 9, 6.0, 50.0, 0.07, 0.4)
	_corps.choc(p, _plat(p - _region.joueur.global_position).normalized() * 2.0)
	if vie <= 0.0:
		_finir()
		return
	var ph := 1 if vie > vie_max * 2.0 / 3.0 else (2 if vie > vie_max / 3.0 else 3)
	if ph > phase:
		phase = ph
		_cumul = 99.0
	if etat == Etat.AFFUT and _cumul >= 9.0 or etat == Etat.RONDE and _cumul >= 12.0:
		_choir()


## Il tombe de sa borne, ou il se prend les pieds dans le voile.
func _choir() -> void:
	_cumul = 0.0
	_depart = _moi.global_position
	var d := _plat(global_position - _depart)
	_but = _sol(_depart + d.normalized() * (3.2 if _depart.y > global_position.y + 1.0 else 0.6))
	_aller(Etat.TOMBE)
	_corps.jouer("en_l_air" if _depart.y > global_position.y + 1.0 else "sonne", 1.0, 0.1, true)
	Sons.jouer_ici("degat", _depart, 0.0, 1.5)
	if phase == 1:
		_dire("aie", "« Aïe. Enfin, non. Personne n'a dit aïe. »", 3.4)
	for l in _draps:
		l.zone.collision_layer = 0


func _physics_process(dt0: float) -> void:
	_lent -= dt0
	var dt := dt0 * (0.35 if _lent > 0.0 else 1.0)
	_t += dt
	_temps += dt
	var j := _region.joueur
	_flash = maxf(0.0, _flash - dt * 4.0)
	var avant := _moi.global_position
	match etat:
		Etat.ABSENT:
			_attendre(j)
		Etat.ENTREE:
			_entrer(j)
		Etat.AFFUT:
			_affut(dt, j)
		Etat.SAUTE:
			_sauter(dt)
		Etat.RASSEMBLE:
			_rassembler(dt)
		Etat.RONDE:
			_ronde(dt, j)
		Etat.CHARGE:
			_charger(dt, j)
		Etat.DASH:
			_foncer(dt, j)
		Etat.ESSOUFFLE:
			_souffler(dt)
		Etat.TOMBE:
			_a_terre(dt)
		Etat.FIN:
			_fin(dt, j)
	_horloge(dt, j)
	if etat != Etat.PARTI and etat != Etat.ABSENT:
		_habiller(dt, (_moi.global_position - avant) / maxf(dt, 0.001))
	_derniere = j.global_position


## Le corps, puis le voile posé dessus.
func _habiller(dt: float, v: Vector3) -> void:
	var k := 1.0 - exp(-10.0 * dt)
	var veut := 1.0
	if etat == Etat.AFFUT:
		veut = 1.0 if _tire else (0.34 if _vise else 0.0)
	elif etat in [Etat.SAUTE, Etat.ENTREE, Etat.CHARGE]:
		veut = 0.0 if etat != Etat.CHARGE else 0.16
	_app = lerpf(_app, veut, k)
	_mat.set_shader_parameter("apparition", _app)
	_mat.set_shader_parameter("blesse", _flash)
	_mat.set_shader_parameter("dore", move_toward(_mat.get_shader_parameter("dore") if _mat.get_shader_parameter("dore") != null else 0.0, 1.0 if _passe and en_combat() else 0.0, dt * 3.0))
	_jambes.visible = _app > 0.55
	_zone.collision_layer = 4 if en_combat() and (etat != Etat.CHARGE) else 0
	_corps.vitesse = _plat(v) if etat in [Etat.RONDE, Etat.DASH, Etat.FIN] else Vector3.ZERO
	_corps.image(dt)
	# le voile suit la tête : il se tasse quand le lieutenant tombe
	var o := _moi.global_position
	var t := _corps.tete() + Vector3(0, 0.21, 0) - o
	var l := maxf(t.length(), 0.4)
	var y := t / l
	var x := y.cross(_moi.global_basis.z).normalized()
	var b := Basis(x, y * (l / HAUT), x.cross(y))
	_voile.global_transform = Transform3D(b, o)
	_mat.set_shader_parameter("traine", (_moi.global_basis.inverse() * -v).limit_length(9.0) * 0.055)


func _face(vers: Vector3, vite: float, dt: float) -> void:
	var d := vers - _moi.global_position
	if Vector2(d.x, d.z).length() > 0.05:
		_moi.rotation.y = lerp_angle(_moi.rotation.y, atan2(d.x, d.z), 1.0 - exp(-vite * dt))


# --- l'arrivée --------------------------------------------------------------------------
func _attendre(j: Joueur) -> void:
	if not _region.fait("vol") or not j.actif:
		return
	var d := j.global_position - global_position
	if Vector2(d.x, d.z).length() < 20.5 and absf(d.y) < 6.5 and j.au_sol():
		_aller(Etat.ENTREE)
		_moi.visible = true
		_moi.global_position = bornes[0]
		_app = 0.0
		if not _dit.has("personne"):
			_dire("personne", "« Il n'y a personne, ici. »", 3.2)
			Sons.jouer_ici("radio2", bornes[0], -2.0, 0.8)


func _entrer(_j: Joueur) -> void:
	if _t > 3.0:
		_dire("circulez", "« Circulez. C'est une place vide. Très, très vide. »", 3.4)
	if _t > (5.6 if phase == 1 and vie >= vie_max else 1.0):
		add_to_group("cibles")
		_reprendre()


## Ce qu'il fait ensuite, selon ce qui lui reste.
func _reprendre() -> void:
	_cumul = 0.0
	if phase == 2:
		_aller(Etat.RASSEMBLE)
		_dire("lequel", "« Vous voulez me voir ? Très bien. Lequel ? »", 3.4)
	elif phase == 3:
		_coucher()
		if not _dit.has("heure"):
			_dire("heure", "« Puisque c'est comme ça, on va tous être à l'heure. »", 3.4)
			Sons.jouer_ici("cloche", global_position, 6.0, 0.7)
		_charges = 0
		_preparer_charge()
	else:
		_partir_vers(_choisir())


## Les draps retombent, et ne se relèvent plus.
func _coucher() -> void:
	for d in _draps:
		d.zone.collision_layer = 0
		if d.visible:
			d.etat = 4
			var t := create_tween()
			t.tween_property(d.voile, "scale", Vector3(1.5, 0.03, 1.5), 0.35)
			t.tween_property(d.voile, "scale", Vector3(0.01, 0.01, 0.01), 0.9)
			t.tween_callback(func(): d.visible = false)


# --- en haut des bornes -----------------------------------------------------------------
## Une borne d'où il voit Soren, pas trop près, pas la même.
func _choisir() -> int:
	var j := _region.joueur.global_position
	var l := []
	for i in bornes.size():
		var d := _plat(bornes[i] - j).length()
		if i != _borne and d > 9.0 and d < 34.0:
			var o := bornes[i] + Vector3(0, 1.4, 0)
			var libre := _rayon(o, j + Vector3(0, 1.1, 0)).is_empty()
			l.append([(0.0 if libre else 20.0) + absf(d - 20.0) + randf() * 9.0, i])
	l.sort()
	return l[0][1] if not l.is_empty() else (_borne + 5) % bornes.size()


func _rayon(a: Vector3, b: Vector3) -> Dictionary:
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1))


func _partir_vers(i: int) -> void:
	_borne = i
	_depart = _moi.global_position
	_but = bornes[i]
	_aller(Etat.SAUTE)
	_corps.jouer("bond", 1.0, 0.1)
	Sons.jouer_ici("saut", _depart, -4.0, 0.8)


func _sauter(dt: float) -> void:
	var d := clampf(_depart.distance_to(_but) / 24.0, 0.55, 1.15)
	var k := clampf(_t / d, 0.0, 1.0)
	_moi.global_position = _depart.lerp(_but, k) + Vector3(0, 4.0 * k * (1.0 - k) * 3.2, 0)
	_face(_but, 8.0, dt)
	# des fils d'or tombent du voile : on peut le suivre des yeux
	if fmod(_temps, 0.05) < dt:
		Effets.ici(self).gerbe(_moi.global_position + Vector3(0, 0.8, 0), Vector3.DOWN, OR_, 2, 1.0, 70.0, 0.06, 1.1)
	if k >= 1.0:
		_corps.arreter(0.1)
		Sons.jouer_ici("pas_lourd", _but, -6.0, 1.5)
		_cumul = 0.0
		_aller(Etat.AFFUT)


func _affut(dt: float, j: Joueur) -> void:
	var but := j.global_position + Vector3(0, 0.6 if j.bas else 1.1, 0)
	_face(but, 12.0, dt)
	_corps.viser = true
	_corps.cible = but
	# il déteste qu'on vienne le voir
	if _plat(j.global_position - _moi.global_position).length() < 2.6 and absf(j.global_position.y - _moi.global_position.y) < 1.6:
		_dire("pousse", "« Ah non ! Pas de contact ! »", 2.6)
		vie -= 3.0
		_flash = 1.0
		_choir()
		if vie <= 0.0:
			_finir()
		return
	var pause: float = [0.75, 0.7, 0.55][phase - 1]
	var long: float = [1.35, 1.2, 1.0][phase - 1]
	var o := _corps.bouche()
	_vise = _t > pause
	if not _tire and _vise:
		if _t < pause + long - 0.26:
			_sens = (but - o).normalized()
		else:
			# il ne corrige plus : le fil s'épaissit
			_fil.material_override.albedo_color.a = 1.0
		var r := _rayon(o, o + _sens * 60.0)
		_fil.visible = true
		_tendre(_fil, o, r.position if not r.is_empty() else o + _sens * 60.0)
		_fil.scale.x *= 1.0 if _t < pause + long - 0.26 else 2.4
		_dire("fil", "Un fil rouge. Quelqu'un te vise, et il n'y a personne au bout.", 3.2)
		if _t > pause + long:
			_coup(o, j)
	elif _tire and _t > pause + long + [1.5, 1.35, 1.15][phase - 1]:
		_corps.viser = false
		_partir_vers(_choisir())


func _coup(o: Vector3, j: Joueur) -> void:
	_tire = true
	_fil.visible = false
	_fil.material_override.albedo_color.a = 0.75
	var r := _rayon(o, o + _sens * 60.0)
	var b: Vector3 = r.position if not r.is_empty() else o + _sens * 60.0
	_corps.recul(0.9)
	Sons.jouer_ici("decharge", o, 2.0, 1.5)
	_trace.visible = true
	_tendre(_trace, o, b)
	_trace.material_override.albedo_color.a = 0.9
	var t := create_tween()
	t.tween_property(_trace.material_override, "albedo_color:a", 0.0, 0.28)
	t.tween_callback(func(): _trace.visible = false)
	Effets.ici(self).gerbe(b, -_sens, Color(1.0, 0.7, 0.4), 8, 6.0, 60.0, 0.07, 0.3)
	var c := j.global_position + Vector3(0, 0.5 if j.bas else 0.95, 0)
	if Geometry3D.get_closest_point_to_segment(c, o, b).distance_to(c) < (0.55 if j.bas else 0.75):
		j.blesser(14.0, o)


# --- les draps --------------------------------------------------------------------------
func _rang(i: int) -> Vector3:
	var a := _tour + TAU * i / NB
	return _sol(global_position + Vector3(cos(a), 0, sin(a)) * 11.0)


## Tous les draps sortent du sien, et on ne sait plus.
func _rassembler(dt: float) -> void:
	var c := _sol(global_position + Vector3(0, 0, 3.4))
	if _t < 1.1:
		if _t <= dt * 1.5:
			_depart = _moi.global_position
			_corps.jouer("bond", 1.0, 0.1)
		var k := clampf(_t / 1.0, 0.0, 1.0)
		_moi.global_position = _depart.lerp(c, k) + Vector3(0, 4.0 * k * (1.0 - k) * 2.0, 0)
		_face(c, 8.0, dt)
		return
	if not _tire:
		_tire = true
		_corps.arreter(0.1)
		_place = randi() % NB
		_tour = randf() * TAU
		Sons.jouer_ici("passe", c, 2.0, 0.7)
		Effets.ici(self).fumee(c + Vector3(0, 0.8, 0), Vector3.UP, 8, 1.2, 2.0, 1.0, Color("efe6d2"))
		var l := range(NB)
		l.erase(_place)
		for i in _draps.size():
			var d := _draps[i]
			d.place = l[i]
			d.visible = not _passe
			d.global_position = c
			d.etat = 0
			d.t = 0.0
			d.coups = 0.0
			d.voile.scale = Vector3.ONE
	for d in _draps:
		_glisser(d, _rang(d.place), 5.0, dt)
	_moi.global_position = _moi.global_position.move_toward(_rang(_place), 9.0 * dt)
	_face(_rang(_place), 8.0, dt)
	if _t > 2.7:
		_cumul = 0.0
		_cadence = 1.0
		_aller(Etat.RONDE)


func _glisser(d: Drap, p: Vector3, vite: float, dt: float) -> void:
	var a := d.global_position
	d.global_position = d.global_position.lerp(p, 1.0 - exp(-vite * dt))
	var v := (d.global_position - a) / maxf(dt, 0.001)
	if v.length() > 0.4:
		d.rotation.y = lerp_angle(d.rotation.y, atan2(v.x, v.z), 1.0 - exp(-7.0 * dt))
	d.mat.set_shader_parameter("traine", (d.global_basis.inverse() * -v).limit_length(9.0) * 0.055)


func _ronde(dt: float, j: Joueur) -> void:
	_tour += dt * (0.46 if not _passe else 0.62)
	_cadence -= dt
	if _t > 9.0 and not _region.fait("voile_astuce"):
		if _region.memoire:
			_region.faire("voile_astuce")
			_dire("anneau", "L'anneau d'or est là aussi, au milieu de la place. La Mémoire pourrait trier tout ça.", 4.4)
	# le vrai : il tourne avec les autres, et il tire de temps en temps
	if not _vise and not _tire:
		var p := _rang(_place)
		_moi.global_position = _moi.global_position.move_toward(p, (9.0 if _moi.global_position.distance_to(p) > 1.0 else 7.0) * dt)
		_face(_moi.global_position + _plat(p - _moi.global_position).normalized() * 2.0 if _moi.global_position.distance_to(p) > 0.3 else _rang_suivant(_place), 9.0, dt)
	if _cadence <= 0.0 and j.actif:
		var libres := _draps.filter(func(d): return d.etat == 0)
		if (randf() < 0.42 or libres.is_empty() or _passe) and not _vise:
			_vise = true
			_tic = 0.0
			_cadence = 2.6
		elif not libres.is_empty() and not _passe:
			var d: Drap = libres.pick_random()
			d.etat = 1
			d.t = 0.0
			_cadence = 1.35
	if _vise or _tire:
		_tic += dt
		var but := j.global_position + Vector3(0, 0.6 if j.bas else 1.1, 0)
		_face(but, 12.0, dt)
		_corps.viser = true
		_corps.cible = but
		var o := _corps.bouche()
		if not _tire:
			if _tic < 0.8:
				_sens = (but - o).normalized()
			var r := _rayon(o, o + _sens * 60.0)
			_fil.visible = true
			_tendre(_fil, o, r.position if not r.is_empty() else o + _sens * 60.0)
			if _tic > 1.05:
				_coup(o, j)
				_vise = false
		elif _tic > 1.6:
			_tire = false
			_corps.viser = false
	for d in _draps:
		_mener(d, dt, j)


func _rang_suivant(i: int) -> Vector3:
	var a := _tour + TAU * i / NB + 0.3
	return _sol(global_position + Vector3(cos(a), 0, sin(a)) * 11.0)


## Un drap vide : il tourne, puis il fonce, manches en avant.
func _mener(d: Drap, dt: float, j: Joueur) -> void:
	d.t += dt
	d.visible = not _passe
	d.zone.collision_layer = 4 if d.visible and d.etat != 4 else 0
	d.mat.set_shader_parameter("apparition", 1.0)
	match d.etat:
		0:
			_glisser(d, _rang(d.place), 4.0, dt)
			d.rotation.y = lerp_angle(d.rotation.y, atan2(_rang_suivant(d.place).x - d.global_position.x, _rang_suivant(d.place).z - d.global_position.z), 0.2)
		1:
			var v := j.global_position - d.global_position
			d.rotation.y = lerp_angle(d.rotation.y, atan2(v.x, v.z), 0.25)
			d.mat.set_shader_parameter("gonfle", sin(clampf(d.t / 0.7, 0.0, 1.0) * PI * 0.5))
			d.voile.position.y = 0.35 * sin(clampf(d.t / 0.7, 0.0, 1.0) * PI * 0.5)
			if d.t > 0.7:
				d.etat = 2
				d.t = 0.0
				d.touche = false
				d.vers = _plat(v).normalized()
				Sons.jouer_ici("passe", d.global_position, 0.0, 1.5)
		2:
			if _passe:
				d.etat = 3
			d.global_position += d.vers * 15.0 * dt
			d.mat.set_shader_parameter("traine", d.global_basis.inverse() * -d.vers * 0.6)
			var q := j.global_position - d.global_position
			if not d.touche and Vector2(q.x, q.z).length() < 1.05 and q.y < 1.7 and q.y > -1.0:
				d.touche = true
				j.blesser(9.0, d.global_position)
			if d.t > 1.15 or _plat(d.global_position - global_position).length() > 24.0:
				d.etat = 3
				d.t = 0.0
		3:
			d.mat.set_shader_parameter("gonfle", 0.0)
			d.voile.position.y = lerpf(d.voile.position.y, 0.0, 0.2)
			_glisser(d, _rang(d.place), 2.2, dt)
			if d.t > 1.2:
				d.etat = 0
		4:
			# à plat : puis quelque chose le relève
			var k := smoothstep(0.0, 0.3, d.t) * (1.0 - smoothstep(4.6, 5.2, d.t))
			d.voile.scale = Vector3(1.0 + 0.5 * k, maxf(1.0 - k, 0.04), 1.0 + 0.5 * k)
			d.voile.position.y = lerpf(d.voile.position.y, 0.0, 0.3)
			d.mat.set_shader_parameter("gonfle", 0.0)
			d.mat.set_shader_parameter("traine", Vector3.ZERO)
			if d.t > 5.2:
				d.etat = 3
				d.t = 0.0
				d.coups = 0.0
				d.voile.scale = Vector3.ONE


# --- le Cadran en marche ------------------------------------------------------------------
func _preparer_charge() -> void:
	_aller(Etat.CHARGE)
	_depart = _moi.global_position
	var j := _region.joueur.global_position
	var a := atan2(j.z - global_position.z, j.x - global_position.x) + PI + randf_range(-1.3, 1.3)
	_but = _sol(global_position + Vector3(cos(a), 0, sin(a)) * 15.5)
	_corps.viser = false
	_corps.jouer("bond", 1.0, 0.1)


func _charger(dt: float, j: Joueur) -> void:
	if _t < 0.75:
		var k := _t / 0.75
		_moi.global_position = _depart.lerp(_but, k) + Vector3(0, 4.0 * k * (1.0 - k) * 1.6, 0)
		_face(j.global_position, 10.0, dt)
		return
	_moi.global_position = _but
	# une bande rouge au sol : il va passer là
	if _t < 1.5:
		_sens = _plat(j.global_position - _but).normalized()
	_face(_but + _sens, 20.0, dt)
	if not _tire:
		_tire = true
		_corps.jouer("furtif", 1.0, 0.15)
		Sons.jouer_ici("lame", _but, 0.0, 0.8)
		if _dit.has("heure") and not _dit.has("aiguilles"):
			_dire("aiguilles", "Il a remis le Cadran en marche. Saute par-dessus les aiguilles.", 3.6)
	_bande.visible = true
	var l := _portee()
	_bande.global_transform = Transform3D(Basis(Vector3.UP, atan2(_sens.x, _sens.z)) * Basis.from_scale(Vector3(1, 1, l)), _but + _sens * l * 0.5 + Vector3(0, 0.07, 0))
	_bande.material_override.albedo_color.a = 0.26 + 0.2 * absf(sin(_t * 11.0))
	if _t > 1.85:
		_aller(Etat.DASH)
		_tire = true
		_corps.jouer("poignard", 1.0, 0.08, true)
		Sons.jouer_ici("dash", _but, 3.0, 1.1)


## Jusqu'où il fonce : l'autre bord du Cadran.
func _portee() -> float:
	var p := _plat(_but - global_position)
	var b := p.dot(_sens)
	return clampf(-b + sqrt(maxf(0.0, b * b + 17.0 * 17.0 - p.length_squared())), 6.0, 33.0)


func _foncer(dt: float, j: Joueur) -> void:
	var l := _portee()
	var k := clampf(_t * 27.0 / l, 0.0, 1.0)
	_moi.global_position = _but + _sens * l * k
	var q := j.global_position - _moi.global_position
	if _tire and Vector2(q.x, q.z).length() < 1.15 and q.y < 1.6 and q.y > -1.0:
		_tire = false
		j.blesser(14.0, _moi.global_position)
	if k >= 1.0:
		_aller(Etat.ESSOUFFLE)
		_corps.jouer("essouffle", 1.0, 0.2)
		_charges += 1
		_cumul = 0.0


func _souffler(_dt: float) -> void:
	if _t > 1.9:
		_corps.arreter()
		if _charges >= 3:
			_charges = 0
			_partir_vers(_choisir())
		else:
			_preparer_charge()


func _a_terre(_dt: float) -> void:
	var k := clampf(_t / 0.45, 0.0, 1.0)
	_moi.global_position = Vector3(lerpf(_depart.x, _but.x, k), lerpf(_depart.y, _but.y, k * k), lerpf(_depart.z, _but.z, k))
	if k >= 1.0 and not _tire:
		_tire = true
		_corps.jouer("sonne", 1.0, 0.1, true)
		Sons.jouer_ici("presse", _but, -2.0, 1.4)
		Effets.ici(self).fumee(_but + Vector3(0, 0.3, 0), Vector3.UP, 5, 0.7, 2.0, 0.8, Color(0.62, 0.68, 0.74))
	if _t > 2.7:
		_corps.arreter()
		_reprendre()


# --- les aiguilles ------------------------------------------------------------------------
func _tourner(dt: float) -> void:
	for i in 2:
		_angles[i] += VITESSE[i] * _vit * dt
		_aiguilles[i].rotation.y = -_angles[i]


func _horloge(dt: float, j: Joueur) -> void:
	var marche := _passe or (phase == 3 and en_combat())
	_vit = move_toward(_vit, (1.0 if phase == 3 and en_combat() else 0.72) if marche else 0.0, dt * 0.7)
	_tourner(dt)
	for f in _solides:
		if f.disabled != (_vit > 0.02):
			f.set_deferred("disabled", _vit > 0.02)
	if _vit <= 0.02:
		return
	_tic -= 0.0
	if fmod(_temps, 1.0) < dt:
		Sons.jouer_ici("tic", global_position + Vector3(0, 1, 0), 2.0, 0.6)
	if _vit < 0.3:
		return
	var p := to_local(j.global_position)
	if p.y < 0.95 and p.y > -0.5 and _sous(p):
		j.blesser(10.0, j.global_position - _pousse(p))
	# lui aussi peut se faire balayer, quand il ne regarde pas
	if etat in [Etat.ESSOUFFLE, Etat.RONDE] and _sous(to_local(_moi.global_position)):
		if etat == Etat.ESSOUFFLE or _flash > 0.05 or _vise:
			vie -= 4.0
			_flash = 1.0
			_choir()
			_dire("balaye", "« Qui a remis cette horreur en marche ? »" if phase == 2 else "« C'est moi qui l'ai remontée, je sais ! »", 3.0)
			if vie <= 0.0:
				_finir()


## Une aiguille passe-t-elle là ?
func _sous(p: Vector3) -> bool:
	for i in 2:
		var d := Vector2(p.x, p.z).rotated(-_angles[i])
		if d.x > 2.4 and d.x < LONG[i] and absf(d.y) < LARGE[i] * 0.75 + 0.3:
			return true
	return false


func _pousse(p: Vector3) -> Vector3:
	for i in 2:
		var d := Vector2(p.x, p.z).rotated(-_angles[i])
		if d.x > 0.0 and absf(d.y) < LARGE[i] * 0.75 + 0.3:
			var v := Vector2(0, signf(VITESSE[i])).rotated(_angles[i])
			return Vector3(v.x, 0, v.y)
	return Vector3.FORWARD


# --- la fin -------------------------------------------------------------------------------
func _finir() -> void:
	if etat == Etat.FIN:
		return
	vie = 0.0
	_aller(Etat.FIN)
	remove_from_group("cibles")
	_zone.collision_layer = 0
	_trace.visible = false
	for d in _draps:
		d.visible = false
		d.zone.collision_layer = 0
	_depart = _moi.global_position
	_but = _sol(global_position + _plat(_depart - global_position).limit_length(12.0))
	_corps.viser = false
	_corps.jouer("a_genoux", 1.0, 0.15, true)
	_region.joueur.invulnerable = 6.0
	_region.joueur.secouer(0.4)
	Engine.time_scale = 0.35
	Sons.jouer_ici("cloche", global_position, 6.0, 0.8)
	_region.faire("voile_battu")
	await get_tree().create_timer(0.8, true, false, true).timeout
	Engine.time_scale = 1.0


func _fin(dt: float, j: Joueur) -> void:
	if _t < 1.0:
		_moi.global_position = _depart.lerp(_but, smoothstep(0.0, 0.6, _t))
		_face(j.global_position, 6.0, dt)
	elif _t < 4.2:
		_face(j.global_position, 6.0, dt)
		if _t > 1.2:
			_dire("drap", "« Bon. D'accord. C'était un drap. »", 3.0)
	elif not _tire:
		# il laisse tout tomber, et il s'en va
		_tire = true
		_voile.visible = false
		Sons.jouer_ici("claque", _moi.global_position, 0.0, 0.7)
		Effets.ici(self).fumee(_moi.global_position + Vector3(0, 1.0, 0), Vector3.UP, 6, 0.9, 1.6, 0.9, Color("efe6d2"))
		_laisser()
		_corps.jouer("se_leve", 1.3, 0.15)
		_dire("jamais", "« Vous direz au capitaine que vous ne m'avez jamais vu. Ça, au moins, c'est presque vrai. »", 4.4)
	elif _t > 5.6:
		# vers l'avenue du sud, sans se retourner
		var v := _plat(global_position + Vector3(0, 0, 60) - _moi.global_position).normalized()
		_moi.global_position += v * 7.5 * dt
		var r := _rayon(_moi.global_position + Vector3(0, 1.6, 0), _moi.global_position + Vector3(0, -3.0, 0))
		if not r.is_empty():
			_moi.global_position.y = r.position.y
		_face(_moi.global_position + v, 7.0, dt)
		if _t > 12.0:
			_partir()
			vaincu.emit()
	elif _t > 4.9:
		_face(global_position + Vector3(0, 0, 60), 7.0, dt)


## La troisième clé, et le Voile.
func _laisser() -> void:
	var c := _moi.global_position if _moi.visible else _sol(global_position + Vector3(0, 0, 4.0))
	var o: Objet = load("res://scenes/region/objet.tscn").instantiate()
	o.name = "CleCoeur3"
	o.genre = Objet.Genre.CLE
	o.texte = "Troisième clé du Cœur. Celle-là, personne ne te l'a donnée : elle a été volée deux fois dans la même nuit."
	var v: Objet = load("res://scenes/region/objet.tscn").instantiate()
	v.name = "LeVoile"
	v.genre = Objet.Genre.VOILE
	v.texte = "Le Voile. Sous lui, on ne te voit plus, tant que tu te tais. Il sent un peu le lieutenant. Il servira le jour où il faudra entrer chez la Main Noire sans frapper."
	var places := _places(c)
	for e in [[o, places[0]], [v, places[1]]]:
		if String(e[0].name) in _region._pris_noms:
			e[0].free()
			continue
		_region.get_node("Objets").add_child(e[0])
		e[0].global_position = _sol(e[1]) + Vector3(0, 0.1, 0)
		e[0].pris.connect(_region._pris)


## Deux endroits dégagés près de lui : ni sur le moyeu, ni sous une aiguille.
func _places(c: Vector3) -> Array:
	var l := []
	for r in [2.2, 3.4, 5.0, 7.0, 9.0]:
		for i in 12:
			var p := _sol(c + Vector3(cos(TAU * i / 12.0), 0, sin(TAU * i / 12.0)) * r)
			var q := to_local(p)
			var loin := Vector2(q.x, q.z).length()
			if loin < 4.0 or loin > 16.0 or _pres_aiguille(q):
				continue
			if l.is_empty() or (l[0] as Vector3).distance_to(p) > 1.9:
				l.append(p)
			if l.size() == 2:
				return l
	return [_sol(global_position + Vector3(0, 0, 9.0)), _sol(global_position + Vector3(2.5, 0, 9.0))]


func _pres_aiguille(p: Vector3) -> bool:
	for i in 2:
		var d := Vector2(p.x, p.z).rotated(-_angles[i])
		if d.x > -4.0 and d.x < LONG[i] + 1.0 and absf(d.y) < LARGE[i] + 1.1:
			return true
	return false


func _exit_tree() -> void:
	Engine.time_scale = 1.0
