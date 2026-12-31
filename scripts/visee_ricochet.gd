class_name ViseeRicochet
extends MultiMeshInstance3D
## Quand le Ricochet est en main, un pointillé montre où ira le tir : jusqu'au premier mur, puis les deux rebonds d'après.
## Discret : des points de lumière, plus pâles à chaque rebond.

const NB := 46
const PAS := 0.75
var j: Joueur
var _t := 0.0
var _force := 0.0


func _ready() -> void:
	var m := SphereMesh.new()
	m.radius = 0.035
	m.height = 0.07
	m.radial_segments = 6
	m.rings = 3
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.mesh = m
	multimesh.instance_count = NB
	var t := StandardMaterial3D.new()
	t.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	t.vertex_color_use_as_albedo = true
	t.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	t.disable_fog = true
	material_override = t
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	top_level = true
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	custom_aabb = AABB(Vector3(-500, -200, -500), Vector3(1000, 400, 1000))
	visible = false


func _process(dt: float) -> void:
	if j == null:
		return
	var on := j.arme == "ricochet" and j.actif and not j.tenu and not j.scan and not j.surchauffe
	_force = move_toward(_force, 1.0 if on else 0.0, dt * 5.0)
	visible = _force > 0.01
	if not visible:
		return
	_t += dt
	global_transform = Transform3D.IDENTITY
	var b := j.camera.global_basis
	var oeil := j.camera.global_position
	var but := oeil - b.z * 50.0
	var esp := j.get_world_3d().direct_space_state
	var r := esp.intersect_ray(PhysicsRayQueryParameters3D.create(oeil, but, 1 | 4))
	if not r.is_empty():
		but = r.position
	var o := oeil + b * Vector3(0.26, -0.2, -0.7)
	var d := (but - o).normalized()
	var i := 0
	var s := 1.6 + fposmod(_t * 1.6, PAS)
	for tour in 3:
		r = esp.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + d * 34.0, 1 | 4))
		var l: float = 34.0 if r.is_empty() else o.distance_to(r.position)
		while s < l and i < NB:
			var k := clampf(1.0 - s / 30.0, 0.0, 1.0)
			multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * (0.8 + 0.05 * s)), o + d * s))
			multimesh.set_instance_color(i, Color(0.46, 1.0, 0.66, [0.30, 0.75, 0.50][tour] * _force * (0.35 + 0.65 * k)))
			i += 1
			s += PAS
		if r.is_empty() or r.collider.has_method("toucher") or r.collider.has_method("toucher_tir"):
			break
		s = maxf(0.25, s - l)
		o = (r.position as Vector3) + (r.normal as Vector3) * 0.14
		d = d.bounce(r.normal)
	while i < NB:
		multimesh.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ZERO), Vector3.ZERO))
		i += 1
