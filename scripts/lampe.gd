class_name Lampe
extends Node3D
## Lampe frontale de Soren, et toute la lumière vivante des sous-sols : l'anneau qui court dans les plantes à chaque choc,
## les tirs et la charge qui éclairent les parois. Une zone souterraine crée ce nœud ; ailleurs, il n'existe pas.
##
## La roche a sa lumière calculée d'avance : le faisceau est donc ajouté dans son shader (shaders/sous_sol.gdshaderinc).
## Un vrai projecteur s'occupe des bêtes, des pirates et des objets. Pour les ombres, un petit œil placé dans la lampe
## regarde à quelle distance se trouve chaque chose ; ce qu'il ne voit pas est à l'ombre.

const OMBRE := 1 << 11                        # couche 12 : ce que voit l'œil de la lampe
const BRAS := 1 << 12                         # couche 13 : le canon, que la lampe n'éblouit pas
const TAILLE := 512
const PORTEE := 44.0
const PLACE := Vector3(-0.48, 0.24, 0.0)      # sur le côté gauche du casque : c'est ce décalage qui montre les ombres
const PORTEE_OMBRES := 26.0
const TEINTE := Color(1.0, 0.92, 0.78)
## 2 : tout fait une ombre. 1 : les bêtes et les pièces mobiles seulement. 0 : pas d'ombre. Baisse seul si l'image ralentit.
static var niveau := 2
static var allumee := true
var clarte := 1.0                             # chaque salle la règle : plus douce là où il fait jour
var _joueur: Joueur
var _roches: Array[ShaderMaterial] = []
var _force := 0.0
var _hoquet := 0.0
var _spot: SpotLight3D
var _vue: SubViewport
var _oeil: Camera3D
var _feu: OmniLight3D
var _onde := 99.0
var _onde_c := Vector3.ZERO
var _onde_f := 0.0
var _decor: Array = []
var _porteurs := {}                           # créature -> ses doubles, vus par l'œil seulement
var _prochain := 0.0
var _choc := 0.0
var _au_sol := true
var _lent := 0.0
var _mesure := 6.0
var _poudre: MultiMeshInstance3D
static var _noir: ShaderMaterial
var _zones := {}                              # zone -> ses matières de roche


static func creer(region: Region, roches: Array[ShaderMaterial]) -> Lampe:
	if region.joueur.lampe:
		# elle arrive avec Soren, par une porte : la même lampe, qui apprend de nouvelles roches
		region.joueur.lampe.adopter(region, roches)
		return region.joueur.lampe
	var l := Lampe.new()
	l.name = "Lampe"
	l._joueur = region.joueur
	l._roches = roches.duplicate()
	l._zones[region] = roches
	region.add_child(l)
	return l


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	top_level = true
	_joueur.lampe = self
	_joueur.camera.cull_mask &= ~OMBRE
	for m: VisualInstance3D in _joueur.get_node("Tete/Camera/Bras").find_children("*", "VisualInstance3D", true, false):
		if not m is Light3D:
			m.layers = BRAS
	_spot = SpotLight3D.new()
	_spot.light_color = TEINTE
	_spot.spot_range = PORTEE
	_spot.spot_angle = 36.0
	_spot.spot_angle_attenuation = 0.8
	_spot.spot_attenuation = 0.8
	_spot.light_specular = 0.35
	_spot.light_cull_mask = 0xFFFFF & ~BRAS
	_spot.shadow_enabled = false
	add_child(_spot)
	_feu = OmniLight3D.new()
	_feu.omni_range = 8.0
	_feu.visible = false
	add_child(_feu)
	_vue = SubViewport.new()
	_vue.size = Vector2i(TAILLE, TAILLE)
	_vue.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_vue.positional_shadow_atlas_size = 0
	_vue.gui_disable_input = true
	add_child(_vue)
	_oeil = Camera3D.new()
	_oeil.cull_mask = OMBRE
	_oeil.fov = rad_to_deg(atan(0.81)) * 2.0
	_oeil.near = 0.12
	_oeil.far = 50.0
	_oeil.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color.WHITE
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	e.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED
	e.fog_enabled = false
	_oeil.environment = e
	_vue.add_child(_oeil)
	_oeil.make_current()
	for r in _roches:
		r.set_shader_parameter("carte", _vue.get_texture())
	_poudre = Poussiere.faisceau()
	add_child(_poudre)
	_recenser.call_deferred(get_parent())


## Soren passe une porte : la lampe change de zone avec lui, et éclaire les deux côtés.
func adopter(region: Region, roches: Array[ShaderMaterial] = []) -> void:
	if get_parent() != region:
		get_parent().remove_child(self)
		region.add_child(self)
	if _zones.has(region):
		return
	_zones[region] = roches
	for r in roches:
		if not r in _roches:
			_roches.append(r)
		r.set_shader_parameter("carte", _vue.get_texture())
	_recenser.call_deferred(region)


## Cette zone s'en va.
func oublier(region: Region) -> void:
	if not _zones.has(region):
		return
	for r in _zones[region]:
		_roches.erase(r)
	_zones.erase(region)
	_decor = _decor.filter(func(d): return is_instance_valid(d) and not region.is_ancestor_of(d))


## Soren sort au grand jour : elle s'éteint doucement, et reste derrière.
func partir() -> void:
	clarte = 0.0


## Roches, colonnes, grands champignons, pièces de pierre : chacun reçoit un double que seul l'œil de la lampe voit.
## La roche lit l'image de cet œil : elle ne doit donc jamais y être dessinée elle-même.
func _recenser(region: Region) -> void:
	if not is_instance_valid(region):
		return
	for m: MeshInstance3D in region.find_children("*", "MeshInstance3D", true, false):
		var s := m.material_override as ShaderMaterial
		if s and s.shader and s.shader.resource_path.get_file() in ["grotte_dessin.gdshader", "pierre_dessin.gdshader", "flore.gdshader"]:
			var d := _double(m)
			if s in _roches:
				_decor.append(d)
	_couches()


func _couches() -> void:
	for d in _decor:
		d.visible = niveau == 2
	for r in _roches:
		r.set_shader_parameter("ombres", 1.0 if niveau > 0 else 0.0)


static func _double(m: MeshInstance3D) -> MeshInstance3D:
	if _noir == null:
		_noir = ShaderMaterial.new()
		_noir.shader = load("res://shaders/ombre.gdshader")
	var d := MeshInstance3D.new()
	d.set_meta("double", true)
	d.mesh = m.mesh
	d.skin = m.skin
	d.material_override = _noir
	d.layers = OMBRE
	d.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.add_child(d)
	if m.skin and not m.skeleton.is_empty() and m.get_node_or_null(m.skeleton):
		d.skeleton = d.get_path_to(m.get_node(m.skeleton))
		d.lod_bias = 0.4
	return d


func basculer() -> void:
	allumee = not allumee
	Sons.jouer("bip", -16.0, 1.3 if allumee else 0.8)


## Elle s'éteint, puis repart en clignotant.
func hoqueter(duree: float) -> void:
	_hoquet = maxf(_hoquet, duree)


## Éteinte jusqu'à nouvel ordre : le temps d'une chute, par exemple.
func couper() -> void:
	_hoquet = INF


func rallumer() -> void:
	_hoquet = 1.7


## Un choc : un anneau de lumière part de là et réveille ce qui vit sur son passage.
func reveiller(p: Vector3, force: float) -> void:
	if _onde < 14.0 and force < _onde_f * 0.8:
		return
	_onde = 0.0
	_onde_c = p
	_onde_f = force


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_L or e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_DPAD_DOWN:
		basculer()


func _process(dt: float) -> void:
	if not is_instance_valid(_joueur) or not _joueur.is_inside_tree():
		return
	var cam := _joueur.camera
	var t := cam.get_global_transform_interpolated() if cam.is_physics_interpolated_and_enabled() else cam.global_transform
	var b := t.basis.orthonormalized()
	global_transform = Transform3D(b, t.origin + b * PLACE)
	# --- la force : la salle, l'eau, les hoquets
	_hoquet -= dt
	var but := (clarte if allumee else 0.0) * (0.72 if _joueur.immersion > 1.3 else 1.0)
	if _hoquet > 0.0:
		but *= 0.0 if _hoquet > 0.9 else float(fmod(_hoquet * 7.3, 1.0) > 0.45) * 0.8
		_force = but
	_force = move_toward(_force, but, dt * 2.2)
	var on := _force > 0.01
	_spot.visible = on
	_spot.light_energy = _force * 5.0
	var f := _force * 7.5 if on else 0.0
	RenderingServer.global_shader_parameter_set("lampe", Vector4(global_position.x, global_position.y, global_position.z, f))
	RenderingServer.global_shader_parameter_set("lampe_z", Vector4(-b.z.x, -b.z.y, -b.z.z, PORTEE * (0.7 if _joueur.immersion > 1.3 else 1.0)))
	RenderingServer.global_shader_parameter_set("lampe_x", b.x)
	RenderingServer.global_shader_parameter_set("lampe_y", b.y)
	_oeil.global_transform = global_transform
	_vue.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on and niveau > 0 else SubViewport.UPDATE_DISABLED
	_poudre.visible = on
	_prochain -= dt
	if _prochain <= 0.0:
		_prochain = 0.4
		_chercher_porteurs(on and niveau > 0)
	_vivre(dt)
	_feux()
	_surveiller(dt)


# --- ce qui vit ---------------------------------------------------------------------------------
func _vivre(dt: float) -> void:
	var p := _joueur.global_position
	RenderingServer.global_shader_parameter_set("soren", Vector4(p.x, p.y + 0.9, p.z, 0))
	var sol := _joueur.au_sol()
	if sol and not _au_sol and _choc < -7.0:
		reveiller(p, clampf(-_choc * 0.055, 0.4, 1.3))
	_au_sol = sol
	_choc = _joueur.velocity.y if not sol else _choc
	if Effets.lueur.w > 3.0 and _onde > 8.0:
		reveiller(Vector3(Effets.lueur.x, Effets.lueur.y, Effets.lueur.z), 0.9)
	_onde += dt * (15.0 - minf(_onde * 0.25, 8.0))
	var v := _onde_f * clampf(1.0 - _onde / 30.0, 0.0, 1.0)
	RenderingServer.global_shader_parameter_set("onde_vie", Vector4(_onde_c.x, _onde_c.y, _onde_c.z, _onde))
	RenderingServer.global_shader_parameter_set("onde_force", v * v)


## La charge du canon et les tirs en vol : les deux feux les plus proches.
func _feux() -> void:
	var l := []
	if _joueur.charge > 0.05:
		var n := _joueur.noyau.global_position
		l.append([-1.0, n - _joueur.camera.global_basis.z * 0.5, _joueur.charge * (0.95 + 0.18 * sin(Time.get_ticks_msec() * 0.047)), Projectile.TEINTES["charge" if _joueur.arme == "normal" else _joueur.arme]])
	var c := _joueur.camera.global_position
	for q in get_tree().get_nodes_in_group("tirs"):
		var p: Vector3 = q.lieu() if q.has_method("lieu") else q.global_position
		var d := p.distance_to(c)
		if d < 45.0:
			l.append([d, p, {"charge": 2.3, "frein": 1.8, "percuteur": 2.0, "percuteur_fort": 2.8}.get(q.genre, 1.15), Projectile.TEINTES.get(q.genre, Color.WHITE)])
	l.sort_custom(func(x, y): return x[0] < y[0])
	for i in 2:
		var n: String = ["feu_a", "feu_b"][i]
		if i < l.size():
			var p: Vector3 = l[i][1]
			var k: Color = l[i][3]
			RenderingServer.global_shader_parameter_set(n, Vector4(p.x, p.y, p.z, l[i][2]))
			RenderingServer.global_shader_parameter_set(n + "_teinte", Vector3(k.r, k.g, k.b))
		else:
			RenderingServer.global_shader_parameter_set(n, Vector4(0, -999, 0, 0))
	_feu.visible = not l.is_empty()
	if _feu.visible:
		_feu.global_position = l[0][1]
		_feu.light_energy = l[0][2] * 1.4
		_feu.light_color = l[0][3]


# --- les ombres ----------------------------------------------------------------------------------
## Les bêtes, les pirates et les cristaux ont leurs propres matières : l'œil voit des doubles, posés sur les mêmes os.
func _chercher_porteurs(on: bool) -> void:
	for n in _porteurs.keys():
		if not is_instance_valid(n):
			_porteurs.erase(n)
	var vus := {}
	if on:
		for g in ["scannables", "cibles", "agrippables", "boss"]:
			for n in get_tree().get_nodes_in_group(g):
				var r: Node = n.get("maitre") if n.get("maitre") is Node3D else n
				if not r is Node3D or vus.has(r) or not r.is_visible_in_tree():
					continue
				var c: Vector3 = n.centre() if n.has_method("centre") else r.global_position
				if c.distance_to(global_position) < PORTEE_OMBRES:
					vus[r] = true
	for r in vus:
		if not _porteurs.has(r):
			_porteurs[r] = _doubler(r)
	for n in _porteurs:
		for d in _porteurs[n]:
			if is_instance_valid(d):
				d.visible = vus.has(n)


func _doubler(r: Node3D) -> Array:
	var l := []
	for m: MeshInstance3D in r.find_children("*", "MeshInstance3D", true, false):
		if m.mesh and not m.has_meta("double") and _opaque(m):
			l.append(_double(m))
	return l


static func _opaque(m: MeshInstance3D) -> bool:
	var a := m.get_active_material(0)
	if a is BaseMaterial3D:
		return a.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED and a.blend_mode == BaseMaterial3D.BLEND_MODE_MIX
	return a is ShaderMaterial and a.shader and a.shader.resource_path.get_file() in ["chanteur.gdshader"]


# --- la fluidité ----------------------------------------------------------------------------------
## Si l'image reste lente quatre secondes, les ombres perdent un cran.
func _surveiller(dt: float) -> void:
	_mesure -= dt
	if _mesure > 0.0 or niveau == 0 or not OS.has_feature("mobile"):
		return
	_lent = _lent + dt if Engine.get_frames_per_second() < 45.0 and _force > 0.01 else maxf(0.0, _lent - dt)
	if _lent > 4.0:
		_lent = 0.0
		_mesure = 4.0
		niveau -= 1
		_couches()


func _exit_tree() -> void:
	RenderingServer.global_shader_parameter_set("lampe", Vector4(0, -999, 0, 0))
	RenderingServer.global_shader_parameter_set("onde_force", 0.0)
	for n in ["feu_a", "feu_b"]:
		RenderingServer.global_shader_parameter_set(n, Vector4(0, -999, 0, 0))
