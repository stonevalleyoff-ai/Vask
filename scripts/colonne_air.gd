class_name ColonneAir
extends Node3D
## La soufflerie du Conservatoire : une grille souffle vers le haut et porte Soren. Elle ne marche que si le fait demandé est arrivé. L'origine est sur la grille.

@export var rayon := 0.95
@export var haut := 7.4
@export var fait := ""
var _region: Region
var _anneaux: Array[MeshInstance3D] = []
var _t := 0.0
var _dedans := false
var _m: StandardMaterial3D


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	_m = StandardMaterial3D.new()
	_m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_m.albedo_color = Color(0.75, 0.95, 1.0, 0.30)
	for i in 6:
		var a := MeshInstance3D.new()
		a.mesh = TorusMesh.new()
		a.mesh.inner_radius = rayon * 0.86
		a.mesh.outer_radius = rayon * 0.92
		a.mesh.rings = 26
		a.mesh.ring_segments = 4
		a.material_override = _m
		a.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		a.visible = false
		add_child(a)
		_anneaux.append(a)


func souffle() -> bool:
	return fait == "" or _region.fait(fait)


func _physics_process(dt: float) -> void:
	var on := souffle()
	_t += dt
	for i in _anneaux.size():
		var a := _anneaux[i]
		a.visible = on
		if on:
			var k := fposmod(_t * 0.75 + float(i) / _anneaux.size(), 1.0)
			a.position = Vector3(0.05 * sin(_t * 3.0 + i), k * haut, 0.05 * cos(_t * 2.6 + i))
			a.scale = Vector3.ONE * (0.55 + 0.45 * sin(PI * k)) * Vector3(1, 1.6, 1)
	if not on:
		return
	var j := _region.joueur
	var d := j.global_position - global_position
	var la := Vector2(d.x, d.z).length() < rayon and d.y > -0.4 and d.y < haut
	if la and not _dedans:
		Sons.jouer_ici("tuyau", global_position, -6.0, 0.5)
		Sons.jouer("dash", -12.0, 0.7)
	_dedans = la
	if la:
		var but := 11.0 * sqrt(clampf(1.0 - d.y / haut, 0.02, 1.0)) + 1.5
		j.velocity.y = move_toward(j.velocity.y, but, 70.0 * dt)
