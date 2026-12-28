class_name Reflet
extends CharacterBody3D
## Le double de verre, dans la salle des miroirs. Il refait chaque pas de Soren, à l'envers. Mais il a ses propres murs.

@export var plan_x := -111.0           # le miroir
@export var limites := AABB()          # sa moitié de la salle
@export var entree := AABB()           # la moitié de Soren : quand il y entre, le reflet se met en face de lui
const CORPS := preload("res://modeles/soren.glb")
var _dedans := false
var _avant := Vector3.ZERO
var _corps: Node3D
var _anime: AnimationPlayer
var _mat: ShaderMaterial
var _v := 0.0
var _part := -1.0                      # le miroir s'est ouvert : il s'en va
var _bloque := 0.0


func _ready() -> void:
	add_to_group("poids")
	collision_layer = 0
	collision_mask = 1
	motion_mode = CharacterBody3D.MOTION_MODE_FLOATING
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = 0.36
	f.shape.height = 1.5
	f.position.y = 0.95
	add_child(f)
	_corps = CORPS.instantiate()
	add_child(_corps)
	_mat = PetitOume.voile().duplicate()
	_mat.set_shader_parameter("teinte", Vector3(0.62, 0.86, 1.0))
	_mat.set_shader_parameter("plein", 0.62)
	for m in _corps.find_children("*", "MeshInstance3D", true, false):
		m.material_override = _mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var a := _corps.find_children("*", "AnimationPlayer", true, false)
	if not a.is_empty():
		_anime = a[0]
		for n in ["repos", "course"]:
			_anime.get_animation(n).loop_mode = Animation.LOOP_LINEAR
	visible = false


## Le miroir s'ouvre : il salue, et se défait en lumière.
func partir() -> void:
	if _part < 0.0:
		_part = 0.0


func _physics_process(dt: float) -> void:
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null:
		return
	if _part >= 0.0:
		_part += dt
		if visible:
			_corps.rotation.x = sin(clampf((_part - 0.6) / 1.4, 0.0, 1.0) * PI) * 0.55
			_mat.set_shader_parameter("force", clampf(1.0 - (_part - 2.0), 0.0, 1.0))
			if _part > 2.0 and _part - dt <= 2.0:
				Etincelles.creer(get_parent(), global_position + Vector3(0, 1, 0), Color("bfe4ff"), 60, 5.0, 0.12)
				Sons.jouer("fige", -8.0, 1.5)
			visible = _part < 3.0
		return
	var p := j.global_position
	var la := entree.has_point(p)
	if la and not _dedans:
		global_position = Vector3(clampf(2.0 * plan_x - p.x, limites.position.x, limites.end.x), p.y, clampf(p.z, limites.position.z, limites.end.z))
		reset_physics_interpolation()
		_avant = p
		Sons.jouer("fige", -14.0, 1.7)
	_dedans = la
	visible = la
	if not la:
		return
	var d: Vector3 = p - _avant
	_avant = p
	if d.length() > 2.0:
		return
	velocity = Vector3(-d.x, 0, d.z) / dt
	var ici := global_position
	move_and_slide()
	global_position.y = maxf(limites.position.y, p.y)
	var fait: float = Vector2(global_position.x - ici.x, global_position.z - ici.z).length()
	_corps.rotation.y = lerp_angle(_corps.rotation.y, -j._lacet, 0.4)
	_corps.scale.y = 0.62 if j.bas else 1.0
	_v = lerpf(_v, Vector2(d.x, d.z).length() / dt, 0.15)
	# il pousse contre un meuble : ça grince, comme un doigt sur du verre
	_bloque = _bloque + dt if fait < Vector2(d.x, d.z).length() * 0.5 and _v > 2.0 else 0.0
	if _bloque > 0.12:
		_bloque = -0.5
		Sons.jouer_ici("toc", global_position, -8.0, 1.8)
	if _anime:
		var n := "course" if _v > 1.0 else "repos"
		if _anime.current_animation != n:
			_anime.play(n, 0.15)
		_anime.speed_scale = clampf(_v / 6.0, 0.6, 1.7) if n == "course" else 1.0

