class_name GrandSeuil
extends Node3D
## Un Seuil : une grande porte ronde des Oumé, d'une région à l'autre. Elle dort tant que Soren n'a pas le Passage.
## Celles de l'Observatoire et du sanctuaire de l'Ancre mènent à la Gare des Seuils, dans la Cité muette, et en reviennent. Il regarde vers +z ; l'origine est au milieu de l'anneau.

const RAYON := 2.6
@export var vers := "cite"
@export var code := "ci12"
@export var entree := "seuil"
var _k := 0.0
var _region: Region
var _lames: Array[Node3D] = []
var _vue: ShaderMaterial
var _feu: OmniLight3D
var _dit := false
var _ouvre := false
## Vient de servir : on ne repart pas aussitôt.
var _repos := 1.5


func _ready() -> void:
	add_to_group("scannables")
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	var c := PieceOumee.new()
	c.forme = "observatoire_pieces/seuil_cadre"
	add_child(c)
	var v := MeshInstance3D.new()
	var d := QuadMesh.new()
	d.size = Vector2.ONE * RAYON * 2.12
	v.mesh = d
	_vue = ShaderMaterial.new()
	_vue.shader = load("res://shaders/seuil.gdshader")
	v.material_override = _vue
	v.position.z = 0.06
	v.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(v)
	for k in 12:
		var q := Node3D.new()
		q.basis = Basis(Vector3.BACK, TAU * k / 12.0) * Basis(Vector3.RIGHT, PI * 0.5)
		q.position.z = 0.20 + 0.012 * (k % 2)
		var m := MeshInstance3D.new()
		m.mesh = load("res://scenes/region/observatoire_pieces/seuil_lame.res")
		m.material_override = Bloc.peint()
		q.add_child(m)
		add_child(q)
		_lames.append(m)
	_feu = OmniLight3D.new()
	_feu.light_color = Color(0.62, 0.90, 0.88)
	_feu.omni_range = 9.0
	_feu.light_energy = 0.0
	_feu.position.z = 1.6
	add_child(_feu)


func centre() -> Vector3:
	return global_position


func fiche() -> Array:
	return ["seuil", "Seuil oumé", "Une porte entre deux régions. " + ("Il en reste quatre. Celle-ci te connaît." if _region and _region.portail else "Elle dort. Il lui manque une clé, ou quelqu'un.")]


func _physics_process(dt: float) -> void:
	if _region == null or _region.en_route:
		return
	_repos -= dt
	var j := _region.joueur
	var l := to_local(j.global_position + Vector3(0, 0.9, 0))
	var pres := l.length() < 13.0 and l.z > -1.0
	if pres and _region.portail and not _ouvre:
		_ouvre = true
		Sons.jouer_ici("porte", global_position, 4.0, 0.55)
		Sons.jouer("energie", -6.0, 0.6)
	elif not pres and l.length() > 18.0:
		_ouvre = false
	if pres and not _region.portail and not _dit and l.length() < 7.0:
		_dit = true
		_region.hud.dire("Un grand anneau, fermé. Il attend quelque chose que tu n'as pas.", 4.0)
	_k = move_toward(_k, 1.0 if _ouvre else 0.0, dt * 0.6)
	var e := _k * _k * (3.0 - 2.0 * _k)
	for m in _lames:
		m.position.x = 2.95 * e
		m.visible = e < 0.98
	_vue.set_shader_parameter("ouvert", e)
	_feu.light_energy = 1.8 * e
	if _k >= 1.0 and _repos <= 0.0 and j.actif and absf(l.z) * scale.z < 1.05 and Vector2(l.x, l.y).length() < RAYON:
		Sons.jouer("dash", -4.0, 0.6)
		_region.faire("seuils")
		_region.aller(vers, code, entree)
