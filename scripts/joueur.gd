class_name Joueur
extends CharacterBody3D
## Soren Vask, vue subjective. Course avec élan, glissade, course murale, escalade, esquive et canon-bras.
## Tous les réglages de sensation sont dans l'inspecteur.

signal message(texte: String, duree: float)
signal mort
signal en_surchauffe
signal tire(genre: String, depuis: Vector3, vers: Vector3)
## Soren vient d'encaisser : part de vie perdue, et d'où ça vient (x à droite, y dans son dos ; nul si on ne sait pas).
signal touche(part: float, ou: Vector2)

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
@export var temps_charge := TEMPS_CHARGE
@export_subgroup("Chaleur du canon")
## Ce que chauffe un tir : simple, puis en éclats. À 1, le canon surchauffe.
@export var chauffe_tir := 0.045
@export var chauffe_eclats := 0.15
@export var chauffe_percuteur := 0.30
@export var chauffe_ricochet := 0.10
@export var chauffe_fusion := 0.12
## Sous la bascule, le canon refroidit tout seul (par seconde) ; au-dessus, il s'emballe tout seul.
@export var refroidit := 0.30
@export var emballe := 0.06
## En restant appuyé au-delà de la bascule.
@export var surcharge := 0.20
## Durée du blocage après une surchauffe.
@export var duree_surchauffe := 2.2
@export_subgroup("")
@export var recharge_frein := 3.0
@export_group("Confort")
@export_range(0.1, 3.0) var sensibilite := 1.0
@export var secousses := true

const TEMPS_CHARGE := 1.6         # secondes pour charger le canon, sans module
const RAYON := 0.36
const DEBOUT := 1.75
const BAISSE := 0.95
# load et non preload : ces scènes et ces scripts se citent en rond, et le premier lu se retrouverait sans son script
var PROJECTILE: PackedScene = load("res://scenes/projectile.tscn")

var energie := 100.0
var energie_max := 100.0
var resistance := 1.0             # part des dégâts reçue, réduite par les armures
var reprise_lacet := 0.0
var plaques := false              # armure trempée : le verre coupant ne blesse plus
var esquives_max := 1             # deux avec le module d'esquive
var elan := 0.0
var a_frein := false
var portails: Portails             # posé par la zone : Soren peut ouvrir des passages
var grappin: Grappin               # le fil des fileurs, une fois trouvé (scripts/grappin.gd)
var semelles: SemellesAimant       # pour marcher au plafond, sur le fer, une fois trouvées (scripts/semelles.gd)
var outil: Outil                   # posé par la zone : Ancre, Mémoire, Écho ou moteur du temps
var recharge := 0.0
var charge := 0.0                 # de 0 à 1 : la boule entre les pinces
var chaleur := 0.0                # la jauge du canon, de 0 à 1
var trempe := false                   # le canon trempé de la Souffleuse : il garde sa charge deux fois plus longtemps
var surchauffe := false           # il refroidit, plus aucun tir ne part
var armee := false                # une charge attend : le prochain appui la tire
var _porte_charge := false
var _depuis_tir := 9.0
var _bip_chaud := 0.0
var bas := false
var accroupi := false             # baissé exprès, à l'arrêt : il le reste jusqu'au prochain appui
var invulnerable := 0.0
var reprise := Vector3.ZERO
var reprise_envers := false       # on reprend la tête en bas, collé à une plaque
var tactile := Vector2.ZERO
var actif := true
var scan := false
var bottes := false               # Semelles de verre : surfer sur le verre et dans les pentes
var aimant := 3.5                 # distance à laquelle les gouttes d'énergie viennent
var paralysie := 0.0
var bruit := 0.0                  # un tir vient de partir : les pirates l'entendent
var a_eclats := false             # tir en éclats trouvé
## La double impulsion : un second saut, en l'air. Prise dans la grande serre des jardins des toits.
var a_impulsion := false
var a_blindage := false            # les bottes des Forges : la croûte de la braise le porte
var _impulse := false                 # déjà servie depuis le dernier appui
var a_fusion := false             # la Fusion, un crachat de métal blanc, pris dans la base de la Main Noire
var a_ricochet := false           # le Ricochet, un jeu des Oumé, pris au marché couvert
var a_percuteur := false          # le Percuteur, pris au Boutefeu
var ecoute := false               # scan audio : la visière entend la langue des Oumé
var secours := false              # réserve de secours : relève Soren une fois
var gourde := false               # gourde oumée : la réserve de secours se remplit à chaque point d'eau
var doublure := false             # doublure étanche des plongeurs pirates : l'eau glacée des Bassins ne chasse plus Soren
var lampe: Lampe                  # lampe frontale, dans les sous-sols seulement
var immersion := 0.0              # mètres d'eau au-dessus des pieds, posé par la zone
const BASCULE := 0.75             # au-dessus, la chaleur monte toute seule jusqu'à la surchauffe
const NOYE := 1.35                # au-delà, Soren a la tête sous l'eau : tout devient lent et léger
var arme := "normal"
var calme := false                # ni escalade ni course murale
var desarme := false              # pas encore de canon-bras (introduction)
var roulis_libre := 0.0           # inclinaison ajoutée à la caméra par une mise en scène
var verrou: Node3D = null        # la créature ciblée : la caméra reste sur elle
var tenu: ObjetLibre = null      # l'objet serré dans les pinces du canon
var objet_vise: ObjetLibre = null
var _ecart := Vector2.ZERO       # visée libre autour de la cible
var _cache := 0.0                # depuis quand la cible est masquée
var _tenu_v := Vector3.ZERO
var _tenu_p := Vector3.ZERO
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
var _balancement := 0.0
var _affaisse := 0.0
var _roulis := 0.0
var _secousse := 0.0
var _vent := 0.0
var _sonne := Vector2.ZERO         # la tête encore penchée par le dernier coup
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
@onready var canon: CanonBras = $Tete/Camera/Bras/Canon
@onready var noyau: Node3D = $Tete/Camera/Bras/Canon/Noyau
@onready var forme: CollisionShape3D = $Forme


func _ready() -> void:
	# la scène peut le poser tourné : c'est le regard qui prend l'angle, jamais le corps, sinon il marche de travers
	_lacet = rotation.y
	rotation = Vector3.ZERO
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
	if semelles and semelles.retourne():
		d = -d
	if verrou:
		# la caméra tient la cible : le doigt décale seulement la visée, un grand geste décroche
		_ecart -= d * sensibilite
		_lacet -= d.x * sensibilite
		_tangage = clampf(_tangage - d.y * sensibilite, -1.4, 1.4)
		if absf(_ecart.x) > 0.62 or absf(_ecart.y) > 0.50:
			liberer()
		return
	_lacet -= d.x * sensibilite
	_tangage = clampf(_tangage - d.y * sensibilite, -1.45, 1.45)


func orienter(lacet: float, tangage := 0.0) -> void:
	_lacet = lacet
	_tangage = tangage


## Déplacé d'un coup (portail) : la tête se place tout de suite, sans attendre la prochaine image, qui serait fausse.
func replacer(roulis := 0.0) -> void:
	roulis_libre = roulis
	if semelles:
		semelles.remettre(false)
	tete.position.y = _oeil - _affaisse
	tete.rotation = Vector3(0, _lacet, 0)
	camera.rotation = Vector3(_tangage, 0, _roulis + roulis_libre)
	reset_physics_interpolation()


func _souhait() -> Vector3:
	var v := Input.get_vector("gauche", "droite", "avancer", "reculer") + tactile
	if semelles and semelles.retourne():
		v.x = -v.x
	return (Basis(Vector3.UP, _lacet) * Vector3(v.x, 0, v.y)).limit_length(1.0)


func _avance() -> float:
	return Input.get_axis("reculer", "avancer") - tactile.y


func _physics_process(dt: float) -> void:
	if not actif:
		return
	_garder_dehors()
	if not a_l_envers():
		_se_degager(dt)
	_minuteurs(dt)
	_armes(dt)
	if not _escalade.is_empty():
		_grimper(dt)
		return
	var w := _souhait()
	if grappin and grappin.tient():
		_au_sol = false
		elan = minf(1.0, elan + 0.3 * dt)
		grappin.balancer(dt, w)
		_libre = global_position
		return
	if semelles:
		semelles.chercher(dt)
		if semelles.tient():
			semelles.marcher(dt, w)
			return
	var plat := Vector2(velocity.x, velocity.z)
	var vit := plat.length()
	_elan(dt, w, vit)
	var maxi := (vitesse_base + elan * vitesse_elan) * (0.12 if paralysie > 0.0 else 0.55 if prise else 1.0) * (0.66 if immersion > NOYE else 0.86 if immersion > 0.5 else 1.0)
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
			# baissé exprès, ou plafond trop bas pour se relever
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
		velocity.y -= (gravite_saut_court if velocity.y > 0.0 and not _saut_tenu and lance <= 0.0 else gravite) * dt * (0.30 if immersion > NOYE else 1.0)
	if immersion > NOYE and velocity.y < -5.0:
		velocity.y = move_toward(velocity.y, -5.0, 70.0 * dt)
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


## Un appui = une glissade. Rester appuyé ne la prolonge pas. À l'arrêt, il se baisse, et un nouvel appui le relève.
## Il fonce, glisse ou tombe de haut : les vases et les caissettes ne l'arrêtent pas.
func fonce() -> bool:
	return _glisse > 0.0 or _esquive > 0.0 or _surf or velocity.y < -9.0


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
	elif _demande_glisse > 0.0 and paralysie <= 0.0 and _au_sol and not _surf and _glisse <= 0.0:
		_demande_glisse = 0.0
		if not bas:
			bas = true
			accroupi = true
			Sons.jouer("pas_mur", -20.0, 0.7)
		else:
			# relevé, sauf si le plafond l'en empêche : il se relèvera en sortant
			accroupi = not accroupi
	if bas:
		_glisse -= dt
		if _glisse <= 0.0 and not accroupi and not _plafond_bas():
			bas = false
			_pause_glisse = pause_glisse
	else:
		accroupi = false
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


## Peut-on se hisser là ? Une colonne creuse n'arrête que ce qui vient de dehors : la place peut sembler libre à l'intérieur.
## On regarde donc aussi, depuis Soren, si rien ne barre le chemin.
func _passe(but: Vector3) -> bool:
	if _occupe(but, BAISSE):
		return false
	var d := Vector3(but.x - global_position.x, 0, but.z - global_position.z)
	for h: float in [0.35, 0.8]:
		var a := Vector3(global_position.x, but.y + h, global_position.z)
		var r := _rayon(a, a + d + d.normalized() * 0.15)
		if not r.is_empty() and r.normal.y < 0.6:
			return false
	return true


var _libre := Vector3.INF


## Soren ne traverse jamais la pierre : si son dernier pas a franchi une paroi, il revient d'où il vient.
func _garder_dehors() -> void:
	var d := global_position.distance_to(_libre)
	if d > 0.002 and d < 1.2 and _escalade.is_empty():
		var h := Vector3(0, 0.55, 0)
		var r := _rayon(_libre + h, global_position + h)
		if not r.is_empty() and r.collider is StaticBody3D and not r.collider is AnimatableBody3D:
			global_position = _libre
			velocity = velocity.slide(r.normal)
	elif d >= 3.0:
		_surs.clear()
	_libre = global_position


var _surs: Array[Vector3] = []      # les derniers endroits où il marchait librement
var _t_sur := 0.0
var _repere_fixe := Vector3.INF
var _fixe := 0.0
var _essais := 0
var _cap_essai := Vector3.ZERO


## Devant une porte qui s'ouvre : il pousse le stick, mais il n'est pas coincé.
func patienter() -> void:
	_fixe = 0.0
	_essais = 0


## Coincé dans une fente : il pousse le stick, il ne bouge plus et il ne tient sur rien (ou il a essayé de partir
## dans plusieurs sens). Il revient alors là où il marchait juste avant.
func _se_degager(dt: float) -> void:
	_t_sur -= dt
	if global_position.distance_to(_repere_fixe) > 0.4 or not _escalade.is_empty() or _mur != Vector3.ZERO or prise or paralysie > 0.0:
		_repere_fixe = global_position
		_fixe = 0.0
		_essais = 0
		if _au_sol and _t_sur <= 0.0 and not bas and get_floor_normal().y > 0.8 and get_platform_velocity().length() < 0.05 and not _occupe(global_position, DEBOUT):
			_t_sur = 0.3
			_surs.append(global_position)
			if _surs.size() > 12:
				_surs.pop_front()
		return
	var w := _souhait()
	if w.length() > 0.5:
		_fixe += dt
		if _cap_essai == Vector3.ZERO or w.normalized().dot(_cap_essai) < -0.2:
			_cap_essai = w.normalized()
			_essais += 1
	if _tampon > 0.13:
		_essais += 1
	if _fixe < (0.8 if not _au_sol else 1.8) or (_au_sol and _essais < 4):
		return
	_fixe = 0.0
	while not _surs.is_empty():
		var p: Vector3 = _surs.pop_back()
		if p.distance_to(global_position) > 1.2 and not _occupe(p, DEBOUT):
			global_position = p + Vector3(0, 0.05, 0)
			velocity = Vector3.ZERO
			_libre = global_position
			reset_physics_interpolation()
			return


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
	if _regard_repos <= 0.0 and vit > 9.0 and verrou == null:
		var k := 1.0 - exp(-2.6 * dt)
		_lacet = lerp_angle(_lacet, atan2(-h.x, -h.z), k)
		_tangage = lerpf(_tangage, -0.10, k)


func surfe() -> bool:
	return _surf


# --- grappin -----------------------------------------------------------------
## Le Ricochet, et le pointillé qui montre ses rebonds.
func donner_ricochet() -> void:
	a_ricochet = true
	if get_node_or_null("ViseeRicochet") == null:
		var v := ViseeRicochet.new()
		v.name = "ViseeRicochet"
		v.j = self
		add_child(v)


func donner_semelles() -> void:
	if semelles == null:
		semelles = SemellesAimant.new()
		semelles.name = "Semelles"
		add_child(semelles)


## Collé au plafond, la tête en bas.
func a_l_envers() -> bool:
	return semelles != null and semelles.tient()


func donner_grappin() -> void:
	if grappin == null:
		grappin = Grappin.new()
		grappin.name = "Grappin"
		add_child(grappin)


## Le fil vient de prendre : tout le reste s'arrête.
func accrocher_fil() -> void:
	if semelles:
		semelles.lacher()
	_mur = Vector3.ZERO
	_escalade = {}
	_surf = false
	_glisse = 0.0
	_esquive = 0.0
	_tampon = 0.0
	bas = false
	accroupi = false
	_hauteur(DEBOUT)
	liberer(false)


## Le fil est lâché : Soren peut de nouveau courir sur les murs, rebondir, esquiver.
func lacher_fil(pousse: bool) -> void:
	_tampon = 0.0
	_coyote = 0.0
	_au_sol = false
	_dernier_mur = Vector3.ZERO
	_meme_mur = false
	_accroches = 0
	_rebonds = 0
	_esquives = esquives_max
	if pousse:
		# comme sur une toile : l'élan n'est pas écourté si on ne garde pas Saut appuyé
		_saut_tenu = true
		lance = maxf(0.0, velocity.y / gravite)
		_sourd = 0.10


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
	_impulse = false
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


var _bondit := false                  # en l'air parce qu'il a sauté, et pas parce qu'il est tombé


func _sauter() -> void:
	if _tampon <= 0.0:
		return
	if _mur != Vector3.ZERO or (_grace_mur > 0.0 and not _au_sol):
		velocity += _dernier_mur * 6.4
		velocity.y = 8.6
		_bondit = true
		_sourd = 0.25
		_mur = Vector3.ZERO
		_grace_mur = 0.0
		_tampon = 0.0
		Sons.jouer("saut", -10.0, 1.2)
	elif (_au_sol or _coyote > 0.0) and not (bas and _plafond_bas()):
		velocity.y = force_saut
		_bondit = true
		_au_sol = false
		_coyote = 0.0
		_tampon = 0.0
		bas = false
		accroupi = false
		Sons.jouer("saut", -12.0)
	else:
		_rebondir()


## Saut d'un mur vers celui d'en face. Jamais deux fois de suite sur le même :
## il faut deux murs proches pour grimper. Le joystick n'est pas nécessaire.
func _rebondir() -> void:
	if _esquive > 0.0:
		return
	if _rebonds >= rebonds_max:
		_impulser()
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
	if mieux == Vector3.ZERO or a_impulsion and not _impulse and dmin > 9.0 and _souhait().dot(-mieux) > 0.3:
		# pas de mur, ou un mur seul qu'il pousse devant lui : il monte au lieu de s'en écarter
		_impulser()
		return
	_impulse = false
	var long := velocity - mieux * velocity.dot(mieux)
	_bondit = true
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


## Le second saut : il repart vers le haut, et du côté où l'on pousse. Une fois, jusqu'au prochain appui.
func _impulser() -> void:
	if not a_impulsion or _impulse or _au_sol or paralysie > 0.0:
		return
	_impulse = true
	_bondit = true
	_tampon = 0.0
	_sourd = 0.15
	_saut_tenu = true
	velocity.y = 8.9
	var w := _souhait()
	if w.length() > 0.2:
		var v := Vector2(velocity.x, velocity.z)
		v = v.lerp(Vector2(w.x, w.z).normalized() * maxf(v.length(), 8.5), 0.7)
		velocity.x = v.x
		velocity.z = v.y
	Sons.jouer("saut", -7.0, 1.45)
	Sons.jouer("dash", -12.0, 1.5)
	Effets.ici(self).gerbe(global_position, Vector3.DOWN, Color(0.62, 0.86, 1.0), 16, 5.5, 75.0, 0.06, 0.35)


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
		_bondit = false
		_impulse = false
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
	if calme or (_surf and _coulee and _au_sol):
		# lancé sur du verre, il longe la paroi : il ne s'y agrippe pas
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
		if _passe(but):
			break
		r = {}
	if _au_sol and (r.is_empty() or monte < 0.05):
		# un petit muret mince : on l'enjambe
		var h := global_position - n * (RAYON + 0.12) + Vector3(0, 0.9, 0)
		r = _rayon(h, h - Vector3(0, 0.85, 0))
		if not r.is_empty() and r.normal.y > 0.7:
			monte = r.position.y - global_position.y
			but = Vector3(global_position.x, r.position.y + 0.02, global_position.z) - n * 0.75
			if not _passe(but):
				r = {}
	if not _au_sol and r.is_empty() and _bondit:
		# le garde-corps d'un toit : on passe par-dessus, et on retombe derrière
		for e: float in [0.12, 0.28, 0.85]:
			var h := global_position - n * (RAYON + e) + Vector3(0, 2.45, 0)
			var q := _rayon(h, h - Vector3(0, 2.4, 0))
			if q.is_empty() or q.normal.y < 0.7:
				continue
			# trop mince pour qu'un rayon le trouve : on le devine, on passe un peu plus haut
			var plus := 0.02 if e < 0.8 else 0.55
			but = Vector3(global_position.x, q.position.y + plus, global_position.z) - n * maxf(1.05, RAYON + e)
			if _passe(but):
				r = q
				monte = but.y - global_position.y
				break
	if r.is_empty() or (r.collider.is_in_group("lisse") and not (_surf and r.collider.is_in_group("piste"))):
		return
	# un mur qui continue au-dessus, ou un plafond entre les deux : ce rebord-là est de l'autre côté
	var haut := Vector3(global_position.x, but.y + 1.25, global_position.z)
	if monte > 0.5 and (not _rayon(haut, but + Vector3(0, 1.25, 0)).is_empty() or not _rayon(global_position + Vector3(0, 0.9, 0), haut).is_empty()):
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
	if Input.is_action_just_pressed("portail"):
		tirer_portail()
	if Input.is_action_just_pressed("cibler"):
		cibler_au_viseur()
	if Input.is_action_just_pressed("arme"):
		changer_arme()
	# relâche aussi quand l'appui a été perdu (fenêtre quittée, par exemple)
	if _tenu and not tir_tactile and not Input.is_action_pressed("tirer"):
		relacher()
	_chauffer(dt)
	Sons.charge.volume_db = linear_to_db(maxf(0.0001, charge * (0.10 if _tenu else 0.035)))
	Sons.charge.pitch_scale = 0.8 + charge * 0.8 + 0.5 * maxf(0.0, chaleur - BASCULE) / (1.0 - BASCULE)


## La jauge unique du canon. Tirer en rafale et rester appuyé la font monter. Sous la bascule, elle redescend toute seule ;
## au-dessus, elle s'emballe : il faut tirer la charge ou la dépenser dans un pouvoir oumé, sinon le canon surchauffe.
func _chauffer(dt: float) -> void:
	_depuis_tir += dt
	if surchauffe:
		chaleur = maxf(0.0, chaleur - dt / (duree_surchauffe * (0.6 if trempe else 1.0)))
		charge = 0.0
		if chaleur <= 0.0:
			surchauffe = false
			canon.claquer()
			Sons.jouer("pince", -10.0, 1.3)
		return
	if not actif or scan:
		return
	if tenu:
		chaleur = maxf(0.0, chaleur - refroidit * dt)
	elif _tenu:
		_temps_tenu += dt
		if _temps_tenu > 0.2:
			_porte_charge = true
			chaleur += dt * (BASCULE / temps_charge if chaleur < BASCULE else surcharge * (0.5 if trempe else 1.0))
	elif chaleur >= BASCULE:
		chaleur += emballe * (0.5 if trempe else 1.0) * dt
	elif _porte_charge or _depuis_tir > 0.22:
		chaleur = maxf(0.0, chaleur - refroidit * dt)
	# à la bascule, la charge est prête. Un canon brûlant qu'on laisse souffler un instant en garde une aussi
	if chaleur >= BASCULE and not tenu and (_porte_charge or _depuis_tir > 0.28):
		if not armee:
			_conseiller("charge", "Canon chargé : relâche, puis un nouvel appui tire." + (" Tes pouvoirs s'en servent aussi." if a_frein or outil or portails else ""))
		armee = true
		_porte_charge = true
	elif chaleur < BASCULE - 0.05:
		armee = false
	if chaleur < 0.04:
		_porte_charge = false
	charge = move_toward(charge, clampf(chaleur / BASCULE, 0.0, 1.0) if _porte_charge else 0.0, dt * 7.0)
	if chaleur >= BASCULE:
		# un bip à la bascule, puis de plus en plus pressés en approchant de la surchauffe
		_bip_chaud -= dt
		if _bip_chaud <= 0.0:
			var k := (chaleur - BASCULE) / (1.0 - BASCULE)
			_bip_chaud = lerpf(0.65, 0.11, smoothstep(0.15, 0.80, k))
			Sons.jouer("bip", -15.0 + 4.0 * k, 1.5 + 0.35 * k)
	else:
		_bip_chaud = 0.0
	if chaleur >= 1.0:
		_surchauffer()


func _surchauffer() -> void:
	chaleur = 1.0
	surchauffe = true
	armee = false
	_porte_charge = false
	_tenu = false
	_secousse = maxf(_secousse, 0.22)
	canon.surchauffer()
	Sons.jouer("vapeur", -9.0, 1.1)
	Sons.jouer("coupure", -13.0, 1.5)
	Ouie.faire(self, global_position, 0.6)
	en_surchauffe.emit()
	_conseiller("surchauffe", "Surchauffe : le canon refroidit. Tire ta charge avant, ou dépense-la dans un pouvoir.")


## Toute technologie oumée se nourrit de la charge du canon, et la dépense en entier. Rend faux, et le dit, si rien n'est chargé.
func depenser_charge(qui: String) -> bool:
	if not armee:
		Sons.jouer("pince", -10.0, 0.6)
		message.emit("%s besoin d'un canon chargé : garde Tir appuyé jusqu'au bip." % qui, 2.2)
		return false
	armee = false
	_porte_charge = false
	charge = 0.0
	chaleur = maxf(0.08, chaleur - 0.65)
	_depuis_tir = 0.0
	return true


## Un bloc de passage revenu dans le canon y rapporte sa charge.
func rendre_charge() -> void:
	if surchauffe or tenu:
		return
	chaleur = maxf(chaleur, BASCULE + 0.01)
	armee = true
	_porte_charge = true


func presser() -> void:
	if tenu:
		lancer_objet()
		return
	if scan or _tenu or not actif or desarme:
		return
	if surchauffe:
		Sons.jouer("pince", -12.0, 0.6)
		return
	_tenu = true
	_temps_tenu = 0.0
	if armee:
		# la charge part, et emporte presque toute la chaleur
		armee = false
		_porte_charge = false
		charge = 0.0
		chaleur = maxf(0.08, chaleur - 0.65)
		_depuis_tir = 0.0
		if arme == "eclats":
			_cadence = 0.55
			_gerbe(true)
		elif arme == "percuteur":
			_cadence = 0.8
			_tirer("percuteur_fort")
		elif arme == "ricochet":
			_cadence = 0.35
			_tirer("ricochet_fort")
		elif arme == "fusion":
			_cadence = 0.5
			_tirer("fusion_forte")
		else:
			_cadence = 0.2
			_tirer("charge")
	elif _cadence <= 0.0:
		_depuis_tir = 0.0
		if arme == "eclats":
			_cadence = 0.55
			chaleur += chauffe_eclats
			_gerbe(false)
		elif arme == "percuteur":
			_cadence = 0.7
			chaleur += chauffe_percuteur
			_tirer("percuteur")
		elif arme == "ricochet":
			_cadence = 0.34
			chaleur += chauffe_ricochet
			_tirer("ricochet")
		elif arme == "fusion":
			_cadence = 0.30
			chaleur += chauffe_fusion
			_tirer("fusion")
		else:
			_cadence = 0.13
			chaleur += chauffe_tir
			_tirer("normal")


## Relâcher ne tire pas : la charge reste dans le canon.
func relacher() -> void:
	_tenu = false


func tirer_portail() -> void:
	if tenu:
		poser_objet()
	elif portails and not scan and actif and (outil == null or portails.vise):
		portails.tirer()          # avec l'Ancre en plus : le bloc part seulement vers la pierre claire
	elif outil and not scan and actif:
		outil.utiliser()


func tirer_frein() -> void:
	if tenu:
		poser_objet()
		return
	if (portails or outil) and not a_frein:
		tirer_portail()           # tant qu'il n'a pas le Frein, le même bouton suffit
		return
	if not a_frein or recharge > 0.0 or scan or not actif:
		return
	if not depenser_charge("Le Frein a"):
		return
	recharge = recharge_frein
	_tirer("frein")


## Ennemi le plus proche du viseur, pour l'aide à la visée.
func cible(angle_max: float) -> Node3D:
	var f := -camera.global_basis.z
	# une cible verrouillée passe avant les autres, sauf si elle se vise au détail (plaques, point faible)
	if verrou and is_instance_valid(verrou) and verrou.is_in_group("cibles") and verrou.get("visee_fine") != true and _ecart.length() < 0.16:
		return verrou
	var mieux: Node3D = null
	for c in get_tree().get_nodes_in_group("cibles"):
		var p: Vector3 = c.centre()
		var d := p - camera.global_position
		var a := d.angle_to(f)
		# certaines cibles se visent presque sans aide
		var aide = c.get("aide_max")
		if aide != null and a > aide:
			continue
		# pas d'aide vers ce qu'un mur cache : le tir partirait de travers
		if d.length() < 75.0 and a < angle_max and _en_vue(c, p, _rayon_cible(c)):
			angle_max = a
			mieux = c
	return mieux


## D'où part un tir, et vers où. Au travers d'un portail, on vise ce qu'on voit de l'autre côté : la ligne reste droite.
const VISE := 1 | 4 | ObjetLibre.COUCHE | Cassables.COUCHE


func _ligne_de_tir(aide: float) -> Array:
	var b := camera.global_basis
	var oeil := camera.global_position
	var o := oeil + b * Vector3(0.26, -0.2, -0.7)
	if portails and is_instance_valid(portails):
		var v: Dictionary = portails.vise_au_travers(camera.global_transform, aide, VISE)
		if not v.is_empty():
			# tout au bord de l'ouverture, le canon est de trop : le tir part de l'œil
			return [o if portails._entre(v.portail, o, v.but) else oeil - b.z * 0.2, v.but, true]
	var but := oeil - b.z * 60.0
	var c := cible(aide)
	if c:
		but = c.centre()
	else:
		var r := _rayon(oeil, but, VISE)
		if not r.is_empty():
			but = r.position
		if DisplayServer.is_touchscreen_available() and (r.is_empty() or r.collider is Terrain or r.collider is Roche or r.collider is Bloc):
			# au doigt, on vise à peu près : un vase tout près de la mire attire le tir
			for k: Cassables in get_tree().get_nodes_in_group("cassables"):
				var v := k.viser(oeil, -b.z, minf(24.0, oeil.distance_to(but) + 0.6), 0.03)
				if v != Vector3.INF:
					but = v
	return [o, but, c != null]


## Passe d'une forme de tir à l'autre.
func changer_arme() -> void:
	var l := ["normal"]
	if a_eclats:
		l.append("eclats")
	if a_percuteur:
		l.append("percuteur")
	if a_ricochet:
		l.append("ricochet")
	if a_fusion:
		l.append("fusion")
	if l.size() < 2:
		return
	arme = l[(l.find(arme) + 1) % l.size()]
	_tenu = false
	Sons.jouer("pince", -10.0, 1.4)
	message.emit({"eclats": "Tir en éclats", "percuteur": "Percuteur", "ricochet": "Ricochet", "fusion": "Fusion"}.get(arme, "Tir précis"), 1.2)


## Tir en éclats : une gerbe large et courte.
func _gerbe(forte: bool) -> void:
	bruit = 0.4
	Ouie.faire(self, global_position, 0.75 if forte else 0.6)
	var b := camera.global_basis
	var l := _ligne_de_tir(0.17 if DisplayServer.is_touchscreen_available() else 0.06)
	var o: Vector3 = l[0]
	var axe: Vector3 = (l[1] - o).normalized() if l[2] and o.distance_to(l[1]) < 18.0 else -b.z
	for i in (14 if forte else 8):
		var a := randf() * TAU
		var r := sqrt(randf()) * (0.10 if forte else 0.12)
		var p: Projectile = PROJECTILE.instantiate()
		get_parent().add_child(p)
		p.lancer(o, (axe + b.x * cos(a) * r + b.y * sin(a) * r).normalized(), "eclats_forts" if forte else "eclats")
		tire.emit(p.genre, o, (axe + b.x * cos(a) * r + b.y * sin(a) * r).normalized())
		p.depuis(camera, camera.global_transform.affine_inverse() * noyau.global_position)
	canon.tir("eclats_forts" if forte else "eclats")
	_secousse = maxf(_secousse, 0.14)
	Sons.jouer("eclats", -5.0, 0.8 if forte else 1.0)


func _tirer(genre: String) -> void:
	bruit = 0.4
	Ouie.faire(self, global_position, {"normal": 0.5, "charge": 0.75, "frein": 0.4, "percuteur": 0.8, "percuteur_fort": 0.9, "ricochet": 0.35, "ricochet_fort": 0.55, "fusion": 0.10, "fusion_forte": 0.16}[genre])
	var l := _ligne_de_tir(0.17 if DisplayServer.is_touchscreen_available() else 0.045)
	var o: Vector3 = l[0]
	var but: Vector3 = l[1]
	var p: Projectile = PROJECTILE.instantiate()
	get_parent().add_child(p)
	p.lancer(o, (but - o).normalized(), genre)
	tire.emit(genre, o, (but - o).normalized())
	p.depuis(camera, camera.global_transform.affine_inverse() * noyau.global_position)
	canon.tir(genre)
	if genre.begins_with("fusion"):
		# presque rien : un chuintement
		Sons.jouer("fusion", -11.0 if genre == "fusion" else -7.0, randf_range(0.95, 1.08) * (1.0 if genre == "fusion" else 0.75))
	elif genre.begins_with("percuteur"):
		# un coup de piston : sourd, avec le claquement du métal, et Soren recule d'un demi-pas
		Sons.jouer("tir_charge", -5.0, 0.62)
		Sons.jouer("claque", -9.0, 0.7)
		_secousse = maxf(_secousse, 0.2)
		if au_sol():
			velocity += camera.global_basis.z * Vector3(1, 0, 1) * (3.0 if genre == "percuteur" else 4.5)
	else:
		Sons.jouer({"charge": "tir_charge", "frein": "frein", "ricochet_fort": "tir_charge"}.get(genre, "tir"), -12.0 if genre in ["normal", "ricochet"] else -5.0, 1.45 if genre.begins_with("ricochet") else 1.0)
	if genre == "charge":
		_secousse = 0.12


# --- ciblage et prise -----------------------------------------------------------
const PORTEE_VERROU := 60.0
const PORTEE_PRISE := 9.0


## Un doigt touche l'écran, à la place p : une créature se verrouille, un objet proche s'attrape.
## Rend vrai si quelque chose a répondu.
func toucher_ecran(p: Vector2, marge := 58.0) -> bool:
	if not actif or calme or not is_inside_tree():
		return false
	if grappin and grappin.toucher(p):
		return true
	if tenu and camera.unproject_position(tenu.global_position).distance_to(p) < 150.0:
		poser_objet()
		return true
	var mieux: Node3D = null
	var dmin := INF
	for n: Node3D in _touchables():
		var c: Vector3 = n.centre()
		var d := camera.global_position.distance_to(c)
		if camera.is_position_behind(c) or d > (PORTEE_PRISE if n is ObjetLibre else PORTEE_VERROU):
			continue
		var gros := _rayon_cible(n)
		var px := gros / maxf(d, 0.5) * get_viewport().get_visible_rect().size.y * 0.62 + marge
		var e := camera.unproject_position(c).distance_to(p)
		if e > px or n != verrou and not _en_vue(n, c, gros):
			continue
		# à égalité, le plus proche du doigt, puis le plus près de Soren
		var note := e / px + d * 0.006
		if note < dmin:
			dmin = note
			mieux = n
	if mieux == null:
		return false
	if mieux is ObjetLibre:
		attraper(mieux)
	elif mieux == verrou:
		liberer()
	else:
		verrouiller(mieux)
	return true


## À la souris et à la manette : ce qui est le plus près du viseur.
func cibler_au_viseur() -> void:
	if verrou:
		liberer()
	elif tenu:
		poser_objet()
	else:
		toucher_ecran(get_viewport().get_visible_rect().size / 2.0, 150.0)


func _touchables() -> Array:
	var l := get_tree().get_nodes_in_group("cibles") + get_tree().get_nodes_in_group("agrippables")
	for n in get_tree().get_nodes_in_group("scannables"):
		if not n in l:
			l.append(n)
	return l.filter(func(n): return n is Node3D and n != tenu and n.is_visible_in_tree() and n.has_method("centre") and not (n.has_method("fiche") and n.fiche().is_empty()))


func _rayon_cible(n: Node) -> float:
	var r = n.get("rayon_cible")
	return r if r != null else (n as ObjetLibre).rayon if n is ObjetLibre else 1.0


func _en_vue(n: Node, c: Vector3, gros: float) -> bool:
	var o := camera.global_position
	var r := _rayon(o, c)
	return r.is_empty() or r.collider == n or r.position.distance_to(c) < gros + 0.6


func verrouiller(n: Node3D) -> void:
	verrou = n
	_ecart = Vector2.ZERO
	_cache = 0.0
	Sons.jouer("bip", -9.0, 1.25)


func liberer(son := true) -> void:
	if verrou and son:
		Sons.jouer("bip", -14.0, 0.8)
	verrou = null
	_ecart = Vector2.ZERO


## La caméra tourne d'elle-même vers la cible. Le joystick fait alors tourner autour d'elle.
func _suivre_verrou(dt: float) -> void:
	if verrou == null:
		return
	if not is_instance_valid(verrou) or verrou.is_queued_for_deletion() or not verrou.is_inside_tree() or not verrou.is_visible_in_tree() or (verrou.has_method("fiche") and verrou.fiche().is_empty()) or (verrou.get("vie") != null and verrou.vie <= 0.0):
		verrou = null
		_ecart = Vector2.ZERO
		return
	var c: Vector3 = verrou.centre()
	var d := c - camera.global_position
	_cache = 0.0 if _en_vue(verrou, c, _rayon_cible(verrou)) else _cache + dt
	if d.length() > PORTEE_VERROU * 1.2 or _cache > 1.8 or not actif:
		liberer()
		return
	if _regard_repos <= 0.0:
		_ecart = _ecart.move_toward(Vector2.ZERO, dt * 0.35)
	var plat := Vector2(d.x, d.z).length()
	if plat < 0.6:
		return
	var k := 1.0 - exp(-13.0 * dt)
	_lacet = lerp_angle(_lacet, atan2(-d.x, -d.z) + _ecart.x, k)
	_tangage = lerpf(_tangage, clampf(atan2(d.y, plat) + _ecart.y, -1.4, 1.4), k)


## Ce que les pinces pourraient saisir, droit devant : elles s'ouvrent d'avance. Sert aussi aux conseils.
var _t_reperer := 0.0
static var _conseils := {}


func _reperer(dt: float) -> void:
	_t_reperer -= dt
	if _t_reperer > 0.0:
		return
	_t_reperer = 0.12
	objet_vise = null
	if tenu or scan or calme or not actif or desarme:
		return
	var f := -camera.global_basis.z
	var mieux := 0.90
	for o in get_tree().get_nodes_in_group("agrippables"):
		var v: Vector3 = o.global_position - camera.global_position
		var c := v.normalized().dot(f)
		if v.length() < 6.0 and c > mieux and _en_vue(o, o.global_position, o.rayon):
			mieux = c
			objet_vise = o
	if objet_vise:
		_conseiller("prise", "Touche l'objet : les pinces l'attrapent." if DisplayServer.is_touchscreen_available() else "Clic du milieu : attraper l'objet.")
	if verrou == null and not _conseils.has("cible"):
		var e := cible(0.35)
		if e and camera.global_position.distance_to(e.centre()) < 22.0:
			_conseiller("cible", "Touche un ennemi : la caméra reste sur lui." if DisplayServer.is_touchscreen_available() else "Clic du milieu : cibler un ennemi.")


func _conseiller(cle: String, texte: String) -> void:
	if not _conseils.has(cle):
		_conseils[cle] = true
		indice(texte, 3.5)


## Un indice ne s'affiche qu'une fois par partie : la région retient ceux qui ont été lus. Rend vrai s'il vient de paraître.
func indice(texte: String, duree := 4.5) -> bool:
	var r := get_parent()
	if r and r.has_method("a_lire") and not r.a_lire(texte):
		return false
	message.emit(texte, duree)
	return true


## Les pinces attirent l'objet et le serrent.
func attraper(o: ObjetLibre) -> void:
	if tenu or desarme or scan:
		return
	_tenu = false
	charge = 0.0
	armee = false
	_porte_charge = false
	tenu = o
	_tenu_v = Vector3.ZERO
	_tenu_p = o.global_position
	o.saisir()
	Sons.jouer("pince", -8.0, 1.1)
	Sons.jouer("saisie", -14.0)
	var e := Effets.ici(self)
	e.gerbe(o.global_position, (noyau.global_position - o.global_position).normalized(), Color(1, 0.8, 0.5), 9, 7.0, 40.0, 0.04, 0.3)
	e.fumee(o.global_position - Vector3(0, o.rayon, 0), Vector3.UP, 3, 0.35, 0.9, 0.7)
	message.emit("Tir : lancer.  %s : reposer." % ("Touche l'objet" if DisplayServer.is_touchscreen_available() else "Clic du milieu"), 2.2)


func _porter(dt: float) -> void:
	if tenu == null:
		return
	if not is_instance_valid(tenu) or tenu.is_queued_for_deletion():
		tenu = null
		return
	# le bras est dessiné en réduction près de l'œil. On calcule en vraie grandeur, puis on réduit :
	# vu de la caméra, rien ne change, et l'objet n'entre pas dans les murs
	var cam := camera.global_transform
	var bras: Node3D = $Tete/Camera/Bras
	var k := bras.scale.x
	var but: Vector3 = cam * (bras.transform.affine_inverse() * (cam.affine_inverse() * noyau.global_position) + Vector3(0.0, 0.0, -0.10 - tenu.rayon * 0.80))
	_tenu_p += velocity * dt
	var ecart: Vector3 = but - _tenu_p
	if ecart.length() > 0.5:
		# il arrive, tiré par les pinces
		_tenu_p += ecart * (1.0 - exp(-13.0 * dt))
	else:
		# il suit avec un peu de retard, comme un vrai poids
		_tenu_v += (ecart * 420.0 - _tenu_v * 30.0) * minf(dt, 0.02)
		_tenu_p = but - (but - _tenu_p - _tenu_v * minf(dt, 0.02)).limit_length(0.12)
	tenu.reduire(k)
	tenu.global_position = cam.origin + (_tenu_p - cam.origin) * k
	tenu.global_basis = Basis(tenu.global_basis.get_rotation_quaternion().slerp(cam.basis.get_rotation_quaternion() * Quaternion(Vector3(1, 0.4, 0).normalized(), 0.35), 1.0 - exp(-7.0 * dt)))


func lancer_objet() -> void:
	var o := tenu
	tenu = null
	var b := camera.global_basis
	var but := camera.global_position - b.z * 40.0
	var c := cible(0.2)
	if c:
		but = c.centre()
	# pas à travers un mur : on repart de devant les yeux
	# il part de devant les yeux, comme les tirs, et on le voit quitter la main
	var vu := _degager(o)
	var depart := camera.global_position - b.z * 1.1
	var mur := _rayon(camera.global_position, depart - b.z * o.rayon)
	if not mur.is_empty():
		depart = camera.global_position - b.z * maxf(0.0, camera.global_position.distance_to(mur.position) - o.rayon * 1.2)
	o.global_position = depart
	# sur une cible, la cloche est calculée ; sinon on jette droit devant, un peu vers le haut
	var t := maxf(0.08, depart.distance_to(but) / 25.0)
	if c:
		o.lacher((but - depart) / t + Vector3(0, 0.5 * o.gravity_scale * float(ProjectSettings.get_setting("physics/3d/default_gravity")) * t, 0), true)
		o.vers = c
	else:
		o.lacher((but - depart).normalized() * 25.0 + velocity * 0.6 + Vector3(0, 1.2, 0), true)
	o.decaler(vu - depart)
	canon.tir("lancer")
	_cadence = 0.35
	bruit = 0.4
	Sons.jouer("dash", -6.0, 0.8)
	Sons.jouer("pince", -6.0, 1.5)


## L'objet quitte la main là où on le voit, sauf si un mur est entre deux.
func _degager(o: ObjetLibre) -> Vector3:
	var c := camera.global_position
	var v := (_tenu_p - c).limit_length(1.4)
	var r := _rayon(c, c + v + v.normalized() * o.rayon)
	return c + v if r.is_empty() else c + v.normalized() * maxf(0.0, c.distance_to(r.position) - o.rayon * 1.1)


func poser_objet() -> void:
	var o := tenu
	tenu = null
	o.global_position = _degager(o)
	o.lacher(velocity * 0.5 - camera.global_basis.z * 1.5)
	canon.claquer()
	Sons.jouer("pince", -10.0, 0.9)


# --- dégâts --------------------------------------------------------------------
## origine : ce qui l'a frappé, et qui le repousse. venu_de : seulement d'où vient le coup, pour la visière.
func blesser(n: float, origine := Vector3.INF, venu_de := Vector3.INF) -> void:
	if invulnerable > 0.0 or not actif:
		return
	energie -= n * resistance
	invulnerable = 0.7
	_secousse = 0.35
	_encaisser(n * resistance / energie_max, venu_de if venu_de != Vector3.INF else origine)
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
		message.emit("La gourde te relève. Remplis-la au prochain point d'eau." if gourde else "La réserve de secours te relève. Elle est vide, maintenant.", 4.0)
		return
	if energie <= 0.0:
		energie = energie_max
		reapparaitre("Armure à zéro. Reprise au dernier repère.")


## La tête part du côté opposé au coup, et la visière le montre.
func _encaisser(part: float, de: Vector3) -> void:
	var ou := Vector2.ZERO
	if de != Vector3.INF:
		var l := Basis(Vector3.UP, _lacet).inverse() * (de - global_position)
		ou = Vector2(-l.x if semelles and semelles.retourne() else l.x, l.z).normalized()
	var f := clampf(0.45 + part * 3.0 + 0.5 * (1.0 - energie / energie_max), 0.45, 1.5)
	_sonne = Vector2(ou.y * 0.035 - 0.012, ou.x * 0.085 if ou != Vector2.ZERO else randf_range(-0.05, 0.05)) * f
	touche.emit(part, ou)


## Un point d'eau : la gourde se remplit toute seule.
func puiser() -> void:
	if not gourde or secours:
		return
	secours = true
	Sons.jouer("energie", -8.0, 1.2)
	message.emit("La gourde se remplit.", 2.5)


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
	accroupi = false
	_surf = false
	liberer(false)
	if tenu:
		poser_objet()
	paralysie = 0.0
	if prise:
		prise.decrocher()
	elan = 0.0
	charge = 0.0
	chaleur = 0.0
	surchauffe = false
	armee = false
	_porte_charge = false
	_tenu = false
	invulnerable = 1.2
	if semelles:
		semelles.remettre(reprise_envers)
	mort.emit()
	if texte != "":
		message.emit(texte, 3.5)


# --- caméra --------------------------------------------------------------------
func _process(dt: float) -> void:
	var vit := Vector2(velocity.x, velocity.z).length()
	var k := 1.0 - exp(-10.0 * dt)
	_oeil = lerpf(_oeil, 0.68 if bas else 1.35 if _surf else 1.6, 1.0 - exp(-14.0 * dt))
	_affaisse = lerpf(_affaisse, 0.0, k)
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
	var retourne := semelles.vue() if semelles else 0.0
	if retourne > 0.0:
		tete.position.y = lerpf(tete.position.y, DEBOUT - tete.position.y, retourne)
	_suivre_verrou(dt)
	tete.rotation = Vector3(0, _lacet, 0)
	camera.position.x = cos(_balancement) * 0.035 * ampl
	_sonne = _sonne.lerp(Vector2.ZERO, 1.0 - exp(-9.0 * dt))
	var son := _sonne if secousses else Vector2.ZERO
	camera.rotation = Vector3(_tangage - monte * 0.1 - son.x, 0, _roulis + roulis_libre + son.y + (semelles.roulis() if semelles else 0.0))
	camera.fov = lerpf(camera.fov, 78.0 + 15.0 * clampf((vit - 7.0) / 7.0, 0.0, 1.0) + 9.0 * clampf((vit - 15.0) / 11.0, 0.0, 1.0), 1.0 - exp(-6.0 * dt))
	if tenu and not is_instance_valid(tenu):
		tenu = null
	_reperer(dt)
	canon.animer(dt, Vector3(0.33 + cos(_balancement) * 0.014 * ampl, -0.29 + absf(sin(_balancement)) * 0.02 * ampl - _affaisse * 0.25 - (0.3 if scan else 0.0) - monte * 0.12, -0.5), Vector3(0.05, 0.07, -_roulis * 1.2))
	_porter(dt)
	# le vent : à peine un souffle en courant, il ne siffle qu'aux grandes vitesses (surf, chute, portails)
	_vent = lerpf(_vent, 0.005 + 0.014 * clampf(vit / 12.0, 0.0, 1.0) + 0.09 * smoothstep(13.0, 27.0, velocity.length()), 1.0 - exp(-5.0 * dt))
	Sons.vent.volume_db = linear_to_db(_vent)


func vitesse_kmh() -> int:
	return roundi(Vector2(velocity.x, velocity.z).length() * 3.6)


func au_sol() -> bool:
	return _au_sol


func sur_mur() -> bool:
	return _mur != Vector3.ZERO


func grimpe() -> bool:
	return not _escalade.is_empty()
