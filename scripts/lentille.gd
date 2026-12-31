class_name Lentille
extends Node3D
## Une lentille oumée, sur son balcon. Quand la lumière l'atteint, elle suit le regard de Soren s'il se tient à côté.
## Dès qu'il regarde la suivante, elle se cale, et le trait de lumière y reste.

signal reglee
@export var rang := 1
## Hauteur du balcon où Soren se tient, et ce qu'elle doit éclairer (dans la scène).
@export var sol := 0.0
@export var cible := Vector3.ZERO
## D'où vient l'étoile, pour la première seulement.
@export var soleil := Vector3.ZERO
var recoit := false
var fixee := false
var direction := Vector3.FORWARD
var _cale := 0.0
var _cercle: Node3D
var _entrant: Node3D
var _sortant: Node3D
var _tache: MeshInstance3D
var _verre: StandardMaterial3D
var _souffle := 0.0
var _corps: Array[RID] = []


func _ready() -> void:
	add_to_group("scannables")
	var vers := Vector3(0, global_position.y, -30) - global_position
	var pied := PieceOumee.new()
	pied.forme = "observatoire_pieces/lentille_pied"
	pied.rotation.y = atan2(vers.x, vers.z)
	add_child(pied)
	_corps.append(pied.get_rid())
	_cercle = Node3D.new()
	add_child(_cercle)
	for n in ["lentille_cercle", "lentille_verre"]:
		var m := MeshInstance3D.new()
		m.mesh = load("res://scenes/region/observatoire_pieces/%s.res" % n)
		m.material_override = Bloc.peint()
		if n == "lentille_verre":
			_verre = StandardMaterial3D.new()
			_verre.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			_verre.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			_verre.albedo_color = Color(0.55, 0.85, 0.90, 0.35)
			m.material_override = _verre
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_cercle.add_child(m)
	direction = vers.normalized()
	_entrant = rayon_(self)
	_sortant = rayon_(self)
	_tache = MeshInstance3D.new()
	_tache.mesh = SphereMesh.new()
	_tache.mesh.radius = 0.22
	_tache.mesh.height = 0.44
	_tache.mesh.radial_segments = 12
	_tache.mesh.rings = 6
	_tache.material_override = Portail._lueur(Color("ffe9b0"))
	_tache.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_tache.top_level = true
	add_child(_tache)
	_montrer()


## Un trait de lumière : un cœur clair, une gaine plus douce.
static func rayon_(p: Node3D, gros := 1.0) -> Node3D:
	var n := Node3D.new()
	n.top_level = true
	for q in [[0.055, 0.85], [0.17, 0.22], [0.36, 0.09]]:
		var m := MeshInstance3D.new()
		m.mesh = CylinderMesh.new()
		m.mesh.top_radius = q[0] * gros
		m.mesh.bottom_radius = q[0] * gros
		m.mesh.height = 1.0
		m.mesh.radial_segments = 10
		m.mesh.rings = 1
		m.mesh.cap_top = false
		m.mesh.cap_bottom = false
		var t := StandardMaterial3D.new()
		t.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		t.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		t.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		t.albedo_color = Color(1.0, 0.86, 0.55, q[1])
		t.disable_fog = true
		m.material_override = t
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.add_child(m)
	n.visible = false
	p.add_child(n)
	return n


static func tendre(n: Node3D, a: Vector3, b: Vector3) -> void:
	var d := b - a
	var l := d.length()
	if l < 0.05:
		n.visible = false
		return
	var y := d / l
	var x := (Vector3.UP if absf(y.y) < 0.95 else Vector3.RIGHT).cross(y).normalized()
	n.global_transform = Transform3D(Basis(x, y * l, x.cross(y)), (a + b) * 0.5)


func centre() -> Vector3:
	return global_position


func fiche() -> Array:
	if fixee:
		return ["lentille", "Lentille oumée", "Elle est calée. La lumière passe, et file droit vers la suivante."]
	return ["lentille", "Lentille oumée", "Mille ans, et pas une rayure. Elle suit le regard de celui qui se tient à côté. " + ("Elle attend la suivante." if recoit else "Aucune lumière ne lui arrive.")]


## La lumière lui arrive. Déjà réglée dans la partie reprise : elle se cale tout de suite.
func eclairer(deja := false) -> void:
	recoit = true
	if deja:
		_caler(true)
	_montrer()


func _caler(vite := false) -> void:
	fixee = true
	direction = (cible - global_position).normalized()
	if not vite:
		Sons.jouer("pince", -6.0, 0.7)
		Sons.jouer("energie", -4.0, 0.8 + 0.18 * rang)
		Etincelles.creer(get_parent(), cible, Color("ffe9b0"), 30, 5.0, 0.09)
		reglee.emit()


func _physics_process(dt: float) -> void:
	if not recoit:
		return
	_souffle += dt
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if not fixee and j and j.actif:
		var p := j.global_position
		if absf(p.y - sol) < 1.6 and Vector2(p.x - global_position.x, p.z - global_position.z).length() < 3.0:
			var f := -j.camera.global_basis.z
			var a := f.angle_to(cible - j.camera.global_position)
			var large := 0.12 if DisplayServer.is_touchscreen_available() else 0.085
			var but := (cible - global_position).normalized() if a < large else f
			direction = direction.slerp(but, 1.0 - exp(-9.0 * dt)).normalized()
			_cale = _cale + dt if a < large else 0.0
			if _cale > 0.45:
				_caler()
	_montrer()


func _montrer() -> void:
	_verre.albedo_color = Color(1.0, 0.92, 0.70, 0.75 + 0.12 * sin(_souffle * 2.0)) if recoit else Color(0.55, 0.85, 0.90, 0.35)
	var o := global_position
	if absf(direction.y) < 0.98:
		_cercle.global_basis = Basis.looking_at(-direction, Vector3.UP)
	_entrant.visible = recoit and soleil != Vector3.ZERO
	if _entrant.visible:
		tendre(_entrant, o + soleil * 34.0, o)
	_sortant.visible = recoit
	_tache.visible = recoit
	if not recoit:
		return
	var b := cible
	if not fixee:
		var q := PhysicsRayQueryParameters3D.create(o + direction * 1.0, o + direction * 60.0, 1, _corps)
		var r := get_world_3d().direct_space_state.intersect_ray(q) if is_inside_tree() else {}
		b = r.position if not r.is_empty() else o + direction * 60.0
	tendre(_sortant, o, b)
	_tache.global_position = b
	_tache.visible = not fixee
	_tache.scale = Vector3.ONE * (1.0 + 0.2 * sin(_souffle * 9.0))
