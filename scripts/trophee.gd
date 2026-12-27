class_name Trophee
extends Node3D
## Au bout d'une salle d'épreuve : un solide d'or qui flotte. Le toucher, c'est avoir compris le pouvoir.

@export var texte := "Épreuve réussie."
var pris := false
var _t := 0.0
var _d: Node3D


func _ready() -> void:
	_d = Node3D.new()
	add_child(_d)
	for i in 3:
		var m := MeshInstance3D.new()
		if i == 0:
			m.mesh = SphereMesh.new()
			m.mesh.radial_segments = 4
			m.mesh.rings = 1
			m.mesh.radius = 0.42
			m.mesh.height = 1.1
			m.material_override = Portail._lueur(Lisere.FIGE)
		else:
			m.mesh = TorusMesh.new()
			m.mesh.inner_radius = 0.62 + 0.2 * i
			m.mesh.outer_radius = 0.70 + 0.2 * i
			m.mesh.rings = 32
			m.mesh.ring_segments = 6
			m.rotation = Vector3(0.9 * i, 0.4, 0.5 * i)
			m.material_override = Bloc.materiau(Bloc.Matiere.PALE)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_d.add_child(m)


func _process(dt: float) -> void:
	_t += dt
	_d.position.y = 1.5 + 0.12 * sin(_t * 1.8)
	_d.rotation = Vector3(0.2 * sin(_t), _t * 0.9, 0)
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if pris or j == null or (j.global_position + Vector3(0, 1, 0)).distance_to(_d.global_position) > 2.1:
		return
	pris = true
	_d.scale = Vector3.ONE * 0.6
	Etincelles.creer(get_parent(), _d.global_position, Lisere.FIGE, 50, 7.0, 0.1)
	Sons.jouer("chant", -2.0)
	j.message.emit(texte, 5.0)
