class_name Timbre
extends StaticBody3D
## Un timbre de bronze, pendu à un mur. Un tir le fait sonner ; les Oumé jouaient à le toucher par ricochet.
## Il regarde vers +z ; l'origine est au milieu du disque. duree > 0 : il s'éteint après quelques secondes.

signal frappe(t: Timbre)
@export var duree := 0.0
@export var note := 1.0
## Combien de rebonds il exige : autant de points allumés sur son bord. Touché en face, il fait un bruit mat.
@export var rebonds := 1
var sonne := false
var _reste := 0.0
var _bat := 0.0
var _t := 0.0
var _dit := 0.0
var _disque: Node3D
var _coeur: StandardMaterial3D


func _ready() -> void:
	collision_layer = 4
	collision_mask = 0
	add_to_group("cibles")
	add_to_group("scannables")
	var f := CollisionShape3D.new()
	f.shape = SphereShape3D.new()
	f.shape.radius = 0.62
	add_child(f)
	_disque = Node3D.new()
	add_child(_disque)
	var bronze := StandardMaterial3D.new()
	bronze.albedo_color = Color("b88a44")
	bronze.metallic = 0.25
	bronze.roughness = 0.4
	bronze.emission_enabled = true
	bronze.emission = Color("6a4a1c")
	bronze.emission_energy_multiplier = 0.7
	_coeur = StandardMaterial3D.new()
	_coeur.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	for q in [[[[0.62, -0.05], [0.64, 0.03], [0.55, 0.09], [0.50, 0.03], [0.30, 0.05], [0.24, 0.11], [0.0, 0.13]], bronze], [[[0.47, 0.035], [0.40, 0.045]], _coeur], [[[0.17, 0.125], [0.0, 0.14]], _coeur]]:
		var m := MeshInstance3D.new()
		m.mesh = Terminal._tourne(q[0])
		m.rotation.x = PI / 2.0
		m.material_override = q[1]
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_disque.add_child(m)
	for i in rebonds:
		var m := MeshInstance3D.new()
		m.mesh = SphereMesh.new()
		m.mesh.radius = 0.055
		m.mesh.height = 0.11
		m.mesh.radial_segments = 8
		m.mesh.rings = 4
		m.material_override = _coeur
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.position = Vector3((i - (rebonds - 1) * 0.5) * 0.17, -0.31, 0.09)
		_disque.add_child(m)
	_peindre()


func _peindre() -> void:
	_coeur.albedo_color = Color("ffcf6a") if sonne else Color("3f8f72")


func centre() -> Vector3:
	return global_position + global_basis.z * 0.1


func fiche() -> Array:
	return ["timbre", "TIMBRE DE BRONZE", "Un jeu oumé. On le fait sonner en tirant contre un mur, jamais en face : en face, c'est tricher."]


func toucher(_n: float, _p: Vector3) -> void:
	recevoir(0)


## Un tir arrive, après tant de rebonds.
func recevoir(faits: int) -> void:
	if faits < rebonds:
		_bat = 0.35
		Sons.jouer_ici("toc", global_position, -4.0, 0.8)
		var j: Joueur = get_tree().get_first_node_in_group("joueur")
		if j and _dit <= 0.0:
			_dit = 6.0
			j.message.emit("En face, il ne sonne pas. Il veut un rebond." if faits == 0 and rebonds == 1 else "Il lui faut %d rebonds." % rebonds, 2.5)
		return
	_bat = 1.0
	Sons.jouer_ici("cloche", global_position, -3.0, 2.6 * note)
	Effets.ici(self).gerbe(global_position + global_basis.z * 0.2, global_basis.z, Color(1.0, 0.85, 0.5), 14, 6.0, 50.0, 0.05, 0.4)
	_reste = duree
	if not sonne:
		sonne = true
		_peindre()
		frappe.emit(self)


## Remis comme s'il avait déjà sonné (partie reprise).
func allumer() -> void:
	sonne = true
	_reste = 0.0
	_peindre()


func eteindre() -> void:
	sonne = false
	_peindre()


func _physics_process(dt: float) -> void:
	_t += dt
	_dit -= dt
	_bat = move_toward(_bat, 0.0, dt * 0.9)
	_disque.rotation.x = sin(_t * 26.0) * 0.20 * _bat
	_disque.scale = Vector3.ONE * (1.0 + 0.06 * _bat * sin(_t * 40.0))
	if sonne and duree > 0.0:
		_reste -= dt
		_coeur.albedo_color = Color("ffcf6a") if _reste > 1.5 or fmod(_reste, 0.3) > 0.15 else Color("3f8f72")
		if _reste <= 0.0:
			eteindre()
