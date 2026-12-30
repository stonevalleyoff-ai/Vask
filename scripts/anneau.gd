class_name Anneau
extends Node3D
## Un anneau d'or des fileurs oumés : il flotte, et le Grappin s'y accroche. L'origine est au centre.

var _tore: MeshInstance3D
var _fil: MeshInstance3D
var _mat: StandardMaterial3D
var _t := randf() * 9.0
var _k := 0.0                     # 1 : le Grappin peut le prendre tout de suite
var rayon_cible := 0.8
## Faux : il est pris à une pierre qui tombe. Le fil n'y tient pas.
var libre := true


func _ready() -> void:
	add_to_group("anneaux")
	add_to_group("scannables")
	_mat = StandardMaterial3D.new()
	_mat.albedo_color = Color("e0a83c")
	_mat.roughness = 0.35
	_mat.metallic = 0.2
	_mat.emission_enabled = true
	_mat.emission = Color("ffbe48")
	_mat.emission_energy_multiplier = 0.5
	_tore = MeshInstance3D.new()
	_tore.mesh = TorusMesh.new()
	_tore.mesh.inner_radius = 0.50
	_tore.mesh.outer_radius = 0.76
	_tore.mesh.rings = 28
	_tore.mesh.ring_segments = 8
	_tore.material_override = _mat
	add_child(_tore)
	# deux colliers de pierre claire, et un second cercle tout fin autour
	for a: float in [0.0, PI]:
		var c := MeshInstance3D.new()
		c.mesh = BoxMesh.new()
		c.mesh.size = Vector3(0.36, 0.34, 0.36)
		c.material_override = Bloc.materiau(Bloc.Matiere.PALE)
		c.position = Vector3(cos(a) * 0.63, 0, sin(a) * 0.63)
		c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_tore.add_child(c)
	_fil = MeshInstance3D.new()
	_fil.mesh = TorusMesh.new()
	_fil.mesh.inner_radius = 1.02
	_fil.mesh.outer_radius = 1.08
	_fil.mesh.rings = 32
	_fil.mesh.ring_segments = 4
	_fil.material_override = _mat
	add_child(_fil)
	for m in [_tore, _fil]:
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_process(0.0)


func centre() -> Vector3:
	return global_position


func fiche() -> Array:
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if not libre:
		return ["anneau", "Anneau des fileurs", "Il tombe avec sa pierre. Il faudrait l'arrêter avant d'y lancer un fil."]
	return ["anneau", "Anneau des fileurs", "Il ne tient à rien, et il ne tombe pas. " + ("Ton Grappin s'y accroche." if j and j.grappin else "On dirait qu'il attend un fil.")]


func _process(dt: float) -> void:
	_t += dt
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	var vise := j != null and j.grappin != null and (j.grappin.vise == self or j.grappin.anneau == self)
	_k = move_toward(_k, 1.0 if vise else 0.0, dt * 6.0)
	# il tourne sa face vers Soren, et se balance un peu
	var lacet := 0.0
	if j:
		var d := j.global_position - global_position
		lacet = atan2(d.x, d.z)
	_tore.transform = Transform3D(Basis(Vector3.UP, lacet) * Basis(Vector3.RIGHT, PI / 2.0 + 0.12 * sin(_t * 1.1)), Vector3(0, 0.10 * sin(_t * 0.9), 0)).scaled_local(Vector3.ONE * (1.0 + 0.10 * _k))
	_fil.transform = Transform3D(Basis(Vector3.UP, _t * 0.5) * Basis(Vector3.RIGHT, 1.2 + 0.3 * sin(_t * 0.7)), _tore.position).scaled_local(Vector3.ONE * lerpf(1.0, 1.0 + 0.16 * absf(sin(_t * 5.0)), _k))
	_mat.emission_energy_multiplier = lerpf(0.42 + 0.08 * sin(_t * 1.7), 1.5, _k) if libre else 0.10
