class_name Margelle
extends Node3D
## Le puits sec, vu de la surface. Bouché tant que Soren ne l'a pas remonté d'en bas ; ensuite il est plein, et il descend à l'aqueduc.

var _region: Region
var _attente := 0.0
var _pret := false
var _dit := 0.0
var _corps: AnimatableBody3D


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	await get_tree().process_frame
	if not _region.puits:
		var b := Bloc.new()
		b.taille = Vector3(5, 0.4, 6)
		b.matiere = Bloc.Matiere.FERME
		b.position.y = 0.7
		add_child(b)
		return
	_corps = AnimatableBody3D.new()
	_corps.sync_to_physics = false
	_corps.position.y = 0.62
	add_child(_corps)
	_corps.add_child(Flotteur.coupelle())
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = 2.45
	f.shape.height = 0.7
	f.position.y = -0.47
	_corps.add_child(f)
	var e := Eau.new()
	e.taille = Vector2(5, 6)
	e.position.y = 0.38
	add_child(e)
	(e.material_override as ShaderMaterial).set_shader_parameter("rond", false)


func arrivee() -> Vector3:
	return global_position + Vector3(0, 1.1, 0)


func _physics_process(dt: float) -> void:
	_dit -= dt
	var j := _region.joueur
	if _region.en_route:
		return
	var l := j.global_position - global_position
	var plat := Vector2(l.x, l.z).length()
	if not _region.puits:
		if _dit <= 0.0 and plat < 5.0 and absf(l.y) < 4.0:
			_dit = 9.0
			j.message.emit("Un puits sec, bouché. Il s'ouvre d'en dessous.", 4.0)
		return
	if _corps == null:
		return
	if plat < 2.8 and l.y < 2.0 and l.y > -1.0:
		j.puiser()
	var dessus := plat < 1.9 and l.y > 0.3 and l.y < 1.3
	_corps.position.y = lerpf(_corps.position.y, (0.52 if dessus else 0.62) + 0.03 * sin(Time.get_ticks_msec() * 0.0016), 1.0 - exp(-4.0 * dt))
	if not dessus:
		_pret = _pret or plat > 2.4
		_attente = 0.0
	elif _pret and j.au_sol():
		_attente += dt
		if _attente > 0.4 and _dit <= 0.0:
			_dit = 6.0
			j.message.emit("La coupelle s'enfonce. Reste dessus pour descendre.", 2.5)
		if _attente > 1.6:
			_attente = 0.0
			Sons.jouer("plouf", -4.0, 0.7)
			_region.aller("aqueduc", "q9", "puits")
