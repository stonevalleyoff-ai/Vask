class_name ClocheForge
extends StaticBody3D
## Une cloche de quart des Forges. Les Oumé la frappaient pour relever l'équipe. Un tir suffit ; une fois sonnée, son filet d'or reste allumé.
## L'origine est à l'attache. Le dessin (nœud Dessin) pend dessous.

signal frappe(c: ClocheForge)
## Ce qui est retenu dans la partie.
@export var cle := ""
@export var note := 1.0
var sonnee := false
var _bat := 0.0
var _v := 0.0
var _filet: StandardMaterial3D
var _region: Region


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	collision_layer = 4
	collision_mask = 0
	add_to_group("cibles")
	add_to_group("scannables")
	var f := CollisionShape3D.new()
	f.shape = SphereShape3D.new()
	f.shape.radius = 1.0
	f.position.y = -1.1
	add_child(f)
	var m := MeshInstance3D.new()
	m.mesh = TorusMesh.new()
	m.mesh.inner_radius = 0.93
	m.mesh.outer_radius = 1.05
	m.mesh.rings = 24
	m.mesh.ring_segments = 5
	m.position.y = -1.62
	_filet = StandardMaterial3D.new()
	_filet.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.material_override = _filet
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	$Dessin.add_child(m)
	sonnee = _region.fait(cle)
	_peindre()


func _peindre() -> void:
	_filet.albedo_color = Color("ffc24e") if sonnee else Color("5a3a22")


func centre() -> Vector3:
	return global_position + Vector3(0, -1.1, 0)


func toucher(_n: float, p: Vector3) -> void:
	var d := to_local(p)
	_v += 3.2 * (1.0 if d.z > 0.0 else -1.0)
	Sons.jouer_ici("cloche", centre(), 7.0, note * 1.35)
	_region.joueur.secouer(0.12)
	if not sonnee:
		sonnee = true
		_peindre()
		_region.faire(cle)
		frappe.emit(self)


func _process(dt: float) -> void:
	_v += (-_bat * 9.0 - _v * 0.5) * dt
	_bat += _v * dt
	$Dessin.rotation.x = -_bat * 0.32
