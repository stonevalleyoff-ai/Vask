class_name Pirate
extends CharacterBody3D
## Pirate de la Main Noire. Rôdeur : rapide, esquive, attaque à la lame. Ferrailleur : lent, solide, tire par rafales.
## Il monte la garde ou fait sa ronde, doute quand il entend un tir ou aperçoit quelque chose, puis prévient les autres.
## À plusieurs : un seul attaque de près, un autre contourne, les autres tirent de derrière un abri.

signal vaincu(p: Pirate)

enum Etat { GARDE, DOUTE, COMBAT, CHERCHE, SIRENE }

@export var ferrailleur := false
@export var vie := 3.0
@export var vitesse := 4.6
@export var degats_tir := 9.0
@export var degats_lame := 15.0
@export var rafale := 1
@export_group("Perception")
@export var portee_vue := 27.0
@export var angle_vue := 62.0
@export var portee_ouie := 24.0

const ORBE := preload("res://scenes/orbe.tscn")

var mort := false
var etat := Etat.GARDE
## Points de ronde. Vide : il garde son poste.
var ronde: PackedVector3Array = []
## Il ne quitte pas son poste (guetteur en hauteur).
var fixe := false
var role := 0

## Un tir commun à la fois : ils ne tirent pas tous en même temps.
static var _dernier_tir := 0
static var _lame_prise := 0

var _anim: AnimationPlayer
var _sens := 1.0
var _tir := 1.5
var _lame := 0.0
var _attente_lame := 1.0
var _touche_lame := false
var _pas_de_cote := 0.0
var _coups := 0
var _entre_coups := 0.0
var _frein := 0.0
var _clignote := 0.0
var _soupcon := 0.0
var _t := 0.0
var _vu := Vector3.ZERO            # dernière position connue de Soren
var _sans_voir := 0.0
var _i := 0
var _poste := Vector3.ZERO
var _regard := 0.0
var _abri := Vector3.INF
var _t_abri := 0.0
var _chemin: PackedVector3Array = []
var _t_chemin := 0.0
var _voit := false
var _tic := randf() * 0.12
var _signe: Label3D
var _t_signe := 0.0
var _sirene: Node3D = null

@onready var modele: Node3D = $Modele
@onready var bouche: Marker3D = $Modele/Bouche
@onready var viseur: MeshInstance3D = $Modele/Bouche/Viseur


func _ready() -> void:
	add_to_group("pirates")
	_tir = randf_range(1.0, 2.4)
	_sens = 1.0 if randf() < 0.5 else -1.0
	_poste = global_position
	_regard = rotation.y
	_anim = modele.find_child("AnimationPlayer", true, false)
	for n in ["repos", "course"]:
		_anim.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	_anim.play("repos")
	_signe = Label3D.new()
	_signe.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_signe.no_depth_test = true
	_signe.font_size = 96
	_signe.pixel_size = 0.007
	_signe.outline_size = 22
	_signe.outline_modulate = Color(0.03, 0.08, 0.1)
	_signe.position.y = 2.75 if ferrailleur else 2.4
	_signe.visible = false
	add_child(_signe)


func centre() -> Vector3:
	return global_position + Vector3(0, 1.25 if ferrailleur else 1.1, 0)


func freiner(t: float) -> void:
	_frein = t
	Etincelles.creer(get_parent(), centre(), Color("8fe9ff"), 14, 3.0)


func toucher(n: float, _p: Vector3) -> void:
	if mort:
		return
	# touché sans avoir rien vu venir : la surprise fait plus mal
	vie -= n * (2.0 if etat == Etat.GARDE else 1.0)
	_clignote = 0.14
	Sons.jouer("impact", -10.0)
	reperer()
	if vie <= 0.0:
		_mourir()


func _mourir() -> void:
	mort = true
	remove_from_group("cibles")
	remove_from_group("freinable")
	remove_from_group("pirates")
	collision_layer = 0
	modele.visible = true
	viseur.visible = false
	_signe.visible = false
	_anim.speed_scale = 1.0
	_anim.play("mort", 0.08)
	Sons.jouer("mort", -6.0)
	Etincelles.creer(get_parent(), centre(), Color("ff7a59"), 22, 8.0, 0.12)
	Goutte.creer(get_parent(), centre(), 3 if ferrailleur else 1, 8.0)
	vaincu.emit(self)
	await get_tree().create_timer(3.5).timeout
	queue_free()


# --- perception ------------------------------------------------------------------------
func _joueur() -> Joueur:
	return get_tree().get_first_node_in_group("joueur")


func _rayon(a: Vector3, b: Vector3) -> Dictionary:
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1))


func _oeil_voit(j: Joueur) -> bool:
	return _rayon(global_position + Vector3(0, 1.6, 0), j.global_position + Vector3(0, 0.7 if j.bas else 1.4, 0)).is_empty()


func _afficher(t: String, c: Color) -> void:
	_signe.text = t
	_signe.modulate = c
	_signe.visible = true
	_t_signe = 1.1


## Il a repéré Soren, ou un autre le lui a dit.
func reperer(par_un_autre := false) -> void:
	if mort or etat in [Etat.COMBAT, Etat.SIRENE]:
		return
	var j := _joueur()
	if j:
		_vu = j.global_position
	etat = Etat.COMBAT
	_sans_voir = 0.0
	_soupcon = 1.0
	_tir = maxf(_tir, randf_range(0.7, 1.5))
	_afficher("!", Color("ff7a59"))
	if par_un_autre:
		return
	Sons.jouer_ici("alerte", global_position, 2.0)
	var amis := get_tree().get_nodes_in_group("pirates") + get_tree().get_nodes_in_group("drones")
	for a in amis:
		if a != self and a.global_position.distance_to(global_position) < 26.0:
			a.reperer(true)
	# le premier qui voit Soren court donner l'alarme, s'il y en a une
	for s in get_tree().get_nodes_in_group("sirenes"):
		if not fixe and s.disponible() and s.global_position.distance_to(global_position) < 45.0:
			_sirene = s
			etat = Etat.SIRENE


func _percevoir(dt: float, j: Joueur, dist: float) -> void:
	_tic -= dt
	if _tic > 0.0:
		return
	_tic = 0.12
	_voit = j.actif and dist < portee_vue * (1.35 if etat == Etat.COMBAT else 1.0) and _oeil_voit(j)
	if etat in [Etat.COMBAT, Etat.SIRENE]:
		_sans_voir = 0.0 if _voit else _sans_voir + 0.12
		if _voit:
			_vu = j.global_position
		return
	var d := j.global_position - global_position
	d.y = 0.0
	var face := Vector3(sin(rotation.y), 0, cos(rotation.y))
	var angle := rad_to_deg(face.angle_to(d)) if d.length() > 0.1 else 0.0
	if _voit and (angle < angle_vue or dist < 3.0):
		# de près il comprend tout de suite, de loin il lui faut un instant
		_soupcon += 0.12 / (0.12 + dist * 0.045) * (0.5 if j.bas else 1.0)
		if _soupcon >= 1.0:
			reperer()
			return
		if _soupcon > 0.35 and etat == Etat.GARDE:
			_douter(j.global_position)
	else:
		_soupcon = maxf(0.0, _soupcon - 0.05)
	# un tir s'entend de loin, une course dans son dos s'entend de près
	if j.bruit > 0.0 and dist < portee_ouie or (dist < 5.0 and not j.bas and Vector2(j.velocity.x, j.velocity.z).length() > 6.0):
		if etat != Etat.DOUTE:
			_douter(j.global_position)
		else:
			_vu = j.global_position


func _douter(p: Vector3) -> void:
	if etat == Etat.GARDE:
		_afficher("?", Color("f4e26a"))
		Sons.jouer_ici("scan", global_position, -4.0, 0.7)
	etat = Etat.DOUTE
	_vu = p
	_t = 4.0


# --- déplacement --------------------------------------------------------------------------
## Direction pour rejoindre un point : tout droit si la voie est libre, sinon par la carte du camp.
func _vers(p: Vector3, dt: float) -> Vector3:
	var d := p - global_position
	d.y = 0.0
	if d.length() < 0.4:
		return Vector3.ZERO
	_t_chemin -= dt
	if _t_chemin <= 0.0:
		_t_chemin = 0.6
		var o := global_position + Vector3(0, 0.5, 0)
		var libre := _rayon(o, Vector3(p.x, o.y, p.z)).is_empty()
		_chemin = PackedVector3Array() if libre else Carte.chemin(get_parent(), global_position, p)
	while _chemin.size() > 0:
		var q := _chemin[0] - global_position
		q.y = 0.0
		if q.length() > 0.7:
			return q.normalized()
		_chemin.remove_at(0)
	return d.normalized()


## Un endroit proche d'où Soren ne le voit pas, mais d'où il suffit d'un pas pour tirer.
func _chercher_abri(j: Joueur) -> void:
	_abri = Vector3.INF
	var oeil := j.global_position + Vector3(0, 1.5, 0)
	var dmin := 99.0
	for i in 12:
		var a := TAU * i / 12.0 + randf() * 0.4
		var r := 2.5 + (i % 3) * 2.6
		var p := global_position + Vector3(cos(a) * r, 0, sin(a) * r)
		var loin := Vector2(p.x - j.global_position.x, p.z - j.global_position.z).length()
		if loin < 6.0 or loin > 20.0 or r > dmin:
			continue
		if not _rayon(oeil, p + Vector3(0, 1.0, 0)).is_empty() and _rayon(global_position + Vector3(0, 0.6, 0), p + Vector3(0, 0.6, 0)).is_empty() and _sol_sous(p):
			_abri = p
			dmin = r


func _sol_sous(p: Vector3) -> bool:
	return not _rayon(p + Vector3(0, 0.5, 0), p - Vector3(0, 1.5, 0)).is_empty()


func _physics_process(dt_reel: float) -> void:
	_frein -= dt_reel
	_clignote -= dt_reel
	_t_signe -= dt_reel
	if _t_signe <= 0.0:
		_signe.visible = false
	if mort:
		velocity = Vector3(0, velocity.y - 22.0 * dt_reel, 0)
		move_and_slide()
		return
	modele.visible = _clignote <= 0.0 or int(_clignote * 30.0) % 2 == 0
	var lent := 0.14 if _frein > 0.0 else 1.0
	var dt := dt_reel * lent
	_anim.speed_scale = lent
	var j := _joueur()
	if j == null:
		return
	var vers := j.global_position - global_position
	var haut := absf(vers.y)
	vers.y = 0.0
	var dist := vers.length()
	_t -= dt
	_percevoir(dt, j, Vector3(vers.x, haut, vers.z).length())
	var v := Vector3.ZERO
	var regard := rotation.y
	match etat:
		Etat.GARDE:
			if fixe or ronde.is_empty():
				var r := _poste - global_position
				r.y = 0.0
				if r.length() > 1.0 and not fixe:
					v = _vers(_poste, dt) * 2.2
					regard = atan2(v.x, v.z)
				else:
					regard = _regard + sin(Time.get_ticks_msec() * 0.0006 + _poste.x) * 0.7
			else:
				var d := ronde[_i] - global_position
				d.y = 0.0
				if d.length() < 0.9:
					_i = (_i + 1) % ronde.size()
					_t = randf_range(1.0, 2.6)
				if _t <= 0.0:
					v = _vers(ronde[_i], dt) * 2.2
					regard = atan2(v.x, v.z) if v.length() > 0.1 else regard
				else:
					regard += sin(_t * 2.0) * dt
		Etat.DOUTE, Etat.CHERCHE:
			var d := _vu - global_position
			d.y = 0.0
			regard = atan2(d.x, d.z) + (sin(_t * 2.2) * 0.8 if d.length() < 3.0 else 0.0)
			if not fixe and d.length() > 2.2 and (etat == Etat.CHERCHE or _t < 3.0):
				v = _vers(_vu, dt) * (3.6 if etat == Etat.CHERCHE else 2.6)
				if v.length() > 0.1:
					regard = atan2(v.x, v.z)
			if _t <= 0.0:
				etat = Etat.GARDE
				_soupcon = 0.0
		Etat.SIRENE:
			if _sirene == null or not is_instance_valid(_sirene) or not _sirene.disponible() or dist < 5.0:
				etat = Etat.COMBAT
			else:
				var d := _sirene.global_position - global_position
				d.y = 0.0
				if d.length() < 1.6:
					_sirene.declencher()
					etat = Etat.COMBAT
				else:
					v = _vers(_sirene.global_position, dt) * 7.0
					regard = atan2(v.x, v.z)
		Etat.COMBAT:
			regard = atan2(vers.x, vers.z)
			v = _combattre(dt, j, vers, dist, haut)
			if _sans_voir > 3.5 and not fixe:
				etat = Etat.CHERCHE
				_t = 9.0
	rotation.y = lerp_angle(rotation.y, regard, 1.0 - exp(-(16.0 if etat == Etat.COMBAT else 5.0) * dt))
	if is_on_wall() or not _sol_devant(v):
		_sens *= -1.0
		if not _sol_devant(v):
			v = Vector3.ZERO
	velocity = Vector3(v.x * lent, velocity.y - 22.0 * dt_reel, v.z * lent)
	move_and_slide()
	if etat == Etat.COMBAT:
		_tirs(dt, j)
	else:
		viseur.visible = false
	if _lame <= 0.0 and _anim.current_animation != "tir":
		var allure := Vector2(v.x, v.z).length()
		if allure > 0.8:
			_anim.play("course", 0.12, clampf(allure / (2.0 if ferrailleur else 5.0), 0.4, 1.6))
		else:
			_anim.play("repos", 0.2)


func _combattre(dt: float, j: Joueur, vers: Vector3, dist: float, haut: float) -> Vector3:
	var n := vers / maxf(dist, 0.01)
	var cote := Vector3(n.z, 0, -n.x)
	_tir -= dt
	_attente_lame -= dt
	_pas_de_cote -= dt
	_t_abri -= dt
	if randf() < dt * 0.6:
		_sens *= -1.0
	if fixe:
		return Vector3.ZERO
	_attribuer_role(j)
	if not ferrailleur:
		if _pas_de_cote < -1.2 and randf() < dt * 0.7:
			_pas_de_cote = 0.24
		var libre := Time.get_ticks_msec() - _lame_prise > 1300
		if _lame <= 0.0 and _attente_lame <= 0.0 and dist < 5.0 and haut < 1.6 and libre:
			_lame_prise = Time.get_ticks_msec()
			_lame = 0.8
			_touche_lame = false
			_anim.play("lame", 0.08)
			Sons.jouer("lame", -12.0)
	if _lame > 0.0:
		_lame -= dt
		var v := Vector3.ZERO
		if _lame < 0.45 and _lame > 0.13:
			v = n * 13.0
			if not _touche_lame and dist < 1.35 and haut < 1.5:
				_touche_lame = true
				j.blesser(degats_lame, global_position)
		if _lame <= 0.0:
			_attente_lame = randf_range(1.6, 2.6)
		return v
	if _pas_de_cote > 0.0:
		return cote * _sens * 11.0
	var frein_tir := 0.2 if (_tir < 0.45 or _coups > 0) and _voit else 1.0
	if ferrailleur:
		var a := 1.0 if dist > 9.0 else (-0.5 if dist < 5.0 else 0.0)
		return (cote * _sens * 0.8 + (_vers(j.global_position, dt) if a > 0.0 else n) * a) * vitesse * frein_tir
	# perdu de vue : il va le chercher
	if not _voit:
		return _vers(_vu, dt) * vitesse
	match role:
		1:
			# contourner : se placer sur le côté du regard de Soren
			var f := -j.camera.global_basis.z
			f.y = 0.0
			var place := j.global_position + f.normalized().rotated(Vector3.UP, 1.75 * _sens) * 8.0
			if global_position.distance_to(place) > 2.0:
				return _vers(place, dt) * vitesse * 1.25
		2:
			# couvrir : rester à l'abri, sortir pour tirer
			if _t_abri <= 0.0:
				_t_abri = randf_range(2.6, 4.0)
				_chercher_abri(j)
			if _abri != Vector3.INF and _tir > 0.5:
				var d := _abri - global_position
				d.y = 0.0
				return d.normalized() * vitesse * 1.2 if d.length() > 0.5 else Vector3.ZERO
			if dist < 9.0:
				return -n * vitesse
	var a := 1.0 if dist > 12.0 else (-1.0 if dist < 3.5 else 0.35)
	return (cote * _sens * 0.8 + n * a) * vitesse * frein_tir


## Le plus proche presse Soren, le suivant contourne, les autres couvrent.
func _attribuer_role(j: Joueur) -> void:
	if _tic > 0.02:
		return
	var d := global_position.distance_squared_to(j.global_position)
	var rang := 0
	for p in get_tree().get_nodes_in_group("pirates"):
		if p != self and p is Pirate and p.etat == Etat.COMBAT and not p.fixe and not p.ferrailleur and p.global_position.distance_squared_to(j.global_position) < d:
			rang += 1
	role = mini(rang, 2)


func _sol_devant(v: Vector3) -> bool:
	if v.length() < 0.1:
		return true
	var o := global_position + v.normalized() * 0.9 + Vector3(0, 0.5, 0)
	return not _rayon(o, o - Vector3(0, 2.0, 0)).is_empty()


func _tirs(dt: float, j: Joueur) -> void:
	viseur.visible = _lame <= 0.0 and _voit and (_tir < 0.45 or _coups > 0)
	if _tir <= 0.0 and _lame <= 0.0:
		var maintenant := Time.get_ticks_msec()
		if not _voit or maintenant - _dernier_tir < 380:
			_tir = 0.25
		else:
			_dernier_tir = maintenant
			_tir = randf_range(2.2, 3.0) if ferrailleur else randf_range(1.5, 2.6)
			_coups = rafale
			_entre_coups = 0.0
	if _coups <= 0:
		return
	_entre_coups -= dt
	if _entre_coups > 0.0:
		return
	_coups -= 1
	_entre_coups = 0.2
	_anim.stop()
	_anim.play("tir")
	_anim.queue("repos")
	var o := bouche.global_position
	var but := j.global_position + Vector3(0, (0.95 if j.bas else 1.75) * 0.6, 0)
	var v := 16.0 if ferrailleur else 18.0
	but += Vector3(j.velocity.x, 0, j.velocity.z) * (o.distance_to(but) / v) * 0.45
	var p: Orbe = ORBE.instantiate()
	get_parent().add_child(p)
	p.lancer(o, (but - o).normalized() * v, degats_tir)
	Sons.jouer("tir_pirate", -14.0)
