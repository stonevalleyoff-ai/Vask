class_name Effondrement
extends Node3D
## Le forage cède : les trois attaches cassées, la foreuse tombe sur la grille, puis le bord du puits emporte Soren.

const ATTACHES := [Vector3(-4.6, 19.2, 0.0), Vector3(2.4, 19.2, 4.4), Vector3(2.4, 19.2, -4.4)]
const CREUX := Vector2(7.2, 5.7)
@export var groupe: NodePath
var _reste := 3
var _region: Region
var _ouvert := false


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	await get_tree().process_frame
	if _region.forage:
		for n in _pieces(["Tete", "Tige", "Spire"]):
			n.visible = false
			n._forme.disabled = true
		_ouvrir()
		return
	for o in ATTACHES:
		var a := Attache.new()
		a.position = o
		a.rompue.connect(_rompue)
		add_child(a)


func _pieces(debuts: Array) -> Array:
	return get_node(groupe).get_children().filter(func(n): return n is Bloc and debuts.any(func(d): return String(n.name).begins_with(d)))


func _rompue() -> void:
	_reste -= 1
	_region.joueur.secouer(0.25)
	if _reste > 0:
		_region.hud.dire("La foreuse penche. Encore %d." % _reste, 2.5)
		Sons.jouer("grince", -5.0, 0.6)
		return
	_tomber()


func _ouvrir() -> void:
	_ouvert = true
	for n in _pieces(["Barreau", "Traverse", "Grille"]):
		n.ouvrir()
	for n in _pieces(["FondDuPuits"]):
		n._forme.set_deferred("disabled", true)
	for n in get_node(groupe).get_children():
		if n is Panneau and n.global_position.distance_to(global_position) < 14.0:
			n.queue_free()


func _tomber() -> void:
	var j := _region.joueur
	_region.hud.dire("La foreuse lâche !", 2.0)
	Sons.jouer("grince", 0.0, 0.45)
	Sons.jouer("chaine", -2.0, 0.6)
	await get_tree().create_timer(0.5).timeout
	var t := create_tween().set_parallel()
	for n in _pieces(["Tete", "Tige", "Spire"]):
		n._forme.disabled = true
		t.tween_property(n, "position:y", n.position.y - 40.0, 1.25).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	await get_tree().create_timer(0.42).timeout
	_region.forage = true
	_ouvrir()
	Sons.jouer("crash", 2.0, 0.8)
	Sons.jouer("eboule", 2.0)
	j.secouer(1.1)
	for i in 5:
		Etincelles.creer(self, global_position + Vector3(randf_range(-6, 6), 0.6, randf_range(-5, 5)), Color("ffcf8a") if i % 2 else Color("9fe0cf"), 40, 13.0, 0.22)
	_region._sauver()
	await get_tree().create_timer(1.0).timeout
	if not is_inside_tree():
		return
	var d := j.global_position - global_position
	if not j.actif or Vector2(d.x, d.z).length() > 21.0 or d.y > 3.0 or _dedans(d):
		_region.hud.dire("Le puits est ouvert. Tout en bas, une lumière verte.", 4.5)
		return
	_ceder(j, d)


func _dedans(d: Vector3) -> bool:
	return absf(d.x) < CREUX.x and absf(d.z) < CREUX.y


## Le sol se fend sous Soren et glisse avec lui jusqu'au trou.
func _ceder(j: Joueur, d: Vector3) -> void:
	_region.hud.dire("Le bord cède !", 2.0)
	Sons.jouer("eboule", 3.0, 1.15)
	j.actif = false
	j.velocity = Vector3.ZERO
	var dalles: Array[MeshInstance3D] = []
	for i in 9:
		var m := MeshInstance3D.new()
		m.mesh = BoxMesh.new()
		m.mesh.size = Vector3(randf_range(1.2, 2.6), 0.5, randf_range(1.2, 2.6))
		m.material_override = Bloc.materiau(Bloc.Matiere.ROCHE if i % 3 else Bloc.Matiere.VERRE)
		m.position = d + Vector3(randf_range(-2.6, 2.6), -0.32, randf_range(-2.6, 2.6)) if i else d + Vector3(0, -0.28, 0)
		m.rotation.y = randf() * 3.0
		add_child(m)
		dalles.append(m)
	var a := j.global_position
	var but := Vector3(d.x, 0, d.z).normalized() * 3.0
	var duree := clampf(Vector2(d.x, d.z).length() * 0.09, 0.7, 1.7)
	var depuis: Array = dalles.map(func(m): return m.position)
	var t := create_tween()
	t.tween_method(func(u: float):
		var e := u * u
		var p := Vector3(lerpf(d.x, but.x, e), 0, lerpf(d.z, but.z, e))
		var chute := maxf(0.0, 1.0 - maxf(absf(p.x) / (CREUX.x + 1.0), absf(p.z) / (CREUX.y + 1.0)))
		j.global_position = global_position + Vector3(p.x, d.y - 0.5 * u - chute * 6.0, p.z)
		j.roulis_libre = sin(u * 9.0) * 0.10 * u + 0.16 * u
		j.secouer(0.3)
		for i in dalles.size():
			var o: Vector3 = depuis[i]
			dalles[i].position = Vector3(p.x + (o.x - d.x) * (1.0 + e), o.y - 0.5 * u - chute * 6.5 - e * 0.5 * (i % 3), p.z + (o.z - d.z) * (1.0 + e))
			dalles[i].rotation.x = e * (0.5 if i % 2 else -0.6), 0.0, 1.0, duree)
	await t.finished
	j.actif = true
	j.velocity = Vector3(0, -9, 0)
	create_tween().tween_property(j, "roulis_libre", 0.0, 0.8)
	var c := create_tween().set_parallel()
	for m in dalles:
		c.tween_property(m, "position:y", m.position.y - 30.0, 1.6).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)


func _physics_process(_dt: float) -> void:
	if not _ouvert or _region.en_route:
		return
	var j := _region.joueur
	var d := j.global_position - global_position
	if _dedans(d) and d.y < -1.6 and j.actif:
		_region.aller("grottes", "g1", "chute")
