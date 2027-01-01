class_name TapisForge
extends AnimatableBody3D
## Un tapis du laminoir : il emporte Soren, et des lingots encore rouges, qu'il faut sauter. L'origine est au milieu, à hauteur du tapis ; il court le long de x.

@export var long := 30.0
@export var large := 3.2
## En mètres par seconde, vers +x si c'est positif.
@export var allure := -3.0
@export var lingots := 3
var _u := 0.0
var _mat: ShaderMaterial
var _blocs: Array[MeshInstance3D] = []
var _region: Region
var _brule := 0.0
var _bruit: AudioStreamPlayer3D


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	sync_to_physics = false
	add_to_group("lisse")
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = Vector3(long, 0.5, large)
	f.position.y = -0.25
	add_child(f)
	var m := MeshInstance3D.new()
	m.mesh = BoxMesh.new()
	m.mesh.size = Vector3(long, 0.12, large)
	m.mesh.subdivide_width = int(long / 3.0)
	m.position.y = -0.06
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/tapis.gdshader")
	m.material_override = _mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)
	var feu := ShaderMaterial.new()
	feu.shader = load("res://shaders/lingot.gdshader")
	for i in lingots:
		var b := MeshInstance3D.new()
		b.mesh = BoxMesh.new()
		b.mesh.size = Vector3(0.9, 0.62, large * 0.78)
		b.material_override = feu
		b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(b)
		_blocs.append(b)
	_bruit = AudioStreamPlayer3D.new()
	_bruit.stream = Sons.boucle("braisin_roule")
	_bruit.pitch_scale = 0.45
	_bruit.volume_db = -14.0
	_bruit.unit_size = 6.0
	_bruit.max_distance = 36.0
	add_child(_bruit)
	_bruit.play.call_deferred()


func _physics_process(dt: float) -> void:
	_u += allure * dt
	_mat.set_shader_parameter("u", _u)
	_brule -= dt
	var j := _region.joueur
	var p := to_local(j.global_position)
	for i in _blocs.size():
		var x := fposmod(_u + i * long / _blocs.size(), long) - long * 0.5
		# il monte et il disparaît aux deux bouts, entre les rouleaux
		var h := minf(1.0, (long * 0.5 - absf(x)) * 1.5)
		_blocs[i].position = Vector3(x, 0.31 * h - 0.62 * (1.0 - h), 0)
		_blocs[i].visible = h > 0.05
		if _brule <= 0.0 and h > 0.6 and absf(p.x - x) < 0.75 and absf(p.z) < large * 0.39 + 0.3 and p.y < 0.55 and p.y > -0.5 and j.actif:
			_brule = 0.8
			j.blesser(6.0, to_global(Vector3(x, 0, p.z)))
			Sons.jouer("aspire", -8.0, 1.6)
	if j.actif and absf(p.x) < long * 0.5 and absf(p.z) < large * 0.5 + 0.2 and absf(p.y) < 0.12 and j.au_sol():
		j.move_and_collide(global_basis.x * allure * dt)
