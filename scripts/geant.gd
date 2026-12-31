class_name Geant
extends Node3D
## Le Géant de pierre, au sommet du canyon : un gardien assis sur son Trône, fait de blocs qui flottent, tenus par des fils d'or. Il garde la deuxième clé.
## Le nœud se place au milieu de l'arène, à la hauteur du sol ; le Géant est assis derrière, vers -z, et regarde vers +z.
## Trois temps : ses poings, tenus par deux sceaux d'or aux poignets ; son cœur, derrière deux battants qui ne s'ouvrent que quand l'Ancre retient sa main ;
## puis le cœur à nu, les bords de l'arène qui tombent, et le souffle. À la fin, il ne meurt pas : il ouvre la main.
## Les blocs viennent de outils/geant_pieces.py.

signal cede(p: Vector3)
signal offre(p: Vector3)
## Les bords de l'arène tombent (vrai), ou reviennent (faux).
signal bords(tombent: bool)
signal temps(n: int)

enum Etat { DORT, EVEIL, GUETTE, LEVE, FRAPPE, PLANTE, BALAYE, PUISE, LANCE, PRIS, SOUFFLE, SECOUE, CEDE, OFFRE, VEILLE }

@export_group("Résistance")
@export var vie_max := 158.0
## Ce que tient un sceau. Les deux font la première partie de sa vie.
@export var vie_sceau := 28.0
## Ce qui reste quand les battants tombent.
@export var vie_coeur := 58.0
## Secondes où l'Ancre retient sa main, à chaque phase.
@export var duree_prise := [3.6, 6.0, 4.6]
@export var duree_plante := [2.7, 1.7, 1.4]
@export_group("Attaque")
@export var degats_poing := 20.0
@export var degats_claque := 14.0
@export var degats_onde := 10.0
@export var degats_balaye := 14.0
@export var degats_roc := 14.0
@export var degats_souffle := 12.0
## L'annonce, puis la chute de la main, à chaque phase.
@export var annonce := [1.30, 1.15, 0.95]
@export var chute := [0.40, 0.80, 0.70]
@export var repos := [1.7, 1.4, 1.0]

const OR := Color("ffd873")
const GEL := Color("8fe9ff")
const CHAUD := Color("ff7a3a")
## Le corps est dessiné dans son propre repère, puis agrandi. Tout ce qui touche au jeu (mains, cibles, chocs) se compte dans celui de l'arène.
const ECHELLE := 1.26
const RECUL := Vector3(0, 0, 2.6)
const PIVOT := Vector3(0, -5.0, -20.5)
const L1 := 8.6
const L2 := 8.4
const BRAS_HAUT := 12.6               # la main levée, au-dessus de sa cible
var ORBE: PackedScene = load("res://scenes/orbe.tscn")

var etat := Etat.DORT
var vie := 158.0
var phase := 1
var rayon_cible := 2.0
var enclos := 12.5                    # rayon de l'arène, il diminue en phase 3
var sceaux := [28.0, 28.0]
var _t := 0.0
var _temps := 0.0
var _flash := 0.0
var _frein := 0.0
var _suite := 0
var _fait := false
var _k := 0                           # la main qui agit : 0 à gauche de Soren (x < 0), 1 à droite
var _claque := false                  # main ouverte plutôt que poing
var _cible := Vector3.ZERO
var _depart := Vector3.ZERO
var _rocs := 0
var _regard := Vector3(0, 1.6, 8)
var _yeux := 0.05
var _dit := {}
var _lacet := 0.0
var _penche := 0.0
var _roulis := 0.0
var _v_lacet := 0.0
var _v_penche := 0.0
var _battants := 0.0                  # 0 fermés, 1 ouverts
var _tenus := true                    # les battants sont encore là
var _affaisse := 0.0
var _mains: Array[Main] = []
var _c: Node3D
var _suivis := []                     # ce que les tirs touchent, et la pièce que ça suit
var _bassin: MeshInstance3D
var _ventres: Array[MeshInstance3D] = []
var _torse: MeshInstance3D
var _tete: MeshInstance3D
var _oeil: Array[MeshInstance3D] = []
var _portes: Array[MeshInstance3D] = []
var _coeur: MeshInstance3D
var _cage: MeshInstance3D
var _zone_coeur: Zone
var _lum: OmniLight3D
var _fils: MultiMeshInstance3D
var _ombres: Array[MeshInstance3D] = []
var _rayon: MeshInstance3D
var _pieces: Array[MeshInstance3D] = []
var _voile_mal := AnimeOs.voile(Color(1.0, 0.45, 0.2, 0.32))
var _voile_gel := AnimeOs.voile(Color(0.56, 0.91, 1.0, 0.30))
var _sens := -1.0
var _monte := 0.0                     # la main-ascenseur, une fois en paix : 0 en bas, 1 en haut


## Ce que les tirs touchent.
class Zone:
	extends Area3D
	var corps: Geant
	var genre := ""

	func toucher_tir(tir: String, p: Vector3, dir: Vector3) -> Vector3:
		return corps.recevoir(genre, tir, p, dir)

	func toucher(n: float, p: Vector3) -> void:
		corps.recevoir(genre, "charge" if n >= 4.0 else "tir", p, Vector3.DOWN)


## La main posée : on la contourne, on y monte, et un tir dedans ébranle un peu le sceau.
class Appui:
	extends AnimatableBody3D
	var corps: Geant
	var k := 0

	func toucher_tir(tir: String, p: Vector3, dir: Vector3) -> Vector3:
		return corps.recevoir("main%d" % k, tir, p, dir)


## Pour l'Ancre, sa main qui tombe est une pierre comme une autre.
class Prise:
	extends BlocChute
	var corps: Geant
	var k := 0

	func _ready() -> void:
		rayon = 3.0
		taille = Vector3.ZERO
		collision_layer = 0
		collision_mask = 0
		sync_to_physics = false

	func _physics_process(_dt: float) -> void:
		pass

	func _process(_dt: float) -> void:
		pass

	func centre() -> Vector3:
		return corps._mains[k].milieu()

	func ancrer(_d: float) -> void:
		ancre = true
		corps._etre_prise(k)

	func lacher() -> void:
		if ancre:
			ancre = false
			corps._echapper()

	func remise() -> void:
		pass


## Un bras entier : l'épaule, deux blocs, le sceau, la paume et ses doigts.
class Main:
	extends RefCounted
	var cote := 1.0
	var p := Vector3.ZERO              # le poignet, dans le repère du Géant
	var b := Basis.IDENTITY
	var poing := 0.2                   # 0 ouverte, 1 fermée
	var epaule: MeshInstance3D
	var bras: MeshInstance3D
	var avant: MeshInstance3D
	var sceau: MeshInstance3D
	var paume: MeshInstance3D
	var doigts: Array[MeshInstance3D] = []
	var bouts: Array[MeshInstance3D] = []
	var corps: Appui
	var forme: CollisionShape3D
	var zone: Zone
	var prise: Prise
	var roc: MeshInstance3D
	var s := Vector3.ZERO
	var coude := Vector3.ZERO
	var w := Vector3.ZERO              # le poignet, dans le repère du corps

	func milieu() -> Vector3:
		return paume.global_transform * Vector3(0, -1.9, 0)


## Une pierre arrachée au canyon. L'Ancre la fige en vol : elle devient un abri.
class Roc:
	extends BlocChute
	var corps: Geant
	var de := Vector3.ZERO
	var a := Vector3.ZERO
	var t := 0.0
	var vol := 1.3
	var cloche := 6.0
	var brise := false
	var lache := false
	var _vy := 0.0
	var _rond: MeshInstance3D

	func _ready() -> void:
		add_to_group("ancrables")
		taille = Vector3(2.7, 2.5, 2.7)
		rayon = 1.6
		collision_layer = 0
		collision_mask = 0
		sync_to_physics = false
		var f := CollisionShape3D.new()
		f.shape = BoxShape3D.new()
		f.shape.size = taille
		add_child(f)
		var m := Geant.forme("roc")
		m.name = "Dessin"
		add_child(m)
		_rond = Geant.disque(1.9, Lisere.DANGER)
		corps.add_child(_rond)
		_rond.position = a + Vector3(0, 0.08, 0)
		position = de

	func centre() -> Vector3:
		return global_position

	func ancrer(_d: float) -> void:
		if brise:
			return
		ancre = true
		reste = 8.0
		collision_layer = 1
		_rond.visible = false
		Sons.jouer_ici("fige", global_position, -4.0, 0.9)
		Etincelles.creer(corps.get_parent(), global_position, Geant.GEL, 22, 5.0, 0.12)
		($Dessin as MeshInstance3D).material_overlay = corps._voile_gel
		var j := corps._joueur()
		if j and Lisere.touche(j, global_position, taille):
			var d := j.global_position - global_position
			d.y = 0.0
			j.global_position += (d.normalized() if d.length() > 0.1 else Vector3.BACK) * 1.4

	func lacher() -> void:
		ancre = false
		lache = true
		collision_layer = 0
		($Dessin as MeshInstance3D).material_overlay = null

	func remise() -> void:
		pass

	func _process(_dt: float) -> void:
		pass

	func _physics_process(dt: float) -> void:
		if brise:
			return
		if ancre:
			reste -= dt
			visible = reste > 1.6 or fmod(reste, 0.2) > 0.07
			if reste <= 0.0:
				visible = true
				lacher()
			return
		dt *= corps._cadence()
		if lache:
			_vy += 22.0 * dt
			position.y -= _vy * dt
		else:
			t += dt
			var u := t / vol
			position = de.lerp(a, u) + Vector3(0, 4.0 * cloche * u * (1.0 - u), 0)
			$Dessin.rotation += Vector3(2.6, 1.1, 0.7) * dt
			_rond.scale = Vector3.ONE * lerpf(0.4, 1.0, clampf(u, 0.0, 1.0)) * Vector3(1, 0.3, 1)
		if position.y <= 0.9:
			if Vector2(position.x, position.z).length() > corps.enclos + 0.6:
				if position.y < -26.0:
					briser(false)
				return
			briser(true)

	func briser(choc: bool) -> void:
		brise = true
		remove_from_group("ancrables")
		_rond.queue_free()
		if choc:
			corps._choc(position * Vector3(1, 0, 1), 2.1, corps.degats_roc, 5.5, 8.0)
			Sons.jouer_ici("eboule", global_position, 0.0, randf_range(0.9, 1.15))
			Etincelles.creer(corps.get_parent(), global_position, Color("c9a888"), 34, 8.0, 0.24)
			corps._goutte(position * Vector3(1, 0, 1), 0.30)
		queue_free()


static func forme(n: String) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = load("res://scenes/region/geant_pieces/%s.res" % n)
	m.material_override = Bloc.peint()
	return m


static func disque(r: float, c: Color) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = TorusMesh.new()
	m.mesh.inner_radius = r * 0.86
	m.mesh.outer_radius = r
	m.mesh.rings = 40
	m.mesh.ring_segments = 5
	m.material_override = AnimeOs.voile(Color(c, 0.85))
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var d := MeshInstance3D.new()
	d.mesh = CylinderMesh.new()
	d.mesh.top_radius = r * 0.86
	d.mesh.bottom_radius = r * 0.86
	d.mesh.height = 0.02
	d.material_override = AnimeOs.voile(Color(c, 0.22))
	d.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.add_child(d)
	return m


func _ready() -> void:
	vie = vie_max
	sceaux = [vie_sceau, vie_sceau]
	_c = Node3D.new()
	_c.position = RECUL
	_c.scale = Vector3.ONE * ECHELLE
	add_child(_c)
	for g in ["boss", "freinable", "scannables"]:
		add_to_group(g)
	_bassin = _piece("bassin")
	_bassin.position = Vector3(0, -7.0, -20.5)
	for s: float in [-1.0, 1.0]:
		var c := _piece("cuisse")
		c.position = Vector3(s * 3.0, -7.3, -16.6)
		c.rotation.y = s * 0.10
		var g := _piece("jambe")
		g.position = Vector3(s * 3.4, -8.0, -13.6)
	for i in 2:
		_ventres.append(_piece("ventre"))
	_torse = _piece("torse")
	_tete = _piece("tete")
	for s: float in [-1.0, 1.0]:
		var o := forme("oeil")
		o.position = Vector3(s * 1.05, 0.38, 1.98)
		_tete.add_child(o)
		_oeil.append(o)
	for i in 2:
		var d := forme(["porte_g", "porte_d"][i])
		d.position = Vector3([-2.06, 2.06][i], 0.2, 2.75)
		_torse.add_child(d)
		_portes.append(d)
	_coeur = forme("coeur")
	_coeur.position = Vector3(0, 0.2, 1.9)
	_torse.add_child(_coeur)
	_cage = forme("cage")
	_cage.position = _coeur.position
	_torse.add_child(_cage)
	_zone_coeur = _zone("coeur", 2.0, _torse, Vector3(0, 0.2, 2.3))
	_zone("pierre", 3.0, _tete, Vector3.ZERO)
	for x: float in [-3.6, 3.6]:
		_zone("pierre", 2.4, _torse, Vector3(x, 0.3, 0.6))
	_lum = OmniLight3D.new()
	_lum.light_color = Color("8ff3e4")
	_lum.omni_range = 16.0
	_lum.light_energy = 0.0
	_lum.position = Vector3(0, 0.2, 4.6)
	_torse.add_child(_lum)
	for i in 2:
		_mains.append(_bras(i))
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = CylinderMesh.new()
	mm.mesh.top_radius = 0.045
	mm.mesh.bottom_radius = 0.045
	mm.mesh.height = 1.0
	mm.mesh.radial_segments = 5
	mm.mesh.rings = 1
	mm.instance_count = 31
	_fils = MultiMeshInstance3D.new()
	_fils.multimesh = mm
	_fils.material_override = Portail._lueur(OR)
	_fils.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_c.add_child(_fils)
	for i in 2:
		var o := disque(3.7, Lisere.DANGER)
		o.visible = false
		add_child(o)
		_ombres.append(o)
	_rayon = MeshInstance3D.new()
	_rayon.mesh = CylinderMesh.new()
	_rayon.mesh.top_radius = 1.0
	_rayon.mesh.bottom_radius = 1.0
	_rayon.mesh.height = 1.0
	_rayon.mesh.radial_segments = 12
	_rayon.material_override = AnimeOs.voile(Color(0.72, 1.0, 0.93, 0.85))
	_rayon.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_rayon.visible = false
	add_child(_rayon)
	for i in 2:
		_mains[i].p = _repos_main(i)[0]
		_mains[i].b = _repos_main(i)[1]
	_penche = 0.42
	_animer(0.0)
	reset_physics_interpolation()


func _piece(n: String) -> MeshInstance3D:
	var m := forme(n)
	_c.add_child(m)
	_pieces.append(m)
	return m


func _zone(genre: String, r: float, piece: Node3D, o: Vector3) -> Zone:
	var z := Zone.new()
	z.corps = self
	z.genre = genre
	z.collision_layer = 4
	z.collision_mask = 0
	z.monitoring = false
	var f := CollisionShape3D.new()
	f.shape = SphereShape3D.new()
	f.shape.radius = r * ECHELLE
	z.add_child(f)
	add_child(z)
	_suivis.append([z, piece, o])
	return z


func _bras(i: int) -> Main:
	var m := Main.new()
	m.cote = [-1.0, 1.0][i]
	m.epaule = _piece("epaule")
	m.bras = _piece("bras")
	m.avant = _piece("avant")
	m.sceau = _piece("sceau")
	m.paume = _piece("paume")
	for q in 5:
		var d := forme("doigt1")
		var b := forme("doigt2")
		m.paume.add_child(d)
		d.add_child(b)
		b.position = Vector3(0, -1.92, 0)
		if q < 4:
			d.position = Vector3(-1.44 + 0.96 * q, -3.62, 0.05)
			d.scale = Vector3.ONE * [0.92, 1.0, 1.0, 0.86][q]
		else:
			d.position = Vector3(-m.cote * 1.85, -1.15, 0.25)
		m.doigts.append(d)
		m.bouts.append(b)
	m.corps = Appui.new()
	m.corps.corps = self
	m.corps.k = i
	m.corps.sync_to_physics = false
	m.corps.collision_layer = 0
	m.corps.collision_mask = 0
	m.corps.add_to_group("lisse")
	m.forme = CollisionShape3D.new()
	m.forme.shape = BoxShape3D.new()
	m.corps.add_child(m.forme)
	add_child(m.corps)
	m.zone = _zone("sceau%d" % i, 1.9, m.sceau, Vector3.ZERO)
	_zone("pierre", 1.5, m.paume, Vector3(0, -2.6, 0))
	m.prise = Prise.new()
	m.prise.corps = self
	m.prise.k = i
	add_child(m.prise)
	m.roc = forme("roc")
	m.roc.visible = false
	m.roc.position = Vector3(0, -2.3, 1.7)
	m.paume.add_child(m.roc)
	return m


# --- ce que voient les autres scripts ----------------------------------------------------
func en_combat() -> bool:
	return etat > Etat.EVEIL and etat < Etat.CEDE


func ralentie() -> bool:
	return _frein > 0.0


func _cadence() -> float:
	return 0.5 if _frein > 0.0 else 1.0


func freiner(t: float) -> void:
	_frein = t
	Etincelles.creer(get_parent(), coeur(), GEL, 26, 6.0)


func coeur() -> Vector3:
	return _torse.global_transform * Vector3(0, 0.2, 2.9)


## L'aide à la visée : le sceau planté, sinon le cœur s'il est ouvert, sinon la tête.
func centre() -> Vector3:
	if phase == 1:
		if etat in [Etat.PLANTE, Etat.PRIS] and sceaux[_k] > 0.0:
			return _mains[_k].sceau.global_position
		var j := _joueur()
		var i := 0 if sceaux[1] <= 0.0 else (1 if sceaux[0] <= 0.0 else (0 if j and to_local(j.global_position).x < 0.0 else 1))
		return _mains[i].sceau.global_position
	return coeur()


func fiche() -> Array:
	if etat >= Etat.CEDE:
		return ["geant", "Le Géant de pierre", "Un gardien des Oumé. Il a fini sa garde. Les fils d'or qui l'attachaient au Trône ne brillent plus."]
	return ["geant", "Le Géant de pierre", "Des blocs qui flottent, tenus par des fils d'or. Deux sceaux aux poignets, un cœur derrière deux battants. Sa main tombe : l'Ancre peut la retenir."]


func _joueur() -> Joueur:
	return get_tree().get_first_node_in_group("joueur")


func _dire(cle: String, texte: String, duree: float, attente: float) -> void:
	if _temps < float(_dit.get(cle, -99.0)):
		return
	_dit[cle] = _temps + attente
	_joueur().message.emit(texte, duree)


## Où est Soren, dans le repère de l'arène.
func _ici() -> Vector3:
	var j := _joueur()
	return to_local(j.global_position) if j else Vector3(0, 0, 6)


# --- les coups qu'il prend ---------------------------------------------------------------
func recevoir(genre: String, tir: String, p: Vector3, dir: Vector3) -> Vector3:
	if not en_combat() or etat == Etat.SECOUE:
		return Vector3.ZERO
	var n: float = {"charge": 5.0, "percuteur": 3.0, "percuteur_fort": 8.0, "eclats": 0.4, "eclats_forts": 0.6}.get(tir, 1.0)
	if genre.begins_with("sceau"):
		var i := int(genre.right(1))
		if phase == 1 and sceaux[i] > 0.0:
			var tenu := i == _k and etat in [Etat.PLANTE, Etat.PRIS]
			_blesser_sceau(i, n * (1.0 if tenu else 0.4), p)
			return Vector3.ZERO
	elif genre.begins_with("main"):
		var i := int(genre.right(1))
		if phase == 1 and sceaux[i] > 0.0:
			_blesser_sceau(i, n * 0.5, p)
			return Vector3.ZERO
	elif genre == "coeur":
		if phase == 3:
			_blesser(n * (1.25 if etat in [Etat.PRIS, Etat.SOUFFLE] else 0.7), p)
			return Vector3.ZERO
		if _battants > 0.45:
			_blesser(n, p)
			return Vector3.ZERO
		if tir == "percuteur_fort" and phase == 2:
			_blesser(n * 0.35, p)
			return Vector3.ZERO
		if phase == 2:
			_dire("battants", "Les battants ne s'ouvrent que quand il force. Retiens sa main avec l'Ancre, pendant qu'elle tombe.", 4.5, 14.0)
	Etincelles.creer(get_parent(), p, Color("fdf8dc"), 6, 8.0, 0.08)
	Sons.jouer("ricoche", -12.0, randf_range(0.45, 0.6))
	return (Vector3.UP * 0.5 - dir).normalized()


func _blesser_sceau(i: int, n: float, p: Vector3) -> void:
	n = minf(n, sceaux[i])
	sceaux[i] -= n
	vie -= n
	_flash = 0.09
	Etincelles.creer(get_parent(), p, OR, 10 if n < 3.0 else 22, 8.0, 0.12)
	Sons.jouer("casse_verre1", -14.0, randf_range(0.6, 0.75))
	if sceaux[i] > 0.0:
		return
	var m := _mains[i]
	m.sceau.mesh = load("res://scenes/region/geant_pieces/sceau_mort.res")
	Etincelles.creer(get_parent(), m.sceau.global_position, OR, 60, 11.0, 0.22)
	Sons.jouer_ici("eboule", m.sceau.global_position, 3.0, 1.2)
	Sons.jouer_ici("casse_verre1", m.sceau.global_position, 2.0, 0.5)
	_joueur().secouer(0.35)
	_goutte(Vector3(clampf(m.p.x, -7.0, 7.0), 0, clampf(m.p.z, -7.0, 7.0)), 1.0)
	if sceaux[0] <= 0.0 and sceaux[1] <= 0.0:
		_changer(2)
	else:
		_dire("sceau", "Un sceau s'est brisé. L'autre main, maintenant.", 3.0, 60.0)
		if etat == Etat.PRIS:
			_mains[_k].prise.ancre = false
			_echapper()


func _blesser(n: float, p: Vector3) -> void:
	vie -= n
	_flash = 0.09
	Etincelles.creer(get_parent(), p, Color("8ff3e4"), 10 if n < 3.0 else 22, 8.0, 0.12)
	Sons.jouer("degat", -12.0, 0.5)
	if phase == 2 and vie <= vie_coeur:
		vie = vie_coeur
		_changer(3)
	elif phase == 3 and vie <= 0.0:
		vie = 0.0
		_ceder()


func _changer(ph: int) -> void:
	phase = ph
	temps.emit(ph)
	_ranger()
	_suite = 0
	_aller(Etat.SECOUE)
	Sons.jouer_ici("mugit3", _tete.global_position, 6.0, 0.42)
	_joueur().secouer(0.6)
	if ph == 2:
		_dire("phase2", "Les sceaux ont lâché. Il ouvre les mains.", 3.2, 60.0)
	else:
		_tenus = false
		for d in _portes:
			_arracher(d)
		Etincelles.creer(get_parent(), coeur(), Color("8ff3e4"), 70, 12.0, 0.2)
		Sons.jouer_ici("explose", coeur(), 2.0, 0.6)
		_dire("phase3", "Son cœur est à nu ! Attention au bord.", 3.4, 60.0)


## Un battant se détache et tombe dans le vide.
func _arracher(d: MeshInstance3D) -> void:
	var c := MeshInstance3D.new()
	c.mesh = d.mesh
	c.material_override = d.material_override
	add_child(c)
	c.global_transform = d.global_transform
	d.visible = false
	var x := signf(d.position.x)
	var t := create_tween().set_parallel()
	t.tween_property(c, "position", c.position + Vector3(x * 7.0, 0, 9.0), 1.8)
	t.tween_property(c, "position:y", -34.0, 1.8).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	t.tween_property(c, "rotation", c.rotation + Vector3(5, x * 3, 2), 1.8)
	t.chain().tween_callback(c.queue_free)


# --- le combat ---------------------------------------------------------------------------
func reveiller() -> void:
	if etat == Etat.DORT:
		_aller(Etat.EVEIL)


## Soren est tombé : on reprend au début du temps en cours, pas du combat.
func souffler() -> void:
	if not en_combat() and etat != Etat.EVEIL:
		return
	_ranger()
	_suite = 0
	if phase == 1:
		sceaux = [vie_sceau, vie_sceau]
		vie = vie_max
		for m in _mains:
			m.sceau.mesh = load("res://scenes/region/geant_pieces/sceau.res")
	else:
		vie = vie_max - 2.0 * vie_sceau if phase == 2 else vie_coeur
	for o in get_parent().get_children():
		if o.has_meta("geant"):
			o.queue_free()
	_aller(Etat.GUETTE)
	_t = -1.4


func _aller(e: Etat) -> void:
	etat = e
	_t = 0.0
	_fait = false


func _ranger() -> void:
	for o in _ombres:
		o.visible = false
	_rayon.visible = false
	for m in _mains:
		m.prise.ancre = false
		if m.prise.is_in_group("ancrables"):
			m.prise.remove_from_group("ancrables")
		m.roc.visible = false
		_solide(m, false)
	for r in get_children():
		if r is Roc:
			r.briser(false)


## Un choc au sol : direct tout près, puis une onde qui se saute.
func _choc(p: Vector3, r: float, degats: float, portee: float, degats_o: float) -> void:
	var j := _joueur()
	if j == null:
		return
	var d := _ici() - p
	var h := d.y
	d.y = 0.0
	if d.length() < r and h < 2.6 and h > -1.5:
		j.blesser(degats, to_global(p))
	if portee > 0.0:
		var o := Onde.new()
		o.vitesse = 11.0
		o.portee = portee
		o.degats = degats_o
		o._r = r * 0.3
		get_parent().add_child(o)
		o.global_position = to_global(p) + Vector3(0, 0.1, 0)
	j.secouer(clampf(0.55 - d.length() * 0.02, 0.12, 0.5))


func _goutte(p: Vector3, chance: float) -> void:
	if randf() > chance:
		return
	var o: Node3D = ORBE.instantiate()
	o.set_meta("geant", true)
	get_parent().add_child(o)
	if Vector2(p.x, p.z).length() > enclos - 1.5:
		p = p.normalized() * (enclos - 2.0)
	o.global_position = to_global(p) + Vector3(0, 1.0, 0)


func _solide(m: Main, oui: bool) -> void:
	m.corps.collision_layer = 1 if oui else 0
	if not oui:
		return
	(m.forme.shape as BoxShape3D).size = Vector3(4.9, 6.8, 1.9) if _claque or etat >= Etat.CEDE else Vector3(4.9, 3.9, 3.5)
	m.forme.position = Vector3(0, -3.4, 0) if _claque or etat >= Etat.CEDE else Vector3(0, -2.9, 0.5)


func _choisir() -> void:
	var x := _ici()
	_k = 0 if x.x < 0.0 else 1
	var l: Array = [["poing", "poing", "balaye", "poing"], ["claque", "rocs", "claque", "balaye"], ["souffle", "claque", "rocs", "balaye", "claque"]][phase - 1]
	var a: String = l[_suite % l.size()]
	_suite += 1
	if phase == 1 and sceaux[_k] <= 0.0:
		_k = 1 - _k
	match a:
		"poing", "claque":
			_claque = a == "claque"
			_aller(Etat.LEVE)
		"balaye":
			_claque = true
			if phase == 1:
				_k = randi() % 2
			_cible = Vector3(0, 0, clampf(x.z, -5.0, 8.0))
			_aller(Etat.BALAYE)
		"rocs":
			_rocs = 0
			_aller(Etat.PUISE)
		"souffle":
			_k = 0 if x.x < 0.0 else 1
			_aller(Etat.SOUFFLE)


func _etre_prise(k: int) -> void:
	var m := _mains[k]
	if not etat in [Etat.LEVE, Etat.FRAPPE] or k != _k:
		m.prise.ancre = false
		return
	_aller(Etat.PRIS)
	m.prise.reste = duree_prise[phase - 1]
	_ombres[k].visible = false
	Sons.jouer_ici("fige", m.milieu(), 1.0, 0.6)
	Sons.jouer_ici("mugit2", _tete.global_position, 5.0, 0.45)
	Etincelles.creer(get_parent(), m.milieu(), GEL, 44, 7.0, 0.15)
	if phase == 1:
		_dire("pris1", "Sa main est retenue ! Le sceau, au poignet !", 2.8, 40.0)
	else:
		_dire("pris2", "Il force, et ses battants s'ouvrent. Tire dans le cœur !", 3.2, 40.0)


func _echapper() -> void:
	if etat != Etat.PRIS:
		return
	var m := _mains[_k]
	if m.prise.is_in_group("ancrables"):
		m.prise.remove_from_group("ancrables")
	_depart = m.p
	_claque = true
	Etincelles.creer(get_parent(), m.milieu(), GEL, 30, 9.0, 0.12)
	Sons.jouer_ici("casse_verre1", m.milieu(), 0.0, 0.7)
	_aller(Etat.GUETTE)


func _physics_process(dt_reel: float) -> void:
	_temps += dt_reel
	_frein -= dt_reel
	_flash -= dt_reel
	var dt := dt_reel * _cadence()
	_t += dt
	var j := _joueur()
	if j == null:
		return
	var x := _ici()
	if etat < Etat.CEDE or etat == Etat.OFFRE:
		_regard = _regard.lerp(x + Vector3(0, 1.4, 0), 1.0 - exp(-dt * 4.0))
	var ph := phase - 1
	match etat:
		Etat.EVEIL:
			if not _fait and _t > 1.3:
				_fait = true
				Sons.jouer_ici("mugit1", _tete.global_position, 6.0, 0.38)
				j.secouer(0.5)
				Etincelles.creer(get_parent(), _torse.global_position + Vector3(0, 3, 2), Color("c9a888"), 60, 7.0, 0.3)
			if _t > 4.4:
				_aller(Etat.GUETTE)
		Etat.GUETTE:
			if _t > repos[ph]:
				_choisir()
		Etat.LEVE:
			var d: float = annonce[ph]
			if _t < d * 0.80:
				var but := x * Vector3(1, 0, 1)
				if but.length() > enclos - 1.5:
					but = but.normalized() * (enclos - 1.5)
				_cible = _cible.lerp(but, 1.0 - exp(-dt * 9.0)) if _fait else but
			if not _fait:
				_fait = true
				Sons.jouer_ici("grince", _mains[_k].epaule.global_position, 0.0, 0.35)
			_montrer_ombre(_k, _cible, 1.35 - 0.35 * minf(_t / d, 1.0))
			_prenable(_k, _t > d * 0.45)
			if _t >= d:
				_depart = _mains[_k].p
				_aller(Etat.FRAPPE)
				Sons.jouer_ici("passe", _mains[_k].milieu(), 0.0, 0.45)
				if phase > 1:
					_dire("claque", "Sa main tombe. L'Ancre la tiendrait.", 2.6, 25.0)
		Etat.FRAPPE:
			_montrer_ombre(_k, _cible, 1.0)
			if _t >= chute[ph]:
				_prenable(_k, false)
				_ombres[_k].visible = false
				var m := _mains[_k]
				_t = chute[ph]
				var fin := _cible_main(_k)
				m.p = fin[0]
				m.b = fin[1]
				m.poing = fin[2]
				_aller(Etat.PLANTE)
				_choc(_cible, 3.5 if not _claque else 3.9, degats_claque if _claque else degats_poing, 12.0, degats_onde)
				Sons.jouer_ici("explose", to_global(_cible), 2.0, 0.55)
				Sons.jouer_ici("eboule", to_global(_cible), 2.0, 0.7)
				Etincelles.creer(get_parent(), to_global(_cible) + Vector3(0, 0.4, 0), Color("d8c3a0"), 50, 10.0, 0.26)
				_animer(0.0)
				_solide(m, true)
				_degager(m)
				if phase == 1:
					_dire("poing", "Son poing est planté. Le sceau d'or, au poignet !", 3.0, 22.0)
		Etat.PLANTE:
			if _t > duree_plante[ph]:
				_solide(_mains[_k], false)
				_aller(Etat.GUETTE)
		Etat.BALAYE:
			var a := 1.0
			var u := (_t - a) / 1.5
			if _t < a:
				_montrer_ombre(_k, Vector3(_mains[_k].cote * (enclos - 2.0), 0, _cible.z), 0.7)
				if _t < a * 0.7:
					_cible.z = lerpf(_cible.z, clampf(x.z, -5.0, 8.0), 1.0 - exp(-dt * 6.0))
			elif u < 1.0:
				_ombres[_k].visible = false
				if not _fait:
					_fait = true
					Sons.jouer_ici("passe", _mains[_k].milieu(), 3.0, 0.4)
				var q := _mains[_k]
				var bout := q.p + q.b * Vector3(0, -6.6, 0)
				var c := Geometry3D.get_closest_point_to_segment(x + Vector3(0, 0.3, 0), q.p, bout)
				var e := x - c
				if x.y < 0.7 and Vector2(e.x, e.z).length() < 1.9 and x.y > -1.0:
					j.blesser(degats_balaye, to_global(c - Vector3(_mains[_k].cote * -2.0, 0, 0)))
				if fmod(_t, 0.06) < dt:
					Etincelles.creer(get_parent(), to_global(q.p * Vector3(1, 0, 1) + Vector3(0, 0.2, 2.0)), Color("d8c3a0"), 5, 5.0, 0.18)
			else:
				_aller(Etat.GUETTE)
		Etat.PUISE:
			if _t > 0.75 and not _mains[_k].roc.visible:
				_mains[_k].roc.visible = true
				Sons.jouer_ici("eboule", _mains[_k].milieu(), -2.0, 0.8)
			if _t > (1.5 if phase == 2 else 1.25):
				_aller(Etat.LANCE)
		Etat.LANCE:
			if not _fait and _t > 0.24:
				_fait = true
				var m := _mains[_k]
				m.roc.visible = false
				var r := Roc.new()
				r.corps = self
				r.de = to_local(m.roc.global_position)
				var v := j.velocity * Vector3(1, 0, 1)
				var but := (x + v * 0.55) * Vector3(1, 0, 1)
				if but.length() > enclos - 1.0:
					but = but.normalized() * (enclos - 1.0)
				r.a = but
				add_child(r)
				Sons.jouer_ici("passe", m.milieu(), 0.0, 0.6)
				_dire("roc", "Une pierre figée en vol fait un bon abri.", 3.0, 45.0) if phase == 3 else null
			if _t > 0.62:
				_rocs += 1
				if _rocs < 2 + int(phase == 3):
					_k = 1 - _k
					_aller(Etat.PUISE)
					_t = 0.35
				else:
					_aller(Etat.GUETTE)
		Etat.PRIS:
			var m := _mains[_k]
			m.prise.reste -= dt_reel
			if fmod(_temps, 0.25) < dt_reel:
				Etincelles.creer(get_parent(), m.milieu(), GEL, 3, 3.0, 0.1)
			if m.prise.reste <= 0.0:
				m.prise.ancre = false
				_echapper()
		Etat.SOUFFLE:
			_souffler(dt, x, j)
		Etat.SECOUE:
			if not _fait and _t > 1.0:
				_fait = true
				if phase == 3:
					enclos = 9.0
					bords.emit(true)
					j.secouer(0.6)
			if _t > (2.4 if phase == 2 else 3.4):
				_aller(Etat.GUETTE)
		Etat.CEDE:
			if not _fait and _t > 2.2:
				_fait = true
				Sons.jouer_ici("mugit2", _tete.global_position, 0.0, 0.5)
			if _t > 5.0:
				bords.emit(false)
				_aller(Etat.OFFRE)
		Etat.OFFRE:
			if not _fait and _t > 2.6:
				_fait = true
				_claque = true
				_solide(_mains[1], true)
				_degager(_mains[1])
				offre.emit(to_global(Vector3(1.2, 1.3, -7.8)))
				Sons.jouer_ici("choc_coque", _mains[1].milieu(), -2.0, 0.5)
		Etat.VEILLE:
			_porter(dt, x)
	_animer(dt)


## Il charge son cœur, puis un trait de lumière traverse l'arène d'un bord à l'autre. Il se saute, ou se fuit ; une pierre figée l'arrête.
func _souffler(dt: float, x: Vector3, j: Joueur) -> void:
	var s: float = _mains[_k].cote
	if not _fait:
		_fait = true
		_cible = Vector3(s * 13.0, 0, clampf(x.z, -4.0, 6.5))
		Sons.jouer_ici("charge_elec", coeur(), 3.0, 0.5)
		_dire("souffle", "Son cœur s'emballe. Tire dedans, puis saute le trait de lumière.", 3.4, 30.0)
	if _t < 1.7:
		_cible.z = lerpf(_cible.z, clampf(x.z, -4.0, 6.5), 1.0 - exp(-dt * 3.0))
	var u := (_t - 1.7) / 1.9
	if u >= 1.0:
		_rayon.visible = false
		_aller(Etat.GUETTE)
		return
	_cible.x = lerpf(s * 13.0, -s * 13.0, smoothstep(0.0, 1.0, maxf(u, 0.0)))
	var a := to_local(coeur())
	var b := _cible + Vector3(0, 0.45, 0)
	var d := (b - a).normalized()
	b += d * 1.5
	_rayon.visible = true
	var e := 0.05 if u < 0.0 else 0.34 + 0.05 * sin(_temps * 50.0)
	# une pierre figée l'arrête
	var h := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(to_global(a + d * 1.5), to_global(b), 1))
	if h and h.collider is Roc:
		b = to_local(h.position)
		if u > 0.0 and fmod(_temps, 0.08) < dt:
			Etincelles.creer(get_parent(), h.position, Color("8ff3e4"), 6, 7.0, 0.1)
	_rayon.transform = _baton(a, b, e)
	if u < 0.0:
		return
	if u < 0.04:
		Sons.jouer_ici("decharge", coeur(), 4.0, 0.5)
		j.secouer(0.2)
	if fmod(_temps, 0.05) < dt:
		Etincelles.creer(get_parent(), to_global(b), Color("8ff3e4"), 4, 6.0, 0.12)
	var c := Geometry3D.get_closest_point_to_segment(x + Vector3(0, 0.75, 0), a, b)
	var ec := x + Vector3(0, 0.75, 0) - c
	if Vector2(ec.x, ec.z).length() < 0.75 and absf(ec.y) < 0.95:
		j.blesser(degats_souffle, to_global(c + Vector3(s, 0, 0)))


func _prenable(k: int, oui: bool) -> void:
	var p := _mains[k].prise
	if oui and not p.is_in_group("ancrables"):
		p.add_to_group("ancrables")
	elif not oui and p.is_in_group("ancrables"):
		p.remove_from_group("ancrables")


func _montrer_ombre(k: int, p: Vector3, e: float) -> void:
	_ombres[k].visible = true
	_ombres[k].position = Vector3(p.x, 0.10 + 0.01 * k, p.z)
	_ombres[k].scale = Vector3(e, 0.3, e)


## Soren ne reste jamais pris dans la main qui vient de se poser.
func _degager(m: Main) -> void:
	var j := _joueur()
	var c := m.corps.to_local(j.global_position + Vector3(0, 0.9, 0)) - m.forme.position
	var h := (m.forme.shape as BoxShape3D).size * 0.5 + Vector3.ONE * 0.45
	if absf(c.x) > h.x or absf(c.y) > h.y + 0.5 or absf(c.z) > h.z:
		return
	var d := j.global_position - to_global(_cible)
	d.y = 0.0
	d = d.normalized() if d.length() > 0.2 else global_basis.z
	var p := _ici()
	for i in 12:
		p += global_basis.inverse() * d * 0.4
		c = m.corps.to_local(to_global(p) + Vector3(0, 0.9, 0)) - m.forme.position
		if absf(c.x) > h.x or absf(c.y) > h.y + 0.5 or absf(c.z) > h.z:
			break
	if Vector2(p.x, p.z).length() > enclos - 0.7:
		p = (p * Vector3(1, 0, 1)).normalized() * (enclos - 0.7) + Vector3(0, p.y, 0)
	j.global_position = to_global(Vector3(p.x, maxf(p.y, 0.05), p.z))


# --- la fin ------------------------------------------------------------------------------
func _ceder() -> void:
	_ranger()
	_aller(Etat.CEDE)
	_en_paix()
	Sons.jouer_ici("explose", coeur(), 4.0, 0.4)
	Etincelles.creer(get_parent(), coeur(), OR, 90, 12.0, 0.22)
	Etincelles.creer(get_parent(), coeur(), Color("8ff3e4"), 60, 9.0, 0.2)
	_joueur().secouer(0.7)
	cede.emit(coeur())


## Ce n'est plus un ennemi : ni barre de vie, ni ciblage.
func _en_paix() -> void:
	for g in ["boss", "freinable"]:
		if is_in_group(g):
			remove_from_group(g)


## Déjà vaincu dans une autre visite : il veille, la main ouverte.
func deja_vaincu() -> void:
	vie = 0.0
	phase = 3
	sceaux = [0.0, 0.0]
	_tenus = false
	for d in _portes:
		d.visible = false
	for m in _mains:
		m.sceau.mesh = load("res://scenes/region/geant_pieces/sceau_mort.res")
	_yeux = 0.45
	_en_paix()
	veiller()
	for i in 60:
		_animer(0.1)
	_claque = true
	_solide(_mains[1], true)


## Il a donné la clé. Il pose le menton sur son poing, et sa main droite reste à qui veut monter.
func veiller() -> void:
	_aller(Etat.VEILLE)
	_monte = 0.0


## La main ouverte : elle part dès que Soren s'y tient, vers le haut ou vers le bas. Elle l'attend en haut tant qu'il y est.
func _porter(dt: float, x: Vector3) -> void:
	var m := _mains[1]
	var c := m.corps.to_local(_joueur().global_position)
	var dessus := absf(c.x) < 2.7 and c.y < 0.5 and c.y > -7.0 and c.z > 0.4 and c.z < 3.0
	if dessus and not _fait:
		_fait = true
		_sens = -1.0 if _monte > 0.5 else 1.0
		Sons.jouer_ici("grince", m.milieu(), -4.0, 0.4)
	elif not dessus and c.length() > 10.5:
		_fait = false
	if not dessus and x.y < 3.0 and x.z > -14.0:
		_sens = -1.0
	elif not dessus and x.y > 9.0 and x.z < -30.0:
		_sens = 1.0
	_monte = move_toward(_monte, 1.0 if _sens > 0.0 else 0.0, dt / 6.5)


## Où est la main-ascenseur, en haut : au bord de la niche, derrière sa tête.
func _haut_main() -> Vector3:
	return Vector3(11.6, 12.0, -24.6)


# --- le mouvement ------------------------------------------------------------------------
## La place et l'orientation d'une main au repos, selon ce qu'il fait.
func _repos_main(i: int) -> Array:
	var s: float = [-1.0, 1.0][i]
	if etat <= Etat.EVEIL or etat == Etat.CEDE or etat == Etat.OFFRE:
		# posées sur les accoudoirs, les doigts vers l'avant
		return [Vector3(s * 13.0, 0.4, -17.6), _base_main(Vector3.BACK, Vector3.DOWN), 0.25]
	if etat == Etat.VEILLE and i == 0:
		# le menton sur le poing
		return [Vector3(-1.6, 6.6, -13.6), _base_main(Vector3(0.3, 1, -0.45), Vector3(0.2, 0.4, -1)), 1.0]
	var b := sin(_temps * 0.9 + i * 2.0)
	return [Vector3(s * 12.4, 4.2 + b * 0.6, -11.0 + 0.4 * cos(_temps * 0.7 + i)), _base_main(Vector3(-s * 0.35, -0.55, 0.8), Vector3(-s * 0.3, -0.6, -0.5)), 0.45]


## Le repère d'une main : où vont les doigts, où regarde la paume.
static func _base_main(doigts: Vector3, paume: Vector3) -> Basis:
	var y := -doigts.normalized()
	var z := (paume - y * paume.dot(y)).normalized()
	return Basis(y.cross(z), y, z)


func _cible_main(i: int) -> Array:
	var m := _mains[i]
	var s := m.cote
	if i == _k:
		match etat:
			Etat.LEVE:
				var u := clampf(_t / annonce[phase - 1], 0.0, 1.0)
				var p := _cible + Vector3(s * 1.6, BRAS_HAUT + 1.8 * sin(u * PI * 0.5), -4.0)
				return [p, _base_main(Vector3(0, -1, 0.15), Vector3.BACK) if not _claque else _base_main(Vector3(0, 0.45, 1), Vector3(0, -1, 0.45)), 1.0 if not _claque else 0.02, 7.0]
			Etat.FRAPPE:
				var u := clampf(_t / chute[phase - 1], 0.0, 1.0)
				var k := pow(u, 2.4) if not _claque else 0.30 * u + 0.70 * pow(u, 2.6)
				var fin := _cible + (Vector3(0, 4.25, -0.4) if not _claque else Vector3(0, 1.15, -3.4))
				return [_depart.lerp(fin, k), _base_main(Vector3(0, -1, 0.02), Vector3.BACK) if not _claque else _base_main(Vector3(0, 0.25 * (1.0 - k), 1), Vector3.DOWN), 1.0 if not _claque else 0.02, 60.0]
			Etat.PLANTE:
				return [m.p, m.b, m.poing, 0.0]
			Etat.BALAYE:
				var k := clampf((_t - 1.0) / 1.5, 0.0, 1.0)
				var p := Vector3(lerpf(s * (enclos + 3.0), -s * (enclos + 2.0), k), 1.0 + (2.5 * maxf(0.0, 0.5 - _t)), _cible.z - 3.0)
				return [p, _base_main(Vector3(s * 0.35 * (1.0 - 2.0 * k), 0, 1), Vector3(-s * 0.9, -0.55, 0)), 0.05, 9.0 if _t < 1.0 else 40.0]
			Etat.PUISE:
				var bas := _t < 0.8
				var p := Vector3(s * 16.5, -8.0, -9.0) if bas else Vector3(s * 13.5, 13.0, -14.0)
				return [p, _base_main(Vector3(0, -1, 0.3), Vector3(-s, 0.2, 0.2)) if bas else _base_main(Vector3(0, 0.9, -0.2), Vector3(0, 0.3, 1)), 0.5, 5.5]
			Etat.LANCE:
				var u := clampf(_t / 0.30, 0.0, 1.0)
				return [Vector3(s * 13.5, 13.0, -14.0).lerp(Vector3(s * 6.0, 8.6, -6.5), u), _base_main(Vector3(0, 0.9 - 0.9 * u, -0.2 + 1.2 * u), Vector3(0, 0.3 - 1.0 * u, 1)), 0.5 - 0.45 * u, 16.0]
			Etat.PRIS:
				# il tire de toutes ses forces : la main tremble, mais ne bouge pas
				return [m.p, m.b, m.poing, 0.0]
	if etat == Etat.SOUFFLE:
		return [Vector3(s * 12.0, 1.6, -13.5), _base_main(Vector3(0, -0.1, 1), Vector3.DOWN), 0.35, 4.0]
	if etat == Etat.SECOUE:
		var a := sin(_temps * 5.0 + i * 1.4)
		return [Vector3(s * 11.5, 11.0 + a * 1.1, -15.0 + a * 0.7), _base_main(Vector3(-s * 0.2, 1, 0.2), Vector3(-s, 0.1, 0.4)), 0.35 + 0.25 * a, 5.0]
	if i == 1 and etat == Etat.OFFRE or i == 1 and etat == Etat.VEILLE:
		var haut := smoothstep(0.0, 1.0, _monte)
		var p := Vector3(3.0, 0.2, -12.2).lerp(_haut_main(), haut)
		p.y += sin(haut * PI) * 1.2
		if etat == Etat.OFFRE and _t < 1.4:
			p += Vector3(1.5, 5.5, -1.0)
		return [p, _base_main(Vector3(-0.42 * (1.0 - haut) - 0.25 * haut, 0.02, 1.0 - 2.0 * haut), Vector3.UP), 0.05, 2.6 if etat == Etat.OFFRE else 30.0]
	var r := _repos_main(i)
	return [r[0], r[1], r[2], 1.6 if etat in [Etat.CEDE, Etat.VEILLE, Etat.EVEIL] else 3.4]


func _ressort(v: float, x: float, but: float, w: float, dt: float) -> Array:
	v += (but - x) * w * w * dt - 2.0 * 0.85 * w * v * dt
	return [v, x + v * dt]


func _animer(dt: float) -> void:
	# les mains d'abord : le corps les suit
	for i in 2:
		var m := _mains[i]
		var c := _cible_main(i)
		var k: float = 1.0 - exp(-dt * c[3])
		m.p = m.p.lerp(c[0], k)
		m.b = m.b.orthonormalized().slerp((c[1] as Basis).orthonormalized(), k).orthonormalized()
		m.poing = lerpf(m.poing, c[2], k)
	# le buste se penche et tourne vers ce que fait la main
	var a := _mains[_k]
	var reg := (_regard - RECUL) / ECHELLE
	var lac := clampf(atan2(reg.x, reg.z - PIVOT.z) * 0.45, -0.3, 0.3)
	var pen := 0.10 + 0.02 * sin(_temps * 0.8)
	var rou := 0.0
	match etat:
		Etat.DORT, Etat.CEDE:
			pen = 0.40 if etat == Etat.DORT else 0.34 + 0.16 * smoothstep(0.0, 1.5, _t) - 0.30 * smoothstep(2.4, 4.0, _t)
			lac = 0.0
		Etat.EVEIL:
			pen = lerpf(0.40, -0.06, smoothstep(0.4, 2.6, _t))
		Etat.LEVE:
			pen = lerpf(0.05, 0.30, clampf((_cible.z + 8.0) / 16.0, 0.0, 1.0))
			lac = -a.cote * 0.22 + a.p.x * 0.012
			rou = a.cote * 0.07
		Etat.FRAPPE, Etat.PLANTE:
			pen = lerpf(0.30, 0.62, clampf((_cible.z + 8.0) / 16.0, 0.0, 1.0))
			lac = -a.cote * 0.26 + a.p.x * 0.014
			rou = -a.cote * 0.05
		Etat.BALAYE:
			pen = 0.44
			lac = clampf(a.p.x * 0.03, -0.4, 0.4)
		Etat.PUISE:
			pen = 0.34 if _t < 0.8 else 0.0
			lac = a.cote * (0.22 if _t < 0.8 else -0.2)
			rou = -a.cote * 0.10 if _t < 0.8 else 0.0
		Etat.LANCE:
			pen = 0.26
			lac = a.cote * -0.32
		Etat.PRIS:
			var f := 0.05 * sin(_temps * 21.0) + 0.05 * sin(_temps * 6.0)
			pen = -0.10 + f
			lac = a.cote * (0.20 + f)
		Etat.SOUFFLE:
			pen = -0.08 if _t < 1.7 else 0.12
			lac = clampf(_cible.x * 0.020, -0.28, 0.28)
		Etat.SECOUE:
			pen = -0.14 + 0.05 * sin(_temps * 17.0)
			rou = 0.06 * sin(_temps * 9.0)
		Etat.OFFRE:
			pen = 0.34
			lac = 0.0
		Etat.VEILLE:
			pen = 0.30 - 0.10 * _monte + 0.012 * sin(_temps * 0.7)
			lac = -0.05 + 0.25 * _monte
	var w := 9.0 if etat in [Etat.FRAPPE, Etat.LANCE, Etat.PRIS] else (4.5 if en_combat() else 1.8)
	if dt > 0.0:
		var pas := minf(dt, 0.05)
		var q := _ressort(_v_penche, _penche, pen, w, pas)
		_v_penche = q[0]
		_penche = q[1]
		q = _ressort(_v_lacet, _lacet, lac, w, pas)
		_v_lacet = q[0]
		_lacet = q[1]
		_roulis = lerpf(_roulis, rou, 1.0 - exp(-dt * 5.0))
	var souffle := 0.14 * sin(_temps * (0.7 if etat in [Etat.DORT, Etat.VEILLE] else 1.5))
	var veut_affaisse := 0.0
	if etat == Etat.CEDE:
		veut_affaisse = smoothstep(0.0, 0.5, _t) - smoothstep(2.4, 4.0, _t)
	_affaisse = lerpf(_affaisse, veut_affaisse, 1.0 - exp(-dt * 6.0))
	var base_ := Basis(Vector3.UP, _lacet) * Basis(Vector3.RIGHT, _penche) * Basis(Vector3.BACK, _roulis)
	var demi := Basis(Vector3.UP, _lacet * 0.4) * Basis(Vector3.RIGHT, _penche * 0.45)
	_ventres[0].transform = Transform3D(demi, PIVOT + demi * Vector3(0, 1.5 + souffle * 0.4 - _affaisse * 0.3, 0))
	_ventres[1].transform = Transform3D(demi.slerp(base_, 0.5), PIVOT + base_ * Vector3(0, 4.3 + souffle * 0.7 - _affaisse * 0.8, 0))
	_torse.transform = Transform3D(base_, PIVOT + base_ * Vector3(0, 8.7 + souffle - _affaisse * 1.3, 0.2))
	# la tête cherche Soren
	var tp := _torse.transform * Vector3(0, 7.2 + souffle * 0.5 - _affaisse * 1.1, 0.9)
	var bt := base_
	if etat == Etat.DORT or etat == Etat.CEDE and _t < 2.4:
		bt = base_ * Basis(Vector3.RIGHT, 0.32)
	elif etat == Etat.VEILLE:
		bt = Basis(Vector3.UP, -0.12 + 0.3 * _monte) * Basis(Vector3.RIGHT, 0.36) * Basis(Vector3.BACK, 0.10)
	else:
		var d := (reg - tp).normalized()
		var ya := clampf(atan2(d.x, d.z), -0.75, 0.75)
		var pi_ := clampf(-asin(clampf(d.y, -1.0, 1.0)), -0.3, 0.75)
		bt = Basis(Vector3.UP, ya) * Basis(Vector3.RIGHT, pi_) * Basis(Vector3.BACK, _roulis * 1.6 + (0.06 * sin(_temps * 23.0) if etat in [Etat.PRIS, Etat.SECOUE] else 0.0))
	var kt := 1.0 - exp(-dt * (5.0 if en_combat() else 2.0)) if dt > 0.0 else 1.0
	_tete.transform = Transform3D(_tete.basis.orthonormalized().slerp(bt.orthonormalized(), kt), tp)
	# les yeux
	var ouvert := 1.0
	if etat == Etat.DORT:
		ouvert = 0.04
	elif etat == Etat.EVEIL:
		ouvert = smoothstep(0.6, 1.4, _t)
	elif etat == Etat.CEDE:
		ouvert = 1.0 - 0.96 * smoothstep(0.0, 0.8, _t) + 0.8 * smoothstep(2.2, 3.4, _t)
	elif etat == Etat.VEILLE:
		ouvert = 0.42
	elif fmod(_temps, 5.3) < 0.16:
		ouvert = 0.08
	_yeux = lerpf(_yeux, ouvert, 1.0 - exp(-dt * 12.0))
	for o in _oeil:
		o.scale = Vector3(1, maxf(_yeux, 0.03), 1)
	# les battants et le cœur
	var veut := 1.0 if etat == Etat.PRIS and phase == 2 else 0.0
	_battants = move_toward(_battants, veut, dt * (2.6 if veut > 0.0 else 1.6))
	if _tenus:
		_portes[0].rotation.y = -_battants * 1.95
		_portes[1].rotation.y = _battants * 1.95
	var bat := 1.0 + 0.07 * sin(_temps * (9.0 if etat == Etat.SOUFFLE else 3.0))
	if etat == Etat.SOUFFLE:
		bat += 0.35 * smoothstep(0.0, 1.7, _t)
	elif etat >= Etat.CEDE:
		bat *= 0.72
	_coeur.scale = Vector3.ONE * bat
	_cage.rotation += Vector3(0.5, 0.8, 0.0) * dt * (0.3 if etat >= Etat.CEDE else 1.0)
	_lum.light_energy = lerpf(_lum.light_energy, (2.6 if etat == Etat.SOUFFLE else 1.4) if (_battants > 0.3 or not _tenus) and etat < Etat.CEDE else 0.0, 1.0 - exp(-dt * 5.0))
	for i in 2:
		_poser_bras(_mains[i], base_, souffle)
	for q in _suivis:
		q[0].position = _c.transform * ((q[1] as Node3D).transform * (q[2] as Vector3))
	_tendre_fils()
	var v: Material = _voile_mal if _flash > 0.0 else null
	if _torse.material_overlay != v:
		for q in _pieces:
			q.material_overlay = v
	for i in 2:
		_mains[i].paume.material_overlay = _voile_gel if etat == Etat.PRIS and i == _k else v


## L'épaule, le coude, le poignet. Les blocs s'écartent quand il tend le bras : les fils suivent.
func _poser_bras(m: Main, base_: Basis, souffle: float) -> void:
	var s := _torse.transform * Vector3(m.cote * 7.2, 1.7 + souffle * 0.4 - _affaisse * 0.7, 0)
	m.s = s
	m.epaule.transform = Transform3D(base_, s)
	m.w = (m.p - RECUL) / ECHELLE
	var d := m.w - s
	var l := maxf(d.length(), 3.0)
	var k := maxf(1.0, l / ((L1 + L2) * 0.985))
	var a := L1 * k
	var b := L2 * k
	var u := d.normalized()
	var x := (a * a - b * b + l * l) / (2.0 * l)
	var h := sqrt(maxf(a * a - x * x, 0.0))
	var pole := Vector3(m.cote * 1.0, 0.55, -0.55)
	if etat == Etat.VEILLE and m.cote < 0.0:
		pole = Vector3(-0.7, -1.0, 0.2)
	pole = (pole - u * pole.dot(u)).normalized()
	m.coude = s + u * x + pole * h
	m.bras.transform = Transform3D(_axe(m.coude - s, base_.z), s + (m.coude - s).normalized() * (a - L1) * 0.5)
	m.avant.transform = Transform3D(_axe(m.w - m.coude, m.b.z), m.coude + (m.w - m.coude).normalized() * (b - L2) * 0.7)
	m.sceau.transform = Transform3D(m.avant.basis, m.w - (m.w - m.coude).normalized() * 0.75)
	m.paume.transform = Transform3D(m.b, m.w)
	m.corps.transform = Transform3D(m.b, m.p)
	for q in 5:
		var c := -lerpf(0.10, 1.46, m.poing)
		var c2 := -lerpf(0.12, 1.55, m.poing)
		if q < 4:
			m.doigts[q].rotation = Vector3(c + 0.05 * sin(_temps * 1.7 + q), 0, (q - 1.5) * 0.07 * (1.0 - m.poing))
			m.bouts[q].rotation.x = c2
		else:
			m.doigts[q].rotation = Vector3(-lerpf(0.15, 1.0, m.poing), 0, -m.cote * lerpf(0.75, 0.25, m.poing))
			m.bouts[q].rotation.x = -lerpf(0.1, 1.0, m.poing)


## Un repère dont -y suit une direction.
static func _axe(d: Vector3, z: Vector3) -> Basis:
	var y := -d.normalized()
	var w := z - y * z.dot(y)
	w = w.normalized() if w.length() > 0.05 else y.cross(Vector3.RIGHT).normalized()
	return Basis(y.cross(w), y, w)


static func _baton(a: Vector3, b: Vector3, r: float) -> Transform3D:
	var d := b - a
	var l := maxf(d.length(), 0.01)
	var y := d / l
	var x := y.cross(Vector3.RIGHT if absf(y.x) < 0.9 else Vector3.BACK).normalized()
	return Transform3D(Basis(x * r, d, x.cross(y) * r), (a + b) * 0.5)


func _tendre_fils() -> void:
	var mm := _fils.multimesh
	var n := 0
	var e := 1.0 if etat < Etat.CEDE else 0.5
	for i in 3:
		var a := i * TAU / 3.0
		var o := Vector3(cos(a), 0, sin(a))
		for q in [[_torse.transform * Vector3(0, 2.6, 0), _tete.transform * Vector3(0, -1.8, 0), 0.8], [_ventres[1].transform.origin, _torse.transform * Vector3(0, -1.6, 0), 1.3],
				[_ventres[0].transform.origin, _ventres[1].transform.origin, 1.4], [_bassin.position, _ventres[0].transform.origin, 1.5]]:
			mm.set_instance_transform(n, _baton(q[0] + o * q[2], q[1] + o * q[2], e))
			n += 1
	for m in _mains:
		for i in 3:
			var a := i * TAU / 3.0 + 0.4
			var o := Vector3(cos(a), 0, sin(a))
			for q in [[_torse.transform * Vector3(m.cote * 4.4, 1.6, 0), m.s, Vector3(0, o.x, o.z) * 0.8], [m.s, m.coude, (m.bras.basis * o) * 0.55], [m.coude, m.w, (m.avant.basis * o) * 0.6]]:
				mm.set_instance_transform(n, _baton(q[0] + q[2], q[1] + q[2], e))
				n += 1
	while n < mm.instance_count:
		mm.set_instance_transform(n, Transform3D(Basis().scaled(Vector3.ONE * 0.001), Vector3(0, -40, 0)))
		n += 1
