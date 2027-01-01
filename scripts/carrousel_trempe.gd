class_name CarrouselTrempe
extends Node3D
## Le manège de la trempe : six plaques pendues à un moyeu qui tourne. Au nord, le four les rougit ; au sud, l'eau les noircit d'un coup, dans la vapeur ; à l'ouest, elles montent.
## Une plaque noire porte Soren. Une plaque orange le brûle et le rejette. Le Frein ralentit tout le manège.
## L'angle : 0 à l'est, 90 au sud, 180 à l'ouest, 270 au nord. Il tourne dans ce sens-là.

const NOMBRE := 6
const RAYON := 10.5
## Hauteur des plaques tout autour : l'angle en degrés, puis la hauteur.
const PROFIL := [[0.0, -19.4], [45.0, -21.8], [88.0, -26.2], [112.0, -25.6], [134.0, -21.6], [160.0, -16.6], [180.0, -13.7], [205.0, -13.1], [270.0, -13.0], [320.0, -15.6], [360.0, -19.4]]
@export var tour := 34.0
var marge_frein := 9.0
var _a := 0.0
var _frein := 0.0
var _plaques: Array[AnimatableBody3D] = []
var _mats: Array[ShaderMaterial] = []
var _tiges: Array[MeshInstance3D] = []
var _chaud: Array[float] = []
var _region: Region
var _brule := 0.0
var _vapeur: Array[MeshInstance3D] = []
var _vt := 9.0


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	add_to_group("freinable")
	var modele: MeshInstance3D = $Modele
	$Moyeu.position.y = -1.6
	for i in NOMBRE:
		var b := AnimatableBody3D.new()
		b.sync_to_physics = false
		b.add_to_group("lisse")
		var f := CollisionShape3D.new()
		f.shape = CylinderShape3D.new()
		f.shape.radius = 2.0
		f.shape.height = 0.42
		f.position.y = -0.21
		b.add_child(f)
		var m := MeshInstance3D.new()
		m.mesh = modele.mesh
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var t: ShaderMaterial = modele.material_override.duplicate()
		t.set_shader_parameter("braise_y", -32.0)
		m.material_override = t
		b.add_child(m)
		add_child(b)
		_plaques.append(b)
		_mats.append(t)
		var c := MeshInstance3D.new()
		c.mesh = BoxMesh.new()
		c.mesh.size = Vector3(0.12, 1.0, 0.12)
		var g := StandardMaterial3D.new()
		g.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		g.albedo_color = Color(0.17, 0.13, 0.16)
		c.material_override = g
		c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(c)
		_tiges.append(c)
		_chaud.append(1.0 if _angle(i) > 262.0 or _angle(i) < 84.0 else 0.0)
	for i in 9:
		var q := MeshInstance3D.new()
		q.mesh = QuadMesh.new()
		q.mesh.size = Vector2(5.0, 5.0)
		var v := ShaderMaterial.new()
		v.shader = load("res://shaders/vapeur.gdshader")
		v.set_shader_parameter("graine", i * 3.7)
		q.material_override = v
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		q.visible = false
		add_child(q)
		_vapeur.append(q)
	_poser()


func freiner(t: float) -> void:
	_frein = t + 1.0


func ralentie() -> bool:
	return _frein > 0.0


func centre() -> Vector3:
	return global_position + Vector3(0, -14.0, 0)


func _angle(i: int) -> float:
	return fposmod(rad_to_deg(_a) + i * 360.0 / NOMBRE, 360.0)


func _hauteur(d: float) -> float:
	for i in PROFIL.size() - 1:
		if d <= PROFIL[i + 1][0]:
			return lerpf(PROFIL[i][1], PROFIL[i + 1][1], smoothstep(0.0, 1.0, (d - PROFIL[i][0]) / (PROFIL[i + 1][0] - PROFIL[i][0])))
	return PROFIL[0][1]


func _poser() -> void:
	$Moyeu.rotation.y = -_a
	for i in NOMBRE:
		var d := _angle(i)
		var r := deg_to_rad(d)
		var y := _hauteur(d)
		_plaques[i].position = Vector3(cos(r) * RAYON, y, sin(r) * RAYON)
		_plaques[i].rotation.y = -r
		var h := -2.0 - (y + 3.3)
		_tiges[i].position = Vector3(cos(r) * RAYON, y + 3.3 + h * 0.5, sin(r) * RAYON)
		_tiges[i].scale.y = h


func _physics_process(dt: float) -> void:
	_frein -= dt
	_brule -= dt
	_a = fposmod(_a + TAU / tour * dt * (0.25 if ralentie() else 1.0), TAU)
	_poser()
	var j := _region.joueur
	for i in NOMBRE:
		var d := _angle(i)
		if d > 262.0 or d < 84.0:
			_chaud[i] = move_toward(_chaud[i], 1.0, dt * 0.5)
		elif _chaud[i] > 0.0:
			if _chaud[i] >= 1.0:
				_plonger(_plaques[i].global_position)
			_chaud[i] = move_toward(_chaud[i], 0.0, dt * 0.55)
		_mats[i].set_shader_parameter("chauffe", _chaud[i])
		if _chaud[i] > 0.45 and _brule <= 0.0 and j.actif:
			var p := j.global_position - _plaques[i].global_position
			if Vector2(p.x, p.z).length() < 2.3 and p.y > -0.3 and p.y < 0.5:
				_brule = 0.9
				j.blesser(7.0, _plaques[i].global_position)
				j.velocity.y = 7.0
				Sons.jouer("aspire", -4.0, 1.7)
	_vt += dt
	for i in _vapeur.size():
		var t := (_vt - i * 0.10) / 2.6
		_vapeur[i].visible = t > 0.0 and t < 1.0
		if _vapeur[i].visible:
			_vapeur[i].position = Vector3(cos(1.55) * RAYON + sin(i * 2.4) * 2.6 * (0.5 + t), -25.0 + t * (7.0 + i % 3 * 2.0), sin(1.55) * RAYON + cos(i * 2.4) * 2.6 * (0.5 + t))
			_vapeur[i].scale = Vector3.ONE * (0.5 + 1.3 * t)
			(_vapeur[i].material_override as ShaderMaterial).set_shader_parameter("age", t)


## Une plaque rouge touche l'eau.
func _plonger(p: Vector3) -> void:
	_vt = 0.0
	Sons.jouer_ici("vapeur", p, 6.0, 0.6)
	Sons.jouer_ici("plouf", p, 2.0, 0.6)


func _process(_dt: float) -> void:
	var c := get_viewport().get_camera_3d()
	if c:
		for v in _vapeur:
			if v.visible:
				v.look_at(v.global_position * 2.0 - c.global_position, Vector3.UP)
