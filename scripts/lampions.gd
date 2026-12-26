class_name Lampions
extends Node3D
## Méduses de l'air, qui flottent dans les grandes salles. Curieuses quand Soren s'arrête, elles s'éparpillent au premier tir.

@export var nombre := 9
@export var zone := Vector3(30, 9, 24)        # demi-dimensions, autour du nœud
@export var teinte := Color(0.4, 1.0, 0.8)
var _l: Array = []
var _calme := 0.0
var _peur := 0.0


class Une:
	var n: MeshInstance3D
	var p: Vector3
	var v: Vector3
	var t: float
	var but: Vector3
	var gene := 0.0


func _ready() -> void:
	add_to_group("scannables")
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/lampion.gdshader")
	m.set_shader_parameter("teinte", Vector3(teinte.r, teinte.g, teinte.b))
	var r := RandomNumberGenerator.new()
	r.seed = hash(name)
	for i in nombre:
		var u := Une.new()
		u.n = MeshInstance3D.new()
		u.n.mesh = load("res://scenes/region/grottes/lampion.res")
		u.n.material_override = m
		u.n.scale = Vector3.ONE * r.randf_range(0.55, 1.25)
		add_child(u.n)
		u.p = Vector3(r.randf_range(-1, 1), r.randf_range(-1, 1), r.randf_range(-1, 1)) * zone * 0.8
		u.but = u.p
		u.t = r.randf() * 20.0
		_l.append(u)


func centre() -> Vector3:
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	var mieux := global_position
	var dmin := INF
	for u: Une in _l:
		var d: float = j.global_position.distance_to(global_position + u.p)
		if d < dmin:
			dmin = d
			mieux = global_position + u.p
	return mieux


func fiche() -> Array:
	return ["lampion", "Lumelin", "Méduse de l'air. Elle se nourrit de poussière de verre et brille pour attirer les spores. Elle vient voir ce qui ne bouge pas."]


func _physics_process(dt: float) -> void:
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or not is_visible_in_tree():
		return
	var pj := j.global_position + Vector3(0, 1.5, 0) - global_position
	_calme = _calme + dt if j.velocity.length() < 1.5 else 0.0
	_peur = maxf(0.0, _peur - dt)
	if j.bruit > 0.0 and absf(pj.x) < zone.x + 12.0 and absf(pj.z) < zone.z + 12.0:
		_peur = 5.0
	var espace := get_world_3d().direct_space_state
	var k := 0
	for u: Une in _l:
		u.t += dt
		u.gene -= dt
		var bat := maxf(0.0, sin(u.t * 1.7))
		var but: Vector3 = u.but
		if _peur > 0.0:
			but = u.p + (u.p - pj).normalized() * 9.0 + Vector3(0, 3, 0)
		elif _calme > 2.0 and k < 3 and u.p.distance_to(pj) < 24.0:
			k += 1
			var a := u.t * 0.25 + k * 2.1
			but = pj + Vector3(cos(a) * 3.2, 0.5 + 0.5 * k, sin(a) * 3.2)
		elif u.p.distance_to(u.but) < 2.0 or u.gene <= -14.0:
			u.but = Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * zone
			u.gene = 0.0
		var d := but - u.p
		u.v += d.normalized() * (3.4 if _peur > 0.0 else 0.9) * (0.25 + bat) * dt
		u.v.y += (bat - 0.32) * 0.5 * dt
		u.v *= exp(-0.8 * dt)
		var suite: Vector3 = u.p + u.v * dt
		if Engine.get_physics_frames() % 6 == _l.find(u) % 6:
			var r := espace.intersect_ray(PhysicsRayQueryParameters3D.create(global_position + u.p, global_position + u.p + u.v.normalized() * 1.6, 1))
			if not r.is_empty():
				u.v = u.v.bounce(r.normal) * 0.7 + r.normal * 0.5
				u.but = u.p + r.normal * 6.0
		u.p = suite.clamp(-zone * 1.15, zone * 1.15)
		u.n.position = u.p
		u.n.rotation = Vector3(clampf(u.v.z * 0.35, -0.5, 0.5), u.t * 0.1, clampf(-u.v.x * 0.35, -0.5, 0.5))
