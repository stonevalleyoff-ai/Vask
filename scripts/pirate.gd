class_name Pirate
extends CharacterBody3D
## Pirate de la Main Noire. Rôdeur : rapide, esquive, attaque à la lame. Ferrailleur : lent, solide, tire par rafales.

signal vaincu(p: Pirate)

@export var ferrailleur := false
@export var vie := 3.0
@export var vitesse := 4.6
@export var degats_tir := 9.0
@export var degats_lame := 15.0
@export var rafale := 1

const ORBE := preload("res://scenes/orbe.tscn")

var mort := false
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

@onready var modele: Node3D = $Modele
@onready var bouche: Marker3D = $Modele/Bouche
@onready var viseur: MeshInstance3D = $Modele/Bouche/Viseur


func _ready() -> void:
	add_to_group("pirates")
	_tir = randf_range(1.0, 2.4)
	_sens = 1.0 if randf() < 0.5 else -1.0
	_anim = modele.find_child("AnimationPlayer", true, false)
	for n in ["repos", "course"]:
		_anim.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	_anim.play("repos")


## Un drone l'a prévenu.
func reperer(_par_un_autre := false) -> void:
	pass


func centre() -> Vector3:
	return global_position + Vector3(0, 1.25 if ferrailleur else 1.1, 0)


func freiner(t: float) -> void:
	_frein = t
	Etincelles.creer(get_parent(), centre(), Color("8fe9ff"), 14, 3.0)


func toucher(n: float, _p: Vector3) -> void:
	if mort:
		return
	vie -= n
	_clignote = 0.14
	Sons.jouer("impact", -10.0)
	if vie <= 0.0:
		_mourir()


func _mourir() -> void:
	mort = true
	remove_from_group("cibles")
	remove_from_group("freinable")
	collision_layer = 0
	modele.visible = true
	viseur.visible = false
	_anim.speed_scale = 1.0
	_anim.play("mort", 0.08)
	Sons.jouer("mort", -6.0)
	Etincelles.creer(get_parent(), centre(), Color("ff7a59"), 22, 8.0, 0.12)
	Goutte.creer(get_parent(), centre(), 3 if ferrailleur else 1, 8.0)
	vaincu.emit(self)
	await get_tree().create_timer(3.5).timeout
	queue_free()


func _physics_process(dt_reel: float) -> void:
	_frein -= dt_reel
	_clignote -= dt_reel
	if mort:
		velocity = Vector3(0, velocity.y - 22.0 * dt_reel, 0)
		move_and_slide()
		return
	modele.visible = _clignote <= 0.0 or int(_clignote * 30.0) % 2 == 0
	var lent := 0.14 if _frein > 0.0 else 1.0
	var dt := dt_reel * lent
	_anim.speed_scale = lent
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null:
		return
	var vers := j.global_position - global_position
	var haut := absf(vers.y)
	vers.y = 0.0
	var dist := vers.length()
	var n := vers / maxf(dist, 0.01)
	var cote := Vector3(n.z, 0, -n.x)
	rotation.y = atan2(vers.x, vers.z)
	_tir -= dt
	_attente_lame -= dt
	_pas_de_cote -= dt
	if randf() < dt * 0.6:
		_sens *= -1.0
	if not ferrailleur:
		if _pas_de_cote < -1.2 and randf() < dt * 0.7:
			_pas_de_cote = 0.24
		if _lame <= 0.0 and _attente_lame <= 0.0 and dist < 5.0 and haut < 1.6:
			_lame = 0.8
			_touche_lame = false
			_anim.play("lame", 0.08)
			Sons.jouer("lame", -12.0)
	var v := Vector3.ZERO
	if _lame > 0.0:
		_lame -= dt
		if _lame < 0.45 and _lame > 0.13:
			v = n * 13.0
			if not _touche_lame and dist < 1.35 and haut < 1.5:
				_touche_lame = true
				j.blesser(degats_lame, global_position)
		if _lame <= 0.0:
			_attente_lame = randf_range(1.6, 2.6)
	elif _pas_de_cote > 0.0:
		v = cote * _sens * 11.0
	else:
		var a := 0.35
		if ferrailleur:
			a = 1.0 if dist > 9.0 else (-0.5 if dist < 5.0 else 0.0)
		elif dist > 12.0:
			a = 1.0
		elif dist < 3.5:
			a = -1.0
		v = (cote * _sens * 0.8 + n * a) * vitesse * (0.2 if _tir < 0.45 or _coups > 0 else 1.0)
	if is_on_wall() or not _sol_devant(v):
		_sens *= -1.0
		if not _sol_devant(v):
			v = Vector3.ZERO
	velocity = Vector3(v.x * lent, velocity.y - 22.0 * dt_reel, v.z * lent)
	move_and_slide()
	_tirs(dt, j)
	if _lame <= 0.0 and _anim.current_animation != "tir":
		var allure := Vector2(v.x, v.z).length()
		if allure > 0.8:
			_anim.play("course", 0.12, clampf(allure / (2.0 if ferrailleur else 5.0), 0.4, 1.6))
		else:
			_anim.play("repos", 0.2)


func _sol_devant(v: Vector3) -> bool:
	if v.length() < 0.1:
		return true
	var o := global_position + v.normalized() * 0.9 + Vector3(0, 0.5, 0)
	return not get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o, o - Vector3(0, 2.0, 0), 1)).is_empty()


func _tirs(dt: float, j: Joueur) -> void:
	viseur.visible = _lame <= 0.0 and (_tir < 0.45 or _coups > 0)
	if _tir <= 0.0 and _lame <= 0.0:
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
