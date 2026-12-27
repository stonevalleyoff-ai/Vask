class_name Memoire
extends Outil
## La Mémoire : elle rejoue le passé d'un lieu. Pendant quatorze secondes, ce qui a disparu est là, et les Oumé marchent encore.

@export var duree := 14.0
@export var recharge := 1.5
var active := false
var _t := 0.0
var _onde: MeshInstance3D
var _bip := 0.0


func _ready() -> void:
	nom = "Mémoire"
	teinte = Color("ffdb7a")
	_onde = MeshInstance3D.new()
	_onde.mesh = SphereMesh.new()
	_onde.mesh.radius = 1.0
	_onde.mesh.height = 2.0
	_onde.mesh.is_hemisphere = false
	_onde.material_override = PetitOume.voile().duplicate()
	(_onde.material_override as ShaderMaterial).set_shader_parameter("plein", 0.05)
	_onde.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_onde.visible = false
	add_child(_onde)
	super()


func pret() -> void:
	_poser(false)


func utiliser() -> void:
	if active:
		_finir()
	elif jauge >= 1.0:
		if not joueur.depenser_charge("La Mémoire a"):
			return
		active = true
		_t = duree
		_bip = 0.0
		joueur.canon.tir("frein")
		Sons.jouer("chant", -6.0, 1.2)
		_poser(true)
		_onde.visible = true
		_onde.global_position = joueur.global_position + Vector3(0, 1, 0)
		_onde.scale = Vector3.ONE * 0.5
		var t := create_tween()
		t.tween_property(_onde, "scale", Vector3.ONE * 34.0, 0.9).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
		t.tween_callback(func(): _onde.visible = false)
	else:
		Sons.jouer("pince", -10.0, 0.6)


func utilisable() -> bool:
	return active or super()


func _poser(passe: bool) -> void:
	for n in get_tree().get_nodes_in_group("souvenirs") + get_tree().get_nodes_in_group("oumes"):
		n.epoque(passe)


func _finir() -> void:
	active = false
	jauge = 0.0
	Sons.jouer("coupure", -8.0, 1.2)
	_poser(false)


func remettre() -> void:
	if active:
		_finir()
	jauge = 1.0


func _physics_process(dt: float) -> void:
	if not active:
		jauge = minf(1.0, jauge + dt / recharge)
		return
	_t -= dt
	jauge = _t / duree
	PetitOume.voile().set_shader_parameter("force", 1.0 if _t > 2.5 or fmod(_t, 0.4) > 0.16 else 0.45)
	if _t < 2.5:
		_bip -= dt
		if _bip <= 0.0:
			_bip = 0.4
			Sons.jouer("scan", -14.0, 1.7)
	if _t <= 0.0:
		_finir()
