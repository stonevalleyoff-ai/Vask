class_name EclatPortail
extends Node3D
## Deux blocs de passage à ramasser, une munition par portail. Ils reviennent au bout d'un moment.

@export var charges := 2
@export var repousse := 14.0
var _absent := 0.0
var _t := randf() * 6.0
var _dessin: Node3D


func _ready() -> void:
	_dessin = Node3D.new()
	add_child(_dessin)
	for i in 2:
		var m := Portail.bloc(Portails.TEINTES[i])
		m.position = Vector3(0, 0.42 - 0.84 * i, 0)
		m.scale = Vector3.ONE * 1.4
		m.rotation.y = PI * 0.5 * i
		_dessin.add_child(m)


func _process(dt: float) -> void:
	_t += dt
	_absent -= dt
	_dessin.visible = _absent <= 0.0
	if not _dessin.visible:
		return
	_dessin.position.y = 1.15 + 0.10 * sin(_t * 2.0)
	_dessin.rotation = Vector3(0.25 * sin(_t * 0.9), _t * 1.4, 0)
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j and j.portails and (j.global_position + Vector3(0, 0.9, 0)).distance_to(_dessin.global_position) < 1.7 and j.portails.recharger(charges):
		_absent = repousse
		Etincelles.creer(get_parent(), _dessin.global_position, Portails.TEINTES[0], 26, 5.0, 0.08)
		Sons.jouer("energie", -8.0, 1.5)
