class_name PuitsForage
extends Node3D
## Le fond du Grand forage. Quand Soren commence à grimper, la Couveuse arrive par en dessous : elle pousse la braise devant elle, la gueule ouverte, et il n'y a qu'à monter.
## On ne la bat pas. Passé le premier palier, elle mord le trépan, le recrache, et redescend. Ça n'arrive qu'une fois.
## L'origine est sur l'axe du puits, à la hauteur zéro. Enfants : Lac (la nappe de braise, dessinée à « lave »), Bete/couveuse.

enum Etat { CALME, REVEIL, MONTE, MORD, RETOMBE, FINI }
const FAIT := "fo_montee"
@export var lave := -36.0
## Au-dessus de cette hauteur, elle se réveille.
@export var seuil := -29.3
## Le premier palier : arrivé là, il est sauvé.
@export var palier := -10.9
@export var palier_centre := Vector3.ZERO
## Une chute plus longue que ça, et on reprend au dernier endroit sûr.
@export var chute := 24.0
@export var eau: ShaderMaterial
var etat := Etat.CALME
var niveau := -36.0
var _t := 0.0
var _sec := 0.0
var _appui := 0.0
var _gueule := 0.1
var _lacet := 0.0
var _sort := 0.0                    # de combien sa gueule dépasse de la braise
var _cri := 0.0
var _mats: Array[ShaderMaterial] = []
var _mat: ShaderMaterial
var _region: Region


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	niveau = lave
	_mat = $Bete/couveuse.material_override
	_mat.set_shader_parameter("ouvert", 1.0)
	for m: MeshInstance3D in _region.find_children("*", "MeshInstance3D", true, false):
		var s := m.material_override as ShaderMaterial
		if s and s.shader.resource_path.get_file() in ["grotte_dessin.gdshader", "forge_bati.gdshader"] and not s in _mats:
			_mats.append(s)
	if _region.fait(FAIT):
		etat = Etat.FINI
	$Bete.visible = false
	_poser()


func _poser() -> void:
	$Lac.position.y = niveau - lave
	$Bete.position.y = niveau - 32.8 + _sort
	$Bete.rotation = Vector3(0, _lacet, 0)
	var v := niveau if etat != Etat.FINI else -9999.0
	for m in _mats:
		m.set_shader_parameter("maree", v)
	_mat.set_shader_parameter("braise_y", niveau - 8.0)
	_mat.set_shader_parameter("gueule", _gueule)


func _physics_process(dt: float) -> void:
	var j := _region.joueur
	if j == null:
		return
	_t += dt
	_sec -= dt
	_cri -= dt
	# on ne retombe jamais de trois étages : on reprend où l'on était
	if j.au_sol() or j.global_position.y > _appui:
		_appui = j.global_position.y
	elif j.actif and j.global_position.y < _appui - chute and j.velocity.y < -9.0:
		_appui = j.global_position.y
		_region.avaler()
		_appui = j.global_position.y
	match etat:
		Etat.CALME:
			if j.actif and j.au_sol() and j.global_position.y > seuil and j.global_position.y < palier - 2.0:
				_aller(Etat.REVEIL)
				Sons.jouer("couveuse", -2.0, 0.8)
				j.secouer(0.35)
				_region.hud.dire("En bas, la braise se soulève.\nElle a suivi le bruit jusqu'ici.", 3.5)
		Etat.REVEIL:
			niveau = move_toward(niveau, lave + 1.0, dt * 0.8)
			if _t > 1.4:
				_aller(Etat.MONTE)
				$Bete.visible = true
				Sons.jouer("couveuse_cri", -1.0, 0.85)
		Etat.MONTE:
			_monter(dt, j)
		Etat.MORD:
			# elle se met de profil : ses mâchoires se referment de chaque côté du trépan
			_lacet = lerp_angle(_lacet, atan2(palier_centre.x - global_position.x, palier_centre.z - global_position.z) + PI * 0.5, 1.0 - exp(-7.0 * dt))
			niveau = move_toward(niveau, -18.6, dt * 9.0)
			_sort = move_toward(_sort, 9.0, dt * 9.0)
			_gueule = 0.95 if _t < 0.95 else move_toward(_gueule, 0.12, dt * 9.0)
			if _t > 1.0 and _cri < 0.0:
				_cri = 99.0
				Sons.jouer("couveuse_mord", 2.0, 0.8)
				Sons.jouer("presse", 0.0, 0.5)
				j.secouer(0.8)
				Etincelles.creer(_region, Vector3(global_position.x, -15.0, global_position.z), Color("ffb060"), 46, 11.0, 0.2)
			if _t > 2.6:
				_aller(Etat.RETOMBE)
				_region.faire(FAIT)
				Sons.jouer("couveuse_cri", -4.0, 0.65)
				_region.hud.dire("Elle a mordu la machine. Elle la recrache.\nElle ne passera pas. Elle n'est pas morte non plus.", 5.0)
		Etat.RETOMBE:
			_gueule = move_toward(_gueule, 0.5, dt * 0.6)
			niveau = move_toward(niveau, lave, dt * (1.0 + _t * 1.6))
			_sort = move_toward(_sort, -7.0, dt * 3.0)
			if niveau <= lave and _sort <= -7.0:
				_aller(Etat.FINI)
				$Bete.visible = false
				Sons.jouer("braise_plonge", -6.0, 0.7)
				_poser()
	if etat not in [Etat.CALME, Etat.FINI]:
		_poser()
		if j.actif and j.global_position.y < niveau + 0.35:
			_avaler()


func _aller(e: Etat) -> void:
	etat = e
	_t = 0.0
	_cri = 0.0


## Plus il a d'avance, plus elle se dépêche. Tout près de lui, elle peine : il a le temps de viser son saut.
func _monter(dt: float, j: Joueur) -> void:
	var d := j.global_position.y - niveau
	var v := clampf((d - 3.0) * 0.27, 0.40, 2.4)
	if _sec > 0.0:
		v = 0.0
	niveau = minf(niveau + v * dt, palier - 3.2)
	# sa gueule s'ouvre quand elle le sent proche ; elle se tourne vers lui, sans jamais l'atteindre d'elle-même
	var proche := clampf(1.0 - (d - 2.5) / 6.0, 0.0, 1.0)
	_sort = move_toward(_sort, lerpf(2.2, 6.4, proche) + 0.7 * sin(_t * 1.7), dt * 3.5)
	_gueule = move_toward(_gueule, lerpf(0.30, 0.85, proche) + 0.12 * sin(_t * 2.9), dt * 1.6)
	var q := j.global_position - global_position
	_lacet = lerp_angle(_lacet, atan2(q.x, q.z), 1.0 - exp(-1.2 * dt))
	if _cri < 0.0:
		_cri = randf_range(4.5, 7.0)
		Sons.jouer("couveuse" if randf() < 0.6 else "couveuse_cri", -5.0, randf_range(0.75, 0.95))
		j.secouer(0.16)
	if j.au_sol() and j.global_position.y > palier:
		_aller(Etat.MORD)


## La braise l'a rattrapé : il reprend plus haut ou plus bas, et elle lui laisse un peu d'avance.
func _avaler() -> void:
	Sons.jouer("aspire", -2.0, 1.2)
	_region.avaler()
	_appui = _region.joueur.global_position.y
	niveau = clampf(_appui - 7.0, lave, niveau)
	_sort = -1.0
	_sec = 1.6


func _process(dt: float) -> void:
	if eau:
		_eau += dt * 7.0
		eau.set_shader_parameter("t", _eau)
	if $Bete.visible:
		_mat.set_shader_parameter("souffle", sin(Time.get_ticks_msec() * 0.0016))
		_mat.set_shader_parameter("colere", 0.9)


var _eau := 0.0
