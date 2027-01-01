class_name Doyenne
extends Node3D
## La Doyenne, gardienne du temple de la Mémoire : le visage de la plus vieille des Oumé, cassé en sept.
## Aujourd'hui, ses morceaux volent autour de Soren et lui tombent dessus : on ne lui fait presque rien. Avec la Mémoire, elle est entière, les colonnes sont debout,
## et après chaque regard son front s'ouvre : c'est là. Le nœud est au milieu de l'arène, au sol.

signal vaincue

enum Etat { DORT, EVEIL, MORCEAUX, ENTIERE, FIN, PAIX }

@export var places := PackedVector3Array()      # où vont les morceaux, dans le visage
@export var place_finale := Vector3.ZERO
@export var colonnes := PackedVector3Array()
@export var vie_max := 80.0
const DOSSIER := "res://scenes/region/memoire/piece_%s.res"
const VISAGE := Vector3(0, 5.4, 0)
const FRONT := Vector3(0, 1.95, -1.55)
const YEUX := Vector3(0, 0.25, -1.3)
var marge_frein := 1.5
var rayon_cible := 1.2
var vie := 80.0
var phase := 1
var etat := Etat.DORT
var _t := 0.0
var _temps := 0.0
var _ecl: Array[Node3D] = []
var _zones: Array[Zone] = []
var _e: Array[int] = []               # ce que fait chaque morceau : 0 tourne, 1 vise, 2 plonge, 3 planté, 4 remonte
var _te: Array[float] = []
var _but: Array[Vector3] = []
var _fele: Array[float] = []
var _ronds: Array[MeshInstance3D] = []
var _tete: Node3D                     # le visage entier : il porte le cœur, les volets, le halo
var _coeur: Zone
var _dcoeur: MeshInstance3D
var _volets: Array[Node3D] = []
var _halo: MeshInstance3D
var _rayon: MeshInstance3D
var _fil: MeshInstance3D
var _choc: MeshInstance3D
var _yeux: OmniLight3D
var _ouvert := 0.0
var _cadence := 1.5
var _cap := 0.0
var _vise := Vector3(0, 0, -1)
var _moment := ""                     # pour l'entière : regard, ouverte, chant
var _tm := 0.0
var _ondes := 0
var _flash := 0.0
var _dit := {}
var _region: Region
var _mat: ShaderMaterial
var _m_coeur: StandardMaterial3D


## Ce que les tirs touchent.
class Zone:
	extends Area3D
	var corps: Doyenne
	var genre := ""
	var num := 0

	func preparer(c: Doyenne, g: String, n: int, r: float) -> Zone:
		corps = c
		genre = g
		num = n
		collision_layer = 4
		collision_mask = 0
		monitoring = false
		var f := CollisionShape3D.new()
		f.shape = SphereShape3D.new()
		f.shape.radius = r
		add_child(f)
		return self

	func toucher(n: float, p: Vector3) -> void:
		corps.recevoir(self, n, p)

	func toucher_tir(tir: String, p: Vector3, _dir: Vector3) -> Vector3:
		corps.recevoir(self, {"charge": 5.0, "percuteur": 3.0, "percuteur_fort": 8.0, "eclats": 0.75, "eclats_forts": 1.1, "ricochet": 1.2, "ricochet_fort": 5.0}.get(tir, 1.0), p)
		return Vector3.ZERO


func _ready() -> void:
	vie = vie_max
	add_to_group("boss")
	add_to_group("scannables")
	add_to_group("souvenirs")
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	var sol := _region.get_node("Ville").find_child("arene_*", false, false) as MeshInstance3D
	_mat = (sol.material_override as ShaderMaterial).duplicate()
	_tete = Node3D.new()
	_tete.position = VISAGE
	add_child(_tete)
	for i in 7:
		var n := Node3D.new()
		add_child(n)
		n.add_child(_piece("eclat%d" % i))
		var z: Zone = Zone.new().preparer(self, "eclat", i, 1.05)
		n.add_child(z)
		_ecl.append(n)
		_zones.append(z)
		_e.append(0)
		_te.append(0.0)
		_but.append(Vector3.ZERO)
		_fele.append(0.0)
		var a := TAU * i / 7.0
		n.position = Vector3(cos(a) * 3.4, 0.55, sin(a) * 3.4)
		n.rotation = Vector3(PI * 0.5 + 0.12 * sin(i * 3.0), 0, 0.3 * cos(i * 5.0))
		var r := MeshInstance3D.new()
		r.mesh = TorusMesh.new()
		r.mesh.inner_radius = 1.45
		r.mesh.outer_radius = 1.75
		r.mesh.rings = 30
		r.mesh.ring_segments = 4
		r.scale.y = 0.15
		r.material_override = Portail._lueur(Lisere.DANGER)
		r.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		r.visible = false
		add_child(r)
		_ronds.append(r)
	_coeur = Zone.new().preparer(self, "coeur", 0, 0.62)
	_coeur.position = FRONT
	_coeur.collision_layer = 0
	_tete.add_child(_coeur)
	_dcoeur = _piece("coeur")
	_dcoeur.position = FRONT + Vector3(0, 0, 0.12)
	_tete.add_child(_dcoeur)
	_m_coeur = StandardMaterial3D.new()
	_m_coeur.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_m_coeur.albedo_color = Color("ffdf9a")
	_dcoeur.material_override = _m_coeur
	for s: float in [-1.0, 1.0]:
		var v := Node3D.new()
		v.position = FRONT + Vector3(s * 0.44, 0, 0.10)
		_tete.add_child(v)
		var m := _piece("voletG" if s < 0.0 else "voletD")
		m.position.x = -s * 0.44
		v.add_child(m)
		_volets.append(v)
	_halo = _piece("halo")
	_halo.material_override = PetitOume.voile()
	_halo.position = Vector3(0, 0.3, 1.1)
	_tete.add_child(_halo)
	_rayon = _tube(0.34, Color(1.0, 0.52, 0.26, 0.85))
	_fil = _tube(0.05, Color(1.0, 0.45, 0.30, 0.8))
	_choc = MeshInstance3D.new()
	_choc.mesh = SphereMesh.new()
	_choc.mesh.radius = 0.7
	_choc.mesh.height = 1.4
	_choc.material_override = _rayon.material_override
	_choc.visible = false
	add_child(_choc)
	_yeux = OmniLight3D.new()
	_yeux.light_color = Color(1.0, 0.62, 0.40)
	_yeux.omni_range = 11.0
	_yeux.light_energy = 0.0
	_yeux.position = YEUX + Vector3(0, 0, -1.2)
	_tete.add_child(_yeux)
	_tete.visible = false
	(_region.get_node("Joueur") as Joueur).mort.connect(_tombe)
	if _region.fait("doyenne"):
		_apaiser()


func _piece(n: String) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = load(DOSSIER % n)
	m.material_override = _mat
	m.layers = 2
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m


func _tube(r: float, c: Color) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = CylinderMesh.new()
	m.mesh.top_radius = r
	m.mesh.bottom_radius = r
	m.mesh.height = 1.0
	m.mesh.radial_segments = 9
	m.mesh.rings = 1
	var t := StandardMaterial3D.new()
	t.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	t.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	t.albedo_color = c
	m.material_override = t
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


func en_combat() -> bool:
	return etat == Etat.MORCEAUX or etat == Etat.ENTIERE


func ralentie() -> bool:
	return false


func centre() -> Vector3:
	if etat == Etat.ENTIERE:
		return _coeur.global_position if _ouvert > 0.5 else _tete.global_position
	var c: Camera3D = _region.joueur.camera
	var mieux := _ecl[0].global_position
	var a := 9.0
	for i in 7:
		var k := (_ecl[i].global_position - c.global_position).angle_to(-c.global_basis.z) - (0.25 if _e[i] == 3 else 0.0)
		if k < a:
			a = k
			mieux = _ecl[i].global_position
	return mieux


func fiche() -> Array:
	if etat == Etat.PAIX:
		return ["doyenne", "LA DOYENNE", "Entière, et de bonne humeur. Enfin, on ne peut pas en être sûr."]
	return ["doyenne", "LA DOYENNE", "Le visage de la plus vieille des Oumé. En morceaux, elle ne sent presque rien. Il faudrait la voir entière, comme avant. Les colonnes d'avant aussi seraient utiles."]


func _dire(cle: String, t: String, d := 3.6, encore := false) -> void:
	if _dit.has(cle) and not encore:
		return
	_dit[cle] = true
	_region.hud.dire(t, d)


func _parler(t: String, d := 3.4) -> void:
	_region.hud.dire(t if _region.langue else "« Ou-ma né ti-so ? »", d)
	Repetiteur.syllabes(_tete, "ou-ma-né-ti-so", 0.5, 6.0)


func _aller(e: Etat) -> void:
	etat = e
	_t = 0.0


func reveiller() -> void:
	_aller(Etat.EVEIL)
	add_to_group("cibles")
	Sons.jouer_ici("eboule", global_position, 4.0, 0.6)
	_parler("« Qui a laissé descendre quelqu'un ? »")


## La Mémoire s'ouvre, ou se referme.
func epoque(passe: bool) -> void:
	if not en_combat():
		return
	if passe:
		_aller(Etat.ENTIERE)
		_moment = "arrive"
		_tm = 0.0
		_cap = _vers_joueur()
		for i in 7:
			_e[i] = 0
			_ronds[i].visible = false
		_dire("entiere", "Elle se souvient d'elle. Mets une colonne entre son regard et toi.", 4.0)
	else:
		_aller(Etat.MORCEAUX)
		_cadence = 1.9
		_rayon.visible = false
		_fil.visible = false
		_choc.visible = false
		_coeur.collision_layer = 0
		Sons.jouer_ici("casse_pot2", _tete.global_position, 5.0, 0.5)
		for i in 7:
			_e[i] = 0
			_te[i] = 0.0


func _vers_joueur() -> float:
	var d := _region.joueur.global_position - global_position
	return atan2(-d.x, -d.z)


func _tombe() -> void:
	if not en_combat() and etat != Etat.EVEIL:
		return
	# Soren est tombé : elle se repose, et elle retrouve la vie du début de la phase
	vie = vie_max * (4 - phase) / 3.0
	_aller(Etat.DORT)
	remove_from_group("cibles")
	_rayon.visible = false
	_fil.visible = false
	_choc.visible = false
	_coeur.collision_layer = 0
	_tete.visible = false
	for i in 7:
		_e[i] = 0
		_ronds[i].visible = false


func recevoir(z: Zone, n: float, p: Vector3) -> void:
	if not en_combat():
		return
	if z.genre == "coeur" and _ouvert > 0.45:
		_flash = 1.0
		vie -= n
		Sons.jouer_ici("impact", p, 2.0, 1.3)
		Effets.ici(self).gerbe(p, (p - _tete.global_position).normalized(), Color(1.0, 0.86, 0.55), 10, 7.0, 45.0, 0.08, 0.4)
		_verifier()
		return
	Sons.jouer_ici("ricoche", p, -6.0, 0.8)
	Effets.ici(self).gerbe(p, Vector3.UP, Color(0.78, 0.80, 0.84), 4, 4.0, 60.0, 0.06, 0.3)
	if etat == Etat.MORCEAUX:
		_fele[z.num] += n
		if _e[z.num] == 3 and _fele[z.num] >= 6.0:
			# un morceau planté, bien touché : il reste au sol un moment
			_fele[z.num] = 0.0
			_te[z.num] = -3.5
			vie -= 1.5
			Sons.jouer_ici("casse_pot1", p, 2.0, 0.7)
			_verifier()
		_dire("rien", "En morceaux, elle ne sent presque rien. Elle se souvient sûrement d'avoir été entière.", 4.5)


func _verifier() -> void:
	if vie <= 0.0:
		_finir()
		return
	var ph := 1 if vie > vie_max * 2.0 / 3.0 else (2 if vie > vie_max / 3.0 else 3)
	if ph > phase:
		phase = ph
		Sons.jouer_ici("tym_cri", _tete.global_position, 2.0, 0.55)
		_region.joueur.secouer(0.4)
		_parler(["", "", "« Tenez-vous droit quand je vous regarde. »", "« J'étais déjà vieille quand cette pierre était jeune. »"][phase])


func _physics_process(dt: float) -> void:
	_t += dt
	_temps += dt
	var j := _region.joueur
	_flash = maxf(0.0, _flash - dt * 4.0)
	_m_coeur.albedo_color = Color("ffdf9a").lerp(Color(1.0, 0.45, 0.25), _flash)
	match etat:
		Etat.DORT:
			for i in 7:
				var a := TAU * i / 7.0
				_poser(i, Vector3(cos(a) * 3.4, 0.55, sin(a) * 3.4), Basis.from_euler(Vector3(PI * 0.5 + 0.12 * sin(i * 3.0), 0, 0.3 * cos(i * 5.0))), 2.0, dt)
			var d := j.global_position - global_position
			if d.y < 2.0 and d.y > -1.0 and Vector2(d.x, d.z).length() < 15.0 and j.au_sol() and j.actif:
				reveiller()
		Etat.EVEIL:
			for i in 7:
				var a := TAU * i / 7.0 + _t * 0.8
				var k := smoothstep(0.15 * i, 0.15 * i + 1.6, _t)
				_poser(i, Vector3(cos(a) * lerpf(3.4, 6.5, k), lerpf(0.55, 4.6, k) + 0.1 * sin(_temps * 20.0) * (1.0 - k), sin(a) * lerpf(3.4, 6.5, k)), _face(i), 4.0, dt)
			if _t > 3.0:
				if _region.has_node("Memoire") and _region.get_node("Memoire").active:
					etat = Etat.MORCEAUX
					epoque(true)
				else:
					_aller(Etat.MORCEAUX)
					_cadence = 0.6
		Etat.MORCEAUX:
			_morceler(dt, j)
		Etat.ENTIERE:
			_regarder(dt, j)
		Etat.FIN:
			_fin(dt)
		Etat.PAIX:
			_tete.position.y = to_local(place_finale).y + 0.04 * sin(_temps * 0.7)
	_ouvrir(dt)


func _ouvrir(dt: float) -> void:
	var veut := 1.0 if etat == Etat.ENTIERE and _moment == "ouverte" else 0.0
	_ouvert = move_toward(_ouvert, veut, dt * 3.0)
	_volets[0].rotation.y = -2.1 * _ouvert
	_volets[1].rotation.y = 2.1 * _ouvert
	_coeur.collision_layer = 4 if _ouvert > 0.45 else 0
	_halo.rotation.z += dt * 0.25


## Un morceau va à sa place, en douceur.
func _poser(i: int, p: Vector3, b: Basis, vite: float, dt: float) -> void:
	var k := 1.0 - exp(-vite * dt)
	_ecl[i].position = _ecl[i].position.lerp(p, k)
	_ecl[i].quaternion = _ecl[i].quaternion.slerp(b.get_rotation_quaternion(), k).normalized()


## Le morceau regarde vers Soren.
func _face(i: int) -> Basis:
	var d := _region.joueur.camera.global_position - _ecl[i].global_position
	d.y *= 0.5
	return Basis.looking_at(d.normalized() if d.length() > 0.5 else Vector3.FORWARD) * Basis.from_euler(Vector3(0, 0, 0.3 * sin(_temps * 0.9 + i)))


# --- aujourd'hui : en morceaux ------------------------------------------------------
func _morceler(dt: float, j: Joueur) -> void:
	_tete.visible = false
	var c := to_local(j.global_position)
	c.y = 0.0
	c = c.limit_length(6.5)
	_cadence -= dt
	if _cadence <= 0.0 and j.actif:
		var n := 1 if phase < 3 else 2
		var l := range(7).filter(func(i): return _e[i] == 0)
		l.shuffle()
		for i in l.slice(0, n):
			_e[i] = 1
			_te[i] = -0.28 * l.find(i)
			_fele[i] = 0.0
		_cadence = [1.65, 1.3, 1.45][phase - 1]
	for i in 7:
		_te[i] += dt
		var t := _te[i]
		var a := TAU * i / 7.0 + _temps * 0.55
		match _e[i]:
			0:
				_poser(i, c + Vector3(cos(a) * 6.3, 4.5 + 0.5 * sin(_temps * 1.3 + i), sin(a) * 6.3), _face(i), 3.0, dt)
			1:
				if t < 0.45:
					_but[i] = to_local(j.global_position)
					_but[i].y = 0.0
					_but[i] = _but[i].limit_length(13.2)
				_ronds[i].visible = t > 0.0
				_ronds[i].position = _but[i] + Vector3(0, 0.08, 0)
				_ronds[i].scale = Vector3(1, 0.15, 1) * lerpf(1.5, 1.0, clampf(t / 0.8, 0.0, 1.0))
				_poser(i, _but[i] + Vector3(0, 6.4, 0), Basis.from_euler(Vector3(-PI * 0.5, 0, _temps * 2.0)), 9.0, dt)
				if t > 0.82:
					_e[i] = 2
					_te[i] = 0.0
					Sons.jouer_ici("lame", _ecl[i].global_position, 0.0, 0.6)
			2:
				_ecl[i].position = _ecl[i].position.move_toward(_but[i] + Vector3(0, 0.55, 0), 42.0 * dt)
				if _ecl[i].position.distance_to(_but[i] + Vector3(0, 0.55, 0)) < 0.1:
					_e[i] = 3
					_te[i] = 0.0
					_ronds[i].visible = false
					Sons.jouer_ici("presse", _ecl[i].global_position, 2.0, 1.1)
					Effets.ici(self).fumee(_ecl[i].global_position, Vector3.UP, 5, 0.7, 2.2, 0.9, Color(0.62, 0.68, 0.74))
					var d := to_local(j.global_position) - _but[i]
					if Vector2(d.x, d.z).length() < 1.95 and d.y < 1.7:
						j.blesser(13.0, _ecl[i].global_position)
					elif Vector2(d.x, d.z).length() < 6.0:
						j.secouer(0.18)
			3:
				# planté, le dos en l'air : la veine d'or se voit
				_poser(i, _but[i] + Vector3(0, 0.55, 0), Basis.from_euler(Vector3(-PI * 0.5 + 0.25, 0, i)), 14.0, dt)
				if t > 1.7:
					_e[i] = 4
					_te[i] = 0.0
			4:
				_poser(i, c + Vector3(cos(a) * 6.3, 4.5, sin(a) * 6.3), _face(i), 2.4, dt)
				if t > 0.8:
					_e[i] = 0


# --- hier : entière -----------------------------------------------------------------
func _regarder(dt: float, j: Joueur) -> void:
	var d := to_local(j.global_position)
	var veut := atan2(-d.x, -d.z)
	var vite: float = [1.5, 1.8, 2.1][phase - 1] if _moment != "regard" else 0.0
	_cap = rotate_toward(_cap, veut, vite * dt)
	_tete.visible = true
	_tete.position = _tete.position.lerp(VISAGE + Vector3(0, 0.12 * sin(_temps * 1.1), 0), 1.0 - exp(-4.0 * dt))
	_tete.rotation.y = _cap
	_tete.rotation.x = lerp_angle(_tete.rotation.x, -0.16, 1.0 - exp(-3.0 * dt))
	for i in 7:
		_poser(i, _tete.transform * places[i], _tete.basis, 9.0, dt)
	_tm += dt
	var oeil := _tete.to_global(YEUX)
	match _moment:
		"arrive":
			if _tm > 0.95:
				_suivant("charge")
				Sons.jouer_ici("cloche", _tete.global_position, 2.0, 1.5)
		"charge":
			# elle ouvre les yeux : un fil rouge montre où elle va regarder
			_vise = (j.global_position + Vector3(0, 0.9, 0) - oeil).normalized()
			_yeux.light_energy = 3.0 * _tm
			_fil.visible = true
			_tendre(_fil, oeil, _arret(oeil, _vise))
			if _tm > [1.2, 1.05, 0.95][phase - 1]:
				_fil.visible = false
				_suivant("regard")
				Sons.jouer_ici("decharge", oeil, 4.0, 0.6)
		"regard":
			var cible := (j.global_position + Vector3(0, 0.9, 0) - oeil).normalized()
			_vise = _vise.slerp(cible, clampf([0.95, 1.2, 1.4][phase - 1] * dt / maxf(_vise.angle_to(cible), 0.001), 0.0, 1.0)).normalized()
			_cap = atan2(-_vise.x, -_vise.z)
			var b := _arret(oeil, _vise)
			_rayon.visible = true
			_choc.visible = true
			_tendre(_rayon, oeil, b)
			_rayon.scale.x *= 0.85 + 0.25 * sin(_temps * 50.0)
			_choc.global_position = b
			_choc.scale = Vector3.ONE * (0.8 + 0.3 * sin(_temps * 37.0))
			if fmod(_temps, 0.09) < dt:
				Effets.ici(self).gerbe(b, (oeil - b).normalized(), Color(1.0, 0.6, 0.3), 3, 6.0, 60.0, 0.07, 0.3)
			var q := Geometry3D.get_closest_point_to_segment(j.global_position + Vector3(0, 0.9, 0), oeil, b)
			if q.distance_to(j.global_position + Vector3(0, 0.9, 0)) < 0.78:
				j.blesser(8.0, oeil)
			if _tm > [2.3, 2.5, 2.7][phase - 1]:
				_rayon.visible = false
				_choc.visible = false
				_yeux.light_energy = 0.0
				_suivant("ouverte")
				Sons.jouer_ici("vapeur", _tete.global_position, 0.0, 0.9)
				_dire("front", "Elle ferme les yeux. Son front s'ouvre : tire.", 2.6)
		"ouverte":
			if _tm > [3.2, 2.9, 2.6][phase - 1]:
				_suivant("chant")
				_ondes = 0
		"chant":
			if _ondes < phase and _tm > 0.35 + _ondes * 0.75:
				_ondes += 1
				var o := Onde.new()
				o.vitesse = 11.0
				o.portee = 15.0
				o.degats = 11.0
				get_parent().add_child(o)
				o.global_position = global_position + Vector3(0, 0.1, 0)
				Sons.jouer_ici("tuyau", _tete.global_position, 4.0, 0.5 + 0.1 * _ondes)
			if _tm > 0.6 + phase * 0.75:
				_suivant("charge")


func _suivant(m: String) -> void:
	_moment = m
	_tm = 0.0


## Jusqu'où va son regard : la première pierre.
func _arret(a: Vector3, v: Vector3) -> Vector3:
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, a + v * 40.0, 1))
	return r.position if not r.is_empty() else a + v * 40.0


# --- la fin -------------------------------------------------------------------------
func _finir() -> void:
	vie = 0.0
	_aller(Etat.FIN)
	remove_from_group("cibles")
	_rayon.visible = false
	_fil.visible = false
	_choc.visible = false
	_yeux.light_energy = 0.0
	for r in _ronds:
		r.visible = false
	for z in _zones:
		z.collision_layer = 0
	_region.joueur.invulnerable = 8.0
	_region.joueur.secouer(0.5)
	Engine.time_scale = 0.35
	Sons.jouer_ici("cloche", _tete.global_position, 6.0, 0.8)
	await get_tree().create_timer(0.8, true, false, true).timeout
	Engine.time_scale = 1.0


func _fin(dt: float) -> void:
	# elle se rassemble, aujourd'hui, pour de bon ; puis elle va reprendre sa place au mur
	_tete.visible = true
	var k := smoothstep(2.6, 7.0, _t)
	var b := to_local(place_finale)
	_tete.position = _tete.position.lerp(VISAGE.lerp(b, k), 1.0 - exp(-3.0 * dt))
	_cap = rotate_toward(_cap, atan2(-(0.0 - b.x), -(0.0 - b.z)) if k > 0.0 else _cap, dt * 1.2)
	_tete.rotation.y = _cap
	_tete.rotation.x = lerpf(_tete.rotation.x, 0.0, 1.0 - exp(-2.0 * dt))
	for i in 7:
		_poser(i, _tete.transform * places[i], _tete.basis, 6.0, dt)
	for e in [[1.6, "ah", "« Ah. »"], [4.4, "belle", "« C'est vrai. J'étais belle. »"], [7.6, "garde", "« Gardez-la. Ici, plus personne ne vient rien reprendre. »"]]:
		if _t > e[0] and not _dit.has(e[1]):
			_dit[e[1]] = true
			_parler(e[2])
	if _t > 11.0:
		_apaiser()
		_region.faire("doyenne")
		for s in get_tree().get_nodes_in_group("souvenirs"):
			if s is SouvenirVille and s.fini == "doyenne":
				s.epoque(false)
		var o: Objet = load("res://scenes/region/objet.tscn").instantiate()
		o.name = "DonDoyenne"
		o.genre = Objet.Genre.RESERVE
		o.texte = "Réserve d'énergie : 20 points de plus, pour toujours. La Doyenne te laisse un peu de son calme."
		_region.get_node("Objets").add_child(o)
		o.global_position = global_position + Vector3(0, 0.3, 3.4)
		o.pris.connect(_region._pris)
		_region.hud.dire("Un souffle remonte du fond du puits, et la grille s'est ouverte.", 5.0)
		vaincue.emit()


func _apaiser() -> void:
	etat = Etat.PAIX
	remove_from_group("boss")
	remove_from_group("souvenirs")
	_tete.visible = true
	_tete.position = to_local(place_finale)
	var b := to_local(place_finale)
	_cap = atan2(b.x, b.z)
	_tete.rotation = Vector3(0, _cap, 0)
	for z in _zones:
		z.collision_layer = 0
	for i in 7:
		_ecl[i].transform = _tete.transform * Transform3D(Basis.IDENTITY, places[i])


func _exit_tree() -> void:
	Engine.time_scale = 1.0
