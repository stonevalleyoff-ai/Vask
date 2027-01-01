class_name Repetiteur
extends Node3D
## Un répétiteur du Conservatoire : un métronome à deux bras, avec une conque pour bouche. Il dit un mot oumé et le mime, tant que quelqu'un est sur le cercle.
## Soren fait le geste deux fois : le mot est à lui. L'origine est au sol ; il regarde vers -z.

const PIECES := "res://scenes/region/conservatoire/piece_rep_%s.res"
@export var mot := "nou-mé"
## saute, baisse, immobile ou frappe
@export var geste := "saute"
@export var sens := "saute"
## Où Soren se tient, dans le repère du répétiteur.
@export var cercle := Vector3(0, 0, -2.6)
var _region: Region
var _corps: Node3D
var _tete: Node3D
var _bras: Array[Node3D] = []
var _gestes: Gestes
var _t := 0.0
var _dit := 0.0
var _mime := 0.0
var _bons := 0
var _su := false
var _la := false
var _lampe: StandardMaterial3D


func _ready() -> void:
	add_to_group("scannables")
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	_corps = Node3D.new()
	add_child(_corps)
	_corps.add_child(Ville.piece(PIECES % "corps"))
	_tete = Node3D.new()
	_tete.position = Vector3(0, 1.22, 0)
	_corps.add_child(_tete)
	_tete.add_child(Ville.piece(PIECES % "tete"))
	for s: float in [-1.0, 1.0]:
		var b := Node3D.new()
		b.position = Vector3(s * 0.30, 0.95, 0)
		b.scale.x = s
		_corps.add_child(b)
		b.add_child(Ville.piece(PIECES % "bras"))
		_bras.append(b)
	_lampe = StandardMaterial3D.new()
	_lampe.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	for i in 2:
		var m := MeshInstance3D.new()
		m.mesh = TorusMesh.new()
		m.mesh.inner_radius = 1.12 - i * 0.35
		m.mesh.outer_radius = 1.20 - i * 0.35
		m.mesh.rings = 32
		m.mesh.ring_segments = 4
		m.material_override = _lampe
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.position = cercle + Vector3(0, 0.02, 0)
		m.scale.y = 0.2
		add_child(m)
	_su = _region.fait("mot_" + geste)
	_bons = 2 if _su else 0


func centre() -> Vector3:
	return global_position + Vector3(0, 1.1, 0)


func fiche() -> Array:
	return ["repetiteur", "RÉPÉTITEUR", "Un automate qui apprend à parler aux enfants. Il dit, il montre, il attend. Il n'a pas l'air de trouver les visiteurs très doués."]


static func syllabes(ici: Node3D, t: String, haut := 1.0, db := 0.0) -> void:
	var n := t.replace(" ", "-").split("-", false)
	for i in n.size():
		ici.get_tree().create_timer(i * 0.20).timeout.connect(_dire_syllabe.bind(weakref(ici), db, haut * (0.80 + 0.13 * (absi(n[i].hash()) % 5))))


static func _dire_syllabe(qui: WeakRef, db: float, haut: float) -> void:
	var ici: Node3D = qui.get_ref()
	if ici and ici.is_inside_tree():
		Sons.jouer_ici("syllabe", ici.global_position + Vector3(0, 1.5, 0), db, haut)


func _physics_process(dt: float) -> void:
	_t += dt
	var j := _region.joueur
	var d := j.global_position - to_global(cercle)
	var la := Vector2(d.x, d.z).length() < 1.35 and absf(d.y) < 1.8
	if la and not _la:
		_gestes = Gestes.new(j) if _gestes == null else _gestes
		_gestes.vider()
		_dit = 0.5
	_la = la
	_lampe.albedo_color = Color("ffcf6a") if _su else (Color("7fe0d4") if la else Color(0.24, 0.42, 0.46))
	_dit -= dt
	_mime = maxf(0.0, _mime - dt)
	if la and not _su:
		_gestes.suivre()
		if _dit <= 0.0:
			_dit = 3.6
			_mime = 2.6
			_gestes.vider()
			_region.hud.dire("« %s ! »" % mot.capitalize().replace(" ", "-"), 2.4)
			syllabes(self, mot)
		elif _dit < 3.2:
			var ok: bool = _gestes.faits.has(geste) if geste != "immobile" else (_dit < 1.3 and _gestes.immobile())
			if ok:
				_bons += 1
				_dit = 2.2
				_mime = 0.0
				_gestes.vider()
				Sons.jouer_ici("tuyau", global_position, -4.0, 1.5 if _bons == 1 else 2.0)
				if _bons >= 2:
					_apprendre()
				else:
					_region.hud.dire("Il hoche la tête. Il veut le voir encore une fois.", 2.0)
	# il bat la mesure ; quand il parle, il montre
	var m := smoothstep(0.0, 0.3, _mime) * smoothstep(2.6, 2.3, _mime)
	var v := sin(_t * 6.0)
	var bx := 0.25 + 0.15 * sin(_t * 1.6)
	var y := 0.0
	var plie := 0.0
	match geste:
		"saute":
			y = 0.32 * m * absf(v)
			bx = lerpf(bx, 2.6, m * absf(v))
		"baisse":
			plie = 0.38 * m
			bx = lerpf(bx, 0.9, m)
		"immobile":
			bx = lerpf(bx, 1.55, m)
		"frappe":
			bx = lerpf(bx, 1.5 + 0.6 * v, m)
	_corps.position.y = y
	_corps.scale = Vector3(1.0 + plie * 0.25, 1.0 - plie, 1.0 + plie * 0.25)
	for b in _bras:
		b.rotation.x = bx
	_tete.rotation.y = lerp_angle(_tete.rotation.y, _vers(j) if la or d.length() < 9.0 else 0.0, 1.0 - exp(-4.0 * dt))
	_tete.rotation.z = 0.08 * sin(_t * 1.6) * (1.0 - m)


func _vers(j: Joueur) -> float:
	var l := to_local(j.global_position)
	return clampf(atan2(-l.x, -l.z), -1.2, 1.2)


func _apprendre() -> void:
	_su = true
	_region.faire("mot_" + geste)
	var n := 0
	for g in ["saute", "baisse", "immobile", "frappe"]:
		n += 1 if _region.fait("mot_" + g) else 0
	_region.hud.dire("« %s » : %s. %s" % [mot, sens, ["", "Un mot sur quatre.", "Deux mots sur quatre.", "Il en manque un.", "Quatre mots. Dans la grande salle, quelqu'un s'est raclé la gorge."][n]], 5.0)
	Sons.jouer("energie", -6.0, 1.2)
