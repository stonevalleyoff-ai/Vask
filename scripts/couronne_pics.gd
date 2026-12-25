class_name CouronnePics
extends Node3D
## Un cercle de pics de verre qui jaillit du sol, puis se rétracte.

var _t := 0.0
var _r := 2.0
var _degats := 14.0
var _sorti := false
var _dessin: MultiMeshInstance3D


func jaillir(p: Vector3, r: float, retard: float, degats: float) -> void:
	global_position = p
	_r = r
	_t = -retard
	_degats = degats
	var n := int(r * 5.2)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = PicVerre.maille()
	mm.instance_count = n
	for i in n:
		var a := TAU * i / n + randf_range(-0.06, 0.06)
		var d := Vector3(cos(a), 0, sin(a))
		var h := randf_range(0.9, 1.7)
		var b := Basis(d.cross(Vector3.UP).normalized(), -randf_range(0.1, 0.4))
		mm.set_instance_transform(i, Transform3D(b.scaled_local(Vector3(1.1, h, 1.1)), d * (r + randf_range(-0.25, 0.25)) + Vector3(0, h * 0.42, 0)))
	_dessin = MultiMeshInstance3D.new()
	_dessin.multimesh = mm
	_dessin.material_override = PicVerre.matiere()
	add_child(_dessin)
	_dessin.scale.y = 0.001
	_dessin.visible = false


func _physics_process(dt: float) -> void:
	_t += dt
	if _t < 0.0:
		return
	_dessin.visible = true
	_dessin.scale.y = maxf(0.001, minf(_t / 0.07, 1.0) if _t < 0.75 else 1.0 - (_t - 0.75) / 0.25)
	if not _sorti:
		_sorti = true
		Sons.jouer("bulle", -9.0, 1.3)
	if _t < 0.22:
		var j: Joueur = get_tree().get_first_node_in_group("joueur")
		var d := Vector2(j.global_position.x - global_position.x, j.global_position.z - global_position.z).length()
		if absf(d - _r) < 0.8 and j.global_position.y - global_position.y < 0.75:
			j.blesser(_degats, global_position)
	if _t > 1.0:
		queue_free()
