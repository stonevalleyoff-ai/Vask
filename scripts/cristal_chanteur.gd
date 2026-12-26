class_name CristalChanteur
extends StaticBody3D
## Un grand cristal qui donne une note quand un tir le touche.

signal chante(note: int)
const RATIOS := [1.0, 1.1892, 1.4983, 1.7818, 2.2449]      # du plus grave au plus aigu
const TEINTES := [Color(0.35, 0.5, 1.0), Color(0.3, 0.95, 1.0), Color(0.45, 1.0, 0.55), Color(1.0, 0.8, 0.35), Color(1.0, 0.42, 0.75)]
@export_range(0, 4) var note := 0
@export var haut := 5.0
var lueur := 0.0
var _mat: ShaderMaterial
var _voix: AudioStreamPlayer3D
var _dessin: MeshInstance3D


func _ready() -> void:
	collision_layer = 5
	collision_mask = 0
	add_to_group("cibles")
	add_to_group("lisse")
	var m := MeshInstance3D.new()
	m.mesh = load("res://scenes/region/grottes/cristal_chant.res")
	m.scale = Vector3(haut * 0.8, haut, haut * 0.8)
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/chanteur.gdshader")
	var t: Color = TEINTES[note]
	_mat.set_shader_parameter("teinte", Vector3(t.r, t.g, t.b))
	m.material_override = _mat
	add_child(m)
	_dessin = m
	var f := CollisionShape3D.new()
	f.shape = CapsuleShape3D.new()
	f.shape.radius = haut * 0.19
	f.shape.height = haut * 1.02
	f.position.y = haut * 0.46
	add_child(f)
	_voix = AudioStreamPlayer3D.new()
	_voix.bus = &"Effets"
	_voix.stream = Sons.son("chant")
	_voix.pitch_scale = RATIOS[note]
	_voix.unit_size = 26.0
	_voix.max_distance = 90.0
	_voix.position.y = haut * 0.6
	_voix.max_polyphony = 3
	add_child(_voix)


func centre() -> Vector3:
	return global_position + Vector3(0, haut * 0.5, 0)


func toucher(_n: float, p: Vector3) -> void:
	sonner(true)
	Etincelles.creer(get_parent(), p, TEINTES[note], 12, 4.0, 0.08)
	chante.emit(note)


## visible : le cristal s'éclaire. Pendant la démonstration, seul le scan le montre.
func sonner(visible_: bool) -> void:
	_voix.play()
	if visible_:
		lueur = 1.0


func _process(dt: float) -> void:
	lueur = maxf(0.0, lueur - dt * 1.1)
	_mat.set_shader_parameter("lueur", lueur * lueur)
