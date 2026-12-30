class_name Detonateur
extends Node3D
## La poignée des dynamiteurs. Soren s'en approche, il appuie : le fil brûle jusqu'au bouchon, et tout saute.
## Un tir sur la caisse marche aussi.

signal enfonce

const CAISSE := preload("res://scenes/region/pirates/detonateur.res")
const POIGNEE := preload("res://scenes/region/pirates/detonateur_poignee.res")
var fait := false
var _tige: MeshInstance3D
var _pres := 0.0
var _feu: OmniLight3D


class Cible extends StaticBody3D:
	var d: Detonateur

	func toucher_tir(_g: String, _p: Vector3, _dir: Vector3) -> Vector3:
		d.appuyer()
		return Vector3.ZERO


func _ready() -> void:
	var c := Cible.new()
	c.d = self
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = Vector3(0.8, 0.75, 0.66)
	f.position.y = 0.37
	c.add_child(f)
	add_child(c)
	var m := MeshInstance3D.new()
	m.mesh = CAISSE
	m.material_override = Bloc.peint()
	add_child(m)
	_tige = MeshInstance3D.new()
	_tige.mesh = POIGNEE
	_tige.material_override = Bloc.peint()
	_tige.position.y = 1.02
	add_child(_tige)
	_feu = OmniLight3D.new()
	_feu.light_color = Color(1.0, 0.45, 0.2)
	_feu.omni_range = 3.5
	_feu.position = Vector3(0, 1.5, 0)
	add_child(_feu)


## Déjà enfoncé dans une partie reprise.
func deja_fait() -> void:
	fait = true
	_tige.position.y = 0.62
	_feu.visible = false


func _physics_process(dt: float) -> void:
	if fait:
		return
	_feu.light_energy = 0.5 + 0.4 * sin(Time.get_ticks_msec() * 0.006)
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	var pres := j != null and j.actif and j.global_position.distance_to(global_position) < 1.9
	_pres = _pres + dt if pres else 0.0
	_tige.position.y = lerpf(1.02, 0.86, clampf(_pres / 0.6, 0.0, 1.0))
	if _pres > 0.6:
		appuyer()


func appuyer() -> void:
	if fait:
		return
	fait = true
	_feu.visible = false
	create_tween().tween_property(_tige, "position:y", 0.62, 0.14)
	Sons.jouer("claque", -4.0, 0.8)
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j:
		j.secouer(0.12)
	enfonce.emit()
