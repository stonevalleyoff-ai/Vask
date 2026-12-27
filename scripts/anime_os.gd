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
var _origine := {}
## Os confiés à quelqu'un d'autre (les pattes) : poser() n'y touche pas.
var exclus := {}


func _init(modele: Node) -> void:
	sq = modele.find_children("*", "Skeleton3D", true, false)[0]
	for i in sq.get_bone_count():
		var n := sq.get_bone_name(i)
		var r := sq.get_bone_global_rest(i).basis.get_rotation_quaternion()
		os[n] = i
		_repos[n] = r
		_avant[n] = sq.get_bone_rest(i).basis.get_rotation_quaternion() * r.inverse()
		_pose[n] = Vector3.ZERO
		_origine[n] = sq.get_bone_global_rest(i).origin


## k : part du chemin faite vers la pose voulue (1 = tout de suite).
func poser(angles: Dictionary, k: float) -> void:
	for n in os:
		if exclus.has(n):
			continue
		var e: Vector3 = (_pose[n] as Vector3).lerp(angles.get(n, Vector3.ZERO), k)
		_pose[n] = e
		var q := Quaternion(Vector3.RIGHT, e.x) * Quaternion(Vector3.UP, e.y) * Quaternion(Vector3.BACK, e.z)
		sq.set_bone_pose_rotation(os[n], _avant[n] * q * _repos[n])


## Tourne un os, dans les axes du modèle, par rapport à son parent.
func fixer(n: String, q: Quaternion) -> void:
	sq.set_bone_pose_rotation(os[n], _avant[n] * q * _repos[n])


## Où en sont les os d'une chaîne, du bassin vers la tête : [rotation, position], dans le repère du modèle.
func chaine(noms: Array) -> Dictionary:
	var r := {}
	var d := Quaternion.IDENTITY
	var p: Vector3 = _origine[noms[0]]
	for i in noms.size():
		var n: String = noms[i]
		if i > 0:
			p += d * ((_origine[n] as Vector3) - _origine[noms[i - 1]])
		var e: Vector3 = _pose[n]
		d = d * Quaternion(Vector3.RIGHT, e.x) * Quaternion(Vector3.UP, e.y) * Quaternion(Vector3.BACK, e.z)
		r[n] = [d, p]
	return r


func origine(n: String) -> Vector3:
	return _origine[n]


func dessins() -> Array:
	return sq.get_parent().find_children("*", "MeshInstance3D", true, false) if sq.find_children("*", "MeshInstance3D", true, false).is_empty() else sq.find_children("*", "MeshInstance3D", true, false)


## Met la bête dans le style dessiné (shaders/bete.gdshader). Les matières sont faites une fois par modèle, puis partagées.
## lueur : force des yeux et des points lumineux. lisere : couleur du ciel ou de la grotte sur le dessus du corps.
func teinter(nom: String, teinte: Color, lueur: float, lisere := Color(0.62, 0.70, 0.80), force := 0.30) -> void:
	for d in dessins():
		peindre(d, nom, teinte, lueur, lisere, force)


static func peindre(d: MeshInstance3D, nom: String, teinte := Color.WHITE, lueur := 0.5, lisere := Color(0.62, 0.70, 0.80), force := 0.30) -> void:
	for k in d.mesh.get_surface_count():
		var cle := "%s%d" % [nom, k]
		if not _matieres.has(cle):
			var a: StandardMaterial3D = d.mesh.surface_get_material(k)
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/bete.gdshader")
			m.set_shader_parameter("points", a.albedo_texture == null)
			m.set_shader_parameter("couleur", a.albedo_texture)
			m.set_shader_parameter("orm", a.roughness_texture)
			m.set_shader_parameter("teinte", teinte if not a.emission_enabled else Color.WHITE)
			m.set_shader_parameter("lueur", lueur if a.emission_enabled else 0.0)
			m.set_shader_parameter("lisere", lisere)
			m.set_shader_parameter("force_lisere", force)
			_matieres[cle] = m
		d.set_surface_override_material(k, _matieres[cle])


static func voile(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = c
	return m
