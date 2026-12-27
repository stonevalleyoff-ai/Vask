class_name Jet
extends Node3D
## Bouche d'eau sous pression : elle crache à intervalles réguliers et pousse Soren dans le vide. L'axe est -Z.

@export var long := 9.0
@export var periode := 2.8
@export var duree := 1.1
@export var decalage := 0.0
var _region: Aqueduc
var _mat: ShaderMaterial
var _dessin: MeshInstance3D
var _t := 0.0
var _k := 0.0


func _ready() -> void:
	var p := get_parent()
	while p and not p is Aqueduc:
		p = p.get_parent()
	_region = p
	_t = decalage
	var b := MeshInstance3D.new()
	b.mesh = TorusMesh.new()
	b.mesh.inner_radius = 0.42
	b.mesh.outer_radius = 0.72
	b.mesh.rings = 14
	b.mesh.ring_segments = 6
	b.rotation.x = PI / 2.0
	b.material_override = Bloc.materiau(Bloc.Matiere.DORE)
	add_child(b)
	_dessin = MeshInstance3D.new()
	_dessin.mesh = Aqueduc.forme("jet")
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/flot.gdshader")
	_mat.set_shader_parameter("grain", load("res://modeles/grain_grotte.png"))
	_dessin.material_override = _mat
	_dessin.scale.z = long / 9.0
	add_child(_dessin)


func _physics_process(dt: float) -> void:
	if not _region.eau or _region.salle == null or _region.salle.code != "q8":
		_mat.set_shader_parameter("front", 0.0)
		return
	_t = fmod(_t + dt, periode)
	var souffle := _t > periode - duree - 0.45 and _t <= periode - duree
	var tire := _t > periode - duree
	if souffle and randf() < 0.3:
		Effets.ici(self).gerbe(global_position, -global_basis.z, Color("bfeee6"), 3, 3.0, 30.0, 0.09, 0.3)
	if tire and _k == 0.0:
		Sons.jouer_ici("vapeur", global_position, -3.0, 1.2)
	_k = move_toward(_k, 1.0 if tire else 0.0, dt * (9.0 if tire else 4.0))
	_mat.set_shader_parameter("front", _k * 14.0)
	if _k < 0.7:
		return
	var l := to_local(_region.joueur.global_position + Vector3(0, 0.9, 0))
	if l.z < 0.0 and l.z > -long and absf(l.x) < 0.85 and absf(l.y) < 1.25:
		_region.joueur.pousser(-global_basis.z * 10.0 + Vector3(0, 2.5, 0), 4.0)
		Sons.jouer("plouf", -4.0, 1.1)
