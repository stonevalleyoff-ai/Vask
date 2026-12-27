class_name PlateauOume
extends AnimatableBody3D
## Plateau oumé qui monte et descend dans un puits. Il attend toujours Soren à son étage.

@export var course := 54.0
@export var vitesse := 9.0
## Ce que Soren doit posséder pour qu'il marche ; vide : rien.
@export var besoin := ""
@export var refus := ""
var _bas := Vector3.ZERO
var _but := 0.0
var _v := 0.0
var _attente := 0.0
var _pret := true
var _dit := 0.0
var _halo: StandardMaterial3D
var _bruit: AudioStreamPlayer3D
var _region: Region


func _ready() -> void:
	sync_to_physics = false
	_bas = global_position
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	var m := MeshInstance3D.new()
	m.mesh = Temple.forme("plateau")
	m.material_override = Temple.matiere(Vector3(0.70, 0.80, 0.80))
	add_child(m)
	_halo = Portail._lueur(Lisere.DORT)
	for r: float in [3.32, 1.9]:
		var t := MeshInstance3D.new()
		t.mesh = TorusMesh.new()
		t.mesh.inner_radius = r - 0.07
		t.mesh.outer_radius = r
		t.mesh.rings = 40
		t.mesh.ring_segments = 5
		t.scale.y = 0.5
		t.position.y = 0.05
		t.material_override = _halo
		t.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(t)
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = 3.35
	f.shape.height = 0.5
	f.position.y = -0.25
	add_child(f)
	_bruit = AudioStreamPlayer3D.new()
	_bruit.bus = &"Effets"
	_bruit.stream = Sons.boucle("bourdon")
	_bruit.pitch_scale = 0.55
	_bruit.unit_size = 8.0
	_bruit.volume_db = -60.0
	add_child(_bruit)
	_bruit.play()


func marche() -> bool:
	return besoin == "" or bool(_region.joueur.get(besoin))


func _physics_process(dt: float) -> void:
	_dit -= dt
	var j := _region.joueur
	if j == null or not j.is_inside_tree():
		return
	var h := global_position.y - _bas.y
	var l := j.global_position - global_position
	var dessus := Vector2(l.x, l.z).length() < 3.2 and l.y > -0.3 and l.y < 0.9
	_halo.albedo_color = Lisere.DORT if not marche() else (Lisere.VIF if _v != 0.0 else Lisere.FIGE)
	if not marche():
		if dessus and _dit <= 0.0 and refus != "":
			_dit = 9.0
			j.indice(refus, 4.5)
		return
	var ici := h if _v == 0.0 else _but
	if dessus:
		_attente = _attente + dt if _pret and j.au_sol() and _v == 0.0 else 0.0
		if _attente > 0.7:
			_attente = 0.0
			_pret = false
			_but = course if h < course * 0.5 else 0.0
			Sons.jouer("verrou", -5.0, 0.8)
	else:
		_attente = 0.0
		_pret = true
		# personne dessus : il rejoint l'étage où se trouve Soren
		if absf(j.global_position.x - global_position.x) < 26.0 and absf(j.global_position.z - global_position.z) < 26.0:
			ici = 0.0 if j.global_position.y < _bas.y + course * 0.5 else course
			_but = ici
	var reste := _but - h
	var v := clampf(reste * 1.6, -vitesse, vitesse)
	if absf(reste) < 0.02:
		if _v != 0.0:
			Sons.jouer_ici("presse", global_position, -10.0, 0.7)
		_v = 0.0
		global_position.y = _bas.y + _but
	else:
		_v = move_toward(_v, v if absf(v) > 0.35 else signf(reste) * 0.35, 7.0 * dt)
		global_position.y = _bas.y + clampf(h + _v * dt, 0.0, course)
	_bruit.volume_db = lerpf(-60.0, -9.0, clampf(absf(_v) / 2.0, 0.0, 1.0))
	_bruit.pitch_scale = 0.45 + absf(_v) * 0.03
