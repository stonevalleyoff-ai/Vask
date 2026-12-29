class_name Eau
extends MeshInstance3D
## Bassin des grottes. On y patauge : pas de collision.

@export var taille := Vector2(10, 10)
@export var fond := Vector3(0.02, 0.15, 0.19)
@export var reflet := Vector3(0.45, 1.0, 0.85)
## Style « réaliste cartoon » : une eau bleue et pleine, un bord net, quelques reflets larges.
@export var dessin := false


func _ready() -> void:
	var p := PlaneMesh.new()
	p.size = taille
	mesh = p
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/eau.gdshader")
	m.set_shader_parameter("grain", load("res://modeles/grain_grotte.png"))
	m.set_shader_parameter("fond", fond)
	m.set_shader_parameter("reflet", reflet)
	m.set_shader_parameter("dessin", dessin)
	material_override = m



# --- le reflet de Soren (essai de solitude) -------------------------------------------------------------------
var _reflet: MeshInstance3D


func _enter_tree() -> void:
	var r := get_parent()
	while r and not r.has_method("discret"):
		r = r.get_parent()
	if r == null or not r.discret() or _reflet:
		return
	var q := PlaneMesh.new()
	q.size = Vector2(2.3, 2.3)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/reflet.gdshader")
	m.render_priority = 3
	_reflet = MeshInstance3D.new()
	_reflet.name = "Reflet"
	_reflet.mesh = q
	_reflet.material_override = m
	_reflet.top_level = true
	_reflet.visible = false
	_reflet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_reflet)


## Il n'apparaît que si Soren a les pieds dans l'eau et regarde vers le bas.
func _process(_dt: float) -> void:
	if _reflet == null:
		return
	var j: Node3D = get_tree().get_first_node_in_group("joueur")
	if j == null or not is_visible_in_tree():
		_reflet.visible = false
		return
	var c: Transform3D = j.camera.global_transform
	var l := to_local(c.origin)
	var v := -c.basis.z
	var k := smoothstep(0.45, 0.80, -v.y) * (1.0 - smoothstep(2.0, 3.0, l.y))
	_reflet.visible = k > 0.01 and l.y > 0.3 and absf(l.x) < taille.x * 0.5 and absf(l.z) < taille.y * 0.5
	if _reflet.visible:
		var h := Vector3(v.x, 0, v.z)
		_reflet.global_position = Vector3(c.origin.x, global_position.y + 0.03, c.origin.z) + (h.normalized() * 0.3 if h.length() > 0.01 else Vector3.ZERO)
		_reflet.global_rotation = Vector3(0, c.basis.get_euler().y, 0)
		_reflet.material_override.set_shader_parameter("force", k)
		_reflet.material_override.set_shader_parameter("lampe", 1.0 if j.lampe and j.lampe.allumee else 0.0)
