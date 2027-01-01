class_name PorteForge
extends Node3D
## Une porte ronde des Forges : un disque de pierre qui roule dans la roche. Une lampe par chose à faire ; quand toutes brûlent, elle s'ouvre.
## L'origine est au centre du disque ; elle regarde vers +z. Le battant est le nœud Dessin, tourné comme dans outils/forges_formes.py (vers +x).

## Ce qui doit être arrivé, une lampe chacun. Vide : elle reste fermée, lampe rouge.
@export var cles := PackedStringArray()
## Retenu quand elle est ouverte.
@export var fait := ""
@export_multiline var refus := ""
## De quel côté elle roule.
@export var sens := 1.0
const COURSE := 6.1
const RAYON := 2.75
var ouverte := false
var _k := 0.0
var _dit := 0.0
var _region: Region
var _corps: StaticBody3D
var _lampes: Array[StandardMaterial3D] = []


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	$Dessin.rotation.y = -PI / 2.0
	_corps = StaticBody3D.new()
	_corps.add_to_group("lisse")
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = Vector3(5.6, 6.0, 0.6)
	_corps.add_child(f)
	add_child(_corps)
	var n := maxi(1, cles.size())
	for i in n:
		var m := MeshInstance3D.new()
		m.mesh = SphereMesh.new()
		m.mesh.radius = 0.20
		m.mesh.height = 0.40
		m.mesh.radial_segments = 10
		m.mesh.rings = 5
		var t := StandardMaterial3D.new()
		t.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.material_override = t
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var a := (i - (n - 1) * 0.5) * 0.30
		m.position = Vector3(sin(a) * 3.3, cos(a) * 3.3, 1.05)
		add_child(m)
		_lampes.append(t)
	if fait != "" and _region.fait(fait):
		_k = 1.0
		_finir()
		_poser()


func compte() -> int:
	var n := 0
	for c in cles:
		if _region.fait(c):
			n += 1
	return n


func _finir() -> void:
	ouverte = true
	_corps.queue_free()


func _poser() -> void:
	var x := smoothstep(0.0, 1.0, _k) * COURSE
	$Dessin.position = Vector3(x * sens, 0, -0.15)
	$Dessin.basis = Basis(Vector3.BACK, -x * sens / RAYON) * Basis(Vector3.UP, -PI / 2.0)


func _physics_process(dt: float) -> void:
	var n := compte()
	for i in _lampes.size():
		_lampes[i].albedo_color = Color("ffb84a") if i < n else (Color("d0402f") if cles.is_empty() else Color(0.40, 0.12, 0.10))
	if not ouverte and not cles.is_empty() and n >= cles.size():
		if _k == 0.0:
			Sons.jouer_ici("porte", global_position, 6.0, 0.5)
			_region.joueur.secouer(0.25)
		_k = minf(1.0, _k + dt * 0.28)
		_poser()
		if _k >= 1.0:
			_finir()
			if fait != "":
				_region.faire(fait)
			Sons.jouer_ici("presse", global_position, 2.0, 0.6)
	_dit -= dt
	if not ouverte and _k == 0.0 and refus != "" and _dit <= 0.0 and _region.joueur.global_position.distance_to(global_position) < 6.5:
		_dit = 16.0
		_region.hud.dire(refus if n == 0 or cles.size() < 2 else "%s\n%d sur %d." % [refus, n, cles.size()], 4.0)
