class_name Raie
extends Node3D
## La raie de verre : elle règne sur la mer de verre. Trop rapide pour être blessée, les tirs glissent sur elle.
## Le Frein, tiré quand elle plonge, la cloue presque sur place : c'est le seul moment où elle encaisse.
## On évite son plongeon en glissant dessous, ou derrière une aiguille. Elle ne chasse qu'au ras du sable.

signal vaincue(p: Vector3)

enum Etat { RONDE, ALIGNE, MENACE, PIQUE, PLUIE, PRISE, TOMBE, MORTE }

@export_group("Résistance")
@export var vie_max := 46.0
@export var duree_prise := 4.5
@export_group("Vol")
@export var vitesse_ronde := 25.0
@export var vitesse_pique := 46.0
@export var hauteur_ronde := 15.0
@export_group("Attaque")
@export var degats_pique := 18.0
@export var degats_pluie := 8.0
@export_group("Territoire")
@export var code_salle := "d2"
@export var demi_zone := Vector2(34, 36)
## Au-dessus de cette hauteur, Soren est tranquille : elle chasse au ras du sable.
@export var plafond := 4.6
@export var echelle := 2.1

const MODELE := preload("res://modeles/raie.glb")
const GEL := Color("8fe9ff")
const VERRE := Color("9fe8d8")

var rayon_cible := 4.5             # pour le ciblage au doigt
var etat := Etat.RONDE
var vie := 46.0
var marge_frein := 4.0
var chasse := false

var _t := 5.0
var _temps := 0.0
var _v := Vector3(0, 0, 25)
var _roulis := 0.0
var _tangage := 0.0
var _axe := Vector3.FORWARD
var _but := Vector3.ZERO
var _depart := Vector3.ZERO
var _s := 0.0
var _long := 1.0
var _coupe := false
var _enchaine := 0
var _pluie := 0.0
var _battement := 0.0
var _flash := 0.0
var _dit_vite := false
var _dit_prise := false
var _t_dit := 0.0
var _centre := Vector3.ZERO
var _modele: Node3D
var _anime: AnimeOs
var _dessins: Array
var _zones: Array[Area3D] = []
var _voile_gel := AnimeOs.voile(Color(0.56, 0.91, 1.0, 0.34))
var _voile_mal := AnimeOs.voile(Color(1.0, 0.36, 0.16, 0.26))


class Zone extends Area3D:
	var corps: Raie

	func toucher_tir(genre: String, p: Vector3, dir: Vector3) -> Vector3:
		return corps.recevoir(genre, p, dir)


func _ready() -> void:
	add_to_group("scannables")
	vie = vie_max
	_centre = global_position
	add_to_group("boss")
	add_to_group("cibles")
	add_to_group("freinable")
	_modele = MODELE.instantiate()
	_modele.scale = Vector3.ONE * echelle
	add_child(_modele)
	_anime = AnimeOs.new(_modele)
	_dessins = _anime.dessins()
	_anime.teinter("raie", Color.WHITE, 0.5)
	for z in [["corps", Vector3(1.0, 0.55, 2.4), Vector3(0, 0.05, -0.1)], ["tete", Vector3(0.95, 0.5, 0.9), Vector3(0, 0, 0.25)],
			["aile1G", Vector3(0.85, 0.24, 1.7), Vector3(0.36, 0.1, 0)], ["aile1D", Vector3(0.85, 0.24, 1.7), Vector3(-0.36, 0.1, 0)],
			["aile2G", Vector3(0.85, 0.2, 1.3), Vector3(0.38, 0, -0.1)], ["aile2D", Vector3(0.85, 0.2, 1.3), Vector3(-0.38, 0, -0.1)],
			["aile3G", Vector3(0.95, 0.18, 0.9), Vector3(0.42, 0, -0.2)], ["aile3D", Vector3(0.95, 0.18, 0.9), Vector3(-0.42, 0, -0.2)]]:
		_zone(z[0], z[1], z[2])
	global_position = _centre + Vector3(26, hauteur_ronde + 8.0, 0)
	reset_physics_interpolation()


func _zone(os: String, taille: Vector3, d: Vector3) -> void:
	var a := BoneAttachment3D.new()
	_anime.sq.add_child(a)
	a.bone_name = os
	var z := Zone.new()
	z.corps = self
	z.collision_layer = 4
	z.collision_mask = 0
	z.monitoring = false
	a.add_child(z)
	var r := _anime.sq.get_bone_global_rest(_anime.os[os])
	var f := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = taille
	f.shape = b
	# la boîte suit les axes du modèle, pas ceux de l'os
	f.transform = r.affine_inverse() * Transform3D(Basis.IDENTITY, r.origin + d)
	z.add_child(f)
	_zones.append(z)


# --- ce que voient les autres scripts ------------------------------------------
func en_combat() -> bool:
	return chasse and etat < Etat.TOMBE


func ralentie() -> bool:
	return etat == Etat.PRISE


func centre() -> Vector3:
	return global_position + global_basis.z * 0.6


## Le Frein éclate au plus près de son corps, ailes et queue comprises.
func centre_proche(p: Vector3) -> Vector3:
	var d := p - global_position
	var x := global_basis.x
	var z := global_basis.z
	return global_position + x * clampf(d.dot(x), -4.4, 4.4) + z * clampf(d.dot(z), -4.0, 2.6)


func freiner(_duree: float) -> void:
	if etat >= Etat.PRISE:
		return
	etat = Etat.PRISE
	_t = duree_prise
	_enchaine = 0
	Sons.jouer_ici("raie_mal", global_position, 4.0, 0.8)
	Etincelles.creer(get_parent(), global_position, GEL, 30, 5.0, 0.14)
	if not _dit_prise:
		_dit_prise = true
		_joueur().message.emit("Elle est prise dans le Frein. Tire !", 3.0)


## Tant qu'elle file, tout ricoche.
func recevoir(genre: String, p: Vector3, dir: Vector3) -> Vector3:
	if etat >= Etat.TOMBE:
		return Vector3.ZERO
	if etat != Etat.PRISE:
		Etincelles.creer(get_parent(), p, VERRE, 6, 8.0, 0.07)
		Sons.jouer("ricoche", -10.0, randf_range(1.05, 1.3))
		if _t_dit <= 0.0:
			_t_dit = 9.0
			var j := _joueur()
			if not j.a_frein:
				j.message.emit("Trop rapide, les tirs glissent sur elle. Il faudrait pouvoir la ralentir.", 3.5)
			elif not _dit_vite:
				_dit_vite = true
				j.message.emit("Elle va trop vite. Tire le Frein quand elle plonge.", 3.0)
		return (Vector3.UP * 0.7 - dir).normalized()
	vie -= {"charge": 5.0, "percuteur": 3.0, "percuteur_fort": 8.0, "eclats": 0.4, "eclats_forts": 0.6}.get(genre, 1.0)
	_flash = 0.07
	Etincelles.creer(get_parent(), p, Color("ff7a2e"), 16 if genre == "charge" else 8, 7.0, 0.11)
	Sons.jouer("degat", -11.0, randf_range(0.8, 0.95))
	Sons.jouer("impact", -10.0, 0.8)
	if vie <= 0.0:
		_tomber()
	return Vector3.ZERO


## Soren est tombé : elle reprend de la hauteur et lui laisse le temps de se relever.
func souffler() -> void:
	if etat < Etat.TOMBE:
		etat = Etat.RONDE
		_t = 4.5
		_enchaine = 0


func _joueur() -> Joueur:
	return get_tree().get_first_node_in_group("joueur")


# --- vol --------------------------------------------------------------------------
func _physics_process(dt: float) -> void:
	_t_dit -= dt
	_flash -= dt
	_temps += dt
	var j := _joueur()
	if j == null or etat == Etat.MORTE:
		return
	_guetter(j)
	_t -= dt
	match etat:
		Etat.RONDE:
			_ronde(j, dt)
		Etat.ALIGNE:
			_voler(_depart, 34.0, 3.6, dt)
			if global_position.distance_to(_depart) < 5.0 or _t <= 0.0:
				etat = Etat.MENACE
				_t = 0.75
				Sons.jouer_ici("raie_pique" if randf() < 0.5 else "raie%d" % randi_range(1, 2), global_position, 8.0)
		Etat.MENACE:
			_menacer(j, dt)
		Etat.PIQUE:
			_piquer(j, dt)
		Etat.PLUIE:
			_pleuvoir(j, dt)
		Etat.PRISE:
			_prise(dt)
		Etat.TOMBE:
			_chute(dt)
			return
	_orienter(dt)


func _guetter(j: Joueur) -> void:
	var r := get_parent() as Region
	var dedans: bool = r == null or (r.salle != null and r.salle.code == code_salle)
	var avant := chasse
	chasse = dedans and j.actif and etat < Etat.TOMBE
	if chasse and not avant:
		_t = maxf(_t, 2.2) if etat == Etat.RONDE else _t
		if r:
			r.hud.objectif("La raie de verre\n" + ("Freine-la quand elle plonge" if j.a_frein else "Glisse sous ses ailes"))


func _atteignable(j: Joueur) -> bool:
	return chasse and j.global_position.y < plafond


func _ronde(j: Joueur, dt: float) -> void:
	var c := _centre
	var r := 27.0
	var h := hauteur_ronde + 8.0
	if chasse:
		c = c.lerp(j.global_position, 0.6)
		r = 21.0
		h = hauteur_ronde
	var d := global_position - c
	var a := atan2(d.z, d.x) + 0.55
	var but := Vector3(c.x + cos(a) * r, _centre.y + h, c.z + sin(a) * r)
	but.y = maxf(but.y, _sol(global_position + _v.normalized() * 9.0) + 4.0)
	_voler(but, vitesse_ronde, 2.6, dt)
	if _t > 0.0 or not _atteignable(j):
		return
	if (vie < vie_max * 0.5 and _enchaine == 0 and randf() < 0.35) or not _choisir_axe(j):
		etat = Etat.PLUIE
		_t = 3.0
		_pluie = 0.0
		_s = 0.0
		_but = j.global_position
		return
	etat = Etat.ALIGNE
	_t = 2.4


## Cherche un couloir libre vers Soren. Derrière une aiguille ou sous un toit, il n'y en a pas.
func _choisir_axe(j: Joueur) -> bool:
	var t := j.global_position + Vector3(0, 1.5, 0)
	var vers := global_position - t
	vers.y = 0.0
	vers = vers.normalized()
	var mieux := -9.0
	for k in 12:
		var d := Vector3(cos(k * TAU / 12.0), 0, sin(k * TAU / 12.0))
		var loin := t + d * 27.0 + Vector3(0, 11.5, 0)
		var note := d.dot(vers) + randf() * 0.5
		var q := loin - _centre
		if absf(q.x) > demi_zone.x + 6.0 or absf(q.z) > demi_zone.y + 6.0:
			note -= 1.5
		if note > mieux and _libre(loin, t + d * 9.0 + Vector3(0, 1.6, 0)) and _libre(t + d * 9.0 + Vector3(0, 1.6, 0), t):
			mieux = note
			_axe = -d
			_depart = loin
	return mieux > -9.0


func _menacer(j: Joueur, dt: float) -> void:
	# elle se cabre, ventre offert, juste avant de plonger
	_v = _v.lerp(Vector3(0, 2.5, 0) - _axe * 3.0, 1.0 - exp(-6.0 * dt))
	global_position += _v * dt
	if _t > 0.0:
		return
	if not _atteignable(j):
		etat = Etat.RONDE
		_t = 2.0
		return
	etat = Etat.PIQUE
	_depart = global_position
	_but = j.global_position
	_s = 0.0
	_coupe = false
	Sons.jouer_ici("dash", global_position, 8.0, 0.5)


func _piquer(j: Joueur, dt: float) -> void:
	var plat := Vector3(_but.x - _depart.x, 0, _but.z - _depart.z)
	_long = maxf(6.0, plat.length())
	# elle corrige sa course pendant la première moitié, puis ne peut plus dévier
	if _s < _long * 0.5:
		var avance := j.velocity * ((_long - _s) / vitesse_pique) * 0.7
		_but = _but.lerp(j.global_position + Vector3(avance.x, 0, avance.z), 1.0 - exp(-14.0 * dt))
		plat = Vector3(_but.x - _depart.x, 0, _but.z - _depart.z)
		_long = maxf(6.0, plat.length())
	_axe = plat.normalized()
	_s += vitesse_pique * dt
	var bas := _but.y + 1.75
	var p := _depart + _axe * _s
	p.y = bas + (_depart.y - bas) * pow(clampf(1.0 - _s / _long, 0.0, 1.0), 1.7)
	p.y = maxf(p.y, _sol(p) + 1.3 if p.distance_to(_but) > 5.0 else p.y)
	_v = (p - global_position) / maxf(dt, 0.0001)
	global_position = p
	_couper(j)
	var devant := not _libre(p, p + _axe * 5.0)
	if _s > _long + 10.0 or (_s > _long * 0.6 and devant):
		_v = _axe * vitesse_pique * 0.8 + Vector3(0, 16, 0)
		etat = Etat.RONDE
		var fort := vie < vie_max * 0.5
		_enchaine = _enchaine + 1 if fort and _enchaine == 0 else 0
		_t = 0.9 if _enchaine > 0 else randf_range(2.6, 4.0) if fort else randf_range(3.6, 5.4)


func _couper(j: Joueur) -> void:
	if _coupe:
		return
	var d := j.global_position - global_position
	var haut := d.y + (0.95 if j.bas else 1.75)
	var x := Vector3(_axe.z, 0, -_axe.x)
	if absf(d.dot(x)) < 2.55 * echelle and absf(d.dot(_axe)) < 2.0 and haut > (-0.1 if j.bas else -0.65) and d.y < 0.6:
		_coupe = true
		j.blesser(degats_pique, global_position - _axe * 4.0)
		j.secouer(0.5)
	elif absf(d.dot(_axe)) < 1.0 and d.length() < 6.0:
		_coupe = true
		j.secouer(0.25)
		Sons.jouer("dash", -4.0, 0.7)


## Pas de couloir pour plonger : elle passe au-dessus et sème des éclats.
func _pleuvoir(j: Joueur, dt: float) -> void:
	if _s == 0.0:
		_but = j.global_position + (j.global_position - global_position).normalized() * 16.0
		_but.y = j.global_position.y + 11.0
	_s += dt
	_voler(_but, 30.0, 3.4, dt)
	var d := j.global_position - global_position
	_pluie -= dt
	if Vector2(d.x, d.z).length() < 9.0 and _pluie <= 0.0:
		_pluie = 0.075
		var p := PicVerre.new()
		get_parent().add_child(p)
		p.lancer(global_position + global_basis.x * randf_range(-3.0, 3.0), (Vector3.DOWN + _v.normalized() * 0.35).normalized(), 25.0, degats_pluie)
		if randf() < 0.4:
			Sons.jouer_ici("lame", global_position, 0.0, 1.3)
	if global_position.distance_to(_but) < 5.0 or _t <= 0.0:
		etat = Etat.RONDE
		_t = randf_range(2.6, 4.2)


func _prise(dt: float) -> void:
	var plat := Vector3(_v.x, 0, _v.z).normalized()
	_v = _v.lerp(plat * 2.6, 1.0 - exp(-7.0 * dt))
	var p := global_position + _v * dt
	var sol := _sol(p) + 2.7
	p.y = move_toward(p.y, sol, 9.0 * dt) if p.y > sol else lerpf(p.y, sol, 1.0 - exp(-4.0 * dt))
	global_position = p
	if _t <= 0.0:
		etat = Etat.RONDE
		_t = randf_range(2.4, 3.4)
		_v = plat * 12.0 + Vector3(0, 14, 0)
		Sons.jouer_ici("raie%d" % randi_range(1, 2), global_position, 6.0)


func _voler(but: Vector3, vit: float, virage: float, dt: float) -> void:
	var c := _v.normalized() if _v.length() > 0.5 else Vector3.FORWARD
	var d := (but - global_position).normalized()
	var angle := c.angle_to(d)
	var axe := c.cross(d)
	if axe.length() > 0.001 and angle > 0.0005:
		c = c.rotated(axe.normalized(), minf(angle, virage * dt))
	var allure := move_toward(_v.length(), vit, 45.0 * dt)
	var signe := axe.y
	_v = c * allure
	global_position += _v * dt
	_roulis = lerpf(_roulis, -signf(signe) * clampf(angle * 1.4, 0.0, 1.05), 1.0 - exp(-5.0 * dt))


func _orienter(dt: float) -> void:
	var f := _axe if etat == Etat.MENACE else _v.normalized()
	if etat in [Etat.PIQUE, Etat.PRISE, Etat.MENACE]:
		_roulis = lerpf(_roulis, 0.0, 1.0 - exp(-8.0 * dt))
	_tangage = lerpf(_tangage, 0.95 if etat == Etat.MENACE else 0.0, 1.0 - exp(-7.0 * dt))
	if f.length() < 0.1 or absf(f.y) > 0.985:
		return
	var b := Basis.looking_at(-f, Vector3.UP) * Basis(Vector3.BACK, _roulis) * Basis(Vector3.RIGHT, -_tangage)
	global_basis = global_basis.orthonormalized().slerp(b.orthonormalized(), 1.0 - exp(-14.0 * dt))


func _sol(p: Vector3) -> float:
	var r := _rayon(Vector3(p.x, 60, p.z), Vector3(p.x, -30, p.z))
	return r.position.y if not r.is_empty() else -20.0


func _libre(a: Vector3, b: Vector3) -> bool:
	return _rayon(a, b).is_empty()


func _rayon(a: Vector3, b: Vector3) -> Dictionary:
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1))


# --- fin ------------------------------------------------------------------------------
func _tomber() -> void:
	vie = 0.0
	etat = Etat.TOMBE
	chasse = false
	_t = 4.0
	_v = Vector3(_v.x, 0, _v.z).normalized() * 7.0 + Vector3(0, 6, 0)
	for g in ["cibles", "freinable", "boss"]:
		remove_from_group(g)
	for z in _zones:
		z.collision_layer = 0
	Sons.jouer_ici("raie_meurt", global_position, 10.0)
	Etincelles.creer(get_parent(), global_position, VERRE, 40, 10.0, 0.18)


func _chute(dt: float) -> void:
	_v.y -= 16.0 * dt
	global_position += _v * dt
	global_basis = Basis(global_basis.z.normalized(), 3.4 * dt) * global_basis
	var s := _sol(global_position)
	if global_position.y > s + 0.5 and _t > 0.0:
		return
	etat = Etat.MORTE
	global_position.y = s + 0.35
	var f := Vector3(_v.x, 0, _v.z).normalized()
	global_basis = Basis.looking_at(-f, Vector3.UP) * Basis(Vector3.BACK, 0.18)
	reset_physics_interpolation()
	for k in 5:
		Etincelles.creer(get_parent(), global_position + global_basis.x * (k - 2) * 2.4, VERRE, 14, 9.0, 0.2)
	Etincelles.creer(get_parent(), global_position, Color("c9b69a"), 34, 8.0, 0.3)
	Sons.jouer("explose", -4.0, 1.25)
	_joueur().secouer(0.6)
	vaincue.emit(global_position)
	var tw := create_tween()
	tw.tween_interval(6.0)
	tw.tween_property(_modele, "position:y", -2.6, 2.5)
	tw.tween_callback(queue_free)


# --- animation ----------------------------------------------------------------------------
func _process(dt: float) -> void:
	for d in _dessins:
		d.material_overlay = _voile_mal if _flash > 0.0 else (_voile_gel if etat == Etat.PRISE else null)
	var lent := 0.16 if etat == Etat.PRISE else 1.0
	_battement += dt * lent * (3.1 if etat == Etat.RONDE else 5.2)
	var a := {}
	var s := sin(_battement)
	var s2 := sin(_battement - 0.7)
	var s3 := sin(_battement - 1.4)
	var u := Vector3(s * 0.34 + 0.05, s2 * 0.30, s3 * 0.30)
	var balaye := 0.0
	match etat:
		Etat.MENACE:
			u = Vector3(0.55, 0.42, 0.30)
		Etat.PIQUE:
			u = Vector3(-0.14, -0.16, -0.05)
			balaye = 0.22
		Etat.PRISE:
			u = Vector3(0.22 + s * 0.12, 0.16 + s2 * 0.12, 0.2 + s3 * 0.1)
		Etat.TOMBE:
			u = Vector3(0.7, 0.6, 0.5)
		Etat.MORTE:
			u = Vector3(-0.16, -0.20, -0.12)
	for i in 3:
		a["aile%dG" % (i + 1)] = Vector3(0, balaye if i == 0 else 0.0, u[i])
		a["aile%dD" % (i + 1)] = Vector3(0, -balaye if i == 0 else 0.0, -u[i])
	for i in 3:
		a["queue%d" % (i + 1)] = Vector3(sin(_battement * 0.8 - i * 0.7) * 0.12, sin(_battement * 0.6 - i * 0.8) * 0.16 + _roulis * 0.14, 0)
	a.aileronG = Vector3(0, 0, s2 * 0.2)
	a.aileronD = Vector3(0, 0, -s2 * 0.2)
	var ouvre := 0.35 if etat in [Etat.MENACE, Etat.PIQUE] else 0.08
	a.corneG = Vector3(0, ouvre + s * 0.05, 0)
	a.corneD = Vector3(0, -ouvre - s * 0.05, 0)
	_anime.poser(a, 1.0 - exp(-(10.0 if etat != Etat.PRISE else 5.0) * dt))


func fiche() -> Array:
	return ["raie", "Raie de verre", "Douze mètres d'envergure. Elle chasse au ras du sable et passe trop vite pour être touchée."]
