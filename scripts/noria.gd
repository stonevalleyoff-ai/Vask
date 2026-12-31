class_name Noria
extends Node3D
## Une chaîne sans fin et ses seaux : elle monte d'un côté (+x), redescend de l'autre (-x), sans jamais s'arrêter. L'origine est en bas, au milieu.
## Les formes viennent de outils/prise_pieces.py (« seau », « maillon »).

@export var hauteur := 27.0
@export var ecart := 1.75
@export var nombre := 9
@export var vitesse := 2.2
var _u := 0.0
var _long := 1.0
var _seaux: Array[AnimatableBody3D] = []
var _chaine: MultiMeshInstance3D


func _ready() -> void:
	_long = 2.0 * hauteur + TAU * ecart
	for i in nombre:
		var b := AnimatableBody3D.new()
		b.sync_to_physics = false
		b.add_to_group("lisse")
		add_child(b)
		var m := MeshInstance3D.new()
		m.name = "Dessin"
		m.mesh = load("res://scenes/region/prise_pieces/seau.res")
		m.material_override = Bloc.peint()
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		b.add_child(m)
		var f := CollisionShape3D.new()
		f.shape = BoxShape3D.new()
		f.shape.size = Vector3(2.5, 0.24, 2.5)
		f.position.y = -0.12
		b.add_child(f)
		_seaux.append(b)
	_chaine = MultiMeshInstance3D.new()
	_chaine.multimesh = MultiMesh.new()
	_chaine.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	_chaine.multimesh.mesh = load("res://scenes/region/prise_pieces/maillon.res")
	_chaine.multimesh.instance_count = int(_long / 1.25)
	_chaine.material_override = Bloc.peint()
	_chaine.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_chaine)
	var s := AudioStreamPlayer3D.new()
	s.bus = &"Effets"
	s.stream = Sons.boucle("eau_court")
	s.volume_db = -10.0
	s.unit_size = 6.0
	s.max_distance = 30.0
	add_child(s)
	s.play.call_deferred()
	_placer()


## Un point du tour, à d mètres du départ : la place, et l'angle de la chaîne (0 : elle monte).
func _point(d: float) -> Array:
	d = fposmod(d, _long)
	if d < hauteur:
		return [Vector3(ecart, d, 0), 0.0]
	d -= hauteur
	if d < PI * ecart:
		var a := d / ecart
		return [Vector3(cos(a) * ecart, hauteur + sin(a) * ecart, 0), a]
	d -= PI * ecart
	if d < hauteur:
		return [Vector3(-ecart, hauteur - d, 0), PI]
	d -= hauteur
	var b := PI + d / ecart
	return [Vector3(cos(b) * ecart, sin(b) * ecart, 0), b]


func _placer() -> void:
	for i in nombre:
		var q := _point(_u + _long * i / nombre)
		var p: Vector3 = q[0]
		# les seaux restent droits, et passent de l'autre côté de la chaîne en haut et en bas
		var c := cos(q[1])
		_seaux[i].position = p + Vector3(1.55 * c, 0, 0)
		_seaux[i].get_node("Dessin").rotation.y = acos(clampf(c, -1.0, 1.0))
	var n := _chaine.multimesh.instance_count
	for k in n:
		var q := _point(_u + _long * k / n)
		_chaine.multimesh.set_instance_transform(k, Transform3D(Basis(Vector3(0, 0, 1), q[1]), q[0]))


func _physics_process(dt: float) -> void:
	_u = fposmod(_u + vitesse * dt, _long)
	_placer()
