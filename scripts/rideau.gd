class_name Rideau
extends Node3D
## Rideau de sable qui tombe du plafond : trop lourd pour le traverser en marchant ou en sautant. Une esquive le perce.

@export var taille := Vector3(26, 30, 1.6)
var _son: AudioStreamPlayer3D
var _dit := 0.0


func _ready() -> void:
	for k in 2:
		var m := MeshInstance3D.new()
		m.mesh = PlaneMesh.new()
		m.mesh.size = Vector2(taille.x, taille.y)
		m.mesh.orientation = PlaneMesh.FACE_Z
		m.position.z = (k - 0.5) * taille.z * 0.8
		var s := ShaderMaterial.new()
		s.shader = load("res://shaders/sable.gdshader")
		s.set_shader_parameter("grain", load("res://modeles/grain_grotte.png"))
		s.set_shader_parameter("decal", k * 0.37)
		m.material_override = s
		add_child(m)
	_son = AudioStreamPlayer3D.new()
	_son.bus = &"Effets"
	_son.stream = Sons.boucle("sable")
	_son.unit_size = 9.0
	_son.max_distance = 60.0
	_son.position.y = -taille.y * 0.2
	add_child(_son)
	_son.play()


func _physics_process(dt: float) -> void:
	_dit -= dt
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or not j.actif:
		return
	var l := to_local(j.global_position + Vector3(0, 0.8, 0))
	if absf(l.x) > taille.x * 0.5 or absf(l.y) > taille.y * 0.5 or absf(l.z) > taille.z * 0.5:
		return
	if j._esquive > -0.10:
		j.secouer(0.12)
		return
	# le poids du sable : il écrase et repousse
	j._mur = Vector3.ZERO
	j._escalade = {}
	j.velocity.y = minf(j.velocity.y, 0.0) - 70.0 * dt
	j.velocity.z = move_toward(j.velocity.z, signf(l.z) * 6.0, 120.0 * dt)
	j.secouer(0.15)
	if _dit <= 0.0:
		_dit = 9.0
		j.message.emit("Le sable t'écrase. Il faudrait le percer d'un coup.", 3.0)
