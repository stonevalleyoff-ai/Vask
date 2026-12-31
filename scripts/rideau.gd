class_name Rideau
extends Node3D
## Rideau de sable qui tombe du plafond : trop lourd pour le traverser en marchant ou en sautant. Une esquive le perce.

@export var taille := Vector3(26, 30, 1.6)
var _son: AudioStreamPlayer3D
var _dit := 0.0
var _mats: Array[ShaderMaterial] = []
var _horloge := 0.0
var _coule := 1.0                     # 1 : le sable tombe ; 0 : l'Ancre le tient
var fige := false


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
		_mats.append(s)
		add_child(m)
	_son = AudioStreamPlayer3D.new()
	_son.bus = &"Effets"
	_son.stream = Sons.boucle("sable")
	_son.unit_size = 9.0
	_son.max_distance = 60.0
	_son.position.y = -taille.y * 0.2
	add_child(_son)
	_son.play()
	var f := RideauFige.new()
	f.rideau = self
	add_child(f)
	_creuser()


## Au fond de la fosse, là où le sable s'en va : un trou, et de la lumière chaude qui en monte. C'est le chemin des Profondeurs.
func _creuser() -> void:
	var b := ArbreVerre.dessin("bouche")
	b.position = Vector3(0, -17.95, 0)
	b.scale = Vector3(2.1, 1.0, 2.1)
	add_child(b)
	var n := MeshInstance3D.new()
	n.mesh = CylinderMesh.new()
	n.mesh.top_radius = 2.5
	n.mesh.bottom_radius = 2.5
	n.mesh.height = 0.06
	n.material_override = AnimeOs.voile(Color(0.05, 0.02, 0.03, 1.0))
	n.position = Vector3(0, -17.80, 0)
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(n)
	var l := OmniLight3D.new()
	l.light_color = Color(1.0, 0.48, 0.16)
	l.omni_range = 9.0
	l.light_energy = 1.6
	l.position = Vector3(0, -16.4, 0)
	add_child(l)


## L'Ancre le tient, ou le lâche.
func figer(oui: bool) -> void:
	fige = oui
	Sons.jouer_ici("fige" if oui else "eboule", global_position, 0.0, 0.7)
	if oui:
		var j: Joueur = get_tree().get_first_node_in_group("joueur")
		j.message.emit("Le sable s'est arrêté. En bas, il y a un trou, et de la lumière.", 4.0)


func _physics_process(dt: float) -> void:
	_dit -= dt
	_coule = move_toward(_coule, 0.0 if fige else 1.0, dt * 2.2)
	_horloge += dt * _coule
	for m in _mats:
		m.set_shader_parameter("horloge", _horloge)
	_son.volume_db = linear_to_db(maxf(_coule, 0.02))
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or not j.actif:
		return
	var l := to_local(j.global_position + Vector3(0, 0.8, 0))
	if l.y < -14.6 and Vector2(l.x, l.z).length() < 2.7:
		var r := get_tree().current_scene as Region
		if r and not r.en_route:
			r.aller("profondeurs", "pr1", "puits")
		return
	if fige:
		return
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
		j.indice("Le sable t'écrase. Il faudrait le percer d'un coup.", 3.0)
