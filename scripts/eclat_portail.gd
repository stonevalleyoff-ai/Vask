class_name EclatPortail
extends Node3D
## Éclat de passage : deux charges de portail. Il repousse au bout d'un moment.

@export var charges := 2
@export var repousse := 14.0
var _absent := 0.0
var _t := randf() * 6.0
var _dessin: Node3D


func _ready() -> void:
	_dessin = Node3D.new()
	add_child(_dessin)
	for i in 3:
		var m := MeshInstance3D.new()
		m.mesh = PrismMesh.new() if i == 0 else TorusMesh.new()
		if i == 0:
			var o := SphereMesh.new()             # huit faces : un octaèdre
			o.radial_segments = 4
			o.rings = 1
			o.radius = 0.24
			o.height = 0.72
			m.mesh = o
		else:
			m.mesh.inner_radius = 0.36 + 0.10 * i
			m.mesh.outer_radius = 0.40 + 0.10 * i
			m.mesh.rings = 24
			m.mesh.ring_segments = 6
			m.rotation = Vector3(1.1 * i, 0.5 * i, 0)
		m.material_override = Portail._lueur(Portails.TEINTES[0] if i != 1 else Portails.TEINTES[1])
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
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
