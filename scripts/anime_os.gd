class_name AnimeOs
extends RefCounted
## Fait bouger un squelette os par os, sans animation enregistrée.
## Les angles tournent autour des axes du modèle : X négatif, un membre qui pend part vers l'avant.

static var _matieres := {}

var sq: Skeleton3D
var os := {}
var _avant := {}
var _repos := {}
var _pose := {}


func _init(modele: Node) -> void:
	sq = modele.find_children("*", "Skeleton3D", true, false)[0]
	for i in sq.get_bone_count():
		var n := sq.get_bone_name(i)
		var r := sq.get_bone_global_rest(i).basis.get_rotation_quaternion()
		os[n] = i
		_repos[n] = r
		_avant[n] = sq.get_bone_rest(i).basis.get_rotation_quaternion() * r.inverse()
		_pose[n] = Vector3.ZERO


## k : part du chemin faite vers la pose voulue (1 = tout de suite).
func poser(angles: Dictionary, k: float) -> void:
	for n in os:
		var e: Vector3 = (_pose[n] as Vector3).lerp(angles.get(n, Vector3.ZERO), k)
		_pose[n] = e
		var q := Quaternion(Vector3.RIGHT, e.x) * Quaternion(Vector3.UP, e.y) * Quaternion(Vector3.BACK, e.z)
		sq.set_bone_pose_rotation(os[n], _avant[n] * q * _repos[n])


func dessins() -> Array:
	return sq.get_parent().find_children("*", "MeshInstance3D", true, false) if sq.find_children("*", "MeshInstance3D", true, false).is_empty() else sq.find_children("*", "MeshInstance3D", true, false)


## Yeux moins éblouissants et teinte d'ensemble. Les matières sont copiées une fois par modèle, puis partagées.
func teinter(nom: String, teinte: Color, lueur: float) -> void:
	for d in dessins():
		for k in d.mesh.get_surface_count():
			var cle := "%s%d" % [nom, k]
			if not _matieres.has(cle):
				var m: StandardMaterial3D = d.mesh.surface_get_material(k).duplicate()
				if m.emission_enabled:
					m.emission_energy_multiplier = lueur
				else:
					m.albedo_color = teinte
				_matieres[cle] = m
			d.set_surface_override_material(k, _matieres[cle])


static func voile(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = c
	return m
