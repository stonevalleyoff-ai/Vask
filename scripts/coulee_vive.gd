class_name CouleeVive
extends BlocChute
## Un rideau de braise qui coule en travers d'un passage. L'Ancre le fige : il noircit, et l'on passe dessous par la fente, avant qu'il ne reparte.
## Repère local : large en x, haut en y, épais en z. Figé, il s'ouvre : la braise arrêtée en haut laisse le bas libre.

var _mat_feu: ShaderMaterial
var _prise := 0.0
var _haut_m: MeshInstance3D
var _bas_m: MeshInstance3D
var _bruit: AudioStreamPlayer3D
var _brule := 0.0
var _dit := false


func _ready() -> void:
	add_to_group("ancrables")
	add_to_group("remise")
	rayon = 2.2
	collision_layer = 0
	collision_mask = 0
	sync_to_physics = false
	_mat_feu = ShaderMaterial.new()
	_mat_feu.shader = load("res://shaders/coulee_vive.gdshader")
	_mat_feu.set_shader_parameter("haut", taille.y)
	_haut_m = MeshInstance3D.new()
	_haut_m.mesh = BoxMesh.new()
	_haut_m.mesh.size = taille
	_haut_m.mesh.subdivide_height = 8
	_haut_m.mesh.subdivide_width = 6
	_haut_m.material_override = _mat_feu
	_haut_m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_haut_m)
	_bruit = AudioStreamPlayer3D.new()
	_bruit.stream = Sons.boucle("fournaise")
	_bruit.volume_db = 2.0
	_bruit.pitch_scale = 1.5
	_bruit.unit_size = 5.0
	_bruit.max_distance = 30.0
	add_child(_bruit)
	_bruit.play.call_deferred()


func centre() -> Vector3:
	return global_position


func ancrer(t: float) -> void:
	ancre = true
	reste = t
	Sons.jouer("fige", -6.0, 0.6)


func lacher() -> void:
	ancre = false
	Sons.jouer_ici("aspire", centre(), 2.0, 0.6)


func _physics_process(dt: float) -> void:
	if ancre:
		reste -= dt
		if reste <= 0.0:
			lacher()
		return
	_brule -= dt
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or not j.actif or _prise > 0.5:
		return
	var p := to_local(j.global_position)
	if absf(p.x) < taille.x * 0.5 + 0.2 and absf(p.z) < taille.z * 0.5 + 0.35 and absf(p.y + 0.8) < taille.y * 0.5 + 0.9:
		if _brule <= 0.0:
			_brule = 0.6
			# elle le rejette du côté d'où il vient
			j.blesser(8.0, to_global(Vector3(p.x, p.y, -signf(p.z) * 0.6)))
			if not _dit:
				_dit = true
				j.message.emit("Un rideau de braise. L'Ancre saurait l'arrêter.", 3.0)


func _process(dt: float) -> void:
	_prise = move_toward(_prise, 1.0 if ancre else 0.0, dt * (2.6 if ancre else 1.6))
	_mat_feu.set_shader_parameter("prise", _prise)
	_mat_feu.set_shader_parameter("alerte", 1.0 if ancre and reste < 2.0 and fmod(reste, 0.3) > 0.15 else 0.0)
	_bruit.volume_db = lerpf(2.0, -30.0, _prise)
