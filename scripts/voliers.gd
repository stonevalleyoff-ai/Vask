class_name Voliers
extends Node3D
## Les bêtes de falaise, vivantes : elles tournent haut dans le cirque, au soleil, et battent des ailes de temps en temps.
## Celles qui sont arrêtées en plein virage au-dessus du bassin ne bougent pas : tout l'écart est là.

@export var nombre := 7
## Rayon moyen de leurs cercles.
@export var rayon := 14.0
## Une pose pour planer, deux pour battre des ailes (voir outils/chutes_decor.py).
const POSES := ["volier_b", "volier_a", "volier_c"]
var _mm: Array[MultiMesh] = []
var _b: Array = []


func _ready() -> void:
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/flore.gdshader")
	var r := RandomNumberGenerator.new()
	r.seed = 7
	for n: String in POSES:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.use_custom_data = true
		mm.mesh = load("res://scenes/region/chutes/%s.res" % n)
		mm.instance_count = nombre
		var i := MultiMeshInstance3D.new()
		i.multimesh = mm
		i.material_override = mat
		i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		# elles bougent : on donne d'avance la place qu'elles occupent, pour qu'on ne les perde pas de vue
		i.custom_aabb = AABB(Vector3(-45, -12, -30), Vector3(90, 24, 60))
		add_child(i)
		_mm.append(mm)
	for k in nombre:
		_b.append({"c": Vector3(r.randf_range(-12, 12), r.randf_range(-5, 7), r.randf_range(-6, 2)), "r": rayon * r.randf_range(0.7, 1.2),
			"v": r.randf_range(6.5, 9.0) * (1.0 if k % 3 else -1.0), "a": r.randf() * TAU, "bat": r.randf_range(2.0, 9.0), "reste": 0.0, "e": r.randf_range(1.0, 1.4)})
		for mm in _mm:
			mm.set_instance_color(k, Color.WHITE)
			# la lumière du plein soleil, et un décalage à chacune
			mm.set_instance_custom_data(k, Color(0.35, 0.32, 0.27, r.randf()))


func _process(dt: float) -> void:
	for k in nombre:
		var b: Dictionary = _b[k]
		b.a += dt * b.v / b.r
		b.bat -= dt
		if b.bat <= 0.0:
			b.bat = randf_range(4.0, 11.0)
			b.reste = 0.9
		b.reste = maxf(0.0, b.reste - dt)
		var p: Vector3 = b.c + Vector3(cos(b.a) * b.r, 2.5 * sin(b.a * 0.5 + k), sin(b.a) * b.r)
		var av := (Vector3(-sin(b.a), 0.12 * cos(b.a * 0.5 + k), cos(b.a)) * signf(b.v)).normalized()
		var cote := Vector3.UP.cross(av).normalized()
		var haut := av.cross(cote)
		# elle penche vers le dedans du virage
		var roulis := 0.38 * signf(b.v)
		var c2 := cote * cos(roulis) + haut * sin(roulis)
		var h2 := haut * cos(roulis) - cote * sin(roulis)
		var pose := 0 if b.reste <= 0.0 else 1 + int(b.reste / 0.15) % 2
		for m in _mm.size():
			var e: float = b.e if m == pose else 0.0001
			_mm[m].set_instance_transform(k, Transform3D(Basis(c2 * e, h2 * e, av * e), p))
