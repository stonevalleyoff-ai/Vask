class_name CaisseLancee
extends CharacterBody3D
## Caisse lancée par le Ferrailleur en chef. Elle explose où elle tombe.
## Un tir la fait exploser en vol : près de lui, c'est lui qui prend.

const MODELE := preload("res://modeles/d_caisse.glb")
var chef: Node3D
var degats := 14.0
var _v := Vector3.ZERO
var _frein := 0.0
var _t := 0.0
var _finie := false


func _ready() -> void:
	collision_layer = 4
	collision_mask = 0
	add_to_group("cibles")
	add_to_group("freinable")
	var f := CollisionShape3D.new()
	f.shape = SphereShape3D.new()
	f.shape.radius = 0.8
	add_child(f)
	var m := MODELE.instantiate()
	m.scale = Vector3.ONE * 1.1
	add_child(m)


func centre() -> Vector3:
	return global_position


func freiner(t: float) -> void:
	_frein = t


func lancer(o: Vector3, but: Vector3, duree: float) -> void:
	global_position = o
	reset_physics_interpolation()
	_v = (but - o) / duree
	_v.y += 0.5 * 18.0 * duree


func toucher(_n: float, _p: Vector3) -> void:
	exploser()


func exploser() -> void:
	if _finie:
		return
	_finie = true
	Etincelles.creer(get_parent(), global_position, Color("ff7a3a"), 34, 10.0, 0.2)
	Etincelles.creer(get_parent(), global_position, Color("6b3423"), 20, 7.0, 0.3)
	Sons.jouer_ici("explose", global_position, 0.0, 1.35)
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	var d := j.global_position + Vector3(0, 0.8, 0) - global_position
	if d.length() < 3.2:
		j.blesser(degats, global_position)
	if d.length() < 14.0:
		j.secouer(0.3)
	if is_instance_valid(chef) and _t > 0.12 and (chef.centre() - global_position).length() < 4.5:
		chef.souffle_caisse()
	queue_free()


func _physics_process(dt_reel: float) -> void:
	_frein -= dt_reel
	var dt := dt_reel * (0.12 if _frein > 0.0 else 1.0)
	_t += dt
	_v.y -= 18.0 * dt
	var b := global_position + _v * dt
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(global_position, b, 1))
	global_position = b
	rotation += Vector3(3.1, 1.7, 2.3) * dt
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if not r.is_empty() or _t > 5.0 or (j.global_position + Vector3(0, 0.9, 0)).distance_to(b) < 1.3:
		exploser()
