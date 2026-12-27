class_name Drefenain
extends Node3D
## Un terrier et son habitant. Il ne sort que si Soren reste immobile, et plonge au moindre geste brusque.

const MODELE := preload("res://modeles/drefenain.glb")
static var calme := 0.0                       # depuis combien de temps Soren ne bouge plus
static var _image := -1
@export var timide := 1.0
var sorti := 0.0                              # 0 : au fond, 1 : dressé
var _veut := false
var _attente := 0.0
var _t := randf() * 20.0
var _modele: Node3D
var _anime: AnimeOs
var _regard := Vector2.ZERO


func _ready() -> void:
	add_to_group("scannables")
	_t += hash(name) % 13
	_modele = MODELE.instantiate()
	_modele.scale = Vector3.ONE * (1.05 + 0.25 * fposmod(_t * 0.37, 1.0))
	add_child(_modele)
	_anime = AnimeOs.new(_modele)
	_anime.teinter("drefenain", Color.WHITE, 0.7, Color(0.40, 0.72, 0.80), 0.30)
	_modele.position.y = -1.2
	_modele.visible = false
	_attente = 1.8 * timide + fposmod(_t, 2.5)


func centre() -> Vector3:
	return global_position + Vector3(0, 0.75, 0)


func fiche() -> Array:
	return [] if sorti < 0.7 else ["drefenain", "Drefenain", "Fiche rare. Fouisseur presque aveugle à la lumière, mais il entend un grain de sable rouler. Il faut ne plus bouger pour le voir. Les Oumé en avaient dans leurs maisons."]


func _physics_process(dt: float) -> void:
	_t += dt
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null:
		return
	if _image != Engine.get_physics_frames():
		_image = Engine.get_physics_frames()
		var bouge := Vector2(j.velocity.x, j.velocity.z).length() > 1.2 or j.bruit > 0.0
		calme = 0.0 if bouge else calme + dt
	var d := j.global_position.distance_to(global_position)
	var avant := _veut
	if d > 40.0:
		_veut = false
	elif d < 3.2 or (calme <= 0.0 and d < 24.0) or j.bruit > 0.0:
		_veut = false
		_attente = 1.6 * timide + randf() * 2.0
	elif calme > _attente:
		# de temps en temps il rentre, puis ressort : jamais tous à la fois
		_veut = sin(_t * 0.35) > -0.55
	# un seul donne l'alerte, et seulement s'il vient d'avoir peur ; les autres rentrent sans un bruit
	if avant and not _veut and sorti > 0.5 and calme <= 0.0 and Sons.peut_crier("drefenain", global_position, true, 18.0):
		Sons.jouer_ici("petit%d" % randi_range(1, 3), global_position, -9.0, randf_range(0.9, 1.15))
	sorti = move_toward(sorti, 1.0 if _veut else 0.0, dt * (1.1 if _veut else 6.5))
	_modele.visible = sorti > 0.01
	if not _modele.visible:
		return
	var e := sorti * sorti * (3.0 - 2.0 * sorti)
	_modele.position.y = lerpf(-1.2, -0.10, e) + sin(_t * 2.1) * 0.006
	var c := j.global_position - global_position
	var ecoute := sin(_t * 0.5) > 0.6
	var but := Vector2(atan2(c.x, c.z), 0.0)
	if ecoute:
		but.x += sin(_t * 1.7) * 0.9
	_modele.rotation.y = lerp_angle(_modele.rotation.y, but.x, 1.0 - exp(-2.5 * dt))
	var reste := clampf(wrapf(but.x - _modele.rotation.y, -PI, PI), -0.8, 0.8)
	var tic := maxf(0.0, sin(_t * 9.0)) * (1.0 if sin(_t * 0.9) > 0.5 else 0.0)
	_anime.poser({
		"buste": Vector3(-0.05 + sin(_t * 2.1) * 0.02, 0, 0), "cou": Vector3(0, reste * 0.4, sin(_t * 0.6) * 0.10),
		"tete": Vector3(-0.08 + tic * 0.10, reste * 0.6, sin(_t * 0.8) * 0.16),
		"oreilleG": Vector3(sin(_t * 1.9) * 0.2 - tic * 0.3, 0, -0.15 + sin(_t * 1.3) * 0.2), "oreilleD": Vector3(sin(_t * 2.3 + 1.0) * 0.2, 0, 0.15 + sin(_t * 1.1) * 0.2),
		"brasG": Vector3(tic * -0.25, 0, 0), "brasD": Vector3(tic * -0.25, 0, 0), "avantG": Vector3(tic * -0.4, 0, 0), "avantD": Vector3(tic * -0.4, 0, 0),
	}, 1.0 - exp(-12.0 * dt))
