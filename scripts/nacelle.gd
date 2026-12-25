class_name Nacelle
extends AnimatableBody3D
## Nacelle de chantier emballée. Trop rapide pour s'y poser : elle éjecte. Le Frein la fige presque,
## là où elle se trouve à cet instant. Il faut donc tirer au bon moment.

@export var taille := Vector3(5, 0.8, 4.6)
## Déplacement de part et d'autre de sa position de départ.
@export var course := Vector3(0, 0, 4)
@export var vitesse_rapide := 3.4
@export var vitesse_lente := 0.2
@export var marge_frein := 4.0
@export var phase := 0.0
var _frein := 0.0
var _base := Vector3.ZERO
var _lisere: StandardMaterial3D


func _ready() -> void:
	sync_to_physics = false
	add_to_group("freinable")
	add_to_group("lisse")
	_base = position
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = taille
	add_child(f)
	var m := MeshInstance3D.new()
	m.mesh = BoxMesh.new()
	m.mesh.size = taille
	m.material_override = Bloc.materiau(Bloc.Matiere.ROUILLE)
	add_child(m)
	_lisere = StandardMaterial3D.new()
	_lisere.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var l := MeshInstance3D.new()
	l.mesh = BoxMesh.new()
	l.mesh.size = Vector3(taille.x + 0.06, 0.16, taille.z + 0.06)
	l.material_override = _lisere
	add_child(l)


func freiner(t: float) -> void:
	_frein = t + 1.0
	remove_from_group("lisse")


func ralentie() -> bool:
	return _frein > 0.0


func _physics_process(dt: float) -> void:
	_frein -= dt
	phase = fposmod(phase + dt * (vitesse_lente if ralentie() else vitesse_rapide), TAU)
	position = _base + course * sin(phase)
	_lisere.albedo_color = Color("8fe9ff") if ralentie() else Color("ff4a2b")
	if ralentie():
		return
	if not is_in_group("lisse"):
		add_to_group("lisse")
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or not j.actif:
		return
	var d := j.global_position - global_position - Vector3(0, taille.y / 2.0, 0)
	if absf(d.x) < taille.x / 2.0 + 0.3 and absf(d.z) < taille.z / 2.0 + 0.3 and d.y > -0.3 and d.y < 0.3:
		j.blesser(6.0)
		j.velocity = course.normalized() * signf(cos(phase)) * 14.0 + Vector3(0, 6, 0)
		j.message.emit("Trop rapide pour s'y poser. Fige-la avec le Frein.", 2.5)
