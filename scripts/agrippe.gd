class_name Agrippe
extends Node3D
## L'Agrippe : la bête du sanctuaire. Elle grimpe aux parois, se suspend à la voûte, et se laisse planer sur Soren.
## Son dos est couvert de calcaire : les tirs y ricochent. Son ventre luit, et ne se voit que lorsqu'elle plane.
## Elle tombe, donc l'Ancre la fige en plein vol : c'est là qu'on la blesse. Trois phases, une par tiers de vie.
## Le nœud se place au centre de la salle ronde, à la hauteur de l'île.

signal vaincue(p: Vector3)

enum Etat { DORT, EVEIL, GRIMPE, GUETTE, PLANE, PRISE, IMPACT, REMONTE, SECOUE, PLONGE, CHARGE, SONNE, TOMBE, FIN }

@export_group("Résistance")
@export var vie_max := 96.0
## Secondes où l'Ancre la tient en l'air, à chaque phase.
@export var duree_prise := [5.6, 5.0, 4.6]
@export_group("Attaque")
@export var degats_saut := 16.0
@export var degats_griffe := 11.0
@export var degats_charge := 15.0
@export var degats_glace := 10.0
## Durée de l'annonce, puis du vol, à chaque phase.
@export var annonce := [1.15, 0.95, 0.75]
@export var vol := [1.75, 1.55, 1.40]
@export var repos := [2.4, 1.9, 1.5]
@export_group("Corps")
@export var echelle := 2.4

const MODELE := preload("res://modeles/agrippe.glb")
var ORBE: PackedScene = load("res://scenes/orbe.tscn")
const LUEUR := Color(0.35, 1.0, 0.86)
const GEL := Color("8fe9ff")
const EAU := -0.9                     # la surface de l'eau, sous l'île
## La paroi, du bas vers le haut : distance au centre, hauteur. Le mur, le coude, puis la voûte.
const PROFIL := [Vector2(20.9, -0.7), Vector2(21.0, 4.6), Vector2(20.9, 8.9), Vector2(20.3, 11.2), Vector2(18.0, 13.2), Vector2(14.0, 15.1), Vector2(10.0, 16.2), Vector2(6.8, 16.8)]
const LONG := 30.0                    # sa longueur, à peu près
const GARDE := 0.95                   # hauteur du corps au-dessus de la pierre

var etat := Etat.DORT
var vie := 96.0
var phase := 1
var rayon_cible := 2.6                # pour le ciblage au doigt
var sombre := 0.0                     # phase 3 : elle éteint la salle (lu par cite.gd)
var _t := 0.0
var _temps := 0.0
var _flash := 0.0
var _conseil := 0.0
var _dit := {}
var _tour := 0                        # où elle en est dans sa suite d'attaques
var _a := 2.6                         # sa place sur la paroi : angle, et part du chemin vers le haut
var _m := 0.80
var _ba := 2.6
var _bm := 0.8
var _pas := 0.0                       # sa foulée
var _bruit_pas := 0.0
var _colle := 0.0                     # relief de la pierre sous elle
var _allure := 0.0
var _depart := Vector3.ZERO
var _arrivee := Vector3.ZERO
var _q0 := Quaternion.IDENTITY
var _duree := 1.0
var _touche := false
var _suite := 0
var _axe := Vector3.FORWARD
var _corps: Node3D
var _anime: AnimeOs
var _dessins: Array
var _zones: Array[Zone] = []
var _prise: Prise
var _lum: OmniLight3D
var _dos: OmniLight3D
var _ombre: MeshInstance3D
var _glacons: Array[Glacon] = []
var _voile_gel := AnimeOs.voile(Color(0.56, 0.91, 1.0, 0.30))
var _voile_mal := AnimeOs.voile(Color(1.0, 0.36, 0.16, 0.30))


## Ce que les tirs touchent.
class Zone:
	extends Area3D
	var corps: Agrippe
	var genre := ""

	func toucher_tir(tir: String, p: Vector3, dir: Vector3) -> Vector3:
		return corps.recevoir(genre, tir, p, dir)

	func toucher(n: float, p: Vector3) -> void:
		corps.recevoir(genre, "charge" if n >= 4.0 else "tir", p, Vector3.DOWN)


## Pour l'Ancre, elle est une chose qui tombe, comme une pierre.
class Prise:
	extends BlocChute
	var corps: Agrippe

	func _ready() -> void:
		rayon = 3.4
		taille = Vector3.ZERO
		collision_layer = 0
		collision_mask = 0
		sync_to_physics = false

	func _physics_process(_dt: float) -> void:
		pass

	func _process(_dt: float) -> void:
		pass

	func centre() -> Vector3:
		return corps.centre()

	func ancrer(_d: float) -> void:
		ancre = true
		corps._etre_prise()

	func lacher() -> void:
		if ancre:
			ancre = false
			corps._echapper()

	func remise() -> void:
		pass


## Un morceau de la cascade figée, qu'elle décroche. Il tombe : l'Ancre le fige aussi, et on peut s'abriter dessous.
class Glacon:
	extends BlocChute
	var corps: Agrippe
	var attente := 0.0
	var sol := 0.0
	var brise := false
	var _vy := 0.0
	var _rond: MeshInstance3D

	func _ready() -> void:
		add_to_group("ancrables")
		taille = Vector3(1.7, 2.6, 1.7)
		rayon = 1.1
		collision_layer = 0
		collision_mask = 0
		sync_to_physics = false
		var f := CollisionShape3D.new()
		f.shape = CylinderShape3D.new()
		f.shape.radius = 0.85
		f.shape.height = 2.6
		add_child(f)
		var d := MeshInstance3D.new()
		var c := CylinderMesh.new()
		c.top_radius = 0.85
		c.bottom_radius = 0.06
		c.height = 2.9
		c.radial_segments = 7
		c.rings = 1
		d.mesh = c
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.62, 0.88, 0.97)
		m.roughness = 0.35
		m.emission_enabled = true
		m.emission = Color(0.16, 0.42, 0.55)
		d.material_override = m
		add_child(d)
		_halo = MeshInstance3D.new()
		_halo.mesh = TorusMesh.new()
		_halo.mesh.inner_radius = 1.45
		_halo.mesh.outer_radius = 1.53
		_halo.mesh.rings = 28
		_halo.mesh.ring_segments = 5
		_halo.material_override = Portail._lueur(Lisere.FIGE)
		_halo.visible = false
		add_child(_halo)
		_rond = corps._disque(1.25, Color(0.55, 0.85, 1.0))
		_rond.visible = true

	func centre() -> Vector3:
		return global_position

	func lacher() -> void:
		super()
		_vy = 0.0

	func _physics_process(dt: float) -> void:
		if brise:
			return
		_rond.position = Vector3(position.x, sol + 0.08, position.z)
		_rond.scale = Vector3.ONE * (0.55 + 0.45 * clampf(1.0 - (position.y - sol) / 14.0, 0.0, 1.0))
		if ancre:
			reste -= dt
			if reste <= 0.0:
				lacher()
			elif collision_layer == 0:
				var j: Joueur = get_tree().get_first_node_in_group("joueur")
				if j == null or not Lisere.touche(j, global_position, taille):
					collision_layer = 1
			return
		attente -= dt
		if attente > 0.0:
			position.x += sin(attente * 60.0) * 0.012
			return
		_vy = minf(_vy + 13.0 * dt, 15.0)
		position.y -= _vy * dt
		if position.y - 1.4 <= sol:
			corps._briser(self)

	func _process(_dt: float) -> void:
		pass

	func partir() -> void:
		brise = true
		if ancre:
			super.lacher()
		remove_from_group("ancrables")
		collision_layer = 0
		visible = false
		_rond.queue_free()
		get_tree().create_timer(0.3).timeout.connect(queue_free)


func _ready() -> void:
	vie = vie_max
	add_to_group("boss")
	add_to_group("scannables")
	_corps = Node3D.new()
	_corps.name = "Corps"
	add_child(_corps)
	var m: Node3D = MODELE.instantiate()
	m.scale = Vector3.ONE * echelle
	_corps.add_child(m)
	_anime = AnimeOs.new(m)
	_dessins = _anime.dessins()
	_anime.teinter("agrippe", Color(1.35, 1.35, 1.35), 0.75, Color(0.55, 0.74, 0.95), 0.62)
	_zone("ventre", "corps", Vector3(0, -0.34, -0.10), Vector3(0.62, 0.30, 1.15))
	_zone("dos", "corps", Vector3(0, 0.12, -0.10), Vector3(0.80, 0.34, 1.50))
	_zone("tete", "tete", Vector3(0, 0.05, 0.30), Vector3(0.66, 0.56, 0.62))
	for c in ["G", "D"]:
		var s := 1.0 if c == "G" else -1.0
		_zone("patte", "bras" + c, Vector3(s * 0.3, 0, 0.14), Vector3(0.66, 0.26, 0.36))
	_prise = Prise.new()
	_prise.corps = self
	_corps.add_child(_prise)
	_lum = OmniLight3D.new()
	_lum.light_color = LUEUR
	_lum.omni_range = 12.0
	_lum.light_energy = 0.0
	_lum.position = Vector3(0, -1.3, 0.2)
	_corps.add_child(_lum)
	# un peu de jour sur son dos : contre la voûte, on doit pouvoir la suivre des yeux
	_dos = OmniLight3D.new()
	_dos.light_color = Color(0.80, 0.90, 1.0)
	_dos.omni_range = 7.5
	_dos.light_energy = 0.0
	_dos.position = Vector3(0, 3.2, 0.8)
	_corps.add_child(_dos)
	_ombre = _disque(2.6, Lisere.DANGER)
	_ba = _a
	_bm = _m
	_sur_paroi(0.0, Vector2(0, -1), 1.0)
	_anime.poser(_blottie(), 1.0)
	reset_physics_interpolation()


func _zone(genre: String, os: String, d: Vector3, taille: Vector3) -> void:
	var a := BoneAttachment3D.new()
	_anime.sq.add_child(a)
	a.bone_name = os
	var z := Zone.new()
	z.corps = self
	z.genre = genre
	z.collision_layer = 4
	z.collision_mask = 0
	z.monitoring = false
	a.add_child(z)
	var r := _anime.sq.get_bone_global_rest(_anime.os[os])
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = taille
	f.transform = r.affine_inverse() * Transform3D(Basis.IDENTITY, r.origin + d)
	z.add_child(f)
	_zones.append(z)


func _disque(r: float, c: Color) -> MeshInstance3D:
	var o := MeshInstance3D.new()
	o.mesh = TorusMesh.new()
	o.mesh.inner_radius = r * 0.86
	o.mesh.outer_radius = r
	o.mesh.rings = 32
	o.mesh.ring_segments = 4
	o.material_override = Portail._lueur(c)
	o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	o.visible = false
	add_child(o)
	return o


# --- ce que voient les autres scripts ------------------------------------------
func en_combat() -> bool:
	return etat > Etat.EVEIL and etat < Etat.TOMBE


## La visière s'en sert pour givrer sa barre de vie.
func ralentie() -> bool:
	return etat == Etat.PRISE


func centre() -> Vector3:
	return _corps.global_position - _corps.global_basis.y * (0.9 if etat == Etat.PRISE else 0.3)


func centre_proche(p: Vector3) -> Vector3:
	return centre() if etat == Etat.PRISE else centre() + (p - centre()).limit_length(1.6)


func fiche() -> Array:
	if etat == Etat.DORT:
		return ["agrippe_dort", "Rocher accroché à la voûte", "Du calcaire, de la mousse, et un pouls très lent."]
	if etat == Etat.FIN:
		return ["agrippe_fin", "L'Agrippe, endormie", "Elle respire. Une inscription, sous la mousse de son collier de pierre : « Ne pas nourrir. Elle fait semblant. »"]
	return ["agrippe", "L'Agrippe", "Une grimpeuse que les Oumé ont laissée garder le sanctuaire. Mille ans de gouttes lui ont fait une carapace de calcaire. Quand elle plane, son ventre est à découvert, et elle ne tient plus à rien : l'Ancre peut la figer."]


func _joueur() -> Joueur:
	return get_tree().get_first_node_in_group("joueur")


# --- son histoire ---------------------------------------------------------------
func reveiller() -> void:
	if etat != Etat.DORT:
		return
	_aller(Etat.EVEIL)
	add_to_group("cibles")
	_joueur().secouer(0.35)
	Sons.jouer_ici("eboule", _corps.global_position, 2.0, 0.8)


## Soren est tombé au combat : elle remonte, reprend les forces de sa phase, et attend un peu.
func souffler() -> void:
	if not en_combat():
		return
	var j := _joueur()
	if j.energie < j.energie_max - 0.5:
		return                         # ce n'était qu'un bain glacé
	vie = vie_max * (4 - phase) / 3.0
	_ranger()
	_a = _angle(_corps.position)
	_m = 0.8
	_aller(Etat.GRIMPE)
	_t = -4.5
	_choisir_place(0.8)


func _ranger() -> void:
	for g in _glacons:
		if is_instance_valid(g) and not g.brise:
			g.partir()
	_glacons.clear()
	_ombre.visible = false
	_prise.ancre = false
	_prise.remove_from_group("ancrables")


## Un tir l'atteint. Rend la direction où il repart, ou zéro.
func recevoir(genre: String, tir: String, p: Vector3, dir: Vector3) -> Vector3:
	if not en_combat():
		return Vector3.ZERO
	var k := 0.0
	if genre == "ventre":
		k = 1.0 if etat in [Etat.PRISE, Etat.SONNE] else 0.5
	elif genre == "tete":
		k = 0.35
	if k == 0.0:
		Etincelles.creer(get_parent(), p, Color("efe6d2"), 7, 8.0, 0.08)
		Sons.jouer("ricoche", -10.0, randf_range(0.8, 0.95))
		if _conseil <= 0.0:
			_conseil = 11.0
			_joueur().message.emit("Son dos est en pierre. Son ventre, non.", 2.8)
		return (Vector3.UP * 0.5 - dir).normalized()
	vie -= {"charge": 5.0, "percuteur": 3.0, "percuteur_fort": 8.0, "eclats": 0.6, "eclats_forts": 0.9}.get(tir, 1.0) * k
	_flash = 0.08
	Etincelles.creer(get_parent(), p, LUEUR if genre == "ventre" else Color("ff9a5a"), 14 if tir == "charge" else 7, 7.0, 0.11)
	Sons.jouer("impact", -7.0, 0.75)
	var seuil := vie_max * (3 - phase) / 3.0
	if vie <= 0.0:
		_finir()
	elif vie <= seuil:
		vie = seuil
		phase += 1
		_changer_phase()
	return Vector3.ZERO


func _changer_phase() -> void:
	_prise.ancre = false
	_tour = 0
	_suite = 0
	Sons.jouer_ici("raie_mal", _corps.global_position, 4.0, 0.62)
	var j := _joueur()
	j.secouer(0.6)
	var d := j.global_position - _corps.global_position
	d.y = 0.0
	if d.length() < 8.0:
		j.pousser((d.normalized() if d.length() > 0.2 else Vector3.RIGHT) * 7.0 + Vector3(0, 4.0, 0))
	j.message.emit("Elle va secouer la cascade. Regarde où la glace va tomber." if phase == 2 else "Elle éteint la salle. Suis son ventre, et tes oreilles.", 4.0)
	_remonter()


# --- l'Ancre --------------------------------------------------------------------
func _etre_prise() -> void:
	if etat != Etat.PLANE:
		_prise.ancre = false
		return
	_aller(Etat.PRISE)
	_prise.reste = duree_prise[phase - 1]
	_ombre.visible = false
	Sons.jouer_ici("fige", _corps.global_position, 1.0, 0.7)
	Sons.jouer_ici("raie_mal", _corps.global_position, 2.0, 0.8)
	Etincelles.creer(get_parent(), centre(), GEL, 40, 6.0, 0.14)
	if not _dit.has("prise"):
		_dit.prise = true
		_joueur().message.emit("Figée en plein vol ! Tire dans son ventre.", 3.0)


func _echapper() -> void:
	if etat != Etat.PRISE:
		return
	_prise.remove_from_group("ancrables")
	_depart = _corps.position
	_arrivee = _poser_au_sol(_corps.position)
	_duree = 0.45
	_q0 = _corps.quaternion
	_aller(Etat.SONNE)


# --- le corps -------------------------------------------------------------------
func _aller(e: Etat) -> void:
	etat = e
	_t = 0.0
	_touche = false


static func _angle(p: Vector3) -> float:
	return atan2(-p.z, p.x)


## Un point de la paroi : sa place, la direction qui s'en écarte, celle qui monte, et sa distance au centre.
func _paroi(a: float, m: float) -> Array:
	var k := clampf(m, 0.0, 1.0) * (PROFIL.size() - 1)
	var i := mini(int(k), PROFIL.size() - 2)
	var n := PROFIL.size() - 1
	var p0: Vector2 = PROFIL[maxi(i - 1, 0)]
	var p1: Vector2 = PROFIL[i]
	var p2: Vector2 = PROFIL[i + 1]
	var p3: Vector2 = PROFIL[mini(i + 2, n)]
	var q := p1.cubic_interpolate(p2, p0, p3, k - i)
	var t := (p2 - p1).lerp((p3 - p1) * 0.5 if i + 2 <= n else p2 - p1, k - i).normalized()
	var e := Vector3(cos(a), 0, -sin(a))
	return [e * q.x + Vector3(0, q.y, 0), e * -t.y + Vector3(0, t.x, 0), e * t.x + Vector3(0, t.y, 0), q.x]


## Sous l'anneau, on ne peut pas monter tout droit : il n'est tombé qu'au nord et à l'ouest.
static func _degage(a: float) -> bool:
	var d := fposmod(rad_to_deg(a), 360.0)
	return d > 82.0 and d < 244.0


static func _base(avant: Vector3, haut: Vector3) -> Basis:
	var x := haut.cross(avant).normalized()
	return Basis(x, avant.cross(x).normalized(), avant.normalized())


## Pose le corps sur la pierre à (_a, _m), tourné vers sens = (angle, montée).
func _sur_paroi(dt: float, sens: Vector2, k: float) -> void:
	var s := _paroi(_a, _m)
	var ici: Vector3 = s[0]
	var n: Vector3 = s[1]
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(global_position + ici + n * 3.4, global_position + ici - n * 2.4, 1)) if is_inside_tree() else {}
	var relief := clampf((r.position - global_position - ici).dot(n), -1.2, 1.4) if not r.is_empty() else 0.0
	_colle = lerpf(_colle, relief, 1.0 if dt == 0.0 else 1.0 - exp(-6.0 * dt))
	var lat := Vector3(-sin(_a), 0, -cos(_a))
	var av: Vector3 = (lat * sens.x + (s[2] as Vector3) * sens.y).normalized()
	_corps.position = _corps.position.lerp(ici + n * (_colle + GARDE), k)
	_corps.quaternion = _corps.quaternion.normalized().slerp(_base(av, n).get_rotation_quaternion(), k if dt == 0.0 else 1.0 - exp(-7.0 * dt))


## Avance vers (_ba, _bm). Rend la distance qui reste.
func _grimper(dt: float, v: float) -> float:
	var r: float = _paroi(_a, _m)[3]
	var da := wrapf(_ba - _a, -PI, PI) * r
	var dm := (_bm - _m) * LONG
	if _m < 0.44 and _bm > _m and not _degage(_a):
		# coincée sous l'anneau : elle longe le mur jusqu'à la brèche
		var d := fposmod(rad_to_deg(_a), 360.0)
		da = (1.0 if d < 82.0 else -1.0 if d < 344.0 and d >= 244.0 else 1.0) * 8.0
		dm = 0.0
	var l := sqrt(da * da + dm * dm)
	_allure = lerpf(_allure, v if l > 0.5 else 0.0, 1.0 - exp(-5.0 * dt))
	if l > 0.05:
		_a = wrapf(_a + da / l * minf(l, _allure * dt) / r, -PI, PI)
		_m = clampf(_m + dm / l * minf(l, _allure * dt) / LONG, 0.0, 1.0)
	_sur_paroi(dt, Vector2(da, dm) / maxf(l, 0.05) if l > 0.5 else _vers_soren(), 1.0 - exp(-14.0 * dt))
	_foulee(dt, _allure)
	return l


## Collée à la pierre, elle garde la tête tournée vers Soren.
func _vers_soren() -> Vector2:
	var d := _joueur().global_position - global_position - _corps.position
	var s := _paroi(_a, _m)
	var v := Vector2(d.dot(Vector3(-sin(_a), 0, -cos(_a))), d.dot(s[2]))
	return v.normalized() if v.length() > 0.5 else Vector2(0, 1)


func _choisir_place(m := -1.0) -> void:
	_bm = m if m >= 0.0 else randf_range(0.52, 0.86)
	_ba = wrapf(_a + randf_range(0.8, 1.9) * (1.0 if randf() < 0.5 else -1.0), -PI, PI)


# --- les poses. Pour chaque côté : + lève vers l'avant, + abaisse vers la pierre
func _membres(av: Array, ar: Array, dos := 0.0, tete := Vector3.ZERO, gueule := 0.0, queue := 0.0) -> Dictionary:
	var d := {"buste": Vector3(dos * 0.5, 0, 0), "corps": Vector3.ZERO, "tete": tete, "machoire": Vector3(gueule, 0, 0), "queue1": Vector3(queue, 0, 0), "queue2": Vector3(queue, 0, 0)}
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		var c := "G" if i == 0 else "D"
		d["bras" + c] = Vector3(0, -s * av[i].x, -s * av[i].y)
		d["avant" + c] = Vector3(0, -s * av[i].z, -s * 0.62 * absf(av[i].y))
		d["main" + c] = Vector3(0, 0, s * 0.30 * av[i].y)
		d["cuisse" + c] = Vector3(0, s * -ar[i].x, -s * ar[i].y)
		d["tibia" + c] = Vector3(0, s * -ar[i].z, -s * 0.62 * absf(ar[i].y))
		d["pied" + c] = Vector3(0, 0, s * 0.30 * ar[i].y)
	return d


func _foulee(dt: float, v: float) -> void:
	_pas += v * dt * 1.05
	var f := clampf(v / 5.0, 0.0, 1.0)
	var s := sin(_pas)
	var c := cos(_pas)
	var leve := Vector2(maxf(0.0, c), maxf(0.0, -c)) * 0.30 * f
	var b := sin(_temps * 1.7) * 0.03
	_anime.poser(_membres([Vector3(0.18 + 0.50 * s * f, 0.46 - leve.x + b, 0.28), Vector3(0.18 - 0.50 * s * f, 0.46 - leve.y + b, 0.28)],
		[Vector3(-0.10 - 0.42 * s * f, 0.46 - leve.y, 0.30), Vector3(-0.10 + 0.42 * s * f, 0.46 - leve.x, 0.30)], b,
		Vector3(-0.30, 0.16 * s * f, 0), 0.10 + b, 0.12 * s * f), 1.0 - exp(-14.0 * dt))
	_bruit_pas -= v * dt
	if _bruit_pas <= 0.0 and v > 1.0:
		_bruit_pas = 2.6
		Sons.jouer_ici("patte", _corps.global_position, 1.0, randf_range(0.55, 0.75))
		if randf() < 0.22:
			Sons.jouer_ici("grogne%d" % randi_range(1, 2), _corps.global_position, -3.0, 0.55)


## En boule contre la pierre : on ne voit que son dos.
func _blottie() -> Dictionary:
	return _membres([Vector3(1.05, 0.40, 0.7), Vector3(1.05, 0.40, 0.7)], [Vector3(-0.35, 0.42, 0.9), Vector3(-0.35, 0.42, 0.9)], 0.3, Vector3(0.75, 0, 0), 0.0, -0.4)


func _etendue(g := 0.5) -> Dictionary:
	var f := sin(_temps * 19.0) * 0.035
	return _membres([Vector3(0.10, -0.16 + f, 0.0), Vector3(0.10, -0.16 - f, 0.0)], [Vector3(0.0, -0.12 - f, 0.0), Vector3(0.0, -0.12 + f, 0.0)], -0.10, Vector3(-0.15, 0, 0), g, 0.10)


## Le sol sous un point, dans le repère de la salle : la pierre, ou l'eau.
func _sol(p: Vector3) -> float:
	var g := global_position + p
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(g + Vector3(0, 1.2, 0), Vector3(g.x, global_position.y - 4.0, g.z), 1))
	return maxf(EAU, r.position.y - global_position.y if not r.is_empty() else EAU)


func _poser_au_sol(p: Vector3) -> Vector3:
	return Vector3(p.x, _sol(p) + GARDE, p.z)


# --- chaque image ---------------------------------------------------------------
func _physics_process(dt: float) -> void:
	_temps += dt
	_t += dt
	_flash -= dt
	_conseil -= dt
	var j := _joueur()
	if j == null:
		return
	var ici := j.global_position - global_position
	var ouvert := 0.0
	match etat:
		Etat.DORT:
			_lum.light_energy = 0.0
			return
		Etat.EVEIL:
			_eveil(dt, j)
		Etat.GRIMPE:
			_grimper(dt, 6.5 + phase)
			if _t > repos[phase - 1] and j.actif:
				_attaquer(ici)
		Etat.GUETTE:
			_guetter(dt, j, ici)
		Etat.PLANE:
			ouvert = 1.0
			_planer(dt, j, ici)
		Etat.PRISE:
			ouvert = 1.4
			_tenir(dt)
		Etat.IMPACT:
			_impact(dt, j, ici)
		Etat.REMONTE:
			_bondir(dt)
		Etat.SECOUE:
			_secouer(dt, j, ici)
		Etat.PLONGE:
			_plonger(dt, ici)
		Etat.CHARGE:
			_charger(dt, j, ici)
		Etat.SONNE:
			ouvert = 1.0
			_sonner(dt)
		Etat.TOMBE, Etat.FIN:
			_dormir(dt)
	if etat < Etat.TOMBE:
		_lum.light_energy = lerpf(_lum.light_energy, 0.5 + 2.6 * ouvert + 1.0 * sombre, 1.0 - exp(-6.0 * dt))
		_dos.light_energy = lerpf(_dos.light_energy, 1.5 * (1.0 - 0.8 * sombre), 1.0 - exp(-2.0 * dt))
		_voiler(_voile_mal if _flash > 0.0 else _voile_gel if etat == Etat.PRISE else null)
	sombre = move_toward(sombre, 1.0 if phase == 3 and en_combat() else 0.0, dt * 0.8)
	# elle ne se laisse pas traverser
	if etat in [Etat.IMPACT, Etat.SONNE, Etat.FIN]:
		var d := ici - _corps.position
		d.y = 0.0
		if d.length() < 1.9 and absf(ici.y + 0.9 - _corps.position.y) < 1.8:
			j.global_position += (d.normalized() if d.length() > 0.05 else Vector3.RIGHT) * (1.9 - d.length()) * 0.4


func _voiler(m: Material) -> void:
	for d in _dessins:
		d.material_overlay = m


func _eveil(dt: float, j: Joueur) -> void:
	_anime.poser(_blottie() if _t < 1.1 else _membres([Vector3(0.5, 0.2, 0.0), Vector3(0.5, 0.2, 0.0)], [Vector3(-0.3, 0.3, 0.2), Vector3(-0.3, 0.3, 0.2)], -0.35, Vector3(-0.7, sin(_temps * 8.0) * 0.2, 0), 0.75), 1.0 - exp(-5.0 * dt))
	if _t > 1.1 and not _touche:
		_touche = true
		Sons.jouer_ici("rugit", _corps.global_position, 6.0, 1.15)
		j.secouer(0.5)
		Etincelles.creer(get_parent(), _corps.global_position, Color("efe6d2"), 40, 6.0, 0.18)
		j.message.emit("Le rocher de la voûte a des griffes.", 3.0)
	if _t > 2.8:
		_choisir_place(0.62)
		_aller(Etat.GRIMPE)


## Sa suite d'attaques, phase par phase.
func _attaquer(ici: Vector3) -> void:
	var suites := [["saut", "saut", "saut"], ["glace", "charge", "saut", "saut"], ["saut2", "charge", "glace", "saut"]]
	var s: Array = suites[phase - 1]
	var quoi: String = s[_tour % s.size()]
	_tour += 1
	match quoi:
		"glace":
			_bm = 1.0
			_ba = _a
			_aller(Etat.SECOUE)
		"charge" when ici.y < 3.0:
			# elle descend là où l'anneau ne gêne pas, plutôt en face de Soren
			var a := rad_to_deg(_angle(-ici)) if Vector2(ici.x, ici.z).length() > 2.0 else rad_to_deg(_a)
			_ba = deg_to_rad(clampf(fposmod(a, 360.0), 95.0, 232.0))
			_bm = 0.5
			_aller(Etat.PLONGE)
		_:
			_suite = 1 if quoi == "saut2" else 0
			_annoncer(ici)


func _annoncer(ici: Vector3) -> void:
	var a := _angle(ici) if Vector2(ici.x, ici.z).length() > 1.5 else _a
	# du côté où elle est déjà, à une dizaine de mètres au-dessus de lui
	if absf(wrapf(a - _a, -PI, PI)) > 1.3:
		a = _a + clampf(wrapf(a - _a, -PI, PI), -1.3, 1.3)
	_ba = wrapf(a + randf_range(-0.35, 0.35), -PI, PI)
	_bm = 0.74
	_aller(Etat.GUETTE)


## Elle se place, puis s'arrête et le regarde : l'ombre au sol suit Soren jusqu'au départ.
func _guetter(dt: float, j: Joueur, ici: Vector3) -> void:
	if not _touche:
		if _grimper(dt, 10.0 + 1.5 * phase) < 0.8 or _t > 4.0:
			_touche = true
			_t = 0.0
			Sons.jouer_ici("attaque%d" % randi_range(1, 2), _corps.global_position, 5.0, 0.6)
		return
	_allure = 0.0
	_sur_paroi(dt, _vers_soren(), 1.0 - exp(-10.0 * dt))
	var d: float = annonce[phase - 1]
	var u := clampf(_t / d, 0.0, 1.0)
	_anime.poser(_membres([Vector3(0.9 * u, 0.55, 0.5), Vector3(0.9 * u, 0.55, 0.5)], [Vector3(-0.5 * u, 0.6, 0.6), Vector3(-0.5 * u, 0.6, 0.6)], 0.25 * u, Vector3(-0.55, 0, 0), 0.5 * u), 1.0 - exp(-9.0 * dt))
	var vise := Vector3(ici.x, 0, ici.z) + Vector3(j.velocity.x, 0, j.velocity.z) * 0.30
	vise = vise.limit_length(15.0)
	vise.y = ici.y
	_arrivee = _poser_au_sol(vise)
	_montrer_ombre(_arrivee, 1.25 - 0.25 * u)
	if _t >= d:
		_lacher(j)


func _montrer_ombre(p: Vector3, k: float) -> void:
	_ombre.visible = true
	_ombre.position = Vector3(p.x, p.y - GARDE + 0.10, p.z)
	_ombre.scale = Vector3(k, 0.3, k)


func _lacher(_j: Joueur) -> void:
	_depart = _corps.position
	_q0 = _corps.quaternion
	_duree = vol[phase - 1]
	_aller(Etat.PLANE)
	_prise.ancre = false
	_prise.add_to_group("ancrables")
	Sons.jouer_ici("dash", _corps.global_position, 6.0, 0.45)
	Sons.jouer_ici("rugit", _corps.global_position, 1.0, 1.35)
	Etincelles.creer(get_parent(), _corps.global_position, Color("efe6d2"), 16, 5.0, 0.14)
	if not _dit.has("vol"):
		_dit.vol = true
		_joueur().message.emit("Elle se laisse tomber ! L'Ancre peut la figer.", 2.6)


## Le vol : d'abord à plat, puis elle se cabre, ventre offert, juste avant de toucher.
func _planer(dt: float, j: Joueur, ici: Vector3) -> void:
	var u := clampf(_t / _duree, 0.0, 1.0)
	# au début, elle corrige encore un peu
	if u < 0.35:
		var v := Vector3(ici.x, _arrivee.y, ici.z).limit_length(15.0)
		_arrivee = _arrivee.move_toward(Vector3(v.x, _arrivee.y, v.z), 3.0 * dt)
		_montrer_ombre(_arrivee, 1.0)
	var p := _depart.lerp(_arrivee, u)
	p.y = lerpf(_depart.y, _arrivee.y, 0.25 * u + 0.75 * u * u)
	var plat := Vector3(_arrivee.x - _depart.x, 0, _arrivee.z - _depart.z)
	plat = plat.normalized() if plat.length() > 0.5 else Vector3(-cos(_a), 0, sin(_a))
	var cabre := lerpf(0.30, -0.85, smoothstep(0.15, 0.80, u))
	var f := plat * cos(cabre) - Vector3.UP * sin(cabre)
	_corps.position = p
	_corps.quaternion = _q0.slerp(_base(f, plat * sin(cabre) + Vector3.UP * cos(cabre)).get_rotation_quaternion(), smoothstep(0.0, 0.30, u))
	_anime.poser(_etendue(0.35 + 0.6 * u), 1.0 - exp(-11.0 * dt))
	# un bloc de glace figé sur son chemin : elle s'assomme dessus
	for g in _glacons:
		if is_instance_valid(g) and g.ancre and g.position.distance_to(p) < 2.7:
			_briser(g)
			_prise.remove_from_group("ancrables")
			_ombre.visible = false
			_depart = p
			_arrivee = _poser_au_sol(p)
			_duree = 0.5
			_q0 = _corps.quaternion
			_aller(Etat.SONNE)
			Sons.jouer_ici("raie_mal", _corps.global_position, 4.0, 0.7)
			_joueur().message.emit("Elle s'est assommée sur la glace. Son ventre !", 2.8)
			return
	if u >= 1.0:
		_prise.remove_from_group("ancrables")
		_ombre.visible = false
		_aller(Etat.IMPACT)
		_onde(_arrivee, 2.9)
		_coup(j, ici, _arrivee, 2.7, degats_saut)


func _onde(p: Vector3, r: float) -> void:
	var g := global_position + p - Vector3(0, GARDE - 0.1, 0)
	Sons.jouer_ici("presse", g, 0.0, 0.8)
	if p.y - GARDE < -0.4:
		Sons.jouer_ici("plouf", g, 0.0, 0.8)
	Effets.ici(self).fumee(g, Vector3.UP, 7, 0.7, r, 0.9, Color(0.80, 0.90, 0.95))
	Etincelles.creer(get_parent(), g, Color(0.62, 0.88, 0.97), 22, 7.0, 0.14)
	_joueur().secouer(0.4)


func _coup(j: Joueur, ici: Vector3, p: Vector3, r: float, n: float) -> bool:
	var d := ici - p
	if Vector2(d.x, d.z).length() > r or d.y > 1.6 or d.y < -3.0 or j.invulnerable > 0.0:
		return false
	j.blesser(n, global_position + p, global_position + p)
	return true


func _tenir(dt: float) -> void:
	_prise.reste -= dt
	_corps.position.y += sin(_temps * 2.2) * 0.12 * dt
	_corps.rotate_object_local(Vector3.BACK, sin(_temps * 3.1) * 0.05 * dt)
	var g := sin(_temps * 5.0) * 0.10
	_anime.poser(_membres([Vector3(0.1 + g, -0.2, 0.1), Vector3(0.1 - g, -0.2, 0.1)], [Vector3(-g, -0.14, 0), Vector3(g, -0.14, 0)], -0.2, Vector3(-0.35, g, 0), 0.7 + g, g), 1.0 - exp(-4.0 * dt))
	if _prise.reste <= 0.0:
		_prise.lacher()


## Retombée par terre : elle se ramasse, balaie d'un coup de griffes, et repart au mur.
func _impact(dt: float, j: Joueur, ici: Vector3) -> void:
	var d := ici - _corps.position
	d.y = 0.0
	var b := _base(d.normalized() if d.length() > 0.4 else _corps.global_basis.z, Vector3.UP).get_rotation_quaternion()
	if _t < 0.95:
		_corps.quaternion = _corps.quaternion.slerp(b, 1.0 - exp(-4.0 * dt))
	_corps.position.y = lerpf(_corps.position.y, _sol(_corps.position) + GARDE - 0.1, 1.0 - exp(-12.0 * dt))
	var h := smoothstep(0.35, 0.85, _t) * (1.0 - smoothstep(0.95, 1.10, _t))
	var f := smoothstep(0.92, 1.05, _t) * (1.0 - smoothstep(1.25, 1.6, _t))
	_anime.poser(_membres([Vector3(0.2 - 0.9 * h + 1.5 * f, 0.5 - 1.1 * h, 0.3), Vector3(0.2, 0.5, 0.3)], [Vector3(-0.1, 0.5, 0.35), Vector3(-0.1, 0.5, 0.35)], -0.15 * h, Vector3(-0.35, 0.3 * h - 0.4 * f, 0), 0.2 + 0.6 * h), 1.0 - exp(-16.0 * dt))
	if _t > 0.40 and _t - dt <= 0.40:
		Sons.jouer_ici("grogne1", _corps.global_position, 3.0, 0.6)
	if _t > 0.97 and not _touche:
		_touche = true
		Sons.jouer_ici("lame", _corps.global_position, 0.0, 0.6)
		if d.length() < 4.6 and _corps.basis.z.dot(d.normalized()) > -0.25:
			_coup(j, ici, _corps.position, 4.6, degats_griffe)
	if _t > 1.75:
		_remonter()


func _remonter() -> void:
	_depart = _corps.position
	_q0 = _corps.quaternion
	_a = _angle(_depart) + randf_range(-0.5, 0.5) if Vector2(_depart.x, _depart.z).length() > 1.0 else randf() * TAU
	_m = 0.47
	_colle = 0.0
	_duree = 0.95
	_aller(Etat.REMONTE)
	Sons.jouer_ici("saut", _corps.global_position, 2.0, 0.5)


func _bondir(dt: float) -> void:
	var u := clampf(_t / _duree, 0.0, 1.0)
	var s := _paroi(_a, _m)
	var but: Vector3 = s[0] + (s[1] as Vector3) * GARDE
	_corps.position = _depart.lerp(but, u) + Vector3(0, 7.0 * u * (1.0 - u), 0)
	_corps.quaternion = _q0.slerp(_base(s[2], s[1]).get_rotation_quaternion(), smoothstep(0.1, 0.9, u))
	_anime.poser(_etendue(0.2), 1.0 - exp(-10.0 * dt))
	if u >= 1.0:
		Sons.jouer_ici("pas_lourd", _corps.global_position, 2.0, 0.8)
		if _suite > 0 and etat == Etat.REMONTE:
			_suite -= 1
			_annoncer(_joueur().global_position - global_position)
			return
		_aller(Etat.GRIMPE)
		_choisir_place()


# --- la glace -------------------------------------------------------------------
func _secouer(dt: float, j: Joueur, ici: Vector3) -> void:
	if not _touche:
		if _grimper(dt, 11.0) < 1.0 or _t > 5.0:
			_touche = true
			_t = 0.0
			Sons.jouer_ici("rugit", _corps.global_position, 3.0, 1.3)
		return
	_allure = 0.0
	_sur_paroi(dt, Vector2(0, 1), 1.0 - exp(-10.0 * dt))
	var c := sin(_t * 15.0)
	_anime.poser(_membres([Vector3(0.9 + 0.5 * c, 0.1, 0.4), Vector3(0.9 - 0.5 * c, 0.1, 0.4)], [Vector3(-0.2, 0.5, 0.3), Vector3(-0.2, 0.5, 0.3)], 0.0, Vector3(-0.4, 0, 0), 0.5), 1.0 - exp(-20.0 * dt))
	if fmod(_t, 0.42) < dt:
		Sons.jouer_ici("eclisse%d" % randi_range(1, 2), _corps.global_position, 3.0, 0.7)
		j.secouer(0.2)
	var nb := 5 if phase == 2 else 7
	var fait := int(clampf((_t - 0.5) / 0.22, 0.0, nb))
	if fait > _suite:
		_suite = fait
		var p := Vector3(ici.x, 0, ici.z) if fait == 1 else Vector3(randf_range(1.0, 9.5), 0, 0).rotated(Vector3.UP, randf() * TAU)
		if fait > 1 and fait % 2 == 0:
			p = Vector3(ici.x, 0, ici.z) + Vector3(randf_range(2.4, 4.6), 0, 0).rotated(Vector3.UP, randf() * TAU)
		_faire_tomber(p.limit_length(10.5), ici.y)
	if _t > 0.5 + 0.22 * nb + 0.3:
		_suite = 0
		_aller(Etat.GRIMPE)
		_t = repos[phase - 1] - 0.7
		_choisir_place(0.7)


func _faire_tomber(p: Vector3, _h: float) -> void:
	var g := Glacon.new()
	g.corps = self
	g.sol = _sol(p + Vector3(0, 2.0, 0))
	g.attente = 0.55
	g.position = Vector3(p.x, 11.0, p.z)
	g.rotation.y = randf() * TAU
	add_child(g)
	g.reset_physics_interpolation()
	_glacons = _glacons.filter(func(x): return is_instance_valid(x) and not x.brise)
	_glacons.append(g)


func _briser(g: Glacon) -> void:
	var p := g.position
	var j := _joueur()
	var ou := global_position + p
	Sons.jouer_ici("casse_verre1", ou, 0.0, randf_range(0.6, 0.8))
	Effets.ici(self).debris(ou - Vector3(0, 0.8, 0), Vector3.UP, Color(0.62, 0.88, 0.97), 9, 5.0, 0.16)
	Etincelles.creer(get_parent(), ou, Color(0.8, 0.96, 1.0), 12, 6.0, 0.1)
	if not g.ancre and Vector2(j.global_position.x - ou.x, j.global_position.z - ou.z).length() < 1.45 and absf(j.global_position.y - ou.y + 1.2) < 2.4 and j.invulnerable <= 0.0:
		j.blesser(degats_glace, ou, ou)
	# un éclat sur quatre cachait un peu d'énergie
	if randf() < 0.25:
		var o: Node3D = ORBE.instantiate()
		o.position = get_parent().to_local(global_position + Vector3(p.x, g.sol + 0.8, p.z))
		get_parent().add_child(o)
	g.partir()


# --- la charge au ras de l'eau ----------------------------------------------------
func _plonger(dt: float, ici: Vector3) -> void:
	if not _touche:
		var l := _grimper(dt, 12.0)
		if l < 1.0 and _bm > 0.3:
			_bm = 0.02
		elif l < 0.8 or _t > 7.0:
			_touche = true
			_t = 0.0
			Sons.jouer_ici("grogne2", _corps.global_position, 6.0, 0.5)
			Sons.jouer_ici("plouf", _corps.global_position, 2.0, 0.7)
			_depart = _corps.position
			_depart.y = EAU + 0.5
		return
	# à fleur d'eau, face à lui
	var d := Vector3(ici.x - _depart.x, 0, ici.z - _depart.z).normalized()
	_corps.position = _corps.position.lerp(_depart + d * 1.4, 1.0 - exp(-6.0 * dt))
	_corps.quaternion = _corps.quaternion.slerp(_base(d, Vector3.UP).get_rotation_quaternion(), 1.0 - exp(-7.0 * dt))
	_anime.poser(_membres([Vector3(-0.2, 0.55, 0.3), Vector3(-0.2, 0.55, 0.3)], [Vector3(-0.5, 0.6, 0.5), Vector3(-0.5, 0.6, 0.5)], 0.1, Vector3(-0.2, sin(_temps * 14.0) * 0.08, 0), 0.6), 1.0 - exp(-8.0 * dt))
	if _t > (1.0 if phase == 2 else 0.8):
		_axe = d
		_aller(Etat.CHARGE)
		Sons.jouer_ici("rugit", _corps.global_position, 4.0, 1.2)


func _charger(dt: float, j: Joueur, ici: Vector3) -> void:
	var v := 14.0 if phase == 2 else 16.0
	var p := _corps.position + _axe * v * dt
	p.y = lerpf(_corps.position.y, maxf(EAU + 0.5, _sol(p + Vector3(0, 0.8, 0)) + GARDE - 0.15), 1.0 - exp(-12.0 * dt))
	_corps.position = p
	_corps.quaternion = _corps.quaternion.slerp(_base(_axe, Vector3.UP).get_rotation_quaternion(), 1.0 - exp(-9.0 * dt))
	_pas += v * dt * 0.75
	var s := sin(_pas)
	# au galop : les deux bras ensemble, puis les deux pattes
	_anime.poser(_membres([Vector3(0.2 + 0.75 * s, 0.45 - 0.35 * maxf(0.0, cos(_pas)), 0.2), Vector3(0.2 + 0.75 * s, 0.45 - 0.35 * maxf(0.0, cos(_pas)), 0.2)],
		[Vector3(-0.1 - 0.6 * s, 0.5, 0.3), Vector3(-0.1 - 0.6 * s, 0.5, 0.3)], 0.22 * s, Vector3(-0.25, 0, 0), 0.75, -0.2 * s), 1.0 - exp(-18.0 * dt))
	_bruit_pas -= dt
	if _bruit_pas <= 0.0:
		_bruit_pas = 0.22
		Sons.jouer_ici("pas_eau%d" % randi_range(1, 2), _corps.global_position, 4.0, 0.6)
		Etincelles.creer(get_parent(), _corps.global_position - Vector3(0, 0.7, 0), Color(0.62, 0.92, 0.95), 8, 6.0, 0.13)
	if not _touche and _coup(j, ici, p + _axe * 1.0, 2.0, degats_charge):
		_touche = true
	if Vector2(p.x, p.z).length() > 19.6 and _t > 0.5:
		_a = _angle(p)
		_m = 0.03
		_colle = 0.0
		_allure = 0.0
		_aller(Etat.GRIMPE)
		_bm = 0.60
		_ba = _a if _degage(_a) else deg_to_rad(110.0 if fposmod(rad_to_deg(_a), 360.0) < 110.0 or fposmod(rad_to_deg(_a), 360.0) > 344.0 else 220.0)


## Tombée sur le dos, ventre en l'air.
func _sonner(dt: float) -> void:
	var u := clampf(_t / _duree, 0.0, 1.0)
	_corps.position = _depart.lerp(_arrivee, u * u)
	var plat := _corps.basis.z
	plat.y = 0.0
	plat = plat.normalized() if plat.length() > 0.1 else Vector3.FORWARD
	_corps.quaternion = _corps.quaternion.slerp(_base(plat, Vector3.DOWN).get_rotation_quaternion(), 1.0 - exp(-9.0 * dt)) if u > 0.3 else _corps.quaternion
	if u >= 1.0 and not _touche:
		_touche = true
		_onde(_arrivee, 2.4)
	var g := sin(_temps * 9.0) * 0.25
	_anime.poser(_membres([Vector3(0.3 + g, -0.5, 0.4), Vector3(0.3 - g, -0.5, 0.4)], [Vector3(-g, -0.5, 0.3), Vector3(g, -0.5, 0.3)], 0.2, Vector3(0.2, g, 0), 0.6), 1.0 - exp(-10.0 * dt))
	if _t > _duree + 1.7:
		_remonter()


# --- la fin -----------------------------------------------------------------------
func _finir() -> void:
	vie = 0.0
	_ranger()
	_aller(Etat.TOMBE)
	_depart = _corps.position
	_arrivee = _poser_au_sol(Vector3(7.8, 2.0, 0).rotated(Vector3.UP, deg_to_rad(292.0)))
	_q0 = _corps.quaternion
	remove_from_group("cibles")
	for z in _zones:
		z.collision_layer = 0
	_voiler(null)
	Engine.time_scale = 0.35
	Sons.jouer_ici("raie_meurt", _corps.global_position, 4.0, 0.7)
	var j := _joueur()
	j.secouer(0.6)
	j.invulnerable = 5.0
	await get_tree().create_timer(0.8, true, false, true).timeout
	Engine.time_scale = 1.0
	await get_tree().create_timer(2.6).timeout
	if is_inside_tree():
		_aller(Etat.FIN)
		vaincue.emit(global_position + _arrivee)


func _dormir(dt: float) -> void:
	if etat == Etat.TOMBE:
		var u := clampf(_t / 1.1, 0.0, 1.0)
		_corps.position = _depart.lerp(_arrivee, u) + Vector3(0, 3.0 * u * (1.0 - u), 0)
		_corps.quaternion = _q0.slerp(_couchee(), smoothstep(0.0, 1.0, u))
		if u >= 1.0 and not _touche:
			_touche = true
			_onde(_arrivee, 2.4)
	# elle se roule en boule, et son ventre s'éteint presque
	var r := sin(_temps * 0.9)
	var p := _blottie()
	p["buste"] = Vector3(0.22 + 0.05 * r, 0.25, 0)
	p["queue1"] = Vector3(0, 0.6, 0)
	p["queue2"] = Vector3(0, 0.7, 0)
	_anime.poser(p, 1.0 - exp(-2.0 * dt))
	_lum.light_energy = lerpf(_lum.light_energy, 0.35 + 0.15 * r, 1.0 - exp(-1.5 * dt))
	_dos.light_energy = lerpf(_dos.light_energy, 0.7, 1.0 - exp(-1.5 * dt))


func _couchee() -> Quaternion:
	return _base(Vector3(-0.6, 0, 0.8), Vector3(0.12, 1, 0.1).normalized()).get_rotation_quaternion()


## Une partie où elle est déjà battue : elle dort au bord de l'île.
func deja_vaincue() -> void:
	etat = Etat.FIN
	remove_from_group("boss")
	for z in _zones:
		z.collision_layer = 0
	_poser_plus_tard.call_deferred()


func _poser_plus_tard() -> void:
	await get_tree().physics_frame
	await get_tree().physics_frame
	if is_inside_tree():
		_corps.position = _poser_au_sol(Vector3(7.8, 2.0, 0).rotated(Vector3.UP, deg_to_rad(292.0)))
		_corps.quaternion = _couchee()
		_corps.reset_physics_interpolation()


func _exit_tree() -> void:
	Engine.time_scale = 1.0
