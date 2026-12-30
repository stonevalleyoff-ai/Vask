class_name MineFeu
extends Node3D
## Un trou de mine sous le sol de la carrière : un cercle rouge se remplit, puis tout saute. L'origine est au sol.

@export var rayon := 2.5
@export var degats := 17.0
## Secondes avant que ça saute.
var attente := 1.6
var _t := 0.0
var _bord: MeshInstance3D
var _plein: MeshInstance3D
var _mat: StandardMaterial3D
var _bip := 0.0


func _ready() -> void:
	add_to_group("mines_feu")
	_mat = AnimeOs.voile(Color(1.0, 0.25, 0.1, 0.65))
	_bord = MeshInstance3D.new()
	_bord.mesh = TorusMesh.new()
	_bord.mesh.inner_radius = rayon - 0.12
	_bord.mesh.outer_radius = rayon
	_bord.mesh.rings = 36
	_bord.mesh.ring_segments = 3
	_bord.material_override = _mat
	_bord.position.y = 0.08
	_plein = MeshInstance3D.new()
	_plein.mesh = CylinderMesh.new()
	_plein.mesh.top_radius = rayon
	_plein.mesh.bottom_radius = rayon
	_plein.mesh.height = 0.02
	_plein.mesh.radial_segments = 28
	_plein.material_override = AnimeOs.voile(Color(1.0, 0.3, 0.12, 0.24))
	_plein.position.y = 0.06
	for m in [_bord, _plein]:
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(m)
	_plein.scale = Vector3(0.05, 1, 0.05)


func _physics_process(dt: float) -> void:
	_t += dt
	var k := clampf(_t / attente, 0.02, 1.0)
	_plein.scale = Vector3(k, 1, k)
	_mat.albedo_color.a = 0.45 + 0.4 * absf(sin(_t * lerpf(6.0, 22.0, k)))
	_bip -= dt
	if _bip <= 0.0:
		_bip = lerpf(0.4, 0.08, k)
		Sons.jouer_ici("bip", global_position, -8.0, 1.0)
	if _t >= attente:
		_sauter()


func _sauter() -> void:
	set_physics_process(false)
	var e := Effets.ici(self)
	var p := global_position + Vector3(0, 0.3, 0)
	e.impact(p, Vector3.UP, Color(1.0, 0.55, 0.2), 1.9, Color("c7b18c"), true)
	e.debris(p, Vector3.UP, Color("d9c6a4"), 14, 10.0, 0.14)
	e.fumee(p, Vector3.UP, 6, 1.3, 3.0, 1.2, Color(0.9, 0.8, 0.64))
	e.eclairer(p, Color(1.0, 0.6, 0.25), 3.5, 11.0)
	e.souffler(p, rayon + 0.8, 6.0)
	Sons.jouer_ici("explose", p, 2.0, randf_range(0.85, 1.05))
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j:
		var d := Vector2(j.global_position.x - p.x, j.global_position.z - p.z).length()
		if d < 16.0:
			j.secouer(clampf(0.42 - d * 0.026, 0.03, 0.4))
		if d < rayon and j.global_position.y - global_position.y < 2.4:
			j.blesser(degats, p)
	queue_free()
