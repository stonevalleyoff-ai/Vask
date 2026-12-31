class_name BouchePrise
extends Node3D
## La prise d'eau, vue de l'aqueduc des Dunes : une vanne de pierre qui ne s'ouvre que de l'autre côté. Une fois Soren passé par là, elle reste ouverte.
## Elle regarde vers +z. Les formes viennent de outils/prise_pieces.py.

const RAYON := 2.05
@export var vers := "prise"
@export var code := "pe5"
@export var entree := "aqueduc"
var ouverte := false
var _region: Region
var _vanne: Node3D
var _mur: CollisionShape3D
var _dit := false


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	add_child(_forme("bouche"))
	_vanne = _forme("vanne")
	_vanne.position = Vector3(0, 0, -0.5)
	add_child(_vanne)
	# le tuyau : quatre côtés et le fond
	var c := StaticBody3D.new()
	add_child(c)
	for b: Array in [[Vector3(0, -RAYON - 0.02, -1.1), Vector3(3.2, 0.3, 2.6)], [Vector3(0, RAYON + 0.3, -1.1), Vector3(5, 0.7, 2.6)], [Vector3(-RAYON - 0.3, 0, -1.1), Vector3(0.7, 4.4, 2.6)], [Vector3(RAYON + 0.3, 0, -1.1), Vector3(0.7, 4.4, 2.6)], [Vector3(0, 0, -2.3), Vector3(5, 5, 0.2)]]:
		var f := CollisionShape3D.new()
		f.shape = BoxShape3D.new()
		f.shape.size = b[1]
		f.position = b[0]
		c.add_child(f)
	_mur = CollisionShape3D.new()
	_mur.shape = BoxShape3D.new()
	_mur.shape.size = Vector3(4.2, 4.2, 0.5)
	_mur.position = Vector3(0, 0, -0.5)
	c.add_child(_mur)


func _forme(n: String) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = load("res://scenes/region/prise_pieces/%s.res" % n)
	m.material_override = Bloc.peint()
	return m


## La vanne roule sur le côté. vite : elle était déjà ouverte.
func ouvrir(vite := false) -> void:
	if ouverte:
		return
	ouverte = true
	_mur.disabled = true
	var la := Vector3(3.75, 0, 0.35)
	if vite:
		_vanne.position = la
		_vanne.rotation.z = -PI * 0.55
		return
	Sons.jouer_ici("grince", global_position, 0.0, 0.5)
	Sons.jouer_ici("eboule", global_position, -4.0, 0.7)
	var t := create_tween()
	t.tween_property(_vanne, "position", Vector3(0, 0, 0.35), 0.5)
	t.tween_property(_vanne, "position", la, 1.6).set_trans(Tween.TRANS_SINE)
	t.parallel().tween_property(_vanne, "rotation:z", -PI * 0.55, 1.6).set_trans(Tween.TRANS_SINE)


## Devant la bouche, debout, le regard vers la salle.
func arrivee() -> Vector3:
	return global_position + global_basis.z * 1.8 + Vector3(0, -RAYON + 0.3, 0)


func _physics_process(_dt: float) -> void:
	if _region == null or _region.en_route or not _region.joueur.actif:
		return
	if not ouverte:
		if _region.fait("prise"):
			ouvrir(true)
		elif not _dit and _region.joueur.global_position.distance_to(global_position) < 4.6:
			_dit = true
			_region.joueur.message.emit("Une vanne de pierre. De l'autre côté, de l'eau qui court. Elle ne s'ouvre pas d'ici.", 4.0)
		return
	var p := to_local(_region.joueur.global_position + Vector3(0, 0.9, 0))
	if absf(p.x) < 1.6 and absf(p.y) < 2.2 and p.z < -0.9 and p.z > -2.4:
		_region.aller(vers, code, entree)
