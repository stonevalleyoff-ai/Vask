class_name Debris
extends Node3D
## Tout ce qui tombe sans fin dans le Grand Vide : des rochers, des poutres, des jarres, des portes. Un décor : Soren passe au travers.

@export var pieces: PackedStringArray = []
@export var dossier := "res://scenes/region/vide_pieces/"
@export var nombre := 90
## Où : le milieu et la demi-taille de la boîte. Le chemin des pierres à figer reste libre.
@export var milieu := Vector3.ZERO
@export var demi := Vector3(40, 40, 8)
@export var vitesse := Vector2(2.5, 9.0)
@export var libres := PackedVector3Array()          # x, z, rayon : rien ne tombe là
var _mm: Array[MultiMesh] = []
var _d: Array[Dictionary] = []


func _ready() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 12
	var par := maxi(1, nombre / maxi(1, pieces.size()))
	for k in pieces.size():
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = load(dossier + pieces[k] + ".res")
		mm.instance_count = par
		_mm.append(mm)
		var i := MultiMeshInstance3D.new()
		i.multimesh = mm
		i.material_override = Bloc.peint()
		i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		i.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		i.custom_aabb = AABB(milieu - demi - Vector3.ONE * 4.0, demi * 2.0 + Vector3.ONE * 8.0)
		add_child(i)
		for n in par:
			var p := Vector3.ZERO
			for essai in 12:
				p = milieu + Vector3(r.randf_range(-demi.x, demi.x), 0, r.randf_range(-demi.z, demi.z))
				if not _gene(p):
					break
			_d.append({"m": k, "i": n, "p": p, "y": r.randf() * demi.y * 2.0, "v": r.randf_range(vitesse.x, vitesse.y), "a": Vector3(r.randfn(), r.randfn(), r.randfn()).normalized(), "w": r.randf_range(-0.9, 0.9), "o": r.randf() * TAU, "e": r.randf_range(0.6, 1.5)})


func _gene(p: Vector3) -> bool:
	for q in libres:
		if Vector2(p.x - q.x, p.z - q.y).length() < q.z:
			return true
	return false


func _process(_dt: float) -> void:
	var t := Time.get_ticks_msec() * 0.001
	for d in _d:
		var y := fposmod(d.y - d.v * t, demi.y * 2.0)
		# il grossit en arrivant, et se perd en bas
		var e: float = d.e * clampf(minf(y, demi.y * 2.0 - y) * 0.5, 0.001, 1.0)
		_mm[d.m].set_instance_transform(d.i, Transform3D(Basis(d.a, d.o + d.w * t).scaled(Vector3.ONE * e), Vector3(d.p.x, milieu.y - demi.y + y, d.p.z)))
