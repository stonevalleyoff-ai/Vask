class_name Vol
extends Node3D
## Le vol de la troisième clé, rejoué par la Mémoire : un grand voile oumé, deux bottes de pirate, et beaucoup de politesse pour une salle vide.
## L'origine est au pied du socle. « entree » et « sortie » : par où il arrive, par où il s'en va.

@export var entree := Vector3.ZERO
@export var sortie := Vector3.ZERO
var _region: Region
var _moi: Node3D
var _corps: CorpsPirate
var _modele: Node3D
var _voile: MeshInstance3D
var _cle: MeshInstance3D
var _mat: ShaderMaterial
var _t := -1.0
var _dit := 0
var _pas := 0.0
const PAROLES := [
	[1.6, "« Bonsoir. Ne vous dérangez pas. Je suis un Oumé. »"],
	[5.0, "« Un Oumé tout à fait ordinaire, qui vient chercher sa clé. »"],
	[9.3, "« Voilà. Merci. On ne se connaît pas. »"],
	[12.0, "« Aïe. »"],
]


func _ready() -> void:
	add_to_group("souvenirs")
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	_moi = Node3D.new()
	add_child(_moi)
	_modele = LeVoile.MODELE.instantiate()
	_moi.add_child(_modele)
	_corps = CorpsPirate.new(_modele, false)
	for m in _modele.find_children("*", "MeshInstance3D", true, false):
		m.material_override = PetitOume.voile()
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/voile_oume.gdshader")
	_mat.set_shader_parameter("dore", 0.8)
	_mat.set_shader_parameter("apparition", 0.82)
	_voile = MeshInstance3D.new()
	_voile.mesh = LeVoile._drape()
	_voile.material_override = _mat
	_voile.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_moi.add_child(_voile)
	_cle = MeshInstance3D.new()
	_cle.mesh = TorusMesh.new()
	_cle.mesh.inner_radius = 0.10
	_cle.mesh.outer_radius = 0.20
	_cle.mesh.rings = 18
	_cle.mesh.ring_segments = 8
	_cle.material_override = Portail._lueur(Color("ffe08a"))
	_cle.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_cle)
	epoque(false)


func epoque(passe: bool) -> void:
	_moi.visible = false
	_cle.visible = passe
	_t = -1.0
	if not passe or _region == null or _region.joueur == null or _region.joueur.global_position.distance_to(global_position) > 9.0:
		_cle.visible = false
		return
	_t = 0.0
	_dit = 0
	_cle.position = Vector3(0, 1.62, 0)
	_moi.position = entree
	_corps.arreter(0.0)


func _physics_process(dt: float) -> void:
	if _t < 0.0:
		return
	_t += dt
	_cle.rotation += Vector3(0.0, dt * 2.0, 0.0)
	if _dit < PAROLES.size() and _t > PAROLES[_dit][0]:
		_region.hud.dire(PAROLES[_dit][1], 3.2)
		if _dit == 3:
			Sons.jouer_ici("degat", _moi.global_position, -4.0, 1.5)
		_dit += 1
	var avant := _moi.position
	var but := avant
	var devant := Vector3(entree.x, 0, entree.z).normalized() * 2.75
	_moi.visible = _t > 0.7 and _t < 14.0
	if _t > 1.0 and _t < 3.0:
		but = entree.lerp(entree.normalized() * 4.6, smoothstep(1.0, 3.0, _t))
	elif _t >= 3.6 and _t < 7.2:
		but = (entree.normalized() * 4.6).lerp(devant, smoothstep(3.6, 5.6, _t))
	elif _t >= 8.6 and _t < 14.0:
		# il sort par l'autre côté, en faisant le tour du socle, trop vite pour un voile si long
		var a := devant
		var k := clampf((_t - 8.6) / 2.6, 0.0, 1.0)
		var tour := Vector3(0, 0, 3.1)
		but = a.lerp(tour, clampf(k * 2.0, 0.0, 1.0)) if k < 0.5 else tour.lerp(sortie.normalized() * 5.2, k * 2.0 - 1.0)
		if _t > 12.6:
			but = (sortie.normalized() * 5.2).lerp(sortie, clampf((_t - 12.6) / 1.1, 0.0, 1.0))
	if _t >= 3.0 and _t < 3.6:
		_moi.rotation.y += dt * 2.6 * sin((_t - 3.0) * 10.0)
	but.y = lerpf(0.0, entree.y, clampf((Vector2(but.x, but.z).length() - 5.0) / 2.0, 0.0, 1.0)) if false else 0.0
	_moi.position = but
	var v := (but - avant) / maxf(dt, 0.001)
	if v.length() > 0.3:
		_moi.rotation.y = lerp_angle(_moi.rotation.y, atan2(v.x, v.z), 1.0 - exp(-10.0 * dt))
		_pas += dt
		if _pas > 0.34:
			_pas = 0.0
			Sons.jouer_ici("pas_lourd", _moi.global_position, -10.0, 1.4)
	if _t > 11.8 and _corps.geste == "" and _t < 12.4:
		_corps.jouer("touche2", 1.2, 0.08)
	if _t > 7.6 and _t < 8.6:
		_cle.position = Vector3(0, 1.62, 0).lerp(_moi.position + Vector3(0, 1.15, 0), smoothstep(7.6, 8.5, _t))
		if _t - dt <= 7.6:
			_corps.geste_haut("recoit", 1.0)
			Sons.jouer_ici("saisie", global_position + Vector3(0, 1.5, 0), 0.0, 1.0)
	elif _t >= 8.6:
		_cle.position = _moi.position + Vector3(0, 1.15, 0)
		_cle.visible = _moi.visible
	_corps.vitesse = _moi.global_basis.orthonormalized() * Vector3.ZERO + Vector3(v.x, 0, v.z)
	if _moi.visible:
		_corps.image(dt)
		var o := _moi.global_position
		var t := _corps.tete() + Vector3(0, 0.21, 0) - o
		var l := maxf(t.length(), 0.4)
		var y := t / l
		var x := y.cross(_moi.global_basis.z).normalized()
		_voile.global_transform = Transform3D(Basis(x, y * (l / LeVoile.HAUT), x.cross(y)), o)
		_mat.set_shader_parameter("traine", (_moi.global_basis.inverse() * -v).limit_length(9.0) * 0.055)
	if _t > 14.0:
		_t = -1.0
		_cle.visible = false
		if not _region.fait("vol"):
			_region.faire("vol")
			_region.hud.dire("Un voile oumé, avec des bottes de pirate. Il a pris la clé, et il est remonté vers la place.", 5.5)
