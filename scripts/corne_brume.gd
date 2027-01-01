class_name CorneBrume
extends StaticBody3D
## Une corne de brume de la Main Noire, un chiffon enfoncé dans le pavillon : depuis qu'elle nage dessous, plus personne n'ose y souffler.
## Un tir fait sauter le chiffon, et la corne hurle. La Couveuse vient toujours voir. Si elle mord à côté, la corne est perdue.
## L'origine est au pavillon ; le dessin est le nœud Dessin, tourné vers +z.
## La salle dont les pirates sont là, même si Soren n'y est pas encore entré.
@export var garnison := ""
const HURLE := 5.5
const REPOS := 16.0
var cassee := false
var _t := 0.0
var _chiffon: MeshInstance3D
var _region: Region
var _son: AudioStreamPlayer3D


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	collision_layer = 5
	collision_mask = 0
	add_to_group("cibles")
	add_to_group("cornes")
	add_to_group("scannables")
	for q in [[Vector3(1.4, 1.4, 1.9), Vector3(0, 0, 0.3)], [Vector3(0.3, 2.3, 0.3), Vector3(0, -1.2, 0)]]:
		var f := CollisionShape3D.new()
		f.shape = BoxShape3D.new()
		f.shape.size = q[0]
		f.position = q[1]
		add_child(f)
	_chiffon = MeshInstance3D.new()
	_chiffon.mesh = SphereMesh.new()
	_chiffon.mesh.radius = 0.5
	_chiffon.mesh.height = 0.8
	_chiffon.mesh.radial_segments = 8
	_chiffon.mesh.rings = 4
	_chiffon.rotation.x = PI / 2.0
	_chiffon.position.z = 0.92
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color("a58e78")
	_chiffon.material_override = m
	_chiffon.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_chiffon)
	_son = AudioStreamPlayer3D.new()
	_son.stream = Sons.boucle("corne")
	_son.unit_size = 22.0
	_son.max_distance = 180.0
	_son.volume_db = -60.0
	_son.pitch_scale = 0.92 + 0.16 * fmod(absf(position.x) * 0.37, 1.0)
	add_child(_son)
	if _region.fait("fb_alerte"):
		cassee = true
		_chiffon.visible = false
		remove_from_group("cibles")
		$Dessin.rotation = Vector3(1.3, 0.4, 0.7)
		$Dessin.position = Vector3(0.3, -1.6, 0.5)


func centre() -> Vector3:
	return global_position


func hurle() -> bool:
	return _t > REPOS


func toucher(_n: float, p: Vector3) -> void:
	Etincelles.creer(get_parent(), p, Color("fdf0c8"), 8, 6.0, 0.08)
	if not cassee and _t <= 0.0:
		sonner(HURLE)


func sonner(duree: float) -> void:
	if cassee:
		return
	_chiffon.visible = false
	if garnison != "" and _region.avec_pirates:
		_region._reveiller(garnison)
	_t = REPOS + duree
	_son.play()
	_son.volume_db = 4.0
	get_tree().call_group("traqueuse", "appeler", global_position - Vector3(0, 1.0, 0), true)
	# les pirates savent très bien ce qui vient
	for q in get_tree().get_nodes_in_group("pirates"):
		if q is Pirate and q.global_position.distance_to(global_position) < 34.0:
			q.effrayer(0.55)


## La bête vient de mordre à côté.
func casser() -> void:
	if cassee:
		return
	cassee = true
	_t = 0.0
	_son.stop()
	remove_from_group("cibles")
	collision_layer = 0
	Sons.jouer_ici("casse_tole1", global_position, 4.0, 0.7)
	Etincelles.creer(get_parent(), global_position, Color("ffb35a"), 30, 9.0, 0.2)
	var w := create_tween()
	w.tween_property($Dessin, "rotation", Vector3(1.3, 0.4, 0.7), 0.5).set_trans(Tween.TRANS_BOUNCE)
	w.parallel().tween_property($Dessin, "position", Vector3(0.3, -1.6, 0.5), 0.5).set_trans(Tween.TRANS_BOUNCE)


func _process(dt: float) -> void:
	if _t <= 0.0:
		return
	_t -= dt
	if _t > REPOS:
		$Dessin.position = Vector3(randf_range(-0.02, 0.02), randf_range(-0.02, 0.02), 0)
	elif _son.playing:
		_son.volume_db -= dt * 30.0
		if _son.volume_db < -45.0:
			_son.stop()
	if _t <= 0.0:
		_chiffon.visible = false


func fiche() -> Array:
	return ["corne_brume", "Corne de brume", "Une alarme. Quelqu'un lui a enfoncé un chiffon dans la gorge, et l'a cousu. Un tir suffirait à le faire sauter."]
