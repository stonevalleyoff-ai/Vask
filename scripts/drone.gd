class_name Drone
extends CharacterBody3D
## Drones de récup de la Main Noire. Ils gênent plus qu'ils ne blessent.
## Guetteur : sa pince s'agrippe et ralentit, une esquive le décroche.
## Crécelle : elle se charge une seconde, puis paralyse ; on s'éloigne ou on coupe la ligne de vue.
## Cogneur : il recule, puis charge et repousse ; s'il finit dans un mur, il reste sonné.

signal abattu(d: Drone)

enum Modele { GUETTEUR, CRECELLE, COGNEUR }
enum Etat { VEILLE, VOL, PREPARE, AGIT, SONNE, AGRIPPE }

const MODELES := [preload("res://modeles/guetteur.glb"), preload("res://modeles/crecelle.glb"), preload("res://modeles/cogneur.glb")]
const VIES := [2.0, 3.0, 4.0]
const LOIN := [8.0, 7.0, 9.5]
const HAUT := [3.4, 2.8, 1.7]
const VITESSE_ATTAQUE := [15.0, 0.0, 19.0]

## Aides déjà affichées dans la partie.
static var _dites := {}

@export var modele := Modele.GUETTEUR
@export var portee_vue := 26.0
## Distance à son poste au-delà de laquelle il abandonne.
@export var laisse := 42.0
## Il suit Soren à toute allure (grande descente).
@export var escorte := false

var vie := 2.0
var etat := Etat.VEILLE
var aide_max := 0.12
var poste := Vector3.ZERO

var _t := 1.0
var _a := randf() * TAU
var _temps := randf() * 9.0
var _dir := Vector3.FORWARD
var _frein := 0.0
var _flash := 0.0
var _perdu := 0.0
var _regime := 20.0
var _ouvre := 0.0
var _coup := 0.0
var _penche := 0.0
var _touche := false
var _corps: Node3D
var _anime: AnimeOs
var _repos := {}
var _dessins: Array
var _noyau: MeshInstance3D
var _bourdon: AudioStreamPlayer3D
var _voile := AnimeOs.voile(Color(1.0, 0.4, 0.2, 0.5))
var _voile_gel := AnimeOs.voile(Color(0.56, 0.91, 1.0, 0.3))


func _ready() -> void:
	vie = VIES[modele]
	collision_layer = 4
	collision_mask = 0 if escorte else 1
	motion_mode = CharacterBody3D.MOTION_MODE_FLOATING
	for g in ["cibles", "freinable", "drones"]:
		add_to_group(g)
	var f := CollisionShape3D.new()
	f.shape = SphereShape3D.new()
	f.shape.radius = 0.55
	add_child(f)
	_corps = MODELES[modele].instantiate()
	add_child(_corps)
	_anime = AnimeOs.new(_corps)
	_dessins = _anime.dessins()
	for n in _anime.os:
		_repos[n] = _anime.sq.get_bone_pose_position(_anime.os[n])
	if modele == Modele.CRECELLE:
		_noyau = MeshInstance3D.new()
		_noyau.mesh = SphereMesh.new()
		_noyau.mesh.radius = 0.07
		_noyau.mesh.height = 0.14
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = Color("8fe9ff")
		_noyau.material_override = m
		_noyau.position.y = 0.335
		_corps.add_child(_noyau)
	_bourdon = AudioStreamPlayer3D.new()
	_bourdon.bus = &"Effets"
	_bourdon.stream = Sons.boucle("bourdon")
	_bourdon.pitch_scale = [1.25, 1.0, 0.72][modele]
	_bourdon.volume_db = -9.0
	_bourdon.unit_size = 4.0
	_bourdon.max_distance = 34.0
	add_child(_bourdon)
	_bourdon.play(randf())
	poste = global_position
	_t = randf_range(0.8, 2.0)


func centre() -> Vector3:
	return global_position


func freiner(t: float) -> void:
	_frein = t
	if etat == Etat.AGRIPPE:
		_lacher(false)
	Etincelles.creer(get_parent(), global_position, Color("8fe9ff"), 10, 3.0)


func toucher(n: float, p: Vector3) -> void:
	if vie <= 0.0:
		return
	# sonné contre un mur, il encaisse le double
	vie -= n * (2.0 if etat == Etat.SONNE else 1.0)
	_flash = 0.12
	Sons.jouer("impact", -10.0, 1.3)
	Etincelles.creer(get_parent(), p, Color("f4e26a"), 8, 6.0, 0.08)
	reperer()
	if vie <= 0.0:
		_exploser()


## Il a vu Soren, ou un autre le lui a signalé.
func reperer(par_un_autre := false) -> void:
	if etat != Etat.VEILLE:
		return
	etat = Etat.VOL
	_perdu = 0.0
	_t = randf_range(1.0, 2.2)
	var j := _joueur()
	if j:
		var d := global_position - j.global_position
		_a = atan2(d.z, d.x)
	Sons.jouer_ici("scan", global_position, 0.0, 1.7)
	if not par_un_autre:
		for a in get_tree().get_nodes_in_group("drones") + get_tree().get_nodes_in_group("pirates"):
			if a != self and a.global_position.distance_to(global_position) < 20.0:
				a.reperer(true)


## Fin de la descente : il ne file plus, il garde l'endroit.
func se_poser() -> void:
	escorte = false
	collision_mask = 1
	poste = global_position


func _exploser() -> void:
	if etat == Etat.AGRIPPE:
		_lacher(false)
	Etincelles.creer(get_parent(), global_position, Color("ff7a59"), 22, 8.0, 0.12)
	Etincelles.creer(get_parent(), global_position, Color("33383f"), 14, 6.0, 0.17)
	Sons.jouer_ici("explose", global_position, -2.0, 1.7)
	Goutte.creer(get_parent(), global_position)
	abattu.emit(self)
	queue_free()


func _joueur() -> Joueur:
	return get_tree().get_first_node_in_group("joueur")


func _voit(j: Joueur) -> bool:
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(global_position, j.global_position + Vector3(0, 1.2, 0), 1)).is_empty()


func _dire(cle: String, texte: String) -> void:
	if not _dites.has(cle):
		_dites[cle] = true
		_joueur().message.emit(texte, 4.5)


# --- comportement --------------------------------------------------------------------
func _physics_process(dt_reel: float) -> void:
	_frein -= dt_reel
	_flash -= dt_reel
	var lent := 0.14 if _frein > 0.0 else 1.0
	var dt := dt_reel * lent
	_temps += dt
	_t -= dt
	var j := _joueur()
	if j == null or etat == Etat.AGRIPPE:
		if etat == Etat.AGRIPPE:
			_tenir(j, dt_reel)
		return
	var torse := j.global_position + Vector3(0, 0.6 if j.bas else 1.1, 0)
	var vers := torse - global_position
	var dist := vers.length()
	if dist > 70.0 and etat == Etat.VEILLE:
		return
	var regime := 24.0
	var penche := 0.0
	var ouvre := 0.0
	var v := Vector3.ZERO
	match etat:
		Etat.VEILLE:
			var ronde := poste + Vector3(cos(_temps * 0.5) * 2.6, sin(_temps * 1.3) * 0.35, sin(_temps * 0.5) * 2.6)
			v = (ronde - global_position).limit_length(3.0)
			if j.actif and dist < portee_vue and _voit(j):
				reperer()
		Etat.VOL:
			v = _planer(j, 9.0)
			_perdu = 0.0 if _voit(j) else _perdu + dt
			if not j.actif or (not escorte and (_perdu > 5.0 or global_position.distance_to(poste) > laisse)):
				etat = Etat.VEILLE
			elif _t <= 0.0:
				_choisir(j, dist)
		Etat.PREPARE:
			match modele:
				Modele.CRECELLE:
					v = _planer(j, 3.0)
					regime = 30.0
					if randf() < dt * 24.0:
						var c := global_position + Vector3(0, -0.42, 0)
						var a := randf() * TAU
						ArcElectrique.creer(get_parent(), c + Vector3(cos(a), 0.5, sin(a)) * 0.16, c - Vector3(cos(a), randf_range(-3, 2), sin(a)) * 0.16, 1, 0.07, 0.06, 0.02)
				Modele.COGNEUR:
					v = -vers.normalized() * 2.8
					v.y = (torse.y - 0.1 - global_position.y) * 4.0
					penche = -0.28
					regime = 48.0
				Modele.GUETTEUR:
					ouvre = 1.0
					penche = 0.15
			if escorte:
				v += Vector3(j.velocity.x, 0, j.velocity.z)
			if _t <= 0.0:
				_agir(j, torse, vers, dist)
		Etat.AGIT:
			regime = 60.0
			ouvre = 1.0
			penche = 0.5 if modele == Modele.GUETTEUR else 0.14
			v = _dir * VITESSE_ATTAQUE[modele]
			if escorte:
				v += Vector3(j.velocity.x, 0, j.velocity.z) * 0.85
			_porter(j, dist)
		Etat.SONNE:
			regime = 5.0
			v = Vector3(0, -0.8, 0)
			if randf() < dt * 9.0:
				Etincelles.creer(get_parent(), global_position, Color("33383f"), 2, 2.0, 0.1)
			if _t <= 0.0:
				etat = Etat.VOL
				_t = 2.0
	if escorte and etat == Etat.VOL:
		v += Vector3(j.velocity.x, j.velocity.y * 0.6, j.velocity.z)
	velocity = velocity.lerp(v * lent, 1.0 - exp(-(9.0 if etat in [Etat.AGIT, Etat.PREPARE] else 4.0) * dt_reel)) if etat != Etat.AGIT else v * lent
	move_and_slide()
	if etat == Etat.AGIT and get_slide_collision_count() > 0:
		_cogner()
	var face := _dir if etat == Etat.AGIT else vers
	if etat == Etat.VEILLE:
		face = Vector3(-sin(_temps * 0.5), 0, cos(_temps * 0.5))
	if etat != Etat.SONNE:
		rotation.y = lerp_angle(rotation.y, atan2(face.x, face.z), 1.0 - exp(-7.0 * dt))
	var k := 1.0 - exp(-9.0 * dt)
	_penche = lerpf(_penche, penche, k)
	_ouvre = lerpf(_ouvre, ouvre, k)
	_regime = lerpf(_regime, regime, k)
	_corps.rotation = Vector3(_penche, 0, sin(_temps * 18.0) * 0.24 if etat == Etat.SONNE else sin(_temps * 2.3) * 0.07)


## Où se tenir : autour de Soren, plutôt devant lui, au-dessus de sa tête.
func _planer(j: Joueur, vmax: float) -> Vector3:
	_a += sin(_temps * 0.35) * 0.006
	var devant := -j.camera.global_basis.z
	if escorte and j.velocity.length() > 6.0:
		devant = j.velocity
	var ad := atan2(devant.z, devant.x) + sin(_temps * 0.55 + modele * 2.1) * (0.5 if escorte else 0.85)
	_a = lerp_angle(_a, ad, 0.012)
	var but: Vector3 = j.global_position + Vector3(cos(_a), 0, sin(_a)) * LOIN[modele] + Vector3(0, HAUT[modele] + sin(_temps * 2.0) * 0.4, 0)
	for d in get_tree().get_nodes_in_group("drones"):
		if d != self and d.global_position.distance_to(global_position) < 2.4:
			but += (global_position - d.global_position).normalized() * 2.0
	return ((but - global_position) * 1.8).limit_length(vmax)


func _choisir(j: Joueur, dist: float) -> void:
	if (modele == Modele.CRECELLE and (dist > 11.0 or not _voit(j))) or (modele == Modele.GUETTEUR and (j.prise != null or dist > 15.0)) or dist > 18.0:
		_t = 0.5
		return
	etat = Etat.PREPARE
	_t = [0.5, 1.0, 0.75][modele]
	match modele:
		Modele.CRECELLE:
			Sons.jouer_ici("charge_elec", global_position, 5.0)
		Modele.COGNEUR:
			Sons.jouer_ici("bourdon", global_position, 6.0, 1.6)
		Modele.GUETTEUR:
			Sons.jouer_ici("pince", global_position, 2.0, 1.3)


func _agir(j: Joueur, torse: Vector3, vers: Vector3, dist: float) -> void:
	if modele == Modele.CRECELLE:
		_decharger(j, torse, dist)
		return
	etat = Etat.AGIT
	_touche = false
	_t = 1.15 if modele == Modele.GUETTEUR else 0.95
	_dir = (vers + (Vector3.ZERO if escorte else j.velocity * (0.22 if modele == Modele.GUETTEUR else 0.12))).normalized()
	if modele == Modele.COGNEUR:
		_dir.y *= 0.35
		_dir = _dir.normalized()
		Sons.jouer_ici("dash", global_position, 3.0, 0.7)


func _decharger(j: Joueur, torse: Vector3, dist: float) -> void:
	var o := global_position + Vector3(0, 0.3, 0)
	Sons.jouer_ici("decharge", global_position, 7.0)
	etat = Etat.VOL
	_t = randf_range(3.2, 4.8)
	if dist < 10.5 and j.invulnerable <= 0.0 and _voit(j):
		var but := j.camera.global_position - j.camera.global_basis.z * 0.9 - Vector3(0, 0.35, 0)
		ArcElectrique.creer(get_parent(), o, but, 6, 0.26, 0.32)
		j.paralyser(1.15)
		_dire("elec", "Paralysé ! La Crécelle grésille avant de tirer : éloigne-toi ou cache-toi.")
	else:
		ArcElectrique.creer(get_parent(), o, o + Vector3(randf_range(-2, 2), -3, randf_range(-2, 2)), 3, 0.35, 0.22)


## Pendant l'attaque : a-t-il atteint Soren ?
func _porter(j: Joueur, dist: float) -> void:
	if modele == Modele.GUETTEUR and dist < 1.2 and j.invulnerable <= 0.0 and j.prise == null and j.actif:
		etat = Etat.AGRIPPE
		_t = 5.0
		j.prise = self
		collision_layer = 0
		_corps.top_level = true
		_corps.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		Sons.jouer("pince", -2.0)
		j.secouer(0.2)
		_dire("pince", "Agrippé ! " + ("Bouton Dash" if DisplayServer.is_touchscreen_available() else "Esquive") + " pour le décrocher.")
	elif modele == Modele.COGNEUR and not _touche and dist < 1.45 and j.invulnerable <= 0.0 and j.actif:
		_touche = true
		_coup = 1.0
		j.pousser(_dir * (9.0 if escorte else 18.0) + Vector3(0, 4.0 if escorte else 6.5, 0), 5.0)
		Sons.jouer("bidon", -2.0)
		_dire("choc", "Repoussé ! Le Cogneur recule avant de charger : décale-toi, il ira dans le mur.")
		etat = Etat.VOL
		_t = randf_range(3.0, 4.4)
	elif _t <= 0.0:
		etat = Etat.VOL
		_t = randf_range(2.0, 3.4)


func _cogner() -> void:
	if modele == Modele.GUETTEUR:
		etat = Etat.VOL
		_t = randf_range(1.6, 2.6)
		return
	etat = Etat.SONNE
	_t = 1.8
	_coup = 1.0
	velocity = Vector3.ZERO
	Etincelles.creer(get_parent(), global_position + _dir * 0.5, Color("f4e26a"), 18, 7.0)
	Sons.jouer_ici("bidon", global_position, 6.0, 0.9)


# --- agrippé à l'armure -------------------------------------------------------------
func _tenir(j: Joueur, dt: float) -> void:
	_t -= dt
	global_position = j.global_position + Vector3(0, 1.2, 0)
	j.energie = maxf(1.0, j.energie - 1.2 * dt)
	if _t <= 0.0 or not j.actif:
		_lacher(false)


## Décroché d'une esquive, il part en vrille devant le canon.
func decrocher() -> void:
	_lacher(true)


func _lacher(esquive: bool) -> void:
	var j := _joueur()
	if j and j.prise == self:
		j.prise = null
	_corps.top_level = false
	_corps.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_INHERIT
	_corps.transform = Transform3D.IDENTITY
	collision_layer = 4
	var f := -j.camera.global_basis.z
	global_position = j.camera.global_position + f * 1.2
	reset_physics_interpolation()
	if esquive:
		etat = Etat.SONNE
		_t = 1.4
		velocity = f * 9.0
		Etincelles.creer(get_parent(), global_position, Color("f4e26a"), 12, 6.0)
		Sons.jouer("pince", -4.0, 1.5)
	else:
		etat = Etat.VOL
		_t = randf_range(3.5, 5.5)


# --- dessin ----------------------------------------------------------------------------
func _process(dt: float) -> void:
	for d in _dessins:
		d.material_overlay = _voile if _flash > 0.0 else (_voile_gel if _frein > 0.0 else null)
	var lent := 0.14 if _frein > 0.0 else 1.0
	if etat == Etat.AGRIPPE:
		_regime = 70.0
		_ouvre = 0.45
		var j := _joueur()
		if j:
			var c := j.camera.get_global_transform_interpolated()
			var b := c.basis.orthonormalized()
			var p := c.origin - b.z * 1.0 - b.x * (0.62 + sin(_temps * 21.0) * 0.015) + b.y * (0.30 + sin(_temps * 17.0) * 0.015)
			_temps += dt
			_corps.global_transform = Transform3D(b.rotated(b.y, 0.4).scaled(Vector3.ONE * 0.55), p)
	_coup = maxf(0.0, _coup - dt * 2.5)
	var tour := fposmod(_temps_helice(dt * lent), TAU)
	for n in _anime.os:
		var i: int = _anime.os[n]
		var base := _anime.sq.get_bone_rest(i).basis.get_rotation_quaternion()
		if n.begins_with("hel"):
			_anime.sq.set_bone_pose_rotation(i, Quaternion(Vector3.UP, tour * (-1.0 if n == "helD" else 1.0)) * base)
		elif n.begins_with("griffe"):
			var a := PI / 4.0 + int(n.substr(6)) * PI / 2.0
			_anime.sq.set_bone_pose_rotation(i, Quaternion(Vector3(-sin(a), 0, -cos(a)), -_ouvre * 0.95) * base)
		elif n == "belier":
			_anime.sq.set_bone_pose_position(i, (_repos[n] as Vector3) + Vector3(0, 0, -0.09 if etat == Etat.PREPARE else _coup * 0.2))
	if _noyau:
		_noyau.scale = Vector3.ONE * ((1.2 + (1.0 - _t) * 1.8 + randf() * 0.4) if etat == Etat.PREPARE else 1.0)


var _angle := 0.0


func _temps_helice(dt: float) -> float:
	_angle += _regime * dt
	return _angle
