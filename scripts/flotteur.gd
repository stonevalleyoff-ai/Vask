class_name Flotteur
extends AnimatableBody3D
## Grande coupelle de pierre, au fond du puits. Quand l'eau y arrive et que Soren monte dessus, elle le porte jusqu'à la surface.

@export var course := 63.0
@export var vitesse := 8.0
var _region: Aqueduc
var _bas := Vector3.ZERO
var _sens := 0
var _v := 0.0
var _attente := 0.0
var _pret := false
var _dit := 0.0
var _eau: Eau
var _bruit: AudioStreamPlayer3D


func _ready() -> void:
	sync_to_physics = false
	_bas = global_position
	var p := get_parent()
	while p and not p is Aqueduc:
		p = p.get_parent()
	_region = p
	add_child(coupelle())
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = 2.45
	f.shape.height = 0.7
	f.position.y = -0.47
	add_child(f)
	_eau = Eau.new()
	_eau.taille = Vector2(5.3, 6.3)
	add_child(_eau)
	(_eau.material_override as ShaderMaterial).set_shader_parameter("rond", false)
	_eau.position.y = -0.42
	_bruit = AudioStreamPlayer3D.new()
	_bruit.bus = &"Effets"
	_bruit.stream = Sons.boucle("torrent")
	_bruit.unit_size = 7.0
	_bruit.max_distance = 80.0
	_bruit.volume_db = -60.0
	add_child(_bruit)
	_bruit.play()


static func coupelle() -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = Aqueduc.forme("flotteur")
	m.material_override = Aqueduc.matiere(Vector3(0.95, 0.96, 0.86))
	return m


func depuis_le_haut() -> void:
	global_position = _bas + Vector3(0, course - 2.0, 0)
	reset_physics_interpolation()
	_sens = -1


func _physics_process(dt: float) -> void:
	_dit -= dt
	var j := _region.joueur
	if _region.en_route:
		return
	var l := j.global_position - global_position
	var dessus := Vector2(l.x, l.z).length() < 2.2 and l.y > -0.4 and l.y < 0.9
	var h := global_position.y - _bas.y
	var pousse: bool = _region.eau and _region.eau_vers == 2 and _region._flots.puits.front > 14.0
	_eau.visible = pousse or h > 0.1
	if not dessus and _sens == 0:
		_pret = true
	if _sens == 0:
		_attente = _attente + dt if dessus and _pret and j.au_sol() else 0.0
		if dessus and not pousse and _attente > 0.5 and _dit <= 0.0:
			_dit = 9.0
			j.message.emit("Une coupelle de pierre, au fond d'un puits. Assez légère pour flotter, s'il y avait de l'eau.", 4.5)
		if pousse and _attente > 0.8:
			_attente = 0.0
			_sens = 1
			Sons.jouer("plouf", -2.0, 0.6)
			Sons.jouer("eboule", -10.0, 0.8)
	elif _sens == 1 and (not pousse or not dessus and l.y < -5.0):
		_sens = -1
	_v = move_toward(_v, vitesse * _sens, 5.0 * dt)
	h = clampf(h + _v * dt, 0.0, course)
	global_position.y = _bas.y + h
	_bruit.volume_db = lerpf(-46.0, -4.0, clampf(absf(_v) / vitesse, 0.0, 1.0))
	if _sens == 1 and fmod(h, 0.9) < _v * dt:
		var a := randf() * TAU
		Etincelles.creer(_region, global_position + Vector3(cos(a) * 2.6, -0.2, sin(a) * 2.6), Color("d6f5ee"), 6, 5.0, 0.12)
	if _sens == -1 and h <= 0.0:
		_sens = 0
		_v = 0.0
		_pret = not dessus
	elif _sens == 1 and h > course - 7.0 and dessus:
		_region.puits = true
		_region.aller("dunes", "d1", "puits")
