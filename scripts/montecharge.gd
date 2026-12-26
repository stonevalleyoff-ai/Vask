class_name MonteCharge
extends AnimatableBody3D
## Monte-charge oumé entre les grottes et la soute de l'épave. Il relie les deux zones une fois les cristaux accordés.

@export var course := 53.0                    # ce qu'il monte avant de changer de zone ; 0 : on part tout de suite
@export var vers := "dunes"
@export var code := "e2"
@export var vitesse := 8.5
var _bas := Vector3.ZERO
var _attente := 0.0
var _sens := 0
## Faux tant que Soren n'est pas descendu du plateau : sinon il repartirait aussitôt.
var _pret := false
var _v := 0.0
var _dit := 0.0
var _region: Region
var _halo: StandardMaterial3D
var _bruit: AudioStreamPlayer3D


func _ready() -> void:
	sync_to_physics = false
	_bas = global_position
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	for q in [[Vector3(4.4, 0.35, 4.4), 0.0, Bloc.Matiere.PALE], [Vector3(3.3, 0.06, 3.3), 0.19, Bloc.Matiere.SOMBRE]]:
		var m := MeshInstance3D.new()
		m.mesh = BoxMesh.new()
		m.mesh.size = q[0]
		m.position.y = q[1]
		m.material_override = Bloc.materiau(q[2])
		add_child(m)
	_halo = StandardMaterial3D.new()
	_halo.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	for r in [1.35, 0.7]:
		var t := MeshInstance3D.new()
		t.mesh = TorusMesh.new()
		t.mesh.inner_radius = r - 0.09
		t.mesh.outer_radius = r
		t.mesh.rings = 32
		t.mesh.ring_segments = 5
		t.scale.y = 0.4
		t.position.y = 0.24
		t.material_override = _halo
		add_child(t)
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = Vector3(4.4, 0.4, 4.4)
	add_child(f)
	_bruit = AudioStreamPlayer3D.new()
	_bruit.bus = &"Effets"
	_bruit.stream = Sons.boucle("bourdon")
	_bruit.pitch_scale = 0.45
	_bruit.unit_size = 8.0
	_bruit.volume_db = -60.0
	add_child(_bruit)
	_bruit.play()


## Soren arrive de l'autre zone : le plateau est en haut et descend avec lui.
func depuis_le_haut() -> void:
	global_position = _bas + Vector3(0, course - 1.0, 0)
	reset_physics_interpolation()
	_sens = -1


func _dessus(j: Joueur) -> bool:
	var l := to_local(j.global_position)
	return absf(l.x) < 2.0 and absf(l.z) < 2.0 and l.y > 0.0 and l.y < 0.9


func _physics_process(dt: float) -> void:
	_dit -= dt
	var marche := _region.montecharge
	_halo.albedo_color = Color(1.0, 0.80, 0.36) * (0.8 + 0.2 * sin(Time.get_ticks_msec() * 0.004)) if marche else Color(0.35, 0.12, 0.10)
	var j := _region.joueur
	if j == null or _region.en_route:
		return
	var h := global_position.y - _bas.y
	var dessus := _dessus(j)
	if not dessus and _sens == 0:
		_pret = true
	if not marche:
		if dessus and _dit <= 0.0:
			_dit = 10.0
			j.message.emit("Un monte-charge oumé, sans énergie. " + ("Les veines dorées remontent vers la grotte aux cristaux." if course > 0.0 else "Il se répare d'en bas, depuis les grottes."), 5.0)
		return
	if _sens == 0:
		_attente = _attente + dt if dessus and _pret and j.au_sol() else 0.0
		if _attente > 0.9:
			_attente = 0.0
			Sons.jouer("verrou", -3.0, 0.7)
			if course <= 0.0:
				_region.aller(vers, code, "monte-charge")
				return
			_sens = 1
	elif _sens == 1 and not dessus and j.global_position.y < global_position.y - 6.0:
		_sens = -1                               # Soren a sauté en route : il redescend
	_v = move_toward(_v, vitesse * _sens, 6.0 * dt)
	var y := clampf(h + _v * dt, 0.0, maxf(course, 0.0))
	global_position.y = _bas.y + y
	_bruit.volume_db = lerpf(-50.0, -8.0, clampf(absf(_v) / vitesse, 0.0, 1.0))
	if _sens == -1 and y <= 0.0:
		_sens = 0
		_v = 0.0
		_pret = not dessus
		Sons.jouer("presse", -10.0, 0.7)
	elif _sens == 1 and y > course - 9.0:
		if dessus:
			_region.aller(vers, code, "monte-charge")
		if y >= course:
			_sens = -1
			_v = 0.0
