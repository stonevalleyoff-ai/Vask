class_name CarteHolo
extends Control
## La carte : un hologramme en relief de toute la région. Une salle s'y ajoute quand Soren y entre.
## Un doigt tourne, deux doigts déplacent et zooment, une touche donne le nom d'une salle.

const FOV := 30.0
const OR := Color("ffd45a")
const CLAIR := Color("fdf8dc")
## Une lumière par zone ; l'or reste pour Soren et pour les passages.
const TEINTES := {"dunes": Color(0.40, 0.72, 1.0), "grottes": Color(0.20, 0.92, 0.70), "aqueduc": Color(0.26, 0.62, 1.0), "temple": Color(0.70, 0.64, 1.0), "arene": Color(0.62, 0.88, 0.48), "chutes": Color(1.0, 0.82, 0.48), "cite": Color(0.55, 0.90, 0.95), "chantier": Color(1.0, 0.66, 0.34), "nids": Color(1.0, 0.62, 0.66), "vide": Color(0.45, 0.60, 1.0), "prise": Color(0.30, 0.95, 0.95), "trone": Color(1.0, 0.88, 0.42), "observatoire": Color(0.74, 0.84, 1.0), "profondeurs": Color(0.36, 0.86, 0.62), "gare": Color(1.0, 0.80, 0.52), "faubourgs": Color(0.52, 0.62, 1.0), "marche": Color(1.0, 0.62, 0.42), "jardins": Color(0.52, 0.86, 0.62), "conservatoire": Color(1.0, 0.72, 0.42), "memoire": Color(0.40, 0.92, 0.86), "cadran": Color(1.0, 0.84, 0.42), "archives": Color(0.80, 0.56, 0.70), "grande_porte": Color(1.0, 0.70, 0.40), "forges": Color(1.0, 0.48, 0.26), "marteaux": Color(1.0, 0.36, 0.34), "fleuve": Color(1.0, 0.36, 0.24), "repaire": Color(0.98, 0.52, 0.30), "forage": Color(0.98, 0.70, 0.42), "plafonds": Color(1.0, 0.84, 0.50)}
## La cité suspendue est toute en hauteur : une lumière par étage, celle de ses toiles. Indigo en haut, prune au milieu, jade en bas, bleu dans le sanctuaire.
const ETAGES := {"ci1": Color(0.52, 0.62, 1.0), "ci2": Color(0.52, 0.62, 1.0), "ci3": Color(0.52, 0.62, 1.0), "ci9": Color(0.52, 0.62, 1.0), "ci4": Color(0.90, 0.50, 1.0), "ci5": Color(0.90, 0.50, 1.0), "ci6": Color(0.90, 0.50, 1.0), "ci8": Color(0.25, 0.95, 0.65), "ci8b": Color(0.25, 0.95, 0.65),
	"ci0": Color(0.52, 0.62, 1.0), "ci10": Color(0.52, 0.62, 1.0), "ci16": Color(0.90, 0.50, 1.0), "ci11": Color(0.25, 0.95, 0.65), "ci11b": Color(0.25, 0.95, 0.65), "ci12": Color(0.35, 0.70, 1.0), "ci12b": Color(0.35, 0.70, 1.0)}
const NOMS := {"dunes": "Les Dunes de verre", "grottes": "Les grottes", "aqueduc": "L'aqueduc", "temple": "Le temple", "arene": "L'arène", "chutes": "Le Défilé de l'ouest", "cite": "La cité suspendue", "chantier": "Le chantier du Boutefeu", "nids": "Les Nids", "vide": "Le Grand Vide", "prise": "La prise d'eau", "trone": "Le Trône du Géant", "observatoire": "L'Observatoire", "profondeurs": "Les Profondeurs", "gare": "La Gare des Seuils", "faubourgs": "Les Faubourgs bas", "marche": "Le Marché couvert", "jardins": "Les Hauts quartiers", "conservatoire": "Le Conservatoire", "memoire": "Le temple de la Mémoire", "cadran": "La place du Cadran", "archives": "Les Archives", "grande_porte": "La Grande Porte", "forges": "La Descente", "marteaux": "Les Halles des marteaux", "fleuve": "Le Fleuve de braise", "repaire": "La base de la Main Noire", "forage": "Le Grand forage", "plafonds": "Les Plafonds"}
## Une zone qui a son propre repère est posée à sa place sur la carte (le même décalage est dans outils/plan.py).
const DECALAGES := {"chutes": Vector3(-363, -9.5, -117), "cite": Vector3(-583, -32, -118), "chantier": Vector3(-590.2, -23, -27), "nids": Vector3(-581.7, -14, -217.9), "vide": Vector3(-668, -27.25, -164), "prise": Vector3(-465, -43, -150), "trone": Vector3(-724, 34, -216), "observatoire": Vector3(335.5, 12, -189), "profondeurs": Vector3(196, -109, -99), "gare": Vector3(-330, 95, -640), "faubourgs": Vector3(-330, 95, -640), "marche": Vector3(-330, 95, -640), "jardins": Vector3(-330, 95, -640), "conservatoire": Vector3(-330, 95, -640), "memoire": Vector3(-330, 95, -640), "cadran": Vector3(-330, 95, -640), "archives": Vector3(-330, 95, -640), "grande_porte": Vector3(-330, 95, -640), "forges": Vector3(-168, 28, -905), "marteaux": Vector3(-168, 28, -905), "fleuve": Vector3(-168, 28, -905), "repaire": Vector3(-168, 28, -905), "forage": Vector3(-168, 28, -905), "plafonds": Vector3(-168, 28, -905)}
static var _plan: PlanMonde
## Les salles déjà montrées : les nouvelles se construisent sous les yeux du joueur.
static var _connues := {}

var region: Region
var ouverte := false
var tout := false                     # toute la région, ou seulement la zone où l'on est
var neuve := false                    # une salle s'est ajoutée depuis la dernière fois
var _vue: SubViewport
var _cam: Camera3D
var _dessus: Control
var _fond: ShaderMaterial
var _socle: MeshInstance3D
var _salles := {}                     # code -> { d, n, f, t, monte, retard }
var _vus: Array = []
var _ici := ""
var _choix := ""
var _cible := Vector3.ZERO
var _dist := 200.0
var _lacet := 0.0
var _tang := 0.8
var _veut := {"cible": Vector3.ZERO, "dist": 200.0, "lacet": 0.0, "tang": 0.8}
var _doigts := {}                     # doigt -> où il est
var _appui := {}                      # doigt -> [moment, endroit]
var _bouge := false
var _t := 0.0
var _voix: AudioStreamPlayer
var _boutons := {}                    # nom -> Rect2


## La carte existe-t-elle pour cette scène ?
static func connue(r: Node) -> bool:
	return r is Region and NOMS.has(r.zone) and ResourceLoader.exists("res://scenes/region/plan.res")


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	process_mode = PROCESS_MODE_ALWAYS
	visible = false
	set_process(false)
	set_process_input(false)
	_retenir.call_deferred()


## En reprenant une partie, ce qui était déjà sur la carte n'est pas une nouveauté.
func _retenir() -> void:
	if _connues.is_empty() and is_instance_valid(region):
		for c in region.salles_vues():
			_connues[c] = true


func _monter() -> void:
	if _plan == null:
		_plan = load("res://scenes/region/plan.res")
	_vue = SubViewport.new()
	_vue.own_world_3d = true
	_vue.msaa_3d = Viewport.MSAA_4X
	_vue.positional_shadow_atlas_size = 0
	_vue.handle_input_locally = false
	_vue.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_vue)
	var c := TextureRect.new()
	c.texture = _vue.get_texture()
	c.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	c.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(c)
	c.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_cam = Camera3D.new()
	_cam.fov = FOV
	_cam.near = 1.0
	_cam.far = 4000.0
	_cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_vue.add_child(_cam)
	var q := MeshInstance3D.new()
	q.mesh = QuadMesh.new()
	q.custom_aabb = AABB(Vector3.ONE * -1e5, Vector3.ONE * 2e5)
	_fond = ShaderMaterial.new()
	_fond.shader = load("res://shaders/plan_fond.gdshader")
	_fond.render_priority = -100
	q.material_override = _fond
	_vue.add_child(q)
	_socle = MeshInstance3D.new()
	_socle.mesh = PlaneMesh.new()
	_socle.mesh.size = Vector2(2, 2)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/plan_socle.gdshader")
	m.render_priority = -50
	_socle.material_override = m
	_socle.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_vue.add_child(_socle)
	_dessus = Control.new()
	_dessus.mouse_filter = MOUSE_FILTER_IGNORE
	_dessus.draw.connect(_dessiner)
	add_child(_dessus)
	_dessus.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_voix = AudioStreamPlayer.new()
	add_child(_voix)


func _son(nom: String, db: float, hauteur := 1.0) -> void:
	_voix.stream = Sons.son(nom)
	_voix.volume_db = db
	_voix.pitch_scale = hauteur
	_voix.play()


func ouvrir() -> void:
	if ouverte or not is_instance_valid(region) or region.en_route or not region.joueur.actif:
		return
	if _vue == null:
		_monter()
	ouverte = true
	_t = 0.0
	_doigts.clear()
	_appui.clear()
	# le jeu se fige derrière : une seule image, floue, et plus rien d'autre à dessiner
	var im := get_viewport().get_texture().get_image()
	if im and not im.is_empty():
		im.resize(maxi(8, im.get_width() / 10), maxi(8, im.get_height() / 10), Image.INTERPOLATE_BILINEAR)
		_fond.set_shader_parameter("jeu", ImageTexture.create_from_image(im))
	get_viewport().disable_3d = true
	get_tree().paused = true
	for n in get_parent().get_children():
		if n != self and n is CanvasItem:
			n.set_meta("avant_carte", n.visible)
			n.visible = false
	visible = true
	_vue.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	set_process(true)
	set_process_input(true)
	if not DisplayServer.is_touchscreen_available():
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	tout = false
	_vus = region.salles_vues()
	_ici = region.salle.code if region.salle else ""
	_choix = _ici
	_peupler()
	_recentrer(true)
	neuve = false
	Sons.ambiance.process_mode = Node.PROCESS_MODE_ALWAYS
	_son("scan", -9.0, 0.8)


func fermer() -> void:
	if not ouverte:
		return
	ouverte = false
	visible = false
	_vue.render_target_update_mode = SubViewport.UPDATE_DISABLED
	set_process(false)
	set_process_input(false)
	get_viewport().disable_3d = false
	get_tree().paused = false
	Sons.ambiance.process_mode = Node.PROCESS_MODE_INHERIT
	for n in get_parent().get_children():
		if n != self and n is CanvasItem and n.has_meta("avant_carte"):
			n.visible = n.get_meta("avant_carte")
			n.remove_meta("avant_carte")
	if not DisplayServer.is_touchscreen_available():
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _exit_tree() -> void:
	if ouverte:
		fermer()


## Où est Soren sur la carte.
func _soren() -> Vector3:
	return region.joueur.global_position + DECALAGES.get(region.zone, Vector3.ZERO)


## Une forme par salle visitée. Les nouvelles attendent leur tour pour se construire.
func _peupler() -> void:
	var p := _soren()
	var retard := 0.35
	var l := _plan.salles.filter(func(d): return d.code in _vus)
	l.sort_custom(func(a, b): return (0.0 if a.code == _ici else p.distance_to(a.centre)) < (0.0 if b.code == _ici else p.distance_to(b.centre)))
	for d in l:
		if not _salles.has(d.code):
			var n := Node3D.new()
			n.position = d.centre
			n.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
			var ms: Array[ShaderMaterial] = []
			for k in 2:
				var m := MeshInstance3D.new()
				m.mesh = d.traits if k else d.faces
				var s := ShaderMaterial.new()
				s.shader = load("res://shaders/plan_traits.gdshader" if k else "res://shaders/plan_faces.gdshader")
				s.set_shader_parameter("bas", d.bas)
				s.set_shader_parameter("haut", d.haut)
				m.material_override = s
				n.add_child(m)
				ms.append(s)
			_vue.add_child(n)
			_salles[d.code] = {"d": d, "n": n, "m": ms, "monte": 0.0, "retard": 0.0, "duree": 0.4, "force": 0.0}
		var e: Dictionary = _salles[d.code]
		e.monte = 0.0
		e.force = 0.0
		if _connues.has(d.code):
			e.retard = 0.05 + minf(0.5, p.distance_to(d.centre) * 0.0022)
			e.duree = 0.35
		else:
			# jamais montrée : elle se dessine lentement, l'une après l'autre
			e.retard = retard
			e.duree = 0.9
			retard = minf(1.4, retard + 0.22)
			_connues[d.code] = true


func _zone_vue(d: Dictionary) -> bool:
	return tout or d.zone == region.zone


static func _teinte(d: Dictionary) -> Color:
	return ETAGES.get(d.code, TEINTES[d.zone])


## Soren au milieu, et ce qu'on connaît de la zone autour.
func _recentrer(tout_de_suite := false) -> void:
	var lo := Vector3.INF
	var hi := -Vector3.INF
	for k in _salles:
		var d: Dictionary = _salles[k].d
		if _zone_vue(d):
			var b: AABB = d.faces.get_aabb()
			lo = lo.min(b.position + d.centre)
			hi = hi.max(b.end + d.centre)
	var p := _soren()
	if lo == Vector3.INF:
		lo = p - Vector3.ONE * 20.0
		hi = p + Vector3.ONE * 20.0
	var c := (lo + hi) * 0.5
	var r := (hi - lo).length() * 0.5
	_veut.dist = clampf(r / tan(deg_to_rad(FOV * 0.5)) * (0.58 if tout else 0.75), 90.0, 1500.0)
	# assez près pour lire la salle : on garde Soren au centre si la zone est grande
	if not tout:
		_veut.dist = minf(_veut.dist, 330.0)
	_veut.cible = c if _veut.dist < 200.0 or tout else p.lerp(c, 0.25)
	_veut.lacet = region.joueur._lacet if not tout else (0.0 if cos(_lacet) >= 0.0 else PI)      # la région est toute en longueur
	_veut.lacet = _lacet + wrapf(_veut.lacet - _lacet, -PI, PI)
	# la cité se lit de côté, comme une coupe : ses trois étages l'un au-dessus de l'autre
	_veut.tang = 0.36 if region.zone == "cite" and not tout else 0.86 if not tout else 0.72
	if tout_de_suite:
		_lacet = _veut.lacet - 0.5
		_tang = 1.25
		_dist = _veut.dist * 0.55
		_cible = p


func _process(dt: float) -> void:
	_t += dt
	# à la vraie finesse de l'écran, pas à celle des boutons
	var e_ := Vector2i(get_window().size).max(Vector2i(320, 180))
	if _vue.size != e_:
		_vue.size = e_
	_commandes(dt)
	var k := 1.0 - exp(-9.0 * dt)
	_cible = _cible.lerp(_veut.cible, k)
	_dist = lerpf(_dist, _veut.dist, k)
	_lacet = lerpf(_lacet, _veut.lacet, k)
	_tang = lerpf(_tang, _veut.tang, k)
	var b := Basis(Vector3.UP, _lacet) * Basis(Vector3.RIGHT, -_tang)
	_cam.global_transform = Transform3D(b, _cible + b.z * _dist)
	_fond.set_shader_parameter("ouvert", clampf(_t * 5.0, 0.0, 1.0))
	var bas := INF
	# de loin, les arêtes s'affinent, sinon tout devient blanc
	var loin := clampf(420.0 / _dist, 0.30, 1.0)
	for c in _salles:
		var e: Dictionary = _salles[c]
		var ici: bool = c == _ici
		if _t > e.retard:
			e.monte = minf(1.0, e.monte + dt / e.duree)
		var f := 1.0 if _zone_vue(e.d) else 0.0
		e.force = lerpf(e.force, f, 1.0 - exp(-7.0 * dt))
		e.n.visible = e.force > 0.02 and e.monte > 0.0
		if f > 0.0:
			bas = minf(bas, e.d.bas)
		var t: Color = OR if ici else _teinte(e.d)
		if e.d.secret and not ici:
			t = t.lerp(Color.WHITE, 0.45)
		var h: float = e.monte * e.monte * (3.0 - 2.0 * e.monte)
		for m: ShaderMaterial in e.m:
			m.set_shader_parameter("teinte", Vector3(t.r, t.g, t.b))
			m.set_shader_parameter("force", e.force * lerpf(0.5, 1.0, loin) * (1.0 + (0.18 * sin(_t * 3.4) if ici else 0.0)))
			m.set_shader_parameter("monte", h)
			m.set_shader_parameter("choisie", 1.0 if c == _choix else 0.0)
		e.m[1].set_shader_parameter("epais", 1.8 * lerpf(0.35, 1.0, loin) * _vue.size.y / 720.0)
	if bas < INF:
		_socle.position = Vector3(_cible.x, lerpf(_socle.position.y, bas - 9.0, k) if _t > 0.1 else bas - 9.0, _cible.z)
	_socle.scale = Vector3.ONE * _dist * 0.36
	var z: Color = TEINTES[region.zone]
	_socle.material_override.set_shader_parameter("teinte", Vector3(z.r, z.g, z.b))
	_socle.material_override.set_shader_parameter("force", 0.30 * clampf(_t * 2.0, 0.0, 1.0))
	_dessus.queue_redraw()


# --- commandes ---------------------------------------------------------------------
func _commandes(dt: float) -> void:
	var v := Input.get_vector("gauche", "droite", "avancer", "reculer")
	if v.length() > 0.1:
		_deplacer(-v * 900.0 * dt)
	var r := Input.get_vector("regard_gauche", "regard_droite", "regard_haut", "regard_bas")
	if r.length() > 0.1:
		_tourner(-r * 420.0 * dt)
	var g := Input.get_joy_axis(0, JOY_AXIS_TRIGGER_RIGHT) - Input.get_joy_axis(0, JOY_AXIS_TRIGGER_LEFT)
	if absf(g) > 0.1:
		_zoomer(1.0 - g * dt * 1.4)


func _tourner(d: Vector2) -> void:
	_veut.lacet -= d.x * 0.0062
	_veut.tang = clampf(_veut.tang + d.y * 0.0050, 0.12, 1.52)


func _deplacer(d: Vector2) -> void:
	var pas := 2.0 * _dist * tan(deg_to_rad(FOV * 0.5)) / maxf(1.0, size.y)
	var b := Basis(Vector3.UP, _lacet)
	var haut := (_cam.global_basis.y if _tang < 0.5 else -b.z)
	_veut.cible += -b.x * d.x * pas + haut * d.y * pas


func _zoomer(k: float) -> void:
	_veut.dist = clampf(_veut.dist * k, 35.0, 1800.0)


func _input(e: InputEvent) -> void:
	if not ouverte:
		return
	if e is InputEventScreenTouch:
		if e.pressed:
			_doigts[e.index] = e.position
			_appui[e.index] = [Time.get_ticks_msec(), e.position]
			_bouge = _doigts.size() > 1
		else:
			if _appui.has(e.index) and not _bouge and Time.get_ticks_msec() - int(_appui[e.index][0]) < 350 and e.position.distance_to(_appui[e.index][1]) < 20.0:
				_toucher(e.position)
			_doigts.erase(e.index)
			_appui.erase(e.index)
	elif e is InputEventScreenDrag and _doigts.has(e.index):
		if _appui.has(e.index) and e.position.distance_to(_appui[e.index][1]) > 20.0:
			_bouge = true
		if _doigts.size() == 1:
			_tourner(e.position - _doigts[e.index])
		elif _doigts.size() == 2:
			var autre: Vector2 = Vector2.ZERO
			for i in _doigts:
				if i != e.index:
					autre = _doigts[i]
			var avant: Vector2 = _doigts[e.index]
			_deplacer((e.position - avant) * 0.5)
			_zoomer(clampf(maxf(30.0, avant.distance_to(autre)) / maxf(30.0, e.position.distance_to(autre)), 0.7, 1.4))
		_doigts[e.index] = e.position
	elif e is InputEventMouseButton and not DisplayServer.is_touchscreen_available():
		if e.button_index == MOUSE_BUTTON_WHEEL_UP and e.pressed:
			_zoomer(0.88)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN and e.pressed:
			_zoomer(1.14)
		elif e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				_appui[-1] = [0, e.position]
				_bouge = false
			elif not _bouge:
				_toucher(e.position)
	elif e is InputEventMouseMotion and not DisplayServer.is_touchscreen_available():
		if e.button_mask & MOUSE_BUTTON_MASK_LEFT:
			if _appui.has(-1) and e.position.distance_to(_appui[-1][1]) > 6.0:
				_bouge = true
			_tourner(e.relative)
		elif e.button_mask & (MOUSE_BUTTON_MASK_RIGHT | MOUSE_BUTTON_MASK_MIDDLE):
			_deplacer(e.relative)
	elif e.is_action_pressed("carte") or e.is_action_pressed("pause") or e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_B:
		fermer()
	else:
		return
	get_viewport().set_input_as_handled()


func _toucher(p: Vector2) -> void:
	for b in _boutons:
		if (_boutons[b] as Rect2).grow(10.0).has_point(p):
			_presser(b)
			return
	var c := _salle_sous(p)
	if c != "":
		_choix = c
		_son("bip", -14.0, 1.1)


func _presser(b: String) -> void:
	_son("bip", -12.0, 1.25)
	match b:
		"Fermer":
			fermer()
		"Recentrer":
			_choix = _ici
			_recentrer()
		"Région", "Zone":
			tout = not tout
			_recentrer()
		"+":
			_zoomer(0.72)
		"−":
			_zoomer(1.38)


## La salle sous le doigt : la première que rencontre le regard, sinon la plus proche.
func _salle_sous(p: Vector2) -> String:
	var q := p * Vector2(_vue.size) / size
	var o := _cam.project_ray_origin(q)
	var d := _cam.project_ray_normal(q)
	var mieux := ""
	var dmin := INF
	for c in _salles:
		var e: Dictionary = _salles[c]
		if not e.n.visible or not _zone_vue(e.d):
			continue
		var b: AABB = e.d.faces.get_aabb()
		b.position += e.d.centre
		if b.grow(1.0).intersects_ray(o, d) == null:
			continue
		var f: PackedVector3Array = e.d.faces.get_faces()
		for i in range(0, f.size(), 3):
			var r = Geometry3D.ray_intersects_triangle(o - e.d.centre, d, f[i], f[i + 1], f[i + 2])
			if r != null and (o - e.d.centre).distance_to(r) < dmin:
				dmin = (o - e.d.centre).distance_to(r)
				mieux = c
	if mieux != "":
		return mieux
	dmin = 60.0
	for c in _salles:
		if _zone_vue(_salles[c].d) and not _cam.is_position_behind(_salles[c].d.centre):
			var l := _ecran(_salles[c].d.centre).distance_to(p)
			if l < dmin:
				dmin = l
				mieux = c
	return mieux


func _ecran(p: Vector3) -> Vector2:
	return _cam.unproject_position(p) * size / Vector2(_vue.size)


# --- par-dessus : Soren, les passages, les noms, les boutons ---------------------------
func _dessiner() -> void:
	var f := get_theme_default_font()
	var a := clampf(_t * 3.0 - 0.6, 0.0, 1.0)
	# le haut et le bas s'assombrissent : les textes restent lisibles
	var ombre := Color(0.005, 0.02, 0.03, 0.85 * a)
	for q in [[0.0, 118.0], [size.y, size.y - 110.0]]:
		_dessus.draw_polygon(PackedVector2Array([Vector2(0, q[0]), Vector2(size.x, q[0]), Vector2(size.x, q[1]), Vector2(0, q[1])]), PackedColorArray([ombre, ombre, Color(ombre, 0), Color(ombre, 0)]))
	_liens(a)
	_passages(a)
	_fleche(a)
	# le titre, et ce qu'on a trouvé
	var z := region.zone
	var titre: String = "Toute la région" if tout else NOMS[z]
	var n := 0
	var nt := 0
	var s := 0
	var st := 0
	for d in _plan.salles:
		if tout or d.zone == z:
			if d.secret:
				st += 1
				s += int(d.code in _vus)
			else:
				nt += 1
				n += int(d.code in _vus)
	_texte(f, Vector2(size.x * 0.5, 44), titre, 30, Color(CLAIR, a), HORIZONTAL_ALIGNMENT_CENTER)
	_texte(f, Vector2(size.x * 0.5, 72), "Salles : %d sur %d     Recoins : %d sur %d" % [n, nt, s, st], 18, Color(CLAIR, 0.75 * a), HORIZONTAL_ALIGNMENT_CENTER)
	# le nom de la salle choisie, à côté d'elle
	if _salles.has(_choix) and _zone_vue(_salles[_choix].d) and not _cam.is_position_behind(_salles[_choix].d.centre):
		var d: Dictionary = _salles[_choix].d
		var q := _ecran(d.centre)
		var b: AABB = d.faces.get_aabb()
		for i in 8:
			var e: Vector3 = b.get_endpoint(i) + d.centre
			if not _cam.is_position_behind(e):
				q.y = minf(q.y, _ecran(e).y)
		q = (q + Vector2(0, 6)).clamp(Vector2(160, 130), size - Vector2(160, 110))
		var nom: String = d.nom + ("  (tu es ici)" if _choix == _ici else "")
		var l := f.get_string_size(nom, HORIZONTAL_ALIGNMENT_LEFT, -1, 21).x
		_plaque(Rect2(q - Vector2(l * 0.5 + 14, 44), Vector2(l + 28, 36)), Color(0.02, 0.09, 0.12, 0.72 * a), OR if _choix == _ici else _teinte(d))
		_texte(f, q - Vector2(0, 19), nom, 21, Color(CLAIR, a), HORIZONTAL_ALIGNMENT_CENTER)
	# la légende
	var y := size.y - 58.0
	_losange(Vector2(40, y - 6), 8.0, Color(OR, a))
	_texte(f, Vector2(58, y), "Passage pas encore pris", 16, Color(CLAIR, 0.8 * a))
	for i in 2:
		var cp: Color = [Color("ff5a3c"), OR][i]
		_dessus.draw_rect(Rect2(256 + i * 142, y - 14, 16, 16), Color(cp, a), false, 2.0)
		_dessus.draw_rect(Rect2(260 + i * 142, y - 10, 8 if i == 0 else 2, 8), Color(cp, a))
		if i:
			_dessus.draw_rect(Rect2(266 + i * 142, y - 10, 2, 8), Color(cp, a))
		_texte(f, Vector2(280 + i * 142, y), ["Porte fermée", "Porte ouverte"][i], 16, Color(CLAIR, 0.8 * a))
	var aide := "Un doigt : tourner.   Deux doigts : déplacer et zoomer.   Touche une salle pour lire son nom." if DisplayServer.is_touchscreen_available() else "Glisser : tourner.   Clic droit : déplacer.   Molette : zoomer.   M : fermer."
	_texte(f, Vector2(30, y + 30), aide, 15, Color(CLAIR, 0.55 * a))
	# les boutons
	_boutons = {"Fermer": Rect2(size.x - 158, 24, 128, 54), "+": Rect2(size.x - 94, size.y * 0.5 - 70, 64, 64), "−": Rect2(size.x - 94, size.y * 0.5 + 6, 64, 64),
		"Recentrer": Rect2(size.x - 188, size.y - 84, 158, 54), ("Zone" if tout else "Région"): Rect2(size.x - 330, size.y - 84, 128, 54)}
	for b in _boutons:
		var r: Rect2 = _boutons[b]
		_plaque(r, Color(0.03, 0.12, 0.15, 0.70 * a), Color(CLAIR, 0.6 * a))
		_texte(f, r.get_center() + Vector2(0, 7), b, 20 if b.length() > 1 else 30, Color(CLAIR, a), HORIZONTAL_ALIGNMENT_CENTER)


func _texte(f: Font, p: Vector2, t: String, taille: int, c: Color, al := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	var o := p - Vector2(400 if al == HORIZONTAL_ALIGNMENT_CENTER else 0, 0)
	var l := 800.0 if al == HORIZONTAL_ALIGNMENT_CENTER else -1.0
	_dessus.draw_string_outline(f, o, t, al, l, taille, 5, Color(0.01, 0.05, 0.07, 0.8 * c.a))
	_dessus.draw_string(f, o, t, al, l, taille, c)


func _plaque(r: Rect2, fond: Color, bord: Color) -> void:
	var s := StyleBoxFlat.new()
	s.bg_color = fond
	s.border_color = Color(bord, bord.a * 0.8)
	s.set_border_width_all(2)
	s.set_corner_radius_all(int(minf(r.size.y * 0.5, 22.0)))
	s.anti_aliasing = true
	_dessus.draw_style_box(s, r)


func _losange(p: Vector2, r: float, c: Color) -> void:
	_dessus.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -r), p + Vector2(r * 0.72, 0), p + Vector2(0, r), p + Vector2(-r * 0.72, 0)]), c)
	_dessus.draw_polyline(PackedVector2Array([p + Vector2(0, -r - 3), p + Vector2(r * 0.72 + 3, 0), p + Vector2(0, r + 3), p + Vector2(-r * 0.72 - 3, 0), p + Vector2(0, -r - 3)]), Color(c, c.a * 0.55), 1.5, true)


## Là où une salle connue continue vers une salle jamais vue. Un recoin caché ne se trahit jamais ainsi.
func _inconnus() -> Array:
	var l := []
	for p in _plan.passages:
		var va: bool = p.a in _vus
		if va != (p.b in _vus):
			var autre := _fiche(p.b if va else p.a)
			var ici := _fiche(p.a if va else p.b)
			if not autre.is_empty() and not autre.secret and not ici.is_empty() and _zone_vue(ici):
				l.append(p.p)
	for p in _plan.liaisons:
		var va: bool = p.a in _vus
		if p.porte == "" and va != (p.b in _vus):
			var ici := _fiche(p.a if va else p.b)
			if not ici.is_empty() and _zone_vue(ici):
				l.append(p.haut if va else p.bas)
	return l


func _fiche(code: String) -> Dictionary:
	for d in _plan.salles:
		if d.code == code:
			return d
	return {}


func _passages(a: float) -> void:
	var b := 0.5 + 0.5 * sin(_t * 4.0)
	for p in _inconnus():
		if not _cam.is_position_behind(p):
			_losange(_ecran(p), 8.0 + 2.5 * b, Color(OR, a * (0.65 + 0.35 * b)))


## Les puits d'une zone à l'autre, une fois les deux côtés connus, et les portes coulissantes dès qu'on en a vu un.
func _liens(a: float) -> void:
	for p in _plan.liaisons:
		if p.porte != "":
			_porte(p, a)
			continue
		if not (p.a in _vus and p.b in _vus) or _cam.is_position_behind(p.haut) or _cam.is_position_behind(p.bas):
			continue
		var u := _ecran(p.haut)
		var v := _ecran(p.bas)
		var l := u.distance_to(v)
		if tout and l > 6.0:
			var n := int(l / 14.0) + 1
			for i in n:
				var k := (float(i) + fmod(_t * 0.8, 1.0)) / n
				_dessus.draw_circle(u.lerp(v, k), 2.4, Color(CLAIR, 0.75 * a * (1.0 - absf(k * 2.0 - 1.0) * 0.5)), true, -1.0, true)
		for q in [[u, p.a], [v, p.b]]:
			var d := _fiche(q[1])
			if not d.is_empty() and _zone_vue(d):
				_dessus.draw_arc(q[0], 7.0, 0, TAU, 24, Color(CLAIR, 0.8 * a), 2.0, true)


## Une porte coulissante : rouge tant qu'elle est fermée, en or une fois ouverte à Soren.
func _porte(p: Dictionary, a: float) -> void:
	var va: bool = p.a in _vus
	var vb: bool = p.b in _vus
	if not (va or vb) or _cam.is_position_behind(p.haut) or not (va and _zone_vue(_fiche(p.a)) or vb and _zone_vue(_fiche(p.b))):
		return
	var ouvre: bool = va and vb or region.fait("grande_porte" if p.porte == "grande" else "porte_" + p.porte)
	var c := Color(OR if ouvre else Color("ff5a3c"), a * (1.0 if va and vb else 0.70 + 0.30 * sin(_t * 4.0)))
	var o := _ecran(p.haut)
	var e := 4.5 if ouvre else 0.8
	_dessus.draw_rect(Rect2(o - Vector2(13, 13), Vector2(26, 26)), Color(0.01, 0.05, 0.07, 0.75 * a))
	_dessus.draw_rect(Rect2(o - Vector2(13, 13), Vector2(26, 26)), c, false, 2.0)
	for s in [-1.0, 1.0]:
		var x: float = o.x + s * e
		_dessus.draw_rect(Rect2(minf(x, x + s * (9.5 - e)), o.y - 9.5, 9.5 - e, 19), c)


## Soren : une flèche qui montre où il regarde.
func _fleche(a: float) -> void:
	var p := _soren() + Vector3(0, 1.0, 0)
	if _cam.is_position_behind(p):
		return
	var o := _ecran(p)
	var r: float = region.joueur._lacet
	var pas := _dist * 0.02
	var av := (_ecran(p + Vector3(-sin(r), 0, -cos(r)) * pas) - o)
	var co := (_ecran(p + Vector3(cos(r), 0, -sin(r)) * pas) - o)
	var k := fmod(_t * 0.7, 1.0)
	var rond := PackedVector2Array()
	for i in 33:
		var g := TAU * i / 32.0
		rond.append(o + (av * cos(g) + co * sin(g)) * (0.8 + 2.4 * k))
	_dessus.draw_polyline(rond, Color(OR, a * (1.0 - k)), 2.5, true)
	var t := PackedVector2Array([o + av * 1.5, o - av * 0.9 + co * 0.95, o - av * 0.35, o - av * 0.9 - co * 0.95])
	_dessus.draw_colored_polygon(PackedVector2Array([t[0], t[1], t[2]]), Color(1, 0.97, 0.86, a))
	_dessus.draw_colored_polygon(PackedVector2Array([t[0], t[2], t[3]]), Color(OR, a))
	t.append(t[0])
	_dessus.draw_polyline(t, Color(0.05, 0.08, 0.10, 0.8 * a), 2.0, true)
