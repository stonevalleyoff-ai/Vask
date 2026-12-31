class_name GlobeOumara
extends Node3D
## Le planétarium : Oumara entière, en fils de lumière. Quatre régions, et tout au fond un cinquième lieu, que rien ne nomme.

const CLAIR := Color("9fdfe4")
var allume := false
var _k := 0.0
var _t := 0.0
var _globe: MeshInstance3D
var _fond: MeshInstance3D
var _feu: OmniLight3D


func _ready() -> void:
	add_to_group("scannables")
	_globe = _dessin("globe")
	_fond = _dessin("globe_fond")
	_feu = OmniLight3D.new()
	_feu.light_color = CLAIR
	_feu.omni_range = 15.0
	_feu.light_energy = 0.0
	add_child(_feu)
	_montrer()


func _dessin(n: String) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = load("res://scenes/region/observatoire_pieces/%s.res" % n)
	m.material_override = Bloc.peint()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)
	return m


func centre() -> Vector3:
	return global_position


func fiche() -> Array:
	if not allume:
		return []
	return ["planetarium", "Oumara", "Les Dunes, les Chutes, la Cité, les Forges. Quatre régions, quatre signes. Et un cinquième lieu, tout au fond, sous les autres. Personne ne lui a donné de nom. Quelqu'un l'a pourtant entouré trois fois."]


func allumer(vite := false) -> void:
	allume = true
	if vite:
		_k = 1.0
	else:
		Sons.jouer("energie", -2.0, 0.55)
	_montrer()


func _process(dt: float) -> void:
	_t += dt
	if allume and _k < 1.0:
		_k = minf(1.0, _k + dt * 0.55)
	if allume:
		_montrer()


func _montrer() -> void:
	visible = allume
	var e := 1.0 - pow(1.0 - _k, 3.0)
	scale = Vector3.ONE * maxf(0.01, e)
	_globe.rotation.y = _t * 0.10
	_fond.scale = Vector3.ONE * (1.0 + 0.04 * sin(_t * 1.6))
	_feu.light_energy = 1.9 * _k
