class_name Nageuse
extends Node3D
## Une petite de la Couveuse, dans le lac des Plafonds. Elle ne chasse pas : elle tourne sous le quartier, et saute de temps en temps hors de la braise.
## Vue d'en haut, la tête en bas, elle nage dans le ciel. L'origine est au milieu de son tour, au niveau du lac. Enfant : couveuse.

@export var tour := Vector2(12, 10)
@export var allure := 4.5
@export var enfonce := 1.1
var _a := 0.0
var _saut := 0.0
var _h := 0.0
var _v := 0.0
var _prochain := 9.0
var _mat: ShaderMaterial
var _region: Region


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	_mat = $couveuse.material_override
	_mat.set_shader_parameter("ouvert", 1.0)
	_mat.set_shader_parameter("braise_y", global_position.y)


func _physics_process(dt: float) -> void:
	_a += dt * allure / ((tour.x + tour.y) * 0.5)
	_prochain -= dt
	if _prochain <= 0.0 and _h <= 0.0:
		_prochain = randf_range(11.0, 19.0)
		_v = 14.5
		_h = 0.01
		Sons.jouer_ici("couveuse", global_position + Vector3(cos(_a) * tour.x, 0, sin(_a) * tour.y), 2.0, 1.7)
	if _h > 0.0:
		_v -= 11.0 * dt
		_h += _v * dt
		if _h <= 0.0:
			_h = 0.0
			var q := to_global(Vector3(cos(_a) * tour.x, 0.3, sin(_a) * tour.y))
			Sons.jouer_ici("braise_plonge", q, 4.0, 1.2)
			Etincelles.creer(_region, q, Color("ff9a40"), 40, 9.0, 0.22)
			_v = 0.0
	_saut = lerpf(_saut, clampf(_v / 14.0, -1.0, 1.0) if _h > 0.0 else 0.0, 1.0 - exp(-5.0 * dt))
	var b := $couveuse
	b.position = Vector3(cos(_a) * tour.x, _h - enfonce + 0.25 * sin(_a * 5.0), sin(_a) * tour.y)
	var d := Vector3(-sin(_a) * tour.x, 0, cos(_a) * tour.y)
	b.rotation = Vector3(-_saut * 0.9, atan2(d.x, d.z), 0.12 * sin(_a * 3.0))
	_mat.set_shader_parameter("gueule", 0.08 + 0.55 * clampf(_h / 5.0, 0.0, 1.0))


func _process(_dt: float) -> void:
	_mat.set_shader_parameter("souffle", sin(Time.get_ticks_msec() * 0.0021))
