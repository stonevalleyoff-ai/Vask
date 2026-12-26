class_name Joueur
extends CharacterBody3D
## Soren Vask, vue subjective. Course avec élan, glissade, course murale, escalade, esquive et canon-bras.
## Tous les réglages de sensation sont dans l'inspecteur.

signal message(texte: String, duree: float)
signal mort

@export_group("Course")
@export var vitesse_base := 7.4
@export var vitesse_elan := 4.8
@export var acceleration_sol := 52.0
@export var acceleration_air := 17.0
@export_group("Saut")
@export var force_saut := 8.5
@export var gravite := 22.0
@export var gravite_saut_court := 31.0
@export_group("Course murale")
## Distance à laquelle le mur s'attrape : plus c'est petit, plus il faut viser juste.
@export var portee_mur := 0.8
@export var duree_mur := 1.25
@export var vitesse_accroche := 6.0
## Chute pendant la course : c'est elle qui oblige à ressauter à temps.
@export var chute_mur := 6.5
@export var accroches_max := 3
@export_group("Rebond de mur en mur")
@export var portee_rebond := 0.6
@export var rebonds_max := 14
@export_group("Glissade")
@export var duree_glisse := 0.7
@export var pause_glisse := 0.4
@export var vitesse_rampe := 4.2
@export_group("Semelles de verre")
@export var surf_min := 14.0
@export var surf_max := 27.0
@export var surf_direction := 30.0
@export_group("Armes")
@export var temps_charge := 0.75
@export var recharge_frein := 5.0
@export_group("Confort")
@export_range(0.1, 3.0) var sensibilite := 1.0
@export var secousses := true

const RAYON := 0.36
const DEBOUT := 1.75
const BAISSE := 0.95
const PROJECTILE := preload("res://scenes/projectile.tscn")

var energie := 100.0
var energie_max := 100.0
var resistance := 1.0             # part des dégâts reçue, réduite par les armures
var reprise_lacet := 0.0
var plaques := false              # armure trempée : le verre coupant ne blesse plus
var esquives_max := 1             # deux avec le module d'esquive
var elan := 0.0
var a_frein := false
var recharge := 0.0
var charge := 0.0
var bas := false
var invulnerable := 0.0
var reprise := Vector3.ZERO
var tactile := Vector2.ZERO
var actif := true
var scan := false
var bottes := false               # Semelles de verre : surfer sur le verre et dans les pentes
var aimant := 3.5                 # distance à laquelle les gouttes d'énergie viennent
var paralysie := 0.0
var bruit := 0.0                  # un tir vient de partir : les pirates l'entendent
var a_eclats := false             # tir en éclats trouvé
var ecoute := false               # scan audio : la visière entend la langue des Oumé
var secours := false              # réserve de secours : relève Soren une fois
var arme := "normal"
var calme := false                # ni escalade ni course murale
var desarme := false              # pas encore de canon-bras (introduction)
var roulis_libre := 0.0           # inclinaison ajoutée à la caméra par une mise en scène
var lance := 0.0                  # élan donné par une plante : le saut n'est pas écourté
var prise: Node3D = null          # le Guetteur agrippé à l'armure

var _lacet := 0.0
var _tangage := 0.0
var _coyote := 0.0
var _tampon := 0.0
var _glisse := 0.0
var _demande_glisse := 0.0
var _pause_glisse := 0.0
var _rebonds := 0
var _sourd := 0.0             # juste après un rebond, le joystick ne freine pas l'élan
var _vitesse_mur := 0.0
var _esquive := 0.0
var _esquives := 1.0
var _mur := Vector3.ZERO          # normale du mur en cours, ZERO sinon
var _tangente := Vector3.ZERO
var _temps_mur := 0.0
var _dernier_mur := Vector3.ZERO
var _grace_mur := -1.0
var _accroches := 0
var _meme_mur := false
var _pas_mur := 0.0
var _escalade := {}
var _tenu := false
var _temps_tenu := 0.0
var _cadence := 0.0
var _recul := 0.0
var _balancement := 0.0
var _affaisse := 0.0
var _roulis := 0.0
var _secousse := 0.0
var _oeil := 1.6
var _au_sol := false
var _chute := 0.0
var _saut_tenu := false
var _surf := false
var _piste := 0.0              # reste d'accroche après avoir quitté le verre
var _coulee := false           # verre naturel : c'est la pente qui décide de la vitesse
var _sable := false            # sous les semelles, le sable freine
var _regard_repos := 0.0
var _pente_avant := 0.0
var _bloque := 0.0

@onready var tete: Node3D = $Tete
@onready var camera: Camera3D = $Tete/Camera
@onready var canon: Node3D = $Tete/Camera/Bras/Canon
@onready var noyau: MeshInstance3D = $Tete/Camera/Bras/Canon/Noyau
@onready var forme: CollisionShape3D = $Forme


func _ready() -> void:
	reprise = global_position
	for m in canon.find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	forme.shape = forme.shape.duplicate()
	if not DisplayServer.is_touchscreen_available() and DisplayServer.get_name() != "headless":
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		tourner(e.relative * 0.0021)
	elif e.is_action_pressed("pause"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED else Input.MOUSE_MODE_CAPTURED
	elif e is InputEventMouseButton and e.pressed and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED and not DisplayServer.is_touchscreen_available():
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func tourner(d: Vector2) -> void:
	if d.length() > 0.0005:
		_regard_repos = 0.7
	_lacet -= d.x * sensibilite
	_tangage = clampf(_tangage - d.y * sensibilite, -1.45, 1.45)


func orienter(lacet: float, tangage := 0.0) -> void:
	_lacet = lacet
	_tangage = tangage


func _souhait() -> Vector3:
	var v := Input.get_vector("gauche", "droite", "avancer", "reculer") + tactile
	return (Basis(Vector3.UP, _lacet) * Vector3(v.x, 0, v.y)).limit_length(1.0)


func _avance() -> float:
	return Input.get_axis("reculer", "avancer") - tactile.y


func _physics_process(dt: float) -> void:
	if not actif:
		return
	_minuteurs(dt)
	_armes(dt)
	if not _escalade.is_empty():
		_grimper(dt)
		return
	var w := _souhait()
	var plat := Vector2(velocity.x, velocity.z)
	var vit := plat.length()
	_elan(dt, w, vit)
	var maxi := (vitesse_base + elan * vitesse_elan) * (0.12 if paralysie > 0.0 else 0.55 if prise else 1.0)
	_glissade(dt, vit)
	_etat_surf()
	if _esquive > 0.0:
		pass
	elif _surf:
		_surfer(dt, w)
	elif _mur != Vector3.ZERO:
		_courir_mur(dt, w)
	elif bas and _au_sol:
		if _glisse > 0.0:
			# la glissade perd vite son élan
			var f := maxf(0.0, vit - 7.0 * dt) / maxf(vit, 0.01)
			velocity.x = velocity.x * f + w.x * 3.0 * dt
			velocity.z = velocity.z * f + w.z * 3.0 * dt
		else:
			# plafond trop bas pour se relever : Soren rampe
			plat = plat.move_toward(Vector2(w.x, w.z) * vitesse_rampe, 30.0 * dt)
			velocity.x = plat.x
			velocity.z = plat.y
	elif _au_sol or (w.length() > 0.05 and _sourd <= 0.0):
		var cible := Vector2(w.x, w.z) * maxi
		plat = plat.move_toward(cible, (acceleration_sol if _au_sol else acceleration_air) * dt)
		velocity.x = plat.x
		velocity.z = plat.y
	if _mur == Vector3.ZERO and not _au_sol and _esquive <= 0.0 and paralysie <= 0.0:
		_chercher_mur(w, vit)
	_sauter()
	if _mur == Vector3.ZERO and _esquive <= 0.0:
		velocity.y -= (gravite_saut_court if velocity.y > 0.0 and not _saut_tenu and lance <= 0.0 else gravite) * dt
	velocity.y = maxf(velocity.y, -34.0)
	_chute = velocity.y
	var avant := Vector3(velocity.x, 0, velocity.z)
	move_and_slide()
	_apres_deplacement(w, avant)


func _minuteurs(dt: float) -> void:
	_coyote -= dt
	_tampon -= dt
	_esquive -= dt
	_esquives = minf(esquives_max, _esquives + dt / 0.9)
	_grace_mur -= dt
	_sourd -= dt
	_demande_glisse -= dt
	_pause_glisse -= dt
	_temps_mur -= dt
	invulnerable -= dt
	paralysie -= dt
	bruit -= dt
	_piste -= dt
	_regard_repos -= dt
	lance -= dt
	recharge = maxf(0.0, recharge - dt)
	if Input.is_action_just_pressed("sauter"):
		demander_saut()
	if Input.is_action_just_released("sauter"):
		_saut_tenu = false
	if Input.is_action_just_pressed("glisser"):
		demander_glisse()
	if Input.is_action_just_pressed("dash"):
		esquiver()
	scan = Input.is_action_pressed("scanner") or scan_tactile
	var r := Input.get_vector("regard_gauche", "regard_droite", "regard_haut", "regard_bas")
	tourner(r * 2.6 * dt)


var scan_tactile := false
var tir_tactile := false
var saut_tactile := false


func demander_saut() -> void:
	if paralysie > 0.0:
		return
	_tampon = 0.14
	_saut_tenu = true


## Bouton Saut de l'écran tactile.
func appui_saut(on: bool) -> void:
	saut_tactile = on
	if on:
		demander_saut()
	else:
		relacher_saut()


## Un appui = une glissade. Rester appuyé ne la prolonge pas.
func demander_glisse() -> void:
	_demande_glisse = 0.2


## Une plante élastique renvoie Soren vers le haut. Sauter au bon moment donne un peu plus.
func rebondir(hauteur: float) -> void:
	var tenu := _tampon > 0.0 or _saut_tenu and (Input.is_action_pressed("sauter") or saut_tactile)
	velocity.y = sqrt(2.0 * gravite * hauteur * (1.22 if tenu else 1.0))
	lance = velocity.y / gravite
	# l'élan de travers est limité : on garde le temps de viser le chapeau suivant
	var plat := Vector2(velocity.x, velocity.z).limit_length(8.5)
	velocity.x = plat.x
	velocity.z = plat.y
	_au_sol = false
	_coyote = 0.0
	_tampon = 0.0
	_glisse = 0.0
	_surf = false
	_piste = 0.0
	_dernier_mur = Vector3.ZERO
	_rebonds = 0
	_accroches = 0
	_affaisse = 0.2
	elan = minf(1.0, elan + 0.15)


func relacher_saut() -> void:
	_saut_tenu = false


func _elan(dt: float, w: Vector3, vit: float) -> void:
	if vit > 5.0 and w.length() > 0.4:
		elan += 0.42 * dt
	else:
		elan -= (1.6 if _au_sol else 0.1) * dt
	elan = clampf(elan, 0.0, 1.0)


func _glissade(dt: float, vit: float) -> void:
	if _demande_glisse > 0.0 and paralysie <= 0.0 and _pause_glisse <= 0.0 and (_au_sol or _surf) and not bas and (vit > 4.0 or _surf):
		bas = true
		_demande_glisse = 0.0
		_glisse = duree_glisse
		var f := maxf(1.0, minf(vit + 2.4, 13.0) / maxf(vit, 0.5))
		velocity.x *= f
		velocity.z *= f
		Sons.jouer("glisse", -14.0)
	if bas:
		_glisse -= dt
		if _glisse <= 0.0 and not _plafond_bas():
			bas = false
			_pause_glisse = pause_glisse
	_hauteur(BAISSE if bas else DEBOUT)


func _hauteur(h: float) -> void:
	var c: CapsuleShape3D = forme.shape
	if not is_equal_approx(c.height, h):
		c.height = h
		forme.position.y = h / 2.0


func _occupe(pos: Vector3, h: float) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	var c := CapsuleShape3D.new()
	c.radius = RAYON - 0.03
	c.height = h - 0.06
	q.shape = c
	q.transform = Transform3D(Basis(), pos + Vector3(0, h / 2.0 + 0.02, 0))
	q.collision_mask = 1
	return not get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()


func _plafond_bas() -> bool:
	return _occupe(global_position, DEBOUT)


func _rayon(a: Vector3, b: Vector3, masque := 1) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(a, b, masque)
	return get_world_3d().direct_space_state.intersect_ray(q)


# --- Semelles de verre -------------------------------------------------------
var _virage := 0.0


## Sur une piste de verre, on surfe tout le temps. Ailleurs, une glissade lancée dans une pente
## se prolonge tant que ça descend.
func _etat_surf() -> void:
	if not bottes:
		return
	if _mur != Vector3.ZERO:
		# accroché à un mur : c'est la course murale qui prend la main
		_surf = false
		_piste = 0.0
	var sur := _piste > 0.0
	# sur du verre presque plat, on peut marcher
	if sur and _coulee and _au_sol and get_floor_normal().y > 0.99 and Vector2(velocity.x, velocity.z).length() < 6.0:
		sur = false
	if not sur and _au_sol and (_surf or _glisse > 0.0) and is_on_floor():
		var n := get_floor_normal()
		var v := Vector3(velocity.x, 0, velocity.z)
		# la normale penche vers le bas de la pente
		sur = n.y < 0.99 and v.length() > 5.0 and v.normalized().dot(Vector3(n.x, 0, n.z)) > 0.07
	if sur and not _surf:
		Sons.jouer("glisse", -8.0, 0.8)
	_surf = sur or (_surf and not _au_sol)
	floor_max_angle = deg_to_rad(62.0 if _surf else 45.0)
	floor_snap_length = 0.45 if _surf else 0.1
	floor_stop_on_slope = not _surf
	floor_block_on_wall = not _surf


func _surfer(dt: float, w: Vector3) -> void:
	var v := Vector3(velocity.x, 0, velocity.z)
	var vit := v.length()
	var n := get_floor_normal() if is_on_floor() else Vector3.UP
	var pente := Vector3(n.x, 0, n.z)
	var h := v / vit if vit > 1.0 else (pente.normalized() if pente.length() > 0.02 else Basis(Vector3.UP, _lacet) * Vector3.FORWARD)
	var cote := h.cross(Vector3.UP)
	var lat := w.dot(cote)
	if paralysie > 0.0:
		lat = 0.0
	# tirer le joystick en arrière freine, sans faire virer
	lat *= clampf(1.0 + minf(0.0, w.dot(h)) * 1.3, 0.1, 1.0)
	_virage = lerpf(_virage, lat, 1.0 - exp(-8.0 * dt))
	if _au_sol:
		# la pente pousse, sur les côtés aussi : la piste en creux ramène vers son milieu
		v = h * vit + pente * (36.0 if _coulee else 24.0) * dt
		if vit < 6.0 and paralysie <= 0.0:
			# presque arrêté : on se remet en marche soi-même, pour contourner ce qui bloque
			v += w * 45.0 * dt
		vit = v.length()
		if prise:
			vit = move_toward(vit, surf_min * 0.8, 16.0 * dt)
		elif _coulee or _sable:
			# la pente emporte, l'air retient ; le sable freine, et tirer en arrière aussi
			vit = maxf(0.0, vit - (0.4 + 0.010 * vit * vit + (9.0 if _sable else 0.0) + (11.0 if w.dot(h) < -0.5 and vit > 4.0 else 0.0)) * dt)
		elif w.dot(h) < -0.5:
			vit = move_toward(vit, surf_min * 0.7, 12.0 * dt)
		elif vit < surf_min:
			vit = move_toward(vit, surf_min, 13.0 * dt)
		elif vit > surf_max:
			vit = move_toward(vit, surf_max, 14.0 * dt)
		h = v.normalized() if v.length() > 0.05 else h
	# le joystick fait tourner sans freiner
	h = (h * maxf(vit, 8.0) + cote * lat * (surf_direction if _au_sol else 13.0) * dt).normalized()
	velocity.x = h.x * vit
	velocity.z = h.z * vit
	elan = minf(1.0, elan + dt * 0.4)
	# sans toucher à la visée, le regard suit la piste
	if _regard_repos <= 0.0 and vit > 9.0:
		var k := 1.0 - exp(-2.6 * dt)
		_lacet = lerp_angle(_lacet, atan2(-h.x, -h.z), k)
		_tangage = lerpf(_tangage, -0.10, k)


func surfe() -> bool:
	return _surf


# --- course murale ---------------------------------------------------------
func _chercher_mur(w: Vector3, vit: float) -> void:
	if w.length() < 0.5 or _avance() < 0.1 or vit < vitesse_accroche or _coyote > 0.0 or _accroches >= accroches_max:
		return
	var o := global_position + Vector3(0, 0.9, 0)
	var meilleur := {}
	var dmin := 99.0
	for i in 16:
		var d := Vector3.FORWARD.rotated(Vector3.UP, TAU * i / 16.0)
		var r := _rayon(o, o + d * (RAYON + portee_mur))
		if r.is_empty() or absf(r.normal.y) > 0.25 or r.collider.is_in_group("lisse"):
			continue
		var dist := o.distance_to(r.position)
		if dist < dmin:
			dmin = dist
			meilleur = r
	if meilleur.is_empty():
		return
	var n: Vector3 = Vector3(meilleur.normal.x, 0, meilleur.normal.z).normalized()
	var t := n.cross(Vector3.UP).normalized()
	var le_long := w.dot(t)
	var vers := -w.dot(n)
	# arriver presque de face ou s'éloigner du mur ne compte pas
	if absf(le_long) < absf(vers) or vers < -0.15 or velocity.dot(n) > 1.0:
		return
	# il faut un vrai mur : assez haut, et qui se prolonge devant
	var s := signf(le_long)
	var haut := _rayon(o + Vector3(0, 0.85, 0), o + Vector3(0, 0.85, 0) - n * (RAYON + portee_mur + 0.4))
	var devant := _rayon(o + t * s * 1.2, o + t * s * 1.2 - n * (RAYON + portee_mur + 0.4))
	if haut.is_empty() or devant.is_empty():
		return
	var meme := _dernier_mur.dot(n) > 0.9
	if meme and (_meme_mur or _grace_mur > -0.12):
		return
	_mur = n
	_tangente = t * s
	_dernier_mur = n
	_meme_mur = _meme_mur or meme
	_accroches += 1
	_temps_mur = duree_mur
	_vitesse_mur = clampf(vit, 8.0, 12.2)
	velocity.y = clampf(velocity.y, 0.8 if meme else 2.8, 4.5)
	elan = minf(1.0, elan + 0.1)
	Sons.jouer("pas_mur", -8.0)


func _courir_mur(dt: float, w: Vector3) -> void:
	var o := global_position + Vector3(0, 0.9, 0)
	var r := _rayon(o, o - _mur * (RAYON + portee_mur + 0.3))
	_grace_mur = 0.22
	if r.is_empty() or _temps_mur <= 0.0 or _avance() < 0.0 or w.length() < 0.3 or _au_sol:
		_mur = Vector3.ZERO
		return
	_vitesse_mur = maxf(6.5, _vitesse_mur - 2.0 * dt)
	var v := _vitesse_mur
	velocity.x = _tangente.x * v - _mur.x * 5.0
	velocity.z = _tangente.z * v - _mur.z * 5.0
	velocity.y -= (9.0 if velocity.y > 0.0 else chute_mur) * dt
	_pas_mur -= dt
	if _pas_mur < 0.0:
		_pas_mur = 0.19
		Sons.jouer("pas_mur", -14.0)


func _sauter() -> void:
	if _tampon <= 0.0:
		return
	if _mur != Vector3.ZERO or (_grace_mur > 0.0 and not _au_sol):
		velocity += _dernier_mur * 6.4
		velocity.y = 8.6
		_sourd = 0.25
		_mur = Vector3.ZERO
		_grace_mur = 0.0
		_tampon = 0.0
		Sons.jouer("saut", -10.0, 1.2)
	elif (_au_sol or _coyote > 0.0) and not (bas and _plafond_bas()):
		velocity.y = force_saut
		_au_sol = false
		_coyote = 0.0
		_tampon = 0.0
		bas = false
		Sons.jouer("saut", -12.0)
	else:
		_rebondir()


## Saut d'un mur vers celui d'en face. Jamais deux fois de suite sur le même :
## il faut deux murs proches pour grimper. Le joystick n'est pas nécessaire.
func _rebondir() -> void:
	if _rebonds >= rebonds_max or _esquive > 0.0:
		return
	var o := global_position + Vector3(0, 0.7, 0)
	var mieux := Vector3.ZERO
	var dmin := 99.0
	for i in 16:
		var d := Vector3.FORWARD.rotated(Vector3.UP, TAU * i / 16.0)
		var r := _rayon(o, o + d * (RAYON + portee_rebond))
		if r.is_empty() or absf(r.normal.y) > 0.2 or r.collider.is_in_group("lisse"):
			continue
		var n := Vector3(r.normal.x, 0, r.normal.z).normalized()
		if _dernier_mur.dot(n) > 0.9:
			continue
		# priorité au mur qui en a un autre en face : au fond d'une cheminée, on ne repart pas vers la sortie
		var dist := o.distance_to(r.position) + (0.0 if not _rayon(o, o + n * 5.0).is_empty() else 10.0)
		if dist < dmin:
			dmin = dist
			mieux = n
	if mieux == Vector3.ZERO:
		return
	var long := velocity - mieux * velocity.dot(mieux)
	velocity = Vector3(long.x * 0.6, 8.8, long.z * 0.6) + mieux * 6.4
	_dernier_mur = mieux
	_rebonds += 1
	_accroches = maxi(0, _accroches - 1)
	_meme_mur = false
	_grace_mur = 0.0
	_tampon = 0.0
	_sourd = 0.2
	_saut_tenu = true
	Sons.jouer("saut", -9.0, 1.1 + 0.04 * minf(_rebonds, 8))
	Sons.jouer("pas_mur", -8.0)


func _apres_deplacement(w: Vector3, avant: Vector3) -> void:
	var etait := _au_sol
	_au_sol = is_on_floor()
	if bottes and _au_sol:
		var r := _rayon(global_position + Vector3(0, 0.3, 0), global_position - Vector3(0, 0.7, 0))
		_coulee = not r.is_empty() and r.collider.is_in_group("verre")
		_sable = not _coulee and not r.is_empty() and r.collider is Terrain
		if _coulee or not r.is_empty() and r.collider.is_in_group("piste"):
			_piste = 0.2
			_pente_avant = -(r.normal.x * velocity.x + r.normal.z * velocity.z) / maxf(r.normal.y, 0.3)
	if _surf and not _au_sol and Vector2(velocity.x, velocity.z).length() > 6.0 and get_real_velocity().length() < 2.0:
		# coincé sur une arête de la piste : un petit rebond le remet dedans
		_bloque += get_physics_process_delta_time()
		if _bloque > 0.12:
			_bloque = 0.0
			_surf = false
			_piste = 0.0
			velocity = get_wall_normal() * 3.0 + Vector3(0, 6.5, 0) if is_on_wall() else Vector3(0, 6.5, 0)
	else:
		_bloque = 0.0
	if _surf and etait and not _au_sol:
		# un tremplin lance vers le haut
		velocity.y = maxf(velocity.y, minf(_pente_avant, 8.0))
	if _au_sol:
		_coyote = 0.12
		_dernier_mur = Vector3.ZERO
		_accroches = 0
		_rebonds = 0
		_meme_mur = false
		_mur = Vector3.ZERO
		if not etait and _chute < -5.0:
			_affaisse = minf(0.32, -_chute * 0.018)
			Sons.jouer("atterrir", -10.0)
	if not is_on_wall():
		return
	if _surf and avant.length() > 1.0:
		w = avant.normalized()
	# le mur qu'on pousse vraiment, même en pleine course sur un autre
	var pousse := 0.3
	var face := Vector3.ZERO
	for i in get_slide_collision_count():
		var c := get_slide_collision(i).get_normal()
		var n := Vector3(c.x, 0, c.z).normalized()
		if absf(c.y) < 0.7 and w.dot(-n) > pousse and (_mur == Vector3.ZERO or n.dot(_mur) < 0.5):
			pousse = w.dot(-n)
			face = n
	if face != Vector3.ZERO:
		_tenter_escalade(face, avant)
		if not _escalade.is_empty():
			_mur = Vector3.ZERO


# --- escalade et franchissement ---------------------------------------------
func _tenter_escalade(n: Vector3, avant: Vector3) -> void:
	if calme:
		return
	# un rebord de roche est arrondi : s'il est trop penché tout au bord, on cherche un peu plus loin
	var r := {}
	var monte := 0.0
	var but := Vector3.ZERO
	for e: float in [0.4, 0.85]:
		var h := global_position - n * (RAYON + e) + Vector3(0, 2.7, 0)
		r = _rayon(h, h - Vector3(0, 2.75, 0))
		if r.is_empty() or r.normal.y < 0.7:
			r = {}
			continue
		monte = r.position.y - global_position.y
		but = Vector3(global_position.x, r.position.y + 0.02, global_position.z) - n * maxf(0.75, RAYON + e)
		if not _occupe(but, BAISSE):
			break
		r = {}
	if r.is_empty() or (r.collider.is_in_group("lisse") and not (_surf and r.collider.is_in_group("piste"))):
		return
	if monte < 0.05 or monte > (1.25 if _au_sol else 2.35) or (not _au_sol and velocity.y > 5.5 and monte > 0.5):
		return
	var vit := avant.length()
	_escalade = {"a": global_position, "b": but, "t": 0.0, "d": clampf(0.09 + monte * 0.13 - vit * 0.004, 0.1, 0.36), "v": -n * maxf(vit * 0.95, 6.0)}
	if monte > 0.4:
		Sons.jouer("pas_mur", -12.0)
		elan = minf(1.0, elan + 0.12)


func _grimper(dt: float) -> void:
	_escalade.t += dt / _escalade.d
	var t: float = minf(1.0, _escalade.t)
	var p: Vector3 = _escalade.a.lerp(_escalade.b, t)
	p.y = lerpf(_escalade.a.y, _escalade.b.y, minf(1.0, t * 1.5))
	global_position = p
	if t >= 1.0:
		velocity = _escalade.v
		_escalade = {}
		_au_sol = true
		_dernier_mur = Vector3.ZERO
		_accroches = 0
		_rebonds = 0
		_meme_mur = false


func esquiver() -> void:
	if _esquives < 1.0 or _esquive > 0.0 or not _escalade.is_empty() or not actif or paralysie > 0.0:
		return
	if prise:
		prise.decrocher()
	var w := _souhait()
	if w.length() < 0.2:
		w = Basis(Vector3.UP, _lacet) * Vector3.FORWARD
	w = w.normalized()
	if _surf:
		# en plein surf, l'esquive est un écart : elle garde la vitesse
		var avance := Vector3(velocity.x, 0, velocity.z)
		var ecart := w - avance.normalized() * w.dot(avance.normalized())
		velocity = avance + ecart * 13.0 + Vector3(0, maxf(velocity.y, 0.6), 0)
	else:
		velocity = Vector3(w.x * 21.0, maxf(velocity.y, 0.6), w.z * 21.0)
	_esquive = 0.15
	_esquives -= 1.0
	invulnerable = maxf(invulnerable, 0.25)
	_mur = Vector3.ZERO
	Sons.jouer("dash", -9.0)


# --- canon-bras --------------------------------------------------------------
func _armes(dt: float) -> void:
	_cadence -= dt
	if Input.is_action_just_pressed("tirer"):
		presser()
	if Input.is_action_just_released("tirer"):
		relacher()
	if Input.is_action_just_pressed("frein"):
		tirer_frein()
	if Input.is_action_just_pressed("arme"):
		changer_arme()
	# relâche aussi quand l'appui a été perdu (fenêtre quittée, par exemple)
	if _tenu and not tir_tactile and not Input.is_action_pressed("tirer"):
		relacher()
	if _tenu:
		_temps_tenu += dt
		charge = clampf((_temps_tenu - 0.2) / temps_charge, 0.0, 1.0)
	Sons.charge.volume_db = linear_to_db(maxf(0.0001, charge * 0.12))
	Sons.charge.pitch_scale = 0.8 + charge * 1.2


func presser() -> void:
	if scan or _tenu or not actif or desarme:
		return
	_tenu = true
	_temps_tenu = 0.0
	if _cadence <= 0.0:
		if arme == "eclats":
			_cadence = 0.55
			_gerbe(false)
		else:
			_cadence = 0.13
			_tirer("normal")


func relacher() -> void:
	if not _tenu:
		return
	_tenu = false
	if charge > 0.55:
		if arme == "eclats":
			_cadence = 0.55
			_gerbe(true)
		else:
			_tirer("charge")
	charge = 0.0


func tirer_frein() -> void:
	if not a_frein or recharge > 0.0 or scan or not actif:
		return
	recharge = recharge_frein
	_tirer("frein")


## Ennemi le plus proche du viseur, pour l'aide à la visée.
func cible(angle_max: float) -> Node3D:
	var f := -camera.global_basis.z
	var mieux: Node3D = null
	for c in get_tree().get_nodes_in_group("cibles"):
		var d: Vector3 = c.centre() - camera.global_position
		var a := d.angle_to(f)
		# certaines cibles se visent presque sans aide
		var aide = c.get("aide_max")
		if aide != null and a > aide:
			continue
		if d.length() < 75.0 and a < angle_max:
			angle_max = a
			mieux = c
	return mieux


## Passe d'une forme de tir à l'autre.
func changer_arme() -> void:
	if not a_eclats:
		return
	arme = "eclats" if arme == "normal" else "normal"
	charge = 0.0
	_tenu = false
	_recul = 0.6
	Sons.jouer("pince", -10.0, 1.4)
	message.emit("Tir en éclats" if arme == "eclats" else "Tir précis", 1.2)


## Tir en éclats : une gerbe large et courte.
func _gerbe(forte: bool) -> void:
	bruit = 0.4
	var b := camera.global_basis
	var o := camera.global_position + b * Vector3(0.26, -0.2, -0.7)
	var axe := -b.z
	var c := cible(0.17 if DisplayServer.is_touchscreen_available() else 0.06)
	if c and c.centre().distance_to(o) < 18.0:
		axe = (c.centre() - o).normalized()
	for i in (14 if forte else 8):
		var a := randf() * TAU
		var r := sqrt(randf()) * (0.10 if forte else 0.12)
		var p: Projectile = PROJECTILE.instantiate()
		get_parent().add_child(p)
		p.lancer(o, (axe + b.x * cos(a) * r + b.y * sin(a) * r).normalized(), "eclats_forts" if forte else "eclats")
		p.depuis(camera, camera.global_transform.affine_inverse() * noyau.global_position)
	_recul = 1.3
	_secousse = maxf(_secousse, 0.14)
	Sons.jouer("eclats", -5.0, 0.8 if forte else 1.0)


func _tirer(genre: String) -> void:
	bruit = 0.4
	var b := camera.global_basis
	var o := camera.global_position + b * Vector3(0.26, -0.2, -0.7)
	var but := camera.global_position - b.z * 60.0
	var c := cible(0.17 if DisplayServer.is_touchscreen_available() else 0.045)
	if c:
		but = c.centre()
	else:
		var r := _rayon(camera.global_position, but, 1 | 4)
		if not r.is_empty():
			but = r.position
	var p: Projectile = PROJECTILE.instantiate()
	get_parent().add_child(p)
	p.lancer(o, (but - o).normalized(), genre)
	p.depuis(camera, camera.global_transform.affine_inverse() * noyau.global_position)
	_recul = {"normal": 0.45, "charge": 1.0, "frein": 0.8}[genre]
	Sons.jouer({"normal": "tir", "charge": "tir_charge", "frein": "frein"}[genre], -12.0 if genre == "normal" else -5.0)
	if genre == "charge":
		_secousse = 0.12


# --- dégâts --------------------------------------------------------------------
func blesser(n: float, origine := Vector3.INF) -> void:
	if invulnerable > 0.0 or not actif:
		return
	energie -= n * resistance
	invulnerable = 0.7
	_secousse = 0.35
	elan *= 0.5
	Sons.jouer("degat", -5.0)
	if origine != Vector3.INF:
		var d := global_position - origine
		d.y = 0.0
		velocity += d.normalized() * 7.0
		velocity.y = maxf(velocity.y, 3.0)
	if energie <= 0.0 and secours:
		secours = false
		energie = energie_max * 0.5
		invulnerable = 2.0
		paralysie = 0.0
		Sons.jouer("energie", 0.0, 0.8)
		Etincelles.creer(get_parent(), global_position + Vector3(0, 1, 0), Color("ff7f73"), 50, 9.0, 0.16)
		message.emit("La réserve de secours te relève. Elle est vide, maintenant.", 4.0)
		return
	if energie <= 0.0:
		energie = energie_max
		reapparaitre("Armure à zéro. Reprise au dernier repère.")


## Décharge de Crécelle : jambes coupées, mais Soren peut encore viser et tirer.
func paralyser(t: float) -> void:
	if not actif:
		return
	paralysie = t
	invulnerable = maxf(invulnerable, 0.4)
	energie = maxf(1.0, energie - 4.0)
	_mur = Vector3.ZERO
	_secousse = 0.25
	if prise:
		prise.decrocher()


## Coup de bélier : ça repousse loin, sans vraiment blesser.
func pousser(v: Vector3, degats := 0.0) -> void:
	if invulnerable > 0.0 or not actif:
		return
	energie = maxf(1.0, energie - degats)
	invulnerable = 0.6
	_escalade = {}
	_mur = Vector3.ZERO
	velocity = Vector3(velocity.x, 0, velocity.z) + v if _surf else v
	_au_sol = false
	_coyote = 0.0
	_sourd = 0.5
	elan *= 0.4
	_secousse = 0.4


func secouer(force: float) -> void:
	_secousse = maxf(_secousse, force)


func reapparaitre(texte := "") -> void:
	global_position = reprise
	reset_physics_interpolation()
	velocity = Vector3.ZERO
	_lacet = reprise_lacet
	_tangage = 0.0
	_escalade = {}
	_mur = Vector3.ZERO
	bas = false
	_surf = false
	paralysie = 0.0
	if prise:
		prise.decrocher()
	elan = 0.0
	charge = 0.0
	_tenu = false
	invulnerable = 1.2
	mort.emit()
	if texte != "":
		message.emit(texte, 3.5)


# --- caméra --------------------------------------------------------------------
func _process(dt: float) -> void:
	var vit := Vector2(velocity.x, velocity.z).length()
	var k := 1.0 - exp(-10.0 * dt)
	_oeil = lerpf(_oeil, 0.68 if bas else 1.35 if _surf else 1.6, 1.0 - exp(-14.0 * dt))
	_affaisse = lerpf(_affaisse, 0.0, k)
	_recul = lerpf(_recul, 0.0, 1.0 - exp(-11.0 * dt))
	_secousse = maxf(0.0, _secousse - dt)
	if (_au_sol and not bas and not _surf) or _mur != Vector3.ZERO:
		_balancement += vit * dt * 1.05
	var ampl := minf(1.0, vit / 9.0) if (_au_sol or _mur != Vector3.ZERO) and not bas and not _surf else 0.0
	var monte := sin(minf(1.0, _escalade.t) * PI) if not _escalade.is_empty() else 0.0
	var penche := 0.0
	if _mur != Vector3.ZERO:
		penche = -0.2 if _mur.dot(Basis(Vector3.UP, _lacet).x) > 0.0 else 0.2
	elif _surf:
		var h := Vector3(velocity.x, 0, velocity.z).normalized()
		penche = clampf(-_virage * 0.22, -0.22, 0.22) if h != Vector3.ZERO else 0.0
	elif bas:
		penche = 0.07
	_roulis = lerpf(_roulis, penche + monte * 0.07, k)
	var s := (_secousse * 0.12) if secousses else 0.0
	tete.position = Vector3(randf_range(-s, s), _oeil - _affaisse + absf(sin(_balancement)) * 0.075 * ampl, 0)
	tete.rotation = Vector3(0, _lacet, 0)
	camera.position.x = cos(_balancement) * 0.035 * ampl
	camera.rotation = Vector3(_tangage - monte * 0.1, 0, _roulis + roulis_libre)
	camera.fov = lerpf(camera.fov, 78.0 + 15.0 * clampf((vit - 7.0) / 7.0, 0.0, 1.0) + 9.0 * clampf((vit - 15.0) / 11.0, 0.0, 1.0), 1.0 - exp(-6.0 * dt))
	canon.position = Vector3(0.33 + cos(_balancement) * 0.014 * ampl, -0.29 + absf(sin(_balancement)) * 0.02 * ampl - _affaisse * 0.25 - (0.3 if scan else 0.0) - monte * 0.12, -0.5 + _recul * 0.13)
	canon.rotation = Vector3(0.05 + _recul * 0.16, 0.07, -_roulis * 1.2)
	noyau.scale = Vector3.ONE * (0.7 + charge * 0.9 + _recul * 1.6)
	Sons.vent.volume_db = linear_to_db(0.012 + clampf(vit / 14.0, 0.0, 1.0) * 0.11)


func vitesse_kmh() -> int:
	return roundi(Vector2(velocity.x, velocity.z).length() * 3.6)


func au_sol() -> bool:
	return _au_sol


func sur_mur() -> bool:
	return _mur != Vector3.ZERO


func grimpe() -> bool:
	return not _escalade.is_empty()
