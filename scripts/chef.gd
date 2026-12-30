class_name Chef
extends CharacterBody3D
## Le Ferrailleur en chef : costaud, tête nue, un bras de grue. Il garde le forage.
## Sa cuirasse renvoie les tirs. Son point faible est le compresseur qu'il porte dans le dos.
## Quand son grappin se plante dans un mur, il reste coincé : c'est le moment de passer derrière lui.

signal vaincu(p: Vector3)

enum Etat { ATTEND, MARCHE, LANCER, VISE, GRAPPIN, COINCE, TOURNE, SONNE, APPEL, MORT }

@export_group("Résistance")
@export var vie_max := 75.0
@export var part_tete := 0.25
@export var bonus_coince := 1.7
@export_group("Attaque")
@export var vitesse := 3.4
@export var vitesse_rotation := 1.7
@export var degats_grappin := 12.0
@export var degats_tour := 16.0
@export var degats_caisse := 14.0
@export var duree_coince := 2.6
@export var echelle := 1.35

const MODELE := preload("res://modeles/chef.glb")
const ORANGE := Color("ff7a3a")

var rayon_cible := 1.3             # pour le ciblage au doigt
var visee_fine := true            # cible verrouillée : on vise quand même le point faible soi-même
var etat := Etat.ATTEND
var vie := 75.0
var aide_max := 0.02

var _t := 0.0
var _phase := 0.0
var _suite := 0
var _derniere := -1
var _fait := false
var _touche := false
var _dir := Vector3.FORWARD
var _grappin := 0.0               # longueur sortie
var _retour := false
var _pointe := Vector3.ZERO
var _tour := 0.0
var _flash := 0.0
var _frein := 0.0
var _chute := 0.0
var _appels := 0
var _dit_dos := false
var _dit_plaque := 0.0
var _depart := Transform3D.IDENTITY
var _modele: Node3D
var _anime: AnimeOs
var _dessins: Array
var _voile := AnimeOs.voile(Color(1.0, 0.45, 0.2, 0.45))
var _voile_gel := AnimeOs.voile(Color(0.56, 0.91, 1.0, 0.3))
var _chaine: MeshInstance3D
var _ligne: MeshInstance3D
var _caisse: Node3D
var _coeur: MeshInstance3D
var _main_repos := Vector3.ZERO
var _allure := 0.0


class Zone extends Area3D:
	var corps: Chef
	var genre_zone := ""

	func toucher_tir(genre: String, p: Vector3, dir: Vector3) -> Vector3:
		return corps.recevoir(genre, p, dir, genre_zone)


func _ready() -> void:
	vie = vie_max
	_depart = global_transform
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
	_anime.teinter("chef", Color.WHITE, 1.2)
	_main_repos = _anime.sq.get_bone_rest(_anime.os["mainD"]).origin
	for z in [["dos", "buste", Vector3(0.52, 0.60, 0.34), Vector3(0, 1.42, -0.42)], ["tete", "tete", Vector3(0.36, 0.44, 0.36), Vector3(0, 1.99, 0.18)],
			["fer", "buste", Vector3(0.86, 0.72, 0.50), Vector3(0, 1.38, 0.03)], ["fer", "bassin", Vector3(0.62, 0.36, 0.44), Vector3(0, 0.95, 0)],
			["fer", "brasG", Vector3(0.36, 0.44, 0.36), Vector3(0.50, 1.44, 0)], ["fer", "brasD", Vector3(0.36, 0.44, 0.36), Vector3(-0.52, 1.44, 0)],
			["fer", "avantG", Vector3(0.32, 0.46, 0.40), Vector3(0.62, 1.12, 0.08)], ["fer", "avantD", Vector3(0.34, 0.62, 0.50), Vector3(-0.74, 1.0, 0.15)],
			["fer", "cuisseG", Vector3(0.34, 0.5, 0.36), Vector3(0.2, 0.72, 0)], ["fer", "cuisseD", Vector3(0.34, 0.5, 0.36), Vector3(-0.2, 0.72, 0)],
			["fer", "tibiaG", Vector3(0.3, 0.5, 0.36), Vector3(0.28, 0.3, 0)], ["fer", "tibiaD", Vector3(0.3, 0.5, 0.36), Vector3(-0.28, 0.3, 0)]]:
		_zone(z[0], z[1], z[2], z[3])
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color("ff5a2c")
	_coeur = MeshInstance3D.new()
	_coeur.mesh = SphereMesh.new()
	_coeur.mesh.radius = 0.13
	_coeur.mesh.height = 0.20
	_coeur.material_override = m
	_attacher(_coeur, "buste", Vector3(0, 1.40, -0.49))
	_chaine = MeshInstance3D.new()
	_chaine.mesh = CylinderMesh.new()
	_chaine.mesh.top_radius = 0.05
	_chaine.mesh.bottom_radius = 0.05
	_chaine.mesh.height = 1.0
	_chaine.mesh.radial_segments = 6
	_chaine.material_override = Bloc.materiau(Bloc.Matiere.SOMBRE)
	_chaine.top_level = true
	_chaine.visible = false
	add_child(_chaine)
	_ligne = MeshInstance3D.new()
	_ligne.mesh = BoxMesh.new()
	_ligne.mesh.size = Vector3(0.07, 0.07, 1.0)
	var r := AnimeOs.voile(Color(1.0, 0.25, 0.12, 0.65))
	_ligne.material_override = r
	_ligne.top_level = true
	_ligne.visible = false
	add_child(_ligne)
	_caisse = CaisseLancee.MODELE.instantiate()
	_caisse.top_level = true
	_caisse.visible = false
	add_child(_caisse)


func _attacher(n: Node3D, os: String, p: Vector3) -> void:
	var a := BoneAttachment3D.new()
	_anime.sq.add_child(a)
	a.bone_name = os
	a.add_child(n)
	var r := _anime.sq.get_bone_global_rest(_anime.os[os])
	n.transform = r.affine_inverse() * Transform3D(Basis.IDENTITY, p)


func _zone(genre: String, os: String, taille: Vector3, p: Vector3) -> void:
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
	_attacher(z, os, p)


# --- ce que voient les autres scripts ----------------------------------------------
func en_combat() -> bool:
	return etat != Etat.ATTEND and etat != Etat.MORT


func ralentie() -> bool:
	return _frein > 0.0


## L'aide à la visée accroche le compresseur quand il est visible, sinon la tête.
func centre() -> Vector3:
	var j := _joueur()
	var dos := _coeur.global_position
	if j and (j.global_position - global_position).dot(global_basis.z) < 0.0:
		return dos
	return _anime.sq.global_transform * _anime.sq.get_bone_global_pose(_anime.os["tete"]) * Vector3(0, 0.14, 0)


func freiner(t: float) -> void:
	_frein = t
	Etincelles.creer(get_parent(), global_position + Vector3(0, 1.6, 0), Color("8fe9ff"), 18, 4.0)


func recevoir(genre: String, p: Vector3, dir: Vector3, zone: String) -> Vector3:
	if etat == Etat.MORT or etat == Etat.ATTEND:
		return Vector3.ZERO
	var n: float = {"charge": 5.0, "percuteur": 3.0, "percuteur_fort": 8.0, "eclats": 0.4, "eclats_forts": 0.6}.get(genre, 1.0)
	if zone == "fer":
		Etincelles.creer(get_parent(), p, Color("fdf8dc"), 6, 8.0, 0.07)
		Sons.jouer("ricoche", -11.0, randf_range(0.7, 0.9))
		if _dit_plaque <= 0.0:
			_dit_plaque = 12.0
			_joueur().message.emit("Sa cuirasse renvoie les tirs. Son compresseur, dans le dos, n'est pas protégé.", 3.5)
		return (Vector3.UP * 0.5 - dir).normalized()
	_prendre(n * (part_tete if zone == "tete" else 1.0) * (bonus_coince if etat in [Etat.COINCE, Etat.SONNE] and zone == "dos" else 1.0), p)
	return Vector3.ZERO


func souffle_caisse() -> void:
	if etat in [Etat.MORT, Etat.ATTEND]:
		return
	_prendre(6.0, global_position + Vector3(0, 2.0, 0))
	if etat == Etat.MORT:
		return
	_joueur().message.emit("Sa propre caisse ! Bien joué.", 2.0)
	_rentrer()
	_passer(Etat.SONNE, 1.8)


func _prendre(n: float, p: Vector3) -> void:
	vie -= n
	_flash = 0.09
	Etincelles.creer(get_parent(), p, ORANGE, 10 if n < 3.0 else 20, 8.0, 0.11)
	Sons.jouer("degat", -12.0, 0.8)
	Sons.jouer("vapeur", -16.0, 1.4)
	if vie <= 0.0:
		_mourir()


func _joueur() -> Joueur:
	return get_tree().get_first_node_in_group("joueur")


# --- combat --------------------------------------------------------------------------------
func attaquer() -> void:
	_passer(Etat.MARCHE, 1.0)


## Soren est tombé : on reprend du début.
func recommencer() -> void:
	vie = vie_max
	_appels = 0
	_rentrer()
	_caisse.visible = false
	global_transform = _depart
	reset_physics_interpolation()
	_passer(Etat.MARCHE, 2.0)


func _passer(e: Etat, t: float) -> void:
	etat = e
	_t = t
	_fait = false
	_touche = false


func _rentrer() -> void:
	_grappin = 0.0
	_retour = false
	_chaine.visible = false
	_ligne.visible = false


func _physics_process(dt_reel: float) -> void:
	_frein -= dt_reel
	_flash -= dt_reel
	_dit_plaque -= dt_reel
	var lent := 0.25 if _frein > 0.0 else 1.0
	var dt := dt_reel * lent
	_t -= dt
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
		Etat.ATTEND:
			pass
		Etat.MARCHE:
			tourne = 1.0
			var a := 1.0 if dist > 9.0 else (-0.6 if dist < 4.5 else 0.0)
			v = global_basis.z * a * vitesse if absf(angle) < 0.9 else Vector3.ZERO
			if _t <= 0.0 and (absf(angle) < 0.5 or dist < 5.5):
				_choisir(dist)
			elif dist < 2.4 and not _touche and absf(angle) < 1.0:
				_touche = true
				j.blesser(8.0, global_position)
		Etat.LANCER:
			tourne = 0.8 if not _fait else 0.0
			if _t <= 0.42 and not _fait:
				_fait = true
				_jeter(j)
			if _t <= 0.0:
				_suite -= 1
				_passer(Etat.LANCER, 1.05) if _suite > 0 else _passer(Etat.MARCHE, randf_range(0.8, 1.6))
		Etat.VISE:
			tourne = 1.5 if _t > 0.22 else 0.0
			if _t > 0.22:
				# il ajuste jusqu'au dernier moment, puis ne corrige plus
				_dir = (j.global_position + Vector3(0, 0.55 if j.bas else 1.0, 0) - _epaule()).normalized()
			_montrer_ligne()
			if _t <= 0.0:
				_ligne.visible = false
				_passer(Etat.GRAPPIN, 3.0)
				Sons.jouer_ici("chaine", global_position, 6.0)
				Sons.jouer_ici("dash", global_position, 4.0, 0.6)
		Etat.GRAPPIN:
			_lancer_grappin(dt, j)
		Etat.COINCE:
			_pointe = _epaule() + _dir * _grappin
			if randf() < dt * 6.0:
				Etincelles.creer(get_parent(), _coeur.global_position, Color("fdf8dc"), 3, 3.0, 0.12)
			if _t <= 0.0:
				_retour = true
				_passer(Etat.GRAPPIN, 3.0)
				_retour = true
				Sons.jouer_ici("chaine", global_position, 4.0, 1.2)
		Etat.TOURNE:
			if _t > 1.7:
				tourne = 0.6
			elif _t > 0.0:
				if not _fait:
					_fait = true
					Sons.jouer_ici("chaine", global_position, 6.0, 0.8)
				_tour += dt * 9.5
				_grappin = lerpf(_grappin, 2.4, 1.0 - exp(-6.0 * dt))
				v = vers.normalized() * 5.2
				_balayer(j, dist)
			else:
				_rentrer()
				_tour = 0.0
				_passer(Etat.SONNE, 1.7)
				Sons.jouer_ici("vapeur", global_position, 4.0)
		Etat.SONNE:
			if _t <= 0.0:
				_passer(Etat.MARCHE, 0.7)
		Etat.APPEL:
			tourne = 1.0
			if _t <= 0.9 and not _fait:
				_fait = true
				_appeler()
			if _t <= 0.0:
				_passer(Etat.MARCHE, 0.8)
		Etat.MORT:
			_chute = minf(1.0, _chute + dt_reel * 1.5)
	rotation.y += clampf(angle, -vitesse_rotation * tourne * dt, vitesse_rotation * tourne * dt)
	velocity.x = move_toward(velocity.x, v.x * lent, 26.0 * dt_reel)
	velocity.z = move_toward(velocity.z, v.z * lent, 26.0 * dt_reel)
	velocity.y -= 22.0 * dt_reel
	move_and_slide()
	_allure = Vector2(velocity.x, velocity.z).dot(Vector2(global_basis.z.x, global_basis.z.z)) / lent


func _choisir(dist: float) -> void:
	var fort := vie < vie_max * 0.5
	if fort and _appels == 0:
		_appels = 1
		_passer(Etat.APPEL, 1.6)
		return
	var choix := [Etat.LANCER, Etat.VISE] if dist > 5.0 else [Etat.TOURNE, Etat.VISE]
	if dist > 5.0 and dist < 10.0:
		choix.append(Etat.TOURNE)
	choix = choix.filter(func(c): return c != _derniere)
	var e: Etat = choix.pick_random()
	_derniere = e
	match e:
		Etat.LANCER:
			_suite = 3 if fort else 2
			_passer(e, 1.25)
		Etat.VISE:
			_passer(e, 0.75 if fort else 0.95)
			Sons.jouer_ici("vapeur", global_position, 2.0, 1.2)
		Etat.TOURNE:
			_passer(e, 2.25)
			Sons.jouer_ici("rugit", global_position, 0.0, 1.5)


func _main() -> Vector3:
	return _anime.sq.global_transform * _anime.sq.get_bone_global_pose(_anime.os["mainD"]).origin


## Départ du grappin : devant l'épaule droite, à hauteur de poitrine de Soren.
func _epaule() -> Vector3:
	return global_position + global_basis * Vector3(-0.85, 1.75, 0.9)


func _jeter(j: Joueur) -> void:
	_caisse.visible = false
	var o := _main()
	var c := CaisseLancee.new()
	c.chef = self
	c.degats = degats_caisse
	get_parent().add_child(c)
	var d := o.distance_to(j.global_position)
	var duree := clampf(d / 15.0, 0.55, 1.2)
	c.lancer(o, j.global_position + Vector3(j.velocity.x, 0, j.velocity.z) * duree * 0.7 + Vector3(0, 0.4, 0), duree)
	Sons.jouer_ici("dash", global_position, 2.0, 0.8)


func _montrer_ligne() -> void:
	var o := _epaule()
	var r := _rayon(o, o + _dir * 34.0)
	var b: Vector3 = r.position if not r.is_empty() else o + _dir * 34.0
	_ligne.visible = true
	_ligne.global_transform = Transform3D(Basis.looking_at(b - o, Vector3.UP).scaled_local(Vector3(1, 1, o.distance_to(b))), (o + b) * 0.5)


func _rayon(a: Vector3, b: Vector3) -> Dictionary:
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1))


func _lancer_grappin(dt: float, j: Joueur) -> void:
	var o := _epaule()
	if _retour:
		_grappin = move_toward(_grappin, 0.0, 34.0 * dt)
		_pointe = o + _dir * _grappin
		if _grappin <= 0.05:
			_rentrer()
			_passer(Etat.MARCHE, randf_range(0.6, 1.2))
		return
	var avant := o + _dir * _grappin
	_grappin += 31.0 * dt
	_pointe = o + _dir * _grappin
	var torse := j.global_position + Vector3(0, 0.55 if j.bas else 1.0, 0)
	if not _touche and Geometry3D.get_closest_point_to_segment(torse, avant, _pointe).distance_to(torse) < 0.85 and j.invulnerable <= 0.0:
		_touche = true
		_retour = true
		j.blesser(degats_grappin)
		j.invulnerable = 0.0
		j.pousser(-_dir * 13.0 + Vector3(0, 4.0, 0))
		j.message.emit("Il te tire vers lui !", 1.5)
		return
	var r := _rayon(avant, _pointe)
	if not r.is_empty():
		_grappin = o.distance_to(r.position)
		_passer(Etat.COINCE, duree_coince)
		Etincelles.creer(get_parent(), r.position, Color("8d7a6e"), 26, 8.0, 0.22)
		Sons.jouer_ici("bidon", r.position, 6.0, 0.8)
		j.secouer(0.2)
		if not _dit_dos:
			_dit_dos = true
			j.message.emit("Son grappin est coincé. Passe derrière lui !", 3.0)
	elif _grappin > 34.0:
		_retour = true


func _balayer(j: Joueur, dist: float) -> void:
	if _touche or dist > 5.4 or dist < 0.5:
		return
	# la chaîne passe à hauteur de poitrine : on glisse dessous, ou on s'écarte
	var haut := j.global_position.y - global_position.y
	if haut < 1.5 and not j.bas and j.invulnerable <= 0.0:
		_touche = true
		j.blesser(degats_tour, global_position)
		j.message.emit("La chaîne passe à hauteur de poitrine : glisse dessous.", 2.5)


func _appeler() -> void:
	Sons.jouer("alerte", -2.0, 1.3)
	_joueur().message.emit("« Les gars ! Venez jouer ! »", 2.0)
	for i in 2:
		var r := get_parent()
		while not r is Region:
			r = r.get_parent()
		var d: Drone = r.renfort("cogneur" if i == 0 else "crecelle", _depart.origin + Vector3(-6.0 + 3.0 * i, 9.0, -10.0 + 20.0 * i))
		d.laisse = 60.0
		d.reperer(true)


func _mourir() -> void:
	if etat == Etat.MORT:
		return
	vie = 0.0
	_rentrer()
	_caisse.visible = false
	_passer(Etat.MORT, 9.0)
	for g in ["boss", "cibles", "freinable"]:
		remove_from_group(g)
	for z in _modele.find_children("*", "Area3D", true, false):
		z.collision_layer = 0
	_coeur.visible = false
	Sons.jouer("explose", -2.0, 0.9)
	Sons.jouer("rugit", -4.0, 1.4)
	_joueur().secouer(0.6)
	for i in 4:
		Etincelles.creer(get_parent(), global_position + Vector3(randf_range(-1, 1), 1.0 + i * 0.5, randf_range(-1, 1)), ORANGE, 24, 10.0, 0.2)
	Goutte.creer(get_parent(), global_position + Vector3(0, 1.5, 0), 5, 10.0)
	vaincu.emit(global_position)


# --- animation --------------------------------------------------------------------------------
func _process(dt_reel: float) -> void:
	for d in _dessins:
		d.material_overlay = _voile if _flash > 0.0 else (_voile_gel if _frein > 0.0 else null)
	var dt := dt_reel * (0.25 if _frein > 0.0 else 1.0)
	var t := Time.get_ticks_msec() / 1000.0
	_coeur.scale = Vector3.ONE * ((1.15 + 0.18 * sin(t * 18.0)) if etat in [Etat.COINCE, Etat.SONNE] else 1.0 + 0.08 * sin(t * 5.0))
	var a := {}
	_phase += dt * _allure * 1.9
	var s := sin(_phase)
	var c := cos(_phase)
	var m := clampf(absf(_allure) / 3.0, 0.0, 1.0)
	a.cuisseG = Vector3(-s * 0.5 * m - 0.05, 0, 0.04)
	a.cuisseD = Vector3(s * 0.5 * m - 0.05, 0, -0.04)
	a.tibiaG = Vector3(maxf(0.0, c) * 0.8 * m + 0.08, 0, 0)
	a.tibiaD = Vector3(maxf(0.0, -c) * 0.8 * m + 0.08, 0, 0)
	a.piedG = Vector3(s * 0.25 * m, 0, 0)
	a.piedD = Vector3(-s * 0.25 * m, 0, 0)
	a.bassin = Vector3(0.04, s * 0.10 * m, c * 0.05 * m)
	a.buste = Vector3(0.10 + sin(t * 1.8) * 0.02, -s * 0.14 * m, 0)
	a.tete = Vector3(-0.08 + sin(t * 0.9) * 0.03, sin(t * 0.7) * 0.15, 0)
	a.brasG = Vector3(s * 0.4 * m - 0.1, 0, 0.12)
	a.avantG = Vector3(-0.45 - 0.2 * m, 0, 0)
	a.brasD = Vector3(-s * 0.25 * m, 0, -0.10)
	a.avantD = Vector3(-0.1, 0, 0)
	var vif := 9.0
	match etat:
		Etat.ATTEND:
			a.buste = Vector3(0.25, 0.0, 0)
			a.tete = Vector3(0.25 + sin(t * 1.3) * 0.05, 0.2, 0)
			a.brasG = Vector3(-0.9 + sin(t * 5.0) * 0.1, 0, 0)
			a.avantG = Vector3(-0.9, 0, 0)
		Etat.LANCER:
			if not _fait:
				# il ramasse, puis arme par-dessus l'épaule
				var u := clampf((1.25 - _t) / 0.8, 0.0, 1.0)
				a.brasD = Vector3(lerpf(0.2, -2.7, u), 0, -0.25)
				a.avantD = Vector3(lerpf(-0.2, -0.9, u), 0, 0)
				a.buste = Vector3(lerpf(0.35, -0.22, u), lerpf(0.2, -0.45, u), 0)
			else:
				a.brasD = Vector3(-0.9, 0, 0.2)
				a.buste = Vector3(0.38, 0.45, 0)
				vif = 18.0
		Etat.VISE:
			a.brasD = Vector3(-1.05, 0, 0.0)
			a.avantD = Vector3(-0.75, 0, 0)
			a.buste = Vector3(0.05, -0.55, 0)
			a.brasG = Vector3(-1.2, 0, 0.1)
			a.tete = Vector3(0, 0.45, 0)
		Etat.GRAPPIN, Etat.COINCE:
			var tire := sin(t * 16.0) * 0.06 if etat == Etat.COINCE else 0.0
			a.brasD = Vector3(-1.25 + tire, 0, 0.1)
			a.avantD = Vector3(-0.35, 0, 0)
			a.buste = Vector3((-0.22 if etat == Etat.COINCE else 0.2) + tire, 0.25, 0)
			a.brasG = Vector3(-1.3 + tire, 0, -0.35) if etat == Etat.COINCE else a.brasG
			a.cuisseG = Vector3(-0.45, 0, 0.1) if etat == Etat.COINCE else a.cuisseG
			vif = 16.0
		Etat.TOURNE:
			a.brasD = Vector3(-0.25, 0, -1.45)
			a.avantD = Vector3(0, 0, -0.1)
			a.buste = Vector3(0.15, 0.3 if _t > 1.7 else -0.1, 0.12)
			a.brasG = Vector3(-0.2, 0, 0.9)
		Etat.SONNE:
			a.buste = Vector3(0.45 + sin(t * 3.0) * 0.06, sin(t * 2.0) * 0.15, 0)
			a.tete = Vector3(0.4, sin(t * 2.6) * 0.35, 0)
			a.brasG = Vector3(-0.35, 0, 0.1)
			a.brasD = Vector3(-0.35, 0, -0.05)
			a.tibiaG = Vector3(0.45, 0, 0)
			a.tibiaD = Vector3(0.45, 0, 0)
			a.cuisseG = Vector3(-0.4, 0, 0.1)
			a.cuisseD = Vector3(-0.4, 0, -0.1)
		Etat.APPEL:
			a.brasG = Vector3(-2.6, 0, 0.3)
			a.avantG = Vector3(-0.8, 0, 0)
			a.tete = Vector3(-0.3, 0, 0)
		Etat.MORT:
			a.buste = Vector3(0.7, 0.2, 0)
			a.tete = Vector3(0.6, 0.2, 0)
			a.cuisseG = Vector3(-1.5, 0, 0.15)
			a.cuisseD = Vector3(-1.4, 0, -0.15)
			a.tibiaG = Vector3(2.1, 0, 0)
			a.tibiaD = Vector3(2.0, 0, 0)
			a.brasG = Vector3(0.1, 0, 0.2)
			a.brasD = Vector3(-0.2, 0, -0.3)
	_modele.position.y = lerpf(_modele.position.y, -0.62 * echelle if etat == Etat.MORT else -0.10 if etat == Etat.SONNE else 0.0, 1.0 - exp(-7.0 * dt))
	_modele.rotation.y = _tour if etat == Etat.TOURNE and _t < 1.7 else lerp_angle(_modele.rotation.y, 0.0, 1.0 - exp(-9.0 * dt))
	_anime.poser(a, 1.0 - exp(-vif * dt))
	# le grappin : l'os de la main part au bout de la chaîne
	var i: int = _anime.os["mainD"]
	if _grappin > 0.05:
		var bras := _anime.sq.global_transform * _anime.sq.get_bone_global_pose(_anime.os["avantD"])
		var but := _pointe if etat in [Etat.GRAPPIN, Etat.COINCE] else bras * (_main_repos * (1.0 + _grappin / maxf(0.2, _main_repos.length() * echelle)))
		_anime.sq.set_bone_pose_position(i, bras.affine_inverse() * but)
		var o := bras * _main_repos
		var d := but - o
		_chaine.visible = d.length() > 0.3
		if _chaine.visible:
			var y := d.normalized()
			var x := y.cross(Vector3.UP if absf(y.y) < 0.95 else Vector3.RIGHT).normalized()
			_chaine.global_transform = Transform3D(Basis(x, y * d.length(), x.cross(y)), (o + but) * 0.5)
	else:
		_anime.sq.set_bone_pose_position(i, _main_repos)
		_chaine.visible = false
	_caisse.visible = etat == Etat.LANCER and not _fait and _t < 0.95
	if _caisse.visible:
		_caisse.global_position = _main() + Vector3(0, 0.55, 0)
