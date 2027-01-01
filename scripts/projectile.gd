class_name Projectile
extends Node3D
## Tir du canon-bras. Genres : normal, charge, frein.

# load et non preload : ces scènes et ces scripts se citent en rond, et le premier lu se retrouverait sans son script
var CHAMP: PackedScene = load("res://scenes/champ_frein.tscn")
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
var _bonds := 0                       # le Ricochet : combien de fois il peut encore rebondir
var _faits := 0                       # et combien de fois il l'a fait : chaque rebond le rend plus fort
var _halo: MeshInstance3D
var _boule: MeshInstance3D
var _traine: CPUParticles3D
var _spirale := 0.0
var _sortie: DallePortail             # la dalle du portail par où il vient de sortir
var _seuil := 0.0                     # distance parcourue au passage du portail
var _retour := Transform3D()          # de ce côté-ci du portail vers celui d'avant
var _porte := Plane()                 # l'ouverture qu'il va franchir, ou celle d'où il vient
var _devant := false                  # elle est juste devant : le trait visible y sera avant le calcul
var _aller := Transform3D()
var _copie: MeshInstance3D
static var _fuseau: ArrayMesh
static var _plasmas := {}
static var _halos := {}
const TEINTES := {"normal": Color(1.0, 0.74, 0.28), "charge": Color(1.0, 0.70, 0.24), "eclats": Color(0.66, 0.46, 1.0), "eclats_forts": Color(0.72, 0.50, 1.0), "frein": Color(0.36, 0.86, 1.0), "percuteur": Color(1.0, 0.44, 0.16), "percuteur_fort": Color(1.0, 0.36, 0.12), "fusion": Color(1.0, 0.90, 0.62), "fusion_forte": Color(1.0, 0.90, 0.62), "ricochet": Color(0.34, 1.0, 0.60), "ricochet_fort": Color(0.46, 1.0, 0.56), "pirate": Color(1.0, 0.30, 0.12)}


## Un fuseau d'un mètre, dressé sur Y : fin à l'arrière, renflé vers la tête. Rayon 1.
static func fuseau() -> ArrayMesh:
	if _fuseau == null:
		var s := SurfaceTool.new()
		s.begin(Mesh.PRIMITIVE_TRIANGLES)
		var profil := [[0.0, 0.03], [0.22, 0.26], [0.45, 0.50], [0.68, 0.82], [0.84, 1.0], [0.94, 0.74], [1.0, 0.05]]
		var n := 12
		for k in profil.size():
			for i in n + 1:
				var a := TAU * i / n
				s.set_uv(Vector2(float(i) / n, profil[k][0]))
				s.set_normal(Vector3(cos(a), 0.25 if k > 4 else 0.0, sin(a)).normalized())
				s.add_vertex(Vector3(cos(a) * profil[k][1], profil[k][0] - 0.5, sin(a) * profil[k][1]))
		for k in profil.size() - 1:
			for i in n:
				var a := k * (n + 1) + i
				for q in [a, a + n + 1, a + 1, a + 1, a + n + 1, a + n + 2]:
					s.add_index(q)
		_fuseau = s.commit()
	return _fuseau


static func plasma(g: String) -> ShaderMaterial:
	if not _plasmas.has(g):
		var l := []
		for i in 4:
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/plasma.gdshader")
			var c: Color = TEINTES[g]
			m.set_shader_parameter("teinte", Vector3(c.r, c.g, c.b))
			m.set_shader_parameter("graine", i * 2.7)
			m.set_shader_parameter("ampleur", 2.2 if g == "charge" else 1.0)
			l.append(m)
		_plasmas[g] = l
	return _plasmas[g].pick_random()


static func _materiau_halo(g: String) -> ShaderMaterial:
	if not _halos.has(g):
		var c: Color = TEINTES[g]
		var m: ShaderMaterial = Effets.carre(2, true, Vector3(c.r, c.g, c.b)).material_override
		m.set_shader_parameter("force", 0.85)
		_halos[g] = m
	return _halos[g]


func lancer(o: Vector3, dir: Vector3, g: String) -> void:
	genre = g
	add_to_group("tirs")
	_v = dir * {"normal": 78.0, "charge": 60.0, "frein": 52.0, "eclats": 70.0, "eclats_forts": 74.0, "percuteur": 54.0, "percuteur_fort": 54.0, "ricochet": 44.0, "ricochet_fort": 48.0, "fusion": 34.0, "fusion_forte": 30.0}[g]
	global_position = o
	_depart = o
	look_at(o + dir, Vector3.UP if absf(dir.y) < 0.99 else Vector3.RIGHT)
	reset_physics_interpolation()
	_taille = {"normal": 1.0, "charge": 3.0, "frein": 2.6, "eclats": 0.7, "eclats_forts": 0.9, "percuteur": 2.4, "percuteur_fort": 3.6, "ricochet": 1.5, "ricochet_fort": 2.6, "fusion": 1.7, "fusion_forte": 3.2}[g]
	if g.begins_with("eclats"):
		_vie = 0.2 if g == "eclats" else 0.26
	elif g.begins_with("percuteur"):
		_vie = 0.42                     # lourd : il ne va pas loin
	elif g.begins_with("fusion"):
		_vie = 1.6
	elif g.begins_with("ricochet"):
		_vie = 2.4
		_bonds = 4 if g == "ricochet" else 7
	$Dessin.mesh = fuseau()
	$Dessin.material_override = plasma(g)
	_halo = MeshInstance3D.new()
	_halo.mesh = QuadMesh.new()
	_halo.material_override = _materiau_halo(g)
	_halo.scale = Vector3.ONE * {"normal": 0.42, "charge": 1.5, "frein": 1.2, "eclats": 0.26, "eclats_forts": 0.34, "percuteur": 1.1, "percuteur_fort": 1.8, "ricochet": 0.7, "ricochet_fort": 1.3, "fusion": 0.8, "fusion_forte": 1.5}[g]
	_halo.top_level = true
	_halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_halo.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_halo.visible = false
	add_child(_halo)
	if g in ["charge", "frein"] or g.begins_with("percuteur") or g.begins_with("ricochet") or g.begins_with("fusion"):
		_grosse_boule(g)


## Tir chargé et Frein : une vraie boule de plasma, suivie d'escarbilles qui retombent.
func _grosse_boule(g: String) -> void:
	var c: Color = TEINTES[g]
	_boule = MeshInstance3D.new()
	_boule.mesh = SphereMesh.new()
	_boule.mesh.radius = {"charge": 0.17, "percuteur": 0.15, "percuteur_fort": 0.23, "ricochet": 0.10, "ricochet_fort": 0.16, "fusion": 0.11, "fusion_forte": 0.20}.get(g, 0.13)
	_boule.mesh.height = _boule.mesh.radius * 2.0
	_boule.mesh.radial_segments = 24
	_boule.mesh.rings = 12
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/boule.gdshader")
	m.set_shader_parameter("teinte", Vector3(c.r, c.g, c.b))
	m.set_shader_parameter("bouillon", 0.10)
	m.set_shader_parameter("force", 1.25)
	_boule.material_override = m
	_boule.top_level = true
	_boule.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_boule.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_boule.visible = false
	add_child(_boule)
	_traine = CPUParticles3D.new()
	_traine.local_coords = false
	_traine.top_level = true
	_traine.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_traine.amount = 48
	_traine.lifetime = 0.6
	_traine.mesh = BoxMesh.new()
	_traine.mesh.size = Vector3(0.07, 1.0, 0.07)
	_traine.particle_flag_align_y = true
	_traine.spread = 180.0
	_traine.initial_velocity_min = 0.6
	_traine.initial_velocity_max = 3.4
	_traine.gravity = Vector3(0, -9.0, 0)
	_traine.scale_amount_min = 0.03
	_traine.scale_amount_max = 0.13
	var k := Curve.new()
	k.add_point(Vector2(0, 1))
	k.add_point(Vector2(1, 0))
	_traine.scale_amount_curve = k
	var t := StandardMaterial3D.new()
	t.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	t.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	t.disable_fog = true
	t.vertex_color_use_as_albedo = true
	t.vertex_color_is_srgb = true
	_traine.material_override = t
	var f := Gradient.new()
	f.set_color(0, c.lightened(0.2))
	f.set_color(1, Color(c.r * 0.7, c.g * 0.25, c.b * 0.4))
	f.add_point(0.35, c)
	_traine.color_ramp = f
	_traine.emitting = false
	add_child(_traine)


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
	if not _ricoche and _sortie == null and (_bouche == Vector3.INF or d < 3.6) and is_instance_valid(_camera):
		_bouche = _camera.get_global_transform_interpolated() * _bouche_locale
	# la traîne reste accrochée au canon sur les trois premiers mètres, puis suit la tête
	var court := genre.begins_with("eclats")
	var l := lerpf(3.0, {"normal": 1.5, "charge": 2.6, "frein": 2.0, "percuteur": 1.7, "percuteur_fort": 2.4}.get(genre, 0.55), clampf((d - 3.0) / 9.0, 0.0, 1.0))
	var tete := _point(dir, d)
	_spirale += dt
	if _boule:
		# la grosse boule tangue un peu : elle a du poids
		var cx := dir.cross(Vector3.UP if absf(dir.y) < 0.99 else Vector3.RIGHT).normalized()
		tete += (cx * sin(_spirale * 19.0) + cx.cross(dir) * cos(_spirale * 15.0)) * 0.05 * clampf(d / 6.0, 0.0, 1.0)
	var axe := tete - _point(dir, maxf(0.0, d - l))
	var long := maxf(0.05, axe.length())
	axe = axe.normalized() if axe.length() > 0.001 else dir
	var x := axe.cross(Vector3.UP if absf(axe.y) < 0.99 else Vector3.RIGHT).normalized()
	# le fuseau est dressé sur Y : fin côté canon, épais côté tête
	var e: float = {"normal": 0.062, "charge": 0.17, "frein": 0.13, "percuteur": 0.16, "percuteur_fort": 0.22}.get(genre, 0.036) * clampf(0.35 + d / 9.0, 0.35, 1.0)
	var trait_ := Transform3D(Basis(x * e, axe * long, x.cross(axe) * e), tete - axe * long * 0.5)
	var bout := tete - axe * long * 0.14
	$Dessin.global_transform = trait_
	# à cheval sur une ouverture : un trait de chaque côté, et la tête franchit la pierre d'un coup
	var pente := maxf(0.2, absf(dir.dot(_porte.normal)))
	var reste := _porte.distance_to(bout)
	if _devant and _porte.distance_to(tete) < 0.0:
		_doubler()
		$Dessin.global_transform = _aller * trait_
		_copie.global_transform = trait_
		if reste < 0.2:
			bout = _aller * (bout + dir * maxf(0.0, reste + 0.2) / pente)
	elif _sortie:
		_doubler(_porte.distance_to(tete - axe * long) < 0.0)
		_copie.global_transform = _retour * trait_
		if reste < -0.2:
			bout = _retour * bout
		else:
			bout += dir * maxf(0.0, 0.2 - reste) / pente
	elif _copie:
		_copie.visible = false
	_halo.visible = d > 1.2 or not court
	_halo.global_position = bout
	if _boule:
		_boule.visible = true
		_boule.global_position = bout
		_boule.global_basis = Basis(axe, _spirale * 9.0).scaled(Vector3.ONE * clampf(0.35 + d / 5.0, 0.35, 1.0))
		_traine.global_position = bout
		_traine.emitting = d > 0.8
		Effets.ici(self).eclairer(bout, TEINTES[genre], 1.5, 8.0)
	_age += dt


func _point(dir: Vector3, d: float) -> Vector3:
	return _bouche.lerp(_depart, clampf(d / 7.0, 0.0, 1.0)) + dir * d


func _physics_process(dt: float) -> void:
	_vie -= dt
	if genre.begins_with("eclats"):
		# des éclats de matière : ils retombent
		_v.y -= 26.0 * dt
	elif genre.begins_with("fusion"):
		# du métal liquide : ça retombe en cloche
		_v.y -= 17.0 * dt
	var a := global_position
	var b := a
	var r := {}
	var reste := _v.length() * dt
	for tour in 8:
		b = a + _v.normalized() * reste
		var q := PhysicsRayQueryParameters3D.create(a, b, 1 | 4 | ObjetLibre.COUCHE | (0 if genre == "frein" or _ricoche else Cassables.COUCHE))
		q.collide_with_areas = true
		if _sortie and _parcouru < _seuil + 0.4:
			q.exclude = [_sortie.get_rid()]
		r = get_world_3d().direct_space_state.intersect_ray(q)
		if (genre == "charge" or genre.begins_with("percuteur")) and not r.is_empty() and r.collider is Cassables:
			# la grosse boule traverse les vases sans ralentir
			r.collider.frapper(r.rid, 5.0, r.position, _v.normalized())
			r = {}
			continue
		var o := _ouverture(r)
		if o == null:
			break
		# il traverse, et finit son pas de l'autre côté, sur la même ligne
		var fait := a.distance_to(r.position)
		_parcouru += fait
		reste -= fait
		_traverser(o)
		a = o.passage() * (r.position as Vector3)
		global_position = a
		reset_physics_interpolation()
	if r.is_empty() and _vie > 0.0 and not (genre == "frein" and _frole(b)):
		global_position = b
		_parcouru += reste
		_guetter(b)
		return
	var p: Vector3 = r.position if not r.is_empty() else b
	if not r.is_empty() and not _ricoche and genre != "frein" and r.collider.has_method("toucher_tir"):
		var n: Vector3 = r.collider.toucher_tir(genre, p, _v.normalized())
		if n != Vector3.ZERO:
			_rebondir(p, n)
			return
	elif _ricoche:
		pass
	elif not r.is_empty() and r.collider is Cassables:
		r.collider.frapper(r.rid, {"eclats": 0.75, "eclats_forts": 1.1}.get(genre, 1.0), p, _v.normalized())
	elif not r.is_empty() and r.collider is Barriere and genre != "frein":
		r.collider.frapper("eclats" if genre.begins_with("eclats") else "percuteur" if genre.begins_with("percuteur") else "fusion" if genre.begins_with("fusion") else genre, p)
	elif not r.is_empty() and r.collider is Timbre and genre != "frein":
		r.collider.recevoir(_faits)
	elif not r.is_empty() and r.collider.has_method("toucher") and genre != "frein":
		r.collider.toucher({"charge": 5.0, "percuteur": 3.0, "percuteur_fort": 8.0, "eclats": 0.75, "eclats_forts": 1.1, "ricochet": 1.2 + 0.6 * _faits, "ricochet_fort": 3.5 + 0.8 * _faits, "fusion": 1.3, "fusion_forte": 4.0}.get(genre, 1.0), p)
	elif not r.is_empty() and _bonds > 0 and not r.collider is ObjetLibre:
		_bondir(p, r.normal)
		return
	if genre == "frein":
		var c := CHAMP.instantiate()
		get_parent().add_child(c)
		c.ouvrir(p)
	var e := Effets.ici(self)
	var gros: float = {"charge": 1.35, "frein": 0.8, "eclats": 0.22, "eclats_forts": 0.32, "percuteur": 1.2, "percuteur_fort": 1.9, "ricochet": 0.6, "ricochet_fort": 1.0}.get(genre, 0.42)
	if r.is_empty():
		# bout de course : le tir s'effiloche en l'air
		if genre != "eclats" and genre != "eclats_forts":
			e.gerbe(p, _v.normalized(), (TEINTES[genre] as Color).lightened(0.4), 6, 7.0, 25.0, 0.05, 0.3)
	elif r.collider is Cassables or r.collider is ObjetLibre and r.collider.is_queued_for_deletion() and genre != "charge":
		# presque rien : c'est l'objet qui éclate qu'on doit voir, pas l'éclair du tir
		if genre != "eclats":
			e.gerbe(p, r.normal, (TEINTES[genre] as Color).lightened(0.3), 7, 7.0, 60.0, 0.05, 0.25)
			e.eclairer(p + r.normal * 0.5, TEINTES[genre], 1.6, 6.0)
	else:
		var dur: bool = r.collider is Terrain or r.collider is Roche or r.collider is Bloc or r.collider is StaticBody3D and not r.collider.has_method("toucher")
		e.impact(p, r.normal, TEINTES[genre], gros, _matiere(r.collider) if dur else Color(0, 0, 0, 0), dur and genre != "frein")
		if r.collider is RigidBody3D:
			r.collider.apply_impulse(_v.normalized() * (9.0 if genre == "charge" else 13.0 if genre.begins_with("percuteur") else 2.6) * minf(1.0, r.collider.mass), p - r.collider.global_position)
	if genre.begins_with("fusion") and not r.is_empty():
		FlaqueFusion.poser(get_parent(), p, r.normal, genre == "fusion_forte", r.collider)
	if not r.is_empty() and not _ricoche:
		Ouie.faire(self, p, {"fusion": 0.06, "fusion_forte": 0.10, "charge": 0.85, "frein": 0.5, "percuteur": 0.9, "percuteur_fort": 1.0}.get(genre, 0.3))
	if genre.begins_with("percuteur"):
		_onde_de_choc(p, r.collider if not r.is_empty() else null)
	if _traine:
		_lacher_traine()
	queue_free()


## Le Percuteur ne s'arrête pas à ce qu'il touche : la secousse bouscule tout ce qui est autour.
func _onde_de_choc(p: Vector3, touche: Object) -> void:
	var fort := genre == "percuteur_fort"
	var q := 3.6 if fort else 2.2
	Sons.jouer_ici("explose", p, 1.0 if fort else -4.0, 1.25 if fort else 1.6)
	Effets.ici(self).souffler(p, q, 9.0 if fort else 5.0)
	for c in get_tree().get_nodes_in_group("cibles"):
		if c != touche and is_instance_valid(c) and c.has_method("toucher") and c.centre().distance_to(p) < q:
			c.toucher(3.0 if fort else 1.0, p)


## Ce que le tir vient de toucher est-il une ouverture ?
func _ouverture(r: Dictionary) -> Portail:
	if r.is_empty() or not r.collider is DallePortail:
		return null
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	return j.portails.ouverture(r.collider, r.position) if j and j.portails else null


## Le tir passe d'un portail à l'autre. Tout son trajet est transporté d'un bloc, le trait visible compris : rien ne tourne au passage.
## Tant que la traîne n'a pas fini d'entrer, une copie du trait reste de ce côté-ci.
func _traverser(q: Portail) -> void:
	var m := q.passage()
	_v = m.basis * _v
	_depart = m * _depart
	if _bouche == Vector3.INF and is_instance_valid(_camera):
		_bouche = _camera.global_transform * _bouche_locale
	if _bouche != Vector3.INF:
		_bouche = m * _bouche
	_retour = m.affine_inverse()
	_seuil = _parcouru
	_sortie = q.autre.dalle
	_porte = Plane(q.autre.global_basis.z, q.autre.global_position)
	_devant = false


## Une ouverture juste devant ? Le trait visible y sera avant le calcul.
func _guetter(p: Vector3) -> void:
	if _devant:
		return
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or j.portails == null or not j.portails.pret():
		return
	var q := PhysicsRayQueryParameters3D.create(p, p + _v.normalized() * 1.4, 1 | 4 | ObjetLibre.COUCHE)
	if _sortie and _parcouru < _seuil + 0.4:
		q.exclude = [_sortie.get_rid()]
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	var o := _ouverture(r)
	if o and (_sortie == null or not _copie or not _copie.visible):
		_devant = true
		_aller = o.passage()
		_porte = Plane(o.global_basis.z, o.global_position)


## Le second trait, de l'autre côté de l'ouverture.
func _doubler(vu := true) -> void:
	if _copie == null:
		_copie = MeshInstance3D.new()
		_copie.mesh = $Dessin.mesh
		_copie.material_override = $Dessin.material_override
		_copie.top_level = true
		_copie.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_copie.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(_copie)
	_copie.visible = vu


## Couleur des éclats arrachés à ce qu'on touche.
static func _matiere(c: Object) -> Color:
	if c is Bloc:
		return Bloc.COULEURS[c.matiere][0]
	if c is Terrain:
		return Color(0.86, 0.62, 0.40)
	if c is Roche:
		return Color(0.30, 0.34, 0.42)
	return Color(0.45, 0.62, 0.60)


## Les escarbilles finissent de tomber après la disparition du tir.
func _lacher_traine() -> void:
	var t := _traine
	var g := t.global_transform
	remove_child(t)
	get_parent().add_child(t)
	t.global_transform = g
	t.emitting = false
	get_tree().create_timer(0.7).timeout.connect(t.queue_free)


## Renvoyé par une plaque de verre : il repart, sans plus rien blesser.
func _rebondir(p: Vector3, n: Vector3) -> void:
	_sortie = null
	_devant = false
	_v = _v.bounce(n) * 0.7
	Effets.ici(self).gerbe(p, (n + _v.normalized()).normalized(), Color(1, 0.95, 0.8), 9, 9.0, 30.0, 0.05, 0.35)
	_ricoche = true
	if _copie:
		_copie.visible = false
		_copie = null
	_vie = 0.3
	_bouche = p
	_depart = p
	_parcouru = 0.0
	_age = 0.008
	global_position = p + n * 0.12
	reset_physics_interpolation()


## Le Ricochet repart, sans rien perdre. S'il y a une cible presque sur sa route, il se penche vers elle : c'était un jeu d'adresse,
## les Oumé trichaient un peu.
func _bondir(p: Vector3, n: Vector3) -> void:
	_bonds -= 1
	_faits += 1
	_sortie = null
	_devant = false
	var d := _v.normalized().bounce(n)
	var o := p + n * 0.14
	var mieux := cos(deg_to_rad(15.0))
	var vers := d
	for c in get_tree().get_nodes_in_group("cibles"):
		if not is_instance_valid(c) or not c.has_method("centre") or not (c as Node3D).is_visible_in_tree():
			continue
		if c is Timbre and _faits < c.rebonds:
			continue                   # pas encore assez de rebonds : il ne l'attire pas
		var l: Vector3 = c.centre() - o
		if l.length() > 40.0 or l.normalized().dot(d) < mieux or l.dot(n) < 0.05:
			continue
		var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o, c.centre(), 1 | 4))
		if not r.is_empty() and r.collider != c and not c.is_ancestor_of(r.collider) and (r.position as Vector3).distance_to(c.centre()) > 1.0:
			continue
		mieux = l.normalized().dot(d)
		vers = l.normalized()
	_v = vers * _v.length()
	Effets.ici(self).gerbe(p, (n + vers).normalized(), TEINTES[genre], 10, 9.0, 40.0, 0.05, 0.3)
	Effets.ici(self).eclairer(p + n * 0.4, TEINTES[genre], 1.8, 7.0)
	Sons.jouer_ici("ricoche", p, -5.0, 0.95 + 0.09 * _faits)
	Ouie.faire(self, p, 0.35)
	if _copie:
		_copie.visible = false
		_copie = null
	_vie = maxf(_vie, 0.9)
	_bouche = p
	_depart = p
	_parcouru = 0.0
	_age = 0.008
	global_position = o
	look_at(o + vers, Vector3.UP if absf(vers.y) < 0.99 else Vector3.RIGHT)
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
