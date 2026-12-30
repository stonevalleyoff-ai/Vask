class_name Boutefeu
extends CharacterBody3D
## Le Boutefeu, chef des dynamiteurs : tête nue, noir de suie, une hotte de dynamite au dos, un marteau-piston à la place du bras droit.
## Son grand bouclier de tôle renvoie les tirs. Il lance des paquets de dynamite : les pinces du canon les attrapent, et renvoyés dans ses
## jambes, ils font sauter sa garde. On peut aussi passer derrière lui : sa hotte n'est pas protégée.
##   phase 1 : dynamite, ruée au marteau ; phase 2 : il siffle, et la carrière saute par cercles ; phase 3 : le bouclier est en morceaux, il s'énerve.

signal vaincu(p: Vector3)

enum Etat { ATTEND, MARCHE, LANCER, ELAN, RUEE, FRAPPE, PLANTE, SIFFLE, SONNE, PERTE, FUITE, MORT }

@export_group("Résistance")
@export var vie_max := 260.0
@export var part_corps := 0.65
## La tête dépasse du bouclier : on peut la toucher, mais ça ne suffit pas.
@export var part_tete := 0.25
@export var part_hotte := 1.4
## Sonné, tout porte davantage.
@export var bonus_sonne := 1.5
## Dégâts d'un paquet renvoyé.
@export var degats_renvoi := 16.0
@export var duree_sonne := 3.8
@export_group("Attaque")
@export var vitesse := 3.0
@export var vitesse_rotation := 1.55
@export var vitesse_ruee := 12.5
@export var degats_ruee := 18.0
@export var degats_onde := 12.0
@export var echelle := 1.32

const MODELE := preload("res://modeles/boutefeu.glb")
const TOLE := preload("res://scenes/region/pirates/bouclier_grand.res")
const PAQUET := preload("res://scenes/region/pirates/dynamite.res")
const ORANGE := Color("ff7a3a")

var rayon_cible := 1.3
var visee_fine := true
var etat := Etat.ATTEND
var vie := 260.0
var aide_max := 0.02
var phase := 1
## Le milieu de son cratère, et jusqu'où il s'en éloigne.
var milieu := Vector3.ZERO
var enclos := 12.4

var _t := 0.0
var _pas := 0.0
var _suite := 0
var _derniere := -1
var _fait := false
var _touche := false
var _dir := Vector3.FORWARD
var _flash := 0.0
var _frein := 0.0
var _chute := 0.0
var _depuis_feu := 0.0
var _depart := Transform3D.IDENTITY
var _modele: Node3D
var _anime: AnimeOs
var _dessins: Array
var _voile := AnimeOs.voile(Color(1.0, 0.45, 0.2, 0.45))
var _voile_gel := AnimeOs.voile(Color(0.56, 0.91, 1.0, 0.3))
var _tole: MeshInstance3D
var _zone_tole: Zone
var _garde := 0.0                 # 0 : le bouclier devant, 1 : écarté
var _paquet: MeshInstance3D       # celui qu'il a en main, avant de le lancer
var _ligne: MeshInstance3D
var _allure := 0.0
var _dit := {}
var _rire := 4.0
var _feu_dos := 0.0


class Zone extends Area3D:
	var corps: Boutefeu
	var genre_zone := ""

	func toucher_tir(genre: String, p: Vector3, dir: Vector3) -> Vector3:
		return corps.recevoir(genre, p, dir, genre_zone)


func _ready() -> void:
	vie = vie_max
	_depart = global_transform
	milieu = global_position
	collision_layer = 2
	collision_mask = 1
	for g in ["boss", "cibles", "freinable"]:
		add_to_group(g)
	var f := CollisionShape3D.new()
	f.shape = CapsuleShape3D.new()
	f.shape.radius = 0.75
	f.shape.height = 2.7
	f.position.y = 1.36
	add_child(f)
	_modele = MODELE.instantiate()
	_modele.scale = Vector3.ONE * echelle
	add_child(_modele)
	for a in _modele.find_children("*", "AnimationPlayer", true, false):
		a.free()
	_anime = AnimeOs.new(_modele)
	_dessins = _anime.dessins()
	_anime.teinter("boutefeu", Color(1.25, 1.2, 1.15), 1.2, Color(1.0, 0.80, 0.58), 0.55)
	for z in [["hotte", "buste", Vector3(0.62, 0.74, 0.40), Vector3(0, 1.46, -0.42)], ["tete", "tete", Vector3(0.40, 0.46, 0.40), Vector3(0, 1.97, 0.18)],
			["corps", "buste", Vector3(0.84, 0.72, 0.46), Vector3(0, 1.38, 0.06)], ["corps", "bassin", Vector3(0.62, 0.36, 0.44), Vector3(0, 0.95, 0)],
			["corps", "brasG", Vector3(0.36, 0.44, 0.36), Vector3(0.50, 1.44, 0)], ["corps", "avantG", Vector3(0.32, 0.46, 0.40), Vector3(0.62, 1.12, 0.08)],
			["fer", "avantD", Vector3(0.42, 0.72, 0.56), Vector3(-0.74, 1.0, 0.15)],
			["corps", "cuisseG", Vector3(0.34, 0.5, 0.36), Vector3(0.2, 0.72, 0)], ["corps", "cuisseD", Vector3(0.34, 0.5, 0.36), Vector3(-0.2, 0.72, 0)],
			["corps", "tibiaG", Vector3(0.3, 0.5, 0.36), Vector3(0.28, 0.3, 0)], ["corps", "tibiaD", Vector3(0.3, 0.5, 0.36), Vector3(-0.28, 0.3, 0)]]:
		_attacher(_zone(z[0], z[2]), z[1], z[3])
	_tole = MeshInstance3D.new()
	_tole.mesh = TOLE
	_tole.material_override = Bloc.peint()
	add_child(_tole)
	_zone_tole = _zone("tole", Vector3(1.74, 2.2, 0.26))
	_zone_tole.position.z = -0.06
	_tole.add_child(_zone_tole)
	_paquet = MeshInstance3D.new()
	_paquet.mesh = PAQUET
	_paquet.material_override = Bloc.peint()
	_paquet.scale = Vector3.ONE * 1.2
	_paquet.top_level = true
	_paquet.visible = false
	add_child(_paquet)
	_ligne = MeshInstance3D.new()
	_ligne.mesh = BoxMesh.new()
	_ligne.mesh.size = Vector3(1.5, 0.02, 1.0)
	_ligne.material_override = AnimeOs.voile(Color(1.0, 0.25, 0.12, 0.40))
	_ligne.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_ligne.top_level = true
	_ligne.visible = false
	add_child(_ligne)
	_placer_tole(1.0)


func _attacher(n: Node3D, os: String, p: Vector3) -> void:
	var a := BoneAttachment3D.new()
	_anime.sq.add_child(a)
	a.bone_name = os
	a.add_child(n)
	n.transform = _anime.sq.get_bone_global_rest(_anime.os[os]).affine_inverse() * Transform3D(Basis.IDENTITY, p)


func _zone(genre: String, taille: Vector3) -> Zone:
	var z := Zone.new()
	z.corps = self
	z.genre_zone = genre
	z.collision_layer = 4
	z.collision_mask = 0
	z.monitoring = false
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = taille
	z.add_child(f)
	return z


# --- ce que voient les autres scripts ----------------------------------------------------
func en_combat() -> bool:
	return etat != Etat.ATTEND and etat != Etat.MORT


func ralentie() -> bool:
	return _frein > 0.0


func _os(n: String, p := Vector3.ZERO) -> Vector3:
	return _anime.sq.global_transform * _anime.sq.get_bone_global_pose(_anime.os[n]) * p


## L'aide à la visée va à la hotte quand on est derrière lui, à la poitrine quand le bouclier est écarté, sinon à la tête, qui dépasse.
func centre() -> Vector3:
	var j := _joueur()
	if j and (j.global_position - global_position).dot(global_basis.z) < 0.0:
		return global_position + global_basis * Vector3(0, 1.95, -0.6)
	if phase >= 3 or _garde > 0.6:
		return _os("buste", Vector3(0, 0.25, 0))
	return _os("tete", Vector3(0, 0.16, 0))


func fiche() -> Array:
	if etat == Etat.MORT:
		return []
	return ["boutefeu", "Le Boutefeu, chef des dynamiteurs", "Sa tôle renvoie tout. Sa dynamite, elle, se rattrape avec les pinces, et se renvoie. Sa hotte, dans le dos, n'est pas protégée."]


func freiner(t: float) -> void:
	_frein = t
	Etincelles.creer(get_parent(), global_position + Vector3(0, 1.6, 0), Color("8fe9ff"), 18, 4.0)


func recevoir(genre: String, p: Vector3, dir: Vector3, zone: String) -> Vector3:
	if etat in [Etat.MORT, Etat.ATTEND, Etat.PERTE, Etat.FUITE]:
		return Vector3.ZERO
	var n: float = {"charge": 5.0, "percuteur": 3.0, "percuteur_fort": 8.0, "eclats": 0.4, "eclats_forts": 0.6}.get(genre, 1.0)
	if zone == "tole" and genre.begins_with("percuteur"):
		# une partie recommencée avec l'arme : elle fait ce qu'elle doit faire
		souffle(p)
		return Vector3.ZERO
	if zone in ["tole", "fer"]:
		Etincelles.creer(get_parent(), p, Color("fdf8dc"), 6, 8.0, 0.07)
		Sons.jouer("ricoche", -11.0, randf_range(0.6, 0.8))
		if zone == "tole":
			_dire("tole", "Sa tôle renvoie les tirs. Attrape sa dynamite avec les pinces, et rends-la-lui.", 4.0, 14.0)
		return (Vector3.UP * 0.5 - dir).normalized()
	var ouvert := _garde > 0.5 or phase >= 3
	var part: float = {"tete": 1.0 if ouvert else part_tete, "hotte": part_hotte}.get(zone, part_corps)
	_prendre(n * part * (bonus_sonne if etat == Etat.SONNE else 1.0), p)
	if zone == "hotte":
		_dire("hotte", "Sa hotte n'est pas protégée !", 2.0, 40.0)
	return Vector3.ZERO


## Ce qui explose ou se lance : sa tôle l'arrête, s'il est face à ce qui arrive.
func toucher(n: float, p: Vector3) -> void:
	if etat in [Etat.MORT, Etat.ATTEND, Etat.PERTE, Etat.FUITE]:
		return
	var d := p - global_position
	if phase < 3 and _garde < 0.5 and Vector3(d.x, 0, d.z).normalized().dot(global_basis.z) > 0.1:
		Sons.jouer_ici("casse_tole1", p, -2.0, 0.7)
		return
	_prendre(n, p)


## Un de ses paquets vient de lui sauter dans les jambes.
func souffle(p: Vector3) -> void:
	if etat in [Etat.MORT, Etat.ATTEND, Etat.PERTE, Etat.FUITE]:
		return
	_dire("renvoi", ["« Hé ! C'était pour toi ! »", "« Rends-moi ça ! »", "« Bien visé, le casque ! »"].pick_random(), 2.0, 9.0)
	_prendre(degats_renvoi, p)
	if etat in [Etat.MORT, Etat.PERTE, Etat.FUITE]:
		return
	_ranger()
	velocity += (global_position - p).normalized() * Vector3(1, 0, 1) * 6.0
	_passer(Etat.SONNE, duree_sonne if phase < 3 else duree_sonne * 0.62)


func _prendre(n: float, p: Vector3) -> void:
	vie -= n
	_flash = 0.09
	Etincelles.creer(get_parent(), p, ORANGE, 10 if n < 3.0 else 20, 8.0, 0.11)
	Sons.jouer("degat", -12.0, 0.75)
	var reste := vie / vie_max
	if vie <= 0.0:
		vie = 0.0
		_bruler()
	elif phase == 1 and reste < 0.67:
		phase = 2
		_depuis_feu = 99.0
	elif phase == 2 and reste < 0.34:
		phase = 3
		_ranger()
		_passer(Etat.PERTE, 2.1)


func _joueur() -> Joueur:
	return get_tree().get_first_node_in_group("joueur")


## Une phrase, mais pas deux fois de suite.
func _dire(cle: String, texte: String, duree: float, repos: float) -> void:
	var m := Time.get_ticks_msec() / 1000.0
	if m < float(_dit.get(cle, -99.0)):
		return
	_dit[cle] = m + repos
	_joueur().message.emit(texte, duree)


# --- combat --------------------------------------------------------------------------------
func attaquer() -> void:
	_passer(Etat.MARCHE, 1.2)


## Soren est tombé : on reprend du début.
func recommencer() -> void:
	vie = vie_max
	phase = 1
	_suite = 0
	_ranger()
	_tole.visible = true
	_zone_tole.collision_layer = 4
	global_transform = _depart
	reset_physics_interpolation()
	get_tree().call_group("mines_feu", "queue_free")
	for g in get_tree().get_nodes_in_group("grenades"):
		g.queue_free()
	_passer(Etat.MARCHE, 2.0)


func _passer(e: Etat, t: float) -> void:
	etat = e
	_t = t
	_fait = false
	_touche = false


func _ranger() -> void:
	_paquet.visible = false
	_ligne.visible = false


func _physics_process(dt_reel: float) -> void:
	_frein -= dt_reel
	_flash -= dt_reel
	var lent := 0.28 if _frein > 0.0 else 1.0
	var dt := dt_reel * lent
	_t -= dt
	_depuis_feu += dt
	var j := _joueur()
	if j == null:
		return
	var vers := j.global_position - global_position
	vers.y = 0.0
	var dist := vers.length()
	var v := Vector3.ZERO
	var angle := wrapf(atan2(vers.x, vers.z) - rotation.y, -PI, PI)
	var tourne := 0.0
	match etat:
		Etat.MARCHE:
			tourne = 1.0
			var a := 1.0 if dist > 12.0 else (-0.7 if dist < 5.0 else 0.0)
			var cote := global_basis.x * sin(Time.get_ticks_msec() * 0.0007) * 0.55
			v = (global_basis.z * a + cote) * vitesse if absf(angle) < 0.9 else Vector3.ZERO
			_rire -= dt
			if _rire < 0.0:
				_rire = randf_range(9.0, 16.0)
				Sons.jouer_ici("rugit", global_position, -6.0, 1.9)
			if _t <= 0.0 and (absf(angle) < 0.6 or dist < 5.0):
				_choisir(dist)
		Etat.LANCER:
			tourne = 0.9
			if _t <= 0.40 and not _fait:
				_fait = true
				_jeter(j)
			if _t <= 0.0:
				_suite -= 1
				if _suite > 0:
					_passer(Etat.LANCER, 0.95 if phase < 3 else 0.75)
				else:
					_passer(Etat.MARCHE, randf_range(1.3, 2.0) if phase < 3 else randf_range(0.7, 1.2))
		Etat.ELAN:
			# il recule d'un pas, le piston se charge ; il corrige jusqu'au dernier moment
			tourne = 1.6 if _t > 0.25 else 0.0
			_dir = global_basis.z
			v = -global_basis.z * 1.0
			_montrer_ligne()
			if _t <= 0.0:
				_ligne.visible = false
				_passer(Etat.RUEE, 1.25)
				Sons.jouer_ici("vapeur", global_position, 4.0, 0.8)
				Sons.jouer_ici("dash", global_position, 4.0, 0.6)
		Etat.RUEE:
			_dir = _dir.slerp(vers.normalized(), clampf(dt * 0.9, 0.0, 1.0)) if dist > 3.0 and vers.normalized().dot(_dir) > 0.4 else _dir
			rotation.y = atan2(_dir.x, _dir.z)
			v = _dir * vitesse_ruee * (1.0 if phase < 3 else 1.14)
			if randf() < dt * 14.0:
				Effets.ici(self).fumee(global_position, -_dir, 2, 0.5, 1.6, 0.8, Color(0.9, 0.8, 0.64))
			if not _touche and dist < 1.9 and absf(j.global_position.y - global_position.y) < 2.0:
				_touche = true
				j.blesser(degats_ruee, global_position)
				j.invulnerable = 0.0
				j.pousser(_dir * 13.0 + Vector3(0, 5.0, 0))
				_passer(Etat.FRAPPE, 0.5)
			elif is_on_wall() and _t < 1.05:
				# la paroi : il s'y plante tout seul
				var p := global_position + _dir * 1.4 + Vector3(0, 1.2, 0)
				Effets.ici(self).impact(p, -_dir, ORANGE, 1.6, Color("c7b18c"), false)
				Sons.jouer_ici("crash", p, 4.0, 0.8)
				j.secouer(0.35)
				_dire("mur", "Son marteau est planté dans la roche !", 2.0, 20.0)
				_passer(Etat.PLANTE, 2.8)
			elif _t <= 0.0 or (dist > 2.0 and vers.dot(_dir) < -1.0) or dist < 3.2 and _t < 0.8:
				_passer(Etat.FRAPPE, 0.42)
		Etat.FRAPPE:
			tourne = 0.7
			if _t <= 0.0:
				_abattre(j)
				_passer(Etat.PLANTE, 1.45 if phase < 3 else 1.1)
		Etat.PLANTE:
			if _t <= 0.0:
				if phase >= 3 and _suite > 0:
					_suite -= 1
					_passer(Etat.ELAN, 0.55)
				else:
					_passer(Etat.MARCHE, 0.9)
		Etat.SIFFLE:
			tourne = 0.8
			if _t <= 1.0 and not _fait:
				_fait = true
				_mettre_a_feu(j)
			if _t <= 0.0:
				_passer(Etat.MARCHE, 0.8)
		Etat.SONNE:
			if _t <= 0.0:
				_passer(Etat.MARCHE, 0.7)
		Etat.PERTE:
			if _t <= 1.4 and not _fait:
				_fait = true
				_perdre_tole(j)
			if _t <= 0.0:
				_suite = 1
				_passer(Etat.ELAN, 0.8)
		Etat.FUITE:
			# sa hotte brûle : il court en rond, puis tout saute
			rotation.y += dt * 3.4
			v = global_basis.z * 6.5
			_feu_dos -= dt
			if _feu_dos <= 0.0:
				_feu_dos = 0.05
				var q := global_position + global_basis * Vector3(randf_range(-0.3, 0.3), 2.3, -0.7)
				Effets.ici(self).fumee(q, Vector3.UP, 2, 0.4, 2.4, 0.9, Color(0.35, 0.32, 0.30))
				Etincelles.creer(get_parent(), q, Color("ffb45a"), 5, 5.0, 0.12)
			if _t <= 0.0:
				_mourir()
		Etat.MORT:
			_chute = minf(1.0, _chute + dt_reel * 1.5)
	rotation.y += clampf(angle, -vitesse_rotation * tourne * dt, vitesse_rotation * tourne * dt)
	# il reste dans son cratère
	var ec := (global_position - milieu) * Vector3(1, 0, 1)
	if ec.length() > enclos and v.dot(ec) > 0.0 and etat in [Etat.MARCHE, Etat.FUITE]:
		v -= ec.normalized() * v.dot(ec.normalized())
		if etat == Etat.FUITE:
			v -= ec.normalized() * 3.0
	velocity.x = move_toward(velocity.x, v.x * lent, (60.0 if etat == Etat.RUEE else 26.0) * dt_reel)
	velocity.z = move_toward(velocity.z, v.z * lent, (60.0 if etat == Etat.RUEE else 26.0) * dt_reel)
	velocity.y -= 22.0 * dt_reel
	move_and_slide()
	_allure = Vector2(velocity.x, velocity.z).dot(Vector2(global_basis.z.x, global_basis.z.z)) / lent


func _choisir(dist: float) -> void:
	if phase >= 2 and _depuis_feu > (17.0 if phase == 2 else 13.0):
		_depuis_feu = 0.0
		_passer(Etat.SIFFLE, 1.7)
		Sons.jouer_ici("alerte", global_position, 2.0, 1.5)
		_dire("feu", ["« Feu ! Feu partout ! »", "« Bouchez-vous les oreilles ! »"].pick_random(), 1.8, 5.0)
		return
	var choix := [Etat.LANCER, Etat.LANCER, Etat.LANCER, Etat.ELAN] if dist > 6.0 else [Etat.FRAPPE, Etat.ELAN, Etat.LANCER]
	var e: Etat = choix.pick_random()
	if e == _derniere and e != Etat.LANCER:
		e = Etat.LANCER
	elif e == _derniere and _derniere == Etat.LANCER and randf() < 0.5:
		e = Etat.ELAN
	_derniere = e
	match e:
		Etat.LANCER:
			_suite = phase
			_passer(e, 1.15)
		Etat.ELAN:
			_suite = 1 if phase >= 3 else 0
			_passer(e, 0.95 if phase < 3 else 0.7)
			Sons.jouer_ici("vapeur", global_position, 2.0, 1.3)
		Etat.FRAPPE:
			_passer(e, 0.85)
			Sons.jouer_ici("vapeur", global_position, 2.0, 1.3)


## Le chemin de la ruée, peint au sol.
func _montrer_ligne() -> void:
	var o := global_position + Vector3(0, 0.10, 0)
	var l := 12.0
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o + Vector3(0, 1.0, 0), o + Vector3(0, 1.0, 0) + _dir * l, 1))
	if not r.is_empty():
		l = maxf(1.5, o.distance_to(r.position))
	_ligne.visible = true
	_ligne.global_transform = Transform3D(Basis.looking_at(_dir, Vector3.UP).scaled_local(Vector3(1, 1, l)), o + _dir * l * 0.5)


func _jeter(j: Joueur) -> void:
	_paquet.visible = false
	var d := Dynamite.new()
	d.chef = self
	get_parent().add_child(d)
	d.global_position = _os("mainG") + Vector3(0, 0.4, 0)
	var but := j.global_position + Vector3(j.velocity.x, 0, j.velocity.z) * 0.55
	var ec := (but - milieu) * Vector3(1, 0, 1)
	but = Vector3(milieu.x, but.y, milieu.z) + ec.limit_length(enclos)
	if _suite > 1:
		but += Vector3(randf_range(-2.4, 2.4), 0, randf_range(-2.4, 2.4))
	d.envoyer(but, null)
	Sons.jouer_ici("dash", global_position, 2.0, 0.8)
	_dire("lance", "Il lance de la dynamite. Attrape-la avec les pinces !", 3.0, 45.0)


## Le marteau tombe : une onde court sur le sol, elle se saute.
func _abattre(j: Joueur) -> void:
	var p := global_position + global_basis * Vector3(-0.5, 0.05, 1.9)
	var o := Onde.new()
	o.degats = degats_onde
	o.portee = 15.0
	o.vitesse = 11.5
	get_parent().add_child(o)
	o.global_position = Vector3(p.x, global_position.y + 0.05, p.z)
	var e := Effets.ici(self)
	e.impact(p, Vector3.UP, ORANGE, 2.0, Color("c7b18c"), true)
	e.debris(p, Vector3.UP, Color("d9c6a4"), 18, 8.0, 0.12)
	e.fumee(p, Vector3.UP, 7, 1.1, 2.4, 1.1, Color(0.9, 0.8, 0.64))
	e.souffler(p, 4.5, 5.0)
	Sons.jouer_ici("explose", p, 1.0, 1.3)
	Sons.jouer_ici("crash", p, 2.0, 0.7)
	j.secouer(0.4)
	if j.global_position.distance_to(p) < 2.3:
		j.blesser(degats_ruee, p)


## Il siffle : des charges enterrées sautent l'une après l'autre, la première sous Soren. Des pierres dégringolent, bonnes à lancer.
func _mettre_a_feu(j: Joueur) -> void:
	var sol := milieu.y
	var pts := [j.global_position + Vector3(j.velocity.x, 0, j.velocity.z) * 0.5]
	var a0 := randf() * TAU
	for i in (6 if phase == 2 else 9):
		var a := a0 + i * 2.4
		pts.append(milieu + Vector3(cos(a), 0, sin(a)) * (3.0 + 9.0 * sqrt((i + 0.5) / 9.0)))
	for i in pts.size():
		var m := MineFeu.new()
		m.attente = 1.45 + 0.22 * i
		get_parent().add_child(m)
		var ec: Vector3 = ((pts[i] - milieu) * Vector3(1, 0, 1)).limit_length(12.6)
		m.global_position = Vector3(milieu.x + ec.x, sol, milieu.z + ec.z)
	var pierres := get_tree().get_nodes_in_group("pierres_feu")
	for k in 2:
		if pierres.size() + k >= 4:
			break
		var o := ObjetLibre.new()
		o.genre = "roche"
		o.taille = 1.5
		o.add_to_group("pierres_feu")
		var a := randf() * TAU
		get_parent().add_child(o)
		o.global_position = milieu + Vector3(cos(a) * 10.5, 11.0 + k * 2.0, sin(a) * 10.5)
		o.reset_physics_interpolation()


## Le bouclier vole en éclats sous sa propre charge.
func _perdre_tole(j: Joueur) -> void:
	var p := _tole.global_position
	_tole.visible = false
	_zone_tole.collision_layer = 0
	var e := Effets.ici(self)
	e.impact(p, global_basis.z, ORANGE, 2.4, Color("2f3e58"), false)
	e.debris(p, global_basis.z, Color("2f3e58"), 26, 9.0, 0.16)
	e.debris(p, global_basis.z, Color("c8703a"), 22, 9.0, 0.14)
	e.fumee(p, Vector3.UP, 9, 1.4, 2.4, 1.4)
	e.eclairer(p, Color(1.0, 0.6, 0.25), 5.0, 14.0)
	Sons.jouer_ici("explose", p, 4.0, 1.0)
	Sons.jouer_ici("casse_tole2", p, 5.0, 0.6)
	j.secouer(0.5)
	j.message.emit("« Mon bouclier… Mon préféré ! »", 2.4)


## Vaincu : la hotte prend feu.
func _bruler() -> void:
	if etat in [Etat.FUITE, Etat.MORT]:
		return
	_ranger()
	_tole.visible = false
	_zone_tole.collision_layer = 0
	get_tree().call_group("mines_feu", "queue_free")
	for g in get_tree().get_nodes_in_group("grenades"):
		g.queue_free()
	_passer(Etat.FUITE, 2.4)
	remove_from_group("cibles")
	remove_from_group("freinable")
	_frein = 0.0
	_joueur().message.emit("« La hotte… LA HOTTE ! »", 2.2)
	Sons.jouer_ici("rugit", global_position, 2.0, 1.7)


func _mourir() -> void:
	if etat == Etat.MORT:
		return
	_passer(Etat.MORT, 9.0)
	remove_from_group("boss")
	for z in _modele.find_children("*", "Area3D", true, false):
		z.collision_layer = 0
	var j := _joueur()
	var e := Effets.ici(self)
	var p := global_position + Vector3(0, 1.8, 0)
	e.impact(p, Vector3.UP, ORANGE, 3.4, Color("b8431f"), false)
	e.debris(p, Vector3.UP, Color("b8431f"), 30, 11.0, 0.12)
	e.fumee(p, Vector3.UP, 12, 1.7, 3.0, 1.8)
	e.eclairer(p, Color(1.0, 0.6, 0.25), 7.0, 22.0)
	Sons.jouer("explose", 2.0, 0.8)
	j.secouer(0.8)
	velocity = Vector3(0, 8.5, 0) - global_basis.z * 3.0
	for i in 4:
		Etincelles.creer(get_parent(), p + Vector3(randf_range(-1, 1), i * 0.5, randf_range(-1, 1)), ORANGE, 24, 10.0, 0.2)
	Goutte.creer(get_parent(), p, 6, 10.0)
	vaincu.emit(global_position)


## Déjà battu, dans une partie reprise : il dort sur ses gravats, noir de la tête aux pieds.
func deja_vaincu() -> void:
	etat = Etat.MORT
	_chute = 1.0
	_ranger()
	_tole.visible = false
	_zone_tole.collision_layer = 0
	for g in ["boss", "cibles", "freinable"]:
		remove_from_group(g)
	for z in _modele.find_children("*", "Area3D", true, false):
		z.collision_layer = 0


# --- image ----------------------------------------------------------------------------------
func _placer_tole(k: float) -> void:
	var but := 1.0 if etat in [Etat.ATTEND, Etat.PLANTE, Etat.SONNE, Etat.LANCER, Etat.SIFFLE] and (etat != Etat.LANCER or _t < 0.75) and etat != Etat.SIFFLE else 0.0
	_garde = lerpf(_garde, but, k)
	var devant := Vector3(0.10, 1.22, 1.02)
	var cote := Vector3(1.22, 1.12, 0.10)
	var bob := sin(_pas) * 0.03
	_tole.position = devant.lerp(cote, _garde) + Vector3(0, bob, 0)
	_tole.rotation = Vector3(-0.06, 0.05, 0.0).lerp(Vector3(0.0, 1.15, 0.10), _garde)
	if etat == Etat.RUEE:
		_tole.rotation.x = 0.12


func _process(dt_reel: float) -> void:
	for d in _dessins:
		d.material_overlay = _voile if _flash > 0.0 else (_voile_gel if _frein > 0.0 else null)
	var dt := dt_reel * (0.28 if _frein > 0.0 else 1.0)
	var t := Time.get_ticks_msec() / 1000.0
	var a := {}
	_pas += dt * _allure * 1.9
	var s := sin(_pas)
	var c := cos(_pas)
	var m := clampf(absf(_allure) / 3.0, 0.0, 1.0)
	a.cuisseG = Vector3(-s * 0.5 * m - 0.05, 0, 0.04)
	a.cuisseD = Vector3(s * 0.5 * m - 0.05, 0, -0.04)
	a.tibiaG = Vector3(maxf(0.0, c) * 0.8 * m + 0.08, 0, 0)
	a.tibiaD = Vector3(maxf(0.0, -c) * 0.8 * m + 0.08, 0, 0)
	a.piedG = Vector3(s * 0.25 * m, 0, 0)
	a.piedD = Vector3(-s * 0.25 * m, 0, 0)
	a.bassin = Vector3(0.04, s * 0.10 * m, c * 0.05 * m)
	a.buste = Vector3(0.12 + sin(t * 2.2) * 0.02, -s * 0.12 * m, 0)
	a.tete = Vector3(-0.10 + sin(t * 1.1) * 0.03, sin(t * 0.8) * 0.12, sin(t * 0.6) * 0.06)
	# le bras gauche tient le bouclier devant lui
	a.brasG = Vector3(-0.95, 0, -0.10)
	a.avantG = Vector3(-0.75, 0, 0)
	a.brasD = Vector3(-s * 0.22 * m + 0.05, 0, -0.16)
	a.avantD = Vector3(-0.15, 0, 0)
	var vif := 9.0
	match etat:
		Etat.ATTEND:
			# il pose une charge contre la porte, en chantonnant
			a.buste = Vector3(0.42, 0.1 + sin(t * 1.4) * 0.06, 0)
			a.tete = Vector3(0.12, sin(t * 1.4) * 0.2, 0)
			a.brasG = Vector3(-1.1 + sin(t * 4.0) * 0.12, 0, 0)
			a.avantG = Vector3(-0.8, 0, 0)
		Etat.LANCER:
			if not _fait:
				var u := clampf((1.1 - _t) / 0.6, 0.0, 1.0)
				a.brasG = Vector3(lerpf(-0.4, -2.75, u), 0, 0.25)
				a.avantG = Vector3(lerpf(-0.6, -0.9, u), 0, 0)
				a.buste = Vector3(lerpf(0.2, -0.22, u), lerpf(-0.1, 0.45, u), 0)
			else:
				a.brasG = Vector3(-0.9, 0, -0.2)
				a.buste = Vector3(0.38, -0.40, 0)
				vif = 18.0
		Etat.ELAN:
			a.buste = Vector3(0.34, -0.45, 0)
			a.brasD = Vector3(0.95, 0, -0.35)
			a.avantD = Vector3(-0.9 + sin(t * 40.0) * 0.03, 0, 0)
			a.tete = Vector3(-0.3, 0.35, 0)
			a.cuisseG = Vector3(-0.55, 0, 0.05)
			a.tibiaG = Vector3(0.6, 0, 0)
			a.cuisseD = Vector3(0.35, 0, -0.05)
		Etat.RUEE:
			a.buste = Vector3(0.50, 0.15, 0)
			a.brasD = Vector3(0.6, 0, -0.3)
			a.avantD = Vector3(-0.7, 0, 0)
			a.tete = Vector3(-0.45, 0, 0)
			vif = 16.0
		Etat.FRAPPE:
			a.brasD = Vector3(-2.7, 0, -0.15)
			a.avantD = Vector3(-0.7, 0, 0)
			a.buste = Vector3(-0.30, -0.30, 0)
			vif = 12.0
		Etat.PLANTE:
			var tire := sin(t * 15.0) * 0.05
			a.brasD = Vector3(-0.70 + tire, 0, 0.05)
			a.avantD = Vector3(-0.10, 0, 0)
			a.buste = Vector3(0.80 + tire, 0.30, 0)
			a.tete = Vector3(-0.35, -0.2, 0)
			a.brasG = Vector3(-0.3, 0, 0.5)
			a.cuisseG = Vector3(-0.75, 0, 0.12)
			a.tibiaG = Vector3(0.75, 0, 0)
			a.cuisseD = Vector3(-0.45, 0, -0.12)
			a.tibiaD = Vector3(0.65, 0, 0)
			vif = 22.0
		Etat.SIFFLE:
			a.brasD = Vector3(-2.75, 0, -0.35)
			a.avantD = Vector3(-0.2 + sin(t * 20.0) * 0.1, 0, 0)
			a.tete = Vector3(-0.45, 0, 0)
			a.buste = Vector3(-0.15, 0, 0)
		Etat.SONNE:
			a.buste = Vector3(0.45 + sin(t * 3.0) * 0.06, sin(t * 2.0) * 0.15, 0)
			a.tete = Vector3(0.4, sin(t * 2.6) * 0.35, 0)
			a.brasG = Vector3(-0.35, 0, 0.35)
			a.brasD = Vector3(-0.35, 0, -0.05)
			a.tibiaG = Vector3(0.45, 0, 0)
			a.tibiaD = Vector3(0.45, 0, 0)
			a.cuisseG = Vector3(-0.4, 0, 0.1)
			a.cuisseD = Vector3(-0.4, 0, -0.1)
		Etat.PERTE:
			a.brasG = Vector3(-1.6, 0, 0.4)
			a.brasD = Vector3(-0.4, 0, -0.6)
			a.buste = Vector3(-0.25 if _fait else 0.2, 0, 0)
			a.tete = Vector3(0.45 if _fait else 0.0, 0, 0)
		Etat.FUITE:
			a.brasG = Vector3(-2.6 + sin(t * 18.0) * 0.4, 0, 0.5)
			a.brasD = Vector3(-1.4 + sin(t * 16.0) * 0.4, 0, -0.6)
			a.tete = Vector3(-0.4, sin(t * 12.0) * 0.5, 0)
			vif = 16.0
		Etat.MORT:
			a.buste = Vector3(0.10, 0.1, 0)
			a.tete = Vector3(0.25 + sin(t * 1.2) * 0.03, 0.35, 0)
			a.cuisseG = Vector3(-0.35, 0, 0.3)
			a.cuisseD = Vector3(-0.15, 0, -0.25)
			a.tibiaG = Vector3(0.7, 0, 0)
			a.brasG = Vector3(-0.3, 0, 1.1)
			a.brasD = Vector3(-0.2, 0, -0.9)
	# à la fin il tombe sur le dos, les bras en croix
	var couche := smoothstep(0.0, 1.0, _chute)
	_modele.position.y = lerpf(_modele.position.y, 0.42 if etat == Etat.MORT else -0.10 if etat in [Etat.SONNE, Etat.PLANTE] else 0.0, 1.0 - exp(-7.0 * dt))
	_modele.rotation.x = -PI / 2.0 * 0.97 * couche
	_anime.poser(a, 1.0 - exp(-vif * dt))
	_placer_tole(1.0 - exp(-(11.0 if etat in [Etat.SONNE, Etat.PLANTE] else 7.0) * dt))
	_paquet.visible = etat == Etat.LANCER and not _fait and _t < 0.95
	if _paquet.visible:
		_paquet.global_position = _os("mainG", Vector3(0, 0.10, 0)) + Vector3(0, 0.25, 0)
