class_name YeuxRouges
extends Node3D
## Dans le noir, on ne voit des pirates que leurs yeux.

var pirate: Pirate
var _m: StandardMaterial3D
var _t := 0.0


static func poser(p: Pirate) -> YeuxRouges:
	var y := YeuxRouges.new()
	y.pirate = p
	p.get_parent().add_child(y)
	return y


func _ready() -> void:
	_m = Portail._lueur(Color("ff3a1e"))
	for s: float in [-0.075, 0.075]:
		var b := MeshInstance3D.new()
		b.mesh = SphereMesh.new()
		b.mesh.radius = 0.075
		b.mesh.height = 0.10
		b.mesh.radial_segments = 8
		b.mesh.rings = 4
		b.position = Vector3(s, 0, -0.20)
		b.material_override = _m
		b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(b)


func eteindre() -> void:
	var t := create_tween()
	t.tween_property(self, "scale", Vector3.ONE * 0.01, 0.5)
	t.tween_callback(queue_free)


func _process(dt: float) -> void:
	_t += dt
	if not is_instance_valid(pirate) or pirate.mort:
		queue_free()
		return
	global_position = pirate._oeil()
	global_rotation.y = pirate.global_rotation.y
	# de loin, deux braises ; de près, elles reprennent leur taille
	var c := get_viewport().get_camera_3d()
	if c and scale.x > 0.5:
		for b in get_children():
			b.scale = Vector3.ONE * clampf(c.global_position.distance_to(global_position) * 0.13, 0.7, 2.2)
	# un clignement, de temps en temps
	visible = fmod(_t + pirate.get_instance_id() % 7, 3.7) > 0.12
