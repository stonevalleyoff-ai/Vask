class_name Projectile
extends Node3D
## Tir du canon-bras. Genres : normal, charge, frein.

const CHAMP := preload("res://scenes/champ_frein.tscn")
var genre := "normal"
var _v := Vector3.ZERO
var _vie := 1.3
var _approche := {}
var _depart := Vector3.ZERO
var _parcouru := 0.0
var _camera: Camera3D
var _bouche_locale := Vector3.ZERO
var _bouche := Vector3.INF
var _age := 0.008
var _taille := 1.0
var _ricoche := false


func lancer(o: Vector3, dir: Vector3, g: String) -> void:
	genre = g
	add_to_group("tirs")
	_v = dir * {"normal": 78.0, "charge": 60.0, "frein": 52.0, "eclats": 70.0, "eclats_forts": 74.0}[g]
	global_position = o
	_depart = o
	look_at(o + dir, Vector3.UP if absf(dir.y) < 0.99 else Vector3.RIGHT)
	reset_physics_interpolation()
	_taille = {"normal": 1.0, "charge": 3.0, "frein": 2.6, "eclats": 0.7, "eclats_forts": 0.9}[g]
	if g.begins_with("eclats"):
		_vie = 0.2 if g == "eclats" else 0.26
		$Dessin.material_override = $Dessin.material_override.duplicate()
		$Dessin.material_override.albedo_color = Color("d9c9ff")
	if g == "frein":
		$Dessin.material_override = $Dessin.material_override.duplicate()
		$Dessin.material_override.albedo_color = Color("8fe9ff")


func direction() -> Vector3:
	return _v.normalized()


## Point de départ du trait visible : la bouche du canon, dans le repère de la caméra.
func depuis(cam: Camera3D, bouche: Vector3) -> void:
	_camera = cam
	_bouche_locale = bouche
	$Dessin.top_level = true
	$Dessin.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	$Dessin.visible = false


## Le calcul des impacts va par à-coups (un pas de physique = 65 cm). Le trait, lui, est dessiné à chaque image :
## il naît à la bouche du canon, puis rejoint la trajectoire réelle.
func _process(dt: float) -> void:
	if _camera or _ricoche:
		$Dessin.visible = true
		_dessiner(dt)


func _dessiner(dt: float) -> void:
	var dir := _v.normalized()
	var d := minf(_v.length() * _age, _parcouru + 0.7)
	if not _ricoche and (_bouche == Vector3.INF or d < 3.6) and is_instance_valid(_camera):
		_bouche = _camera.get_global_transform_interpolated() * _bouche_locale
	# la traîne reste accrochée au canon sur les trois premiers mètres, puis suit la tête
	var l := lerpf(3.0, 0.9 * _taille, clampf((d - 3.0) / 9.0, 0.0, 1.0))
	var tete := _point(dir, d)
	var axe := tete - _point(dir, maxf(0.0, d - l))
	var long := maxf(0.05, axe.length())
	axe = axe.normalized() if axe.length() > 0.001 else dir
	var x := axe.cross(Vector3.UP if absf(axe.y) < 0.99 else Vector3.RIGHT).normalized()
	# la maille est un cône d'un mètre, dressé sur Y : fin côté canon, épais côté tête
	var e := _taille * clampf(0.3 + d / 9.0, 0.3, 1.0)
	$Dessin.global_transform = Transform3D(Basis(x * e, axe * long, x.cross(axe) * e), tete - axe * long * 0.5)
	_age += dt


func _point(dir: Vector3, d: float) -> Vector3:
	return _bouche.lerp(_depart, clampf(d / 7.0, 0.0, 1.0)) + dir * d


func _physics_process(dt: float) -> void:
	_vie -= dt
	var a := global_position
	var b := a + _v * dt
	var q := PhysicsRayQueryParameters3D.create(a, b, 1 | 4)
	q.collide_with_areas = true
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	if r.is_empty() and _vie > 0.0 and not (genre == "frein" and _frole(b)):
		global_position = b
		_parcouru += _v.length() * dt
		return
	var p: Vector3 = r.position if not r.is_empty() else b
	if not r.is_empty() and not _ricoche and genre != "frein" and r.collider.has_method("toucher_tir"):
		var n: Vector3 = r.collider.toucher_tir(genre, p, _v.normalized())
		if n != Vector3.ZERO:
			_rebondir(p, n)
			return
	elif _ricoche:
		pass
	elif not r.is_empty() and r.collider is Barriere and genre != "frein":
		r.collider.frapper("eclats" if genre.begins_with("eclats") else genre, p)
	elif not r.is_empty() and r.collider.has_method("toucher") and genre != "frein":
		r.collider.toucher({"charge": 5.0, "eclats": 0.75, "eclats_forts": 1.1}.get(genre, 1.0), p)
	if genre == "frein":
		var c := CHAMP.instantiate()
		get_parent().add_child(c)
		c.ouvrir(p)
	Etincelles.creer(get_parent(), p, Color("8fe9ff") if genre == "frein" else Color("f4e26a"), 16 if genre == "charge" else 7)
	queue_free()


## Renvoyé par une plaque de verre : il repart, sans plus rien blesser.
func _rebondir(p: Vector3, n: Vector3) -> void:
	_v = _v.bounce(n) * 0.7
	_ricoche = true
	_vie = 0.3
	_bouche = p
	_depart = p
	_parcouru = 0.0
	_age = 0.008
	global_position = p + n * 0.12
	reset_physics_interpolation()


## Le tir de Frein éclate au plus près d'une cible qu'il frôle : pas besoin de toucher pile.
func _frole(p: Vector3) -> bool:
	for f in get_tree().get_nodes_in_group("freinable"):
		if f is Orbe:
			continue
		var d := p.distance_to(f.centre_proche(p) if f.has_method("centre_proche") else f.centre() if f.has_method("centre") else f.global_position)
		var marge = f.get("marge_frein")
		var avant: float = _approche.get(f, -1.0)
		if avant > 0.0 and d > avant and avant < 4.0 + (marge if marge != null else 0.0):
			return true
		if avant < 0.0 or d < avant:
			_approche[f] = d
	return false
