class_name DoubleEcho
extends AnimatableBody3D
## L'écho de Soren : il refait ce que Soren vient de faire, tirs compris. On peut monter sur sa tête.

var trace: Array = []                 # [moment, place, lacet, tangage, accroupi]
var tirs: Array = []                  # [moment, sorte, depuis, vers]
var fin := 0.0
var _t := 0.0
var _i := 0
var _tir := 0
var _apres := 0.0
var _corps: Node3D
var _anime: AnimationPlayer
var _v := 0.0
var _mat: ShaderMaterial


func _ready() -> void:
	sync_to_physics = false
	add_to_group("poids")
	add_to_group("lisse")
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = 0.55
	f.shape.height = 1.75
	f.position.y = 0.875
	add_child(f)
	_corps = load("res://modeles/soren.glb").instantiate()
	add_child(_corps)
	_mat = PetitOume.voile().duplicate()
	_mat.set_shader_parameter("teinte", Vector3(0.36, 0.95, 0.86))
	_mat.set_shader_parameter("plein", 0.42)
	for m in _corps.find_children("*", "MeshInstance3D", true, false):
		m.material_override = _mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var a := _corps.find_children("*", "AnimationPlayer", true, false)
	if not a.is_empty():
		_anime = a[0]
		for n in ["repos", "course"]:
			_anime.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	_t = trace[0][0]
	global_position = trace[0][1]
	reset_physics_interpolation()
	_porter()


## Soren le traverse, sauf par le dessus.
func _porter() -> void:
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	var d := j.global_position - global_position
	var dessus := d.y > 1.55 and Vector2(d.x, d.z).length() < 1.2
	# la courte échelle : en sautant contre lui, on prend appui sur ses épaules
	if not dessus and d.y > 0.95 and Vector2(d.x, d.z).length() < 0.95 and not j.au_sol() and j.velocity.y < 4.5:
		j._affaisse = 1.78 - d.y
		j.global_position.y = global_position.y + 1.78
		j.velocity.y = maxf(j.velocity.y, 0.0)
		j._libre = j.global_position
		dessus = true
	collision_layer = 1 if dessus else 0


func _physics_process(dt: float) -> void:
	_t += dt
	var avant := global_position
	while _i < trace.size() - 2 and trace[_i + 1][0] < _t:
		_i += 1
	var a: Array = trace[_i]
	var b: Array = trace[mini(_i + 1, trace.size() - 1)]
	var k := clampf((_t - a[0]) / maxf(0.001, b[0] - a[0]), 0.0, 1.0)
	global_position = (a[1] as Vector3).lerp(b[1], k)
	_corps.rotation.y = lerp_angle(a[2], b[2], k)
	_corps.scale.y = 0.62 if a[4] else 1.0
	_v = lerpf(_v, Vector2(global_position.x - avant.x, global_position.z - avant.z).length() / dt, 0.15)
	if _anime:
		var n := "course" if _v > 1.0 else "repos"
		if _anime.current_animation != n:
			_anime.play(n, 0.15)
		_anime.speed_scale = clampf(_v / 6.0, 0.6, 1.7) if n == "course" else 1.0
	while _tir < tirs.size() and tirs[_tir][0] <= _t:
		var q: Array = tirs[_tir]
		var p: Projectile = load("res://scenes/projectile.tscn").instantiate()
		get_parent().add_child(p)
		p.lancer(q[2], q[3], q[1])
		Sons.jouer("tir", -16.0, 1.25)
		_tir += 1
	_porter()
	if _t >= fin:
		_apres += dt
		_mat.set_shader_parameter("force", 1.0 if _apres < 2.0 else 1.0 - (_apres - 2.0) * 2.0)
		if _apres > 2.5:
			queue_free()
