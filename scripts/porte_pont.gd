class_name PortePont
extends Node3D
## La porte ronde d'un pont de la ville : deux battants, trois lampes au-dessus. Elle s'ouvre quand les trois horloges sonnent.
## Sans horloges (besoin = 0), elle reste fermée : une lampe rouge. L'origine est au sol, au milieu du passage ; elle regarde vers +z.

const PIECES := "res://scenes/region/faubourgs/piece_%s.res"
@export var besoin := 3
@export_multiline var refus := ""
## Au lieu des horloges : des timbres à faire sonner. Il faut autant de lampes (besoin) que de timbres ; fait : ce qui est retenu dans la partie.
@export var timbres: Array[NodePath] = []
@export var fait := ""
var _region: Ville
var _battants: Array[Node3D] = []
var _lampes: Array[StandardMaterial3D] = []
var _k := 0.0
var _dit := 0.0
var _corps: StaticBody3D
var ouverte := false


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	for s in [-1.0, 1.0]:
		var b := Node3D.new()
		b.position = Vector3(s * 2.3, 2.2, 0)
		add_child(b)
		var m := Ville.piece(PIECES % "battant")
		m.position.x = -s * 2.3
		if s < 0.0:
			m.rotation.y = PI
		b.add_child(m)
		_battants.append(b)
	_corps = StaticBody3D.new()
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = Vector3(5.2, 5.4, 0.5)
	f.position.y = 2.4
	_corps.add_child(f)
	_corps.add_to_group("lisse")
	add_child(_corps)
	for i in maxi(besoin, 1):
		var m := MeshInstance3D.new()
		m.mesh = SphereMesh.new()
		m.mesh.radius = 0.24
		m.mesh.height = 0.5
		m.mesh.radial_segments = 10
		m.mesh.rings = 5
		var t := StandardMaterial3D.new()
		t.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.material_override = t
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.position = Vector3((i - (maxi(besoin, 1) - 1) * 0.5) * 0.95, 5.55, 1.35)
		add_child(m)
		_lampes.append(t)
	if fait != "" and _region.fait(fait):
		for t in timbres:
			(get_node(t) as Timbre).allumer()
	if besoin > 0 and _compte() >= besoin:
		_k = 1.0
		_finir()


func _compte() -> int:
	if timbres.is_empty():
		return _region.horloges()
	var n := 0
	for t in timbres:
		if (get_node(t) as Timbre).sonne:
			n += 1
	return n


func _finir() -> void:
	ouverte = true
	_corps.queue_free()


func _physics_process(dt: float) -> void:
	var n := _compte() if besoin > 0 else 0
	for i in _lampes.size():
		_lampes[i].albedo_color = Color("ffb84a") if i < n else (Color("d0402f") if besoin == 0 else Color(0.42, 0.13, 0.12))
	if besoin > 0 and n >= besoin and _k < 1.0:
		if _k == 0.0:
			Sons.jouer_ici("porte", global_position, 4.0, 0.55)
			if fait != "":
				_region.faire(fait)
		_k = minf(1.0, _k + dt * 0.4)
		if _k >= 1.0:
			_finir()
			Sons.jouer_ici("presse", global_position, 0.0, 0.7)
	for i in 2:
		_battants[i].rotation.y = (1.0 if i == 0 else -1.0) * smoothstep(0.0, 1.0, _k) * 1.75
	_dit -= dt
	if not ouverte and _dit <= 0.0 and refus != "" and _region.joueur.global_position.distance_to(global_position) < 5.5:
		_dit = 14.0
		var t := refus
		if besoin > 0 and timbres.is_empty():
			t = [refus, "Une lampe sur trois est allumée. Il reste deux horloges.", "Deux lampes sur trois. Encore une horloge.", ""][n]
		if t != "":
			_region.hud.dire(t, 4.5)
