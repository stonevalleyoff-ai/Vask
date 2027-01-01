class_name Memoire
extends Outil
## La Mémoire : elle rejoue le passé d'un lieu. Pendant quatorze secondes, ce qui a disparu est là, et les Oumé marchent encore.

@export var duree := 14.0
@export var recharge := 1.5
var active := false
var _t := 0.0
var _long := 14.0
var _onde: MeshInstance3D
var _bip := 0.0
## L'outil que Soren tenait avant : on le lui rend hors des lieux de mémoire.
var _autre: Outil
var _la := false
var _lieu: LieuMemoire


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


## Dans une région, la Mémoire ne prend la main que là où un lieu se souvient. Dans les salles d'épreuve, elle est le seul outil.
func _lier() -> void:
	if not is_inside_tree():
		return
	joueur = get_tree().get_first_node_in_group("joueur")
	if get_parent() is Region:
		_poser(false)
		return
	super()


func pret() -> void:
	_poser(false)


func _chercher() -> void:
	_lieu = null
	for l: LieuMemoire in get_tree().get_nodes_in_group("lieux_memoire"):
		if l.contient(joueur.global_position):
			_lieu = l
			break
	var la := active or _lieu != null
	if la != _la:
		_la = la
		if la:
			_autre = joueur.outil
			joueur.outil = self
		elif joueur.outil == self:
			joueur.outil = _autre
	elif not la and joueur.outil == self:
		joueur.outil = _autre


func utiliser() -> void:
	if active:
		_finir()
	elif jauge >= 1.0:
		if not joueur.depenser_charge("La Mémoire a"):
			return
		active = true
		_long = _tient()
		_t = _long
		_bip = 0.0
		joueur.canon.tir("frein")
		Sons.jouer("souvenir", -3.0)
		_poser(true)
		_onde.visible = true
		_onde.global_position = joueur.global_position + Vector3(0, 1, 0)
		_onde.scale = Vector3.ONE * 0.5
		var t := create_tween()
		t.tween_property(_onde, "scale", Vector3.ONE * 34.0, 0.9).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
		t.tween_callback(func(): _onde.visible = false)
	else:
		Sons.jouer("pince", -10.0, 0.6)


## Combien de temps le passé tient ici.
func _tient() -> float:
	return _lieu.duree if _lieu and _lieu.duree > 0.0 else duree


func utilisable() -> bool:
	return active or super()


func _poser(passe: bool) -> void:
	for n in get_tree().get_nodes_in_group("souvenirs") + get_tree().get_nodes_in_group("oumes"):
		n.epoque(passe)
	if get_parent() is Region:
		get_parent().epoque(passe, joueur.global_position if joueur else Vector3.ZERO)


func _finir() -> void:
	active = false
	jauge = 0.0
	Sons.jouer("souvenir_fin", -5.0)
	_poser(false)


func remettre() -> void:
	if active:
		_finir()
	jauge = 1.0


func _physics_process(dt: float) -> void:
	if joueur and get_parent() is Region:
		_chercher()
	if not active:
		jauge = minf(1.0, jauge + dt / recharge)
		return
	_t -= dt
	jauge = clampf(_t / _long, 0.0, 1.0)
	PetitOume.voile().set_shader_parameter("force", 1.0 if _t > 2.5 or fmod(_t, 0.4) > 0.16 else 0.45)
	if _t < 2.5:
		_bip -= dt
		if _bip <= 0.0:
			_bip = 0.4
			Sons.jouer("scan", -14.0, 1.7)
	if _t <= 0.0:
		_finir()
