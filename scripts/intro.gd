class_name Intro
extends Node3D
## Introduction, en vue subjective, à bord du Créancier : la prime, la poursuite, la panne, la chute, le crash.
## Tout est minuté sur les voix et la musique (temps réel, en secondes). Le crash est inévitable.
## Chaque série de débris bien esquivée sauve un objet, retrouvé ensuite près de l'épave.

## Faux : on la revoit depuis l'écran de départ, sans toucher à la partie.
static var nouvelle_partie := true

## Le film à bord (scripts/bord.gd) a déjà joué : on entre dans le cockpit à cet instant de la musique.
const ENTREE := 11.0
static var depart := ENTREE

const REPLIQUES := [
	[11.3, "creancier", "bo_comptes", "Ils... ils repartent ? Ils ont dû lire nos comptes."],
	[15.3, "soren", "in_cible", "Donne-moi... la cible."],
	[18.5, "creancier", "in_devant", "Il est droit devant ! Vaisseau de la Main Noire... Une prime de douze mille !"],
	[22.9, "soren", "bo_diner", "De quoi dîner."],
	[33.6, "creancier", "in_planete", "C'est curieux... Cette planète n'est pas répertoriée."],
	[38.7, "soren", "in_unefois", "Si. Une fois."],
	[40.7, "creancier", "in_pardon", "Pardon ?!"],
	[42.0, "soren", "in_rien", "Rien ! Rapproche-nous !"],
	[45.6, "creancier", "bo_cimetiere", "Nous entrons dans un cimetière... Et ce n'est pas une image."],
	[49.4, "soren", "bo_dedans", "Là ! On passe dedans !"],
	[52.5, "creancier", "bo_quoi", "Dedans quoi ? Dedans quoi ?!"],
	[57.2, "soren", "in_tiens", "Je le tiens... Je le tiens !"],
	[66.0, "creancier", "in_onze", "Réacteur... arrêté. L'horloge de bord... vient de perdre onze minutes."],
	[73.6, "creancier", "in_patience", "Je perds la soute ! Je perds l'aile ! Je perds patience !"],
	[78.6, "soren", "in_cockpit", "Garde le cockpit entier !"],
	[81.9, "creancier", "in_objectif", "C'est un objectif... ambitieux !"],
	[101.0, "maar", "in_maar", "Laissez-le tomber. Personne... ne repart d'ici."],
	[105.3, "creancier", "in_connaissez", "Vous... Vous connaissez cette voix ?"],
	[108.2, "soren", "in_pilote", "Tais-toi... et pilote !"],
	[111.4, "creancier", "bo_lumieres", "Il y a des lumières, en bas !"],
	[113.2, "soren", "bo_combien", "Combien ?"],
	[115.0, "creancier", "bo_trop", "Beaucoup trop."],
	[116.6, "creancier", "bo_honneur", "Ce fut un honneur, monsieur ! Enfin... relatif."],
]
const PRISE_EN_MAIN := 19.5
const GEL_A := 61.0
const GEL_B := 64.0
const PANNE := 64.6
const SERIES := [[73.0, 86.0, "Réserve de secours", "secours", "Réserve sauvée", "Réserve perdue"], [87.0, 100.0, "Module de charge", "module", "Module sauvé", "Module perdu"], [104.5, 118.0, "Journal de bord", "journal", "Journal sauvé", "Journal perdu"]]
const FIN_COMMANDES := 118.6
const CRASH := 121.0
const FIN := 123.6
const VITESSE_SOL := 118.0
## Pendant ce temps l'écran est noir : tout est dessiné une fois, pour ne pas accrocher plus tard.
const CHAUFFE := 0.9
## La carcasse géante : on y entre, on en sort.
const CARCASSE_A := 52.4
const CARCASSE_B := 57.6
const VITESSE_CEINTURE := 112.0
const ONDE := 60.15

enum Genre { TIR, BARRE, MINE, MISSILE, DEBRIS }

class Obstacle:
	var n: Node3D
	var v := Vector3.ZERO
	var r := 1.0
	var genre := 0
	var vie := 0
	var angle := 0.0
	var long := 0.0                 # demi-longueur d'une barre, 0 : sans fin
	var vrille := Vector3.ZERO
	var tourne := 0.0
	var alerte: MeshInstance3D
	var passe := false
	var mort := false

var t := 0.0
var coque := 100.0
var allure := 2140
var accroche := false
var manche := Vector2.ZERO
var tire := false
var _souris := Vector2.ZERO
var _p := Vector2.ZERO
var _v := Vector2.ZERO
var _inv := 0.0
var _dash := 0.0
var _roulis := 0.0
var _tour := 0.0
var _cadence := 0.0
var _cote := 1.0
var _choc := 0.0
var _lent := 1.0
var _avance := 0.0
var _air := 0.0
var _hz := 0.0
var _parle := 0
var _attaque := 0
var _attaques: Array = []
var _serie := -1
var _coups := 0
var _sauves: Array = []
var _alarme := 0.0
var _fini := false
var _obst: Array[Obstacle] = []
var _tirs: Array = []
var _fissures: Array = []
var _ecran_t := 0.0
var _plonge := 0.0
var _aiguilles: Array = []
var _ceinture: Node3D
var _phare: SpotLight3D
var _onde: MeshInstance3D
var _suspendus: Array = []
var _nuages: Node3D
var _reliefs: Node3D
var _voulu := 0.0
var _mur: MeshInstance3D

var _cam: Camera3D
var _poste: Node3D
var _pirate: Node3D
var _flammes: Array[MeshInstance3D] = []
var _planete: Node3D
var _sol: Node3D
var _ciel: ShaderMaterial
var _env: Environment
var _traits: ShaderMaterial
var _chute: ShaderMaterial
var _feu: ShaderMaterial
var _voile: ColorRect
var _rouge: OmniLight3D
var _bord: OmniLight3D
var _soleil: DirectionalLight3D
var _hud: IntroHud
var _blanc: ColorRect
var _dialogue: Dialogue
var _musique: AudioStreamPlayer
var _boucles := {}
var _ecrans: Array = []
var _mats := {}


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if DisplayServer.get_name() != "headless" and not DisplayServer.is_touchscreen_available() else Input.MOUSE_MODE_VISIBLE
	Input.emulate_mouse_from_touch = false
	t = depart
	while _parle < REPLIQUES.size() and REPLIQUES[_parle][0] < t:
		_parle += 1
	_decor()
	_vaisseau()
	_ceinturer()
	_paysage()
	_interface()
	_sonoriser()
	_chauffer()
	_ecrire_attaques()
	ResourceLoader.load_threaded_request("res://scenes/region/dunes_region.tscn")


func _notification(quoi: int) -> void:
	if quoi == NOTIFICATION_WM_GO_BACK_REQUEST:
		passer()


# --- mise en place ---------------------------------------------------------------------
func _lumineux(c: Color, a := 1.0, add := false) -> StandardMaterial3D:
	var cle := "%s%s%s" % [c, a, add]
	if not _mats.has(cle):
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = Color(c, a)
		m.disable_fog = true
		if a < 1.0 or add:
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			m.cull_mode = BaseMaterial3D.CULL_DISABLED
		if add:
			m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		_mats[cle] = m
	return _mats[cle]


func _maille(m: Mesh, mat: Material, parent: Node3D, p := Vector3.ZERO, rot := Vector3.ZERO) -> MeshInstance3D:
	var i := MeshInstance3D.new()
	i.mesh = m
	i.material_override = mat
	i.position = p
	i.rotation = rot
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(i)
	return i


func _cylindre(r1: float, r2: float, h: float, n := 10) -> CylinderMesh:
	var c := CylinderMesh.new()
	c.top_radius = r1
	c.bottom_radius = r2
	c.height = h
	c.radial_segments = n
	c.rings = 1
	return c


func _boule(r: float, n := 12) -> SphereMesh:
	var s := SphereMesh.new()
	s.radius = r
	s.height = r * 2.0
	s.radial_segments = n
	s.rings = n / 2
	return s


func _decor() -> void:
	var w := WorldEnvironment.new()
	_env = Environment.new()
	var ciel := Sky.new()
	_ciel = ShaderMaterial.new()
	_ciel.shader = load("res://shaders/espace.gdshader")
	ciel.sky_material = _ciel
	ciel.radiance_size = Sky.RADIANCE_SIZE_32
	_env.sky = ciel
	_env.background_mode = Environment.BG_SKY
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	_env.ambient_light_color = Color("5d8f96")
	_env.ambient_light_energy = 0.55
	_env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	_env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_env.tonemap_white = 6.0
	_env.fog_enabled = true
	_env.fog_light_color = Color("0b2b38")
	_env.fog_density = 0.0016
	_env.fog_sky_affect = 0.0
	w.environment = _env
	add_child(w)
	_soleil = DirectionalLight3D.new()
	_soleil.light_color = Color("ffeccb")
	_soleil.light_energy = 1.5
	_soleil.look_at_from_position(Vector3(-0.36, 0.42, -0.30) * 10.0, Vector3.ZERO)
	add_child(_soleil)
	_planete = Node3D.new()
	add_child(_planete)
	for k in 2:
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/planete.gdshader")
		m.set_shader_parameter("halo", k == 1)
		var b := _maille(_boule(100.0 if k == 0 else 107.0, 96), m, _planete)
		if k == 1:
			(b.mesh as SphereMesh).flip_faces = true
	var an := PlaneMesh.new()
	an.size = Vector2(440, 440)
	var ma := ShaderMaterial.new()
	ma.shader = load("res://shaders/anneau.gdshader")
	_maille(an, ma, _planete, Vector3.ZERO, Vector3(0.42, 0, 0.30))
	# poussière qui défile
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	var q := BoxMesh.new()
	mm.mesh = q
	mm.instance_count = 170
	for i in 170:
		mm.set_instance_transform(i, Transform3D.IDENTITY)
		mm.set_instance_custom_data(i, Color(randf(), randf(), randf(), randf()))
	var tr := MultiMeshInstance3D.new()
	tr.multimesh = mm
	tr.custom_aabb = AABB(Vector3(-200, -200, -200), Vector3(400, 400, 400))
	_traits = ShaderMaterial.new()
	_traits.shader = load("res://shaders/trait.gdshader")
	tr.material_override = _traits
	tr.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(tr)
	# les dunes, pour la fin de la chute
	_sol = Node3D.new()
	_sol.visible = false
	add_child(_sol)
	var pl := PlaneMesh.new()
	pl.size = Vector2(1500, 1700)
	pl.subdivide_width = 130
	pl.subdivide_depth = 150
	_chute = ShaderMaterial.new()
	_chute.shader = load("res://shaders/chute.gdshader")
	var s := _maille(pl, _chute, _sol, Vector3(0, 0, -500))
	s.extra_cull_margin = 200.0
	# des aiguilles de verre filent de chaque côté ; tout au bout, une haute dune où tout s'arrête
	var verre := StandardMaterial3D.new()
	verre.albedo_color = Color("4fae9c")
	verre.roughness = 0.25
	verre.emission_enabled = true
	verre.emission = Color("1d5a55")
	verre.disable_fog = true
	verre.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_DITHER
	verre.distance_fade_min_distance = 640.0
	verre.distance_fade_max_distance = 420.0
	for i in 26:
		var h := randf_range(26.0, 74.0)
		var cote := -1.0 if i % 2 == 0 else 1.0
		var a := _maille(_cylindre(0.3, h * 0.13, h, 7), verre, _sol, Vector3(cote * randf_range(26.0, 170.0), h * 0.5 + 6.0, 0), Vector3(randf_range(-0.12, 0.12), randf() * TAU, randf_range(-0.12, 0.12)))
		_aiguilles.append([a, randf() * 700.0])
	_mur = _maille(_boule(1.0, 28), verre, _sol)
	_mur.scale = Vector3(150, 46, 60)


func _vaisseau() -> void:
	_cam = Camera3D.new()
	_cam.fov = 74.0
	_cam.near = 0.05
	_cam.far = 1600.0
	add_child(_cam)
	_cam.make_current()
	_poste = Node3D.new()
	_cam.add_child(_poste)
	var c: Node3D = load("res://modeles/cockpit.glb").instantiate()
	c.rotation.y = PI
	_poste.add_child(c)
	var bras: Node3D = load("res://modeles/canon.glb").instantiate()
	bras.scale = Vector3.ONE * 0.62
	bras.position = Vector3(0.47, -0.47, -0.60)
	bras.rotation = Vector3(0.12, 0.22, -0.1)
	_poste.add_child(bras)
	for m in _poste.find_children("*", "VisualInstance3D", true, false):
		m.layers = 2
	# le poste a sa propre lumière, qui ne touche pas le dehors
	_soleil.light_cull_mask = 1
	var l := DirectionalLight3D.new()
	l.light_color = Color("ffe2b0")
	l.light_energy = 0.9
	l.light_cull_mask = 2
	l.look_at_from_position(Vector3(-1.5, 2.5, 0.6), Vector3.ZERO)
	add_child(l)
	_rouge = OmniLight3D.new()
	_rouge.light_color = Color("ff3a1a")
	_rouge.omni_range = 3.0
	_rouge.light_energy = 0.0
	_rouge.light_cull_mask = 2
	_rouge.position = Vector3(0, 0.4, -0.5)
	_poste.add_child(_rouge)
	_bord = OmniLight3D.new()
	_bord.light_color = Color("8fe9ff")
	_bord.omni_range = 1.6
	_bord.light_energy = 0.7
	_bord.light_cull_mask = 2
	_bord.position = Vector3(0, -0.12, -0.45)
	_poste.add_child(_bord)
	var d := PI / 180.0
	for e in [[Vector2(0.27, 0.15), Vector3(0, -0.268, -0.690), Vector3(-20 * d, 0, 0)], [Vector2(0.215, 0.146), Vector3(-0.318, -0.212, -0.560), Vector3(-16 * d, 26 * d, 0)], [Vector2(0.19, 0.130), Vector3(0.312, -0.216, -0.560), Vector3(-16 * d, -26 * d, 0)]]:
		var v := SubViewport.new()
		v.size = Vector2i(256, int(256.0 * e[0].y / e[0].x))
		v.render_target_update_mode = SubViewport.UPDATE_ONCE
		v.disable_3d = true
		add_child(v)
		var o := Control.new()
		o.size = v.size
		o.draw.connect(_dessiner_ecran.bind(o, _ecrans.size()))
		v.add_child(o)
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.disable_fog = true
		m.albedo_texture = v.get_texture()
		var qm := QuadMesh.new()
		qm.size = e[0]
		var im := _maille(qm, m, _poste, e[1], e[2])
		im.layers = 2
		_ecrans.append([v, o])
	# le vaisseau de la Main Noire, vu de dos
	_pirate = load("res://modeles/raider.glb").instantiate()
	_pirate.scale = Vector3.ONE * 1.75
	_pirate.rotation.y = PI
	add_child(_pirate)
	for f in [[-0.62, 0.18, 0.5], [0.58, 0.05, 0.66], [0.0, 0.92, 0.33]]:
		for k in 2:
			_flammes.append(_maille(_cylindre(0.02, f[2] * (0.8 - 0.35 * k), 3.6 - k, 12), _lumineux(Color("ff8a4a") if k == 0 else Color("fff0cf"), 0.62, true), _pirate, Vector3(f[0], f[1], -5.8 + 0.4 * k), Vector3(-PI / 2.0, 0, 0)))


func _interface() -> void:
	var c := CanvasLayer.new()
	c.layer = 2
	add_child(c)
	var f := ColorRect.new()
	f.set_anchors_preset(Control.PRESET_FULL_RECT)
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_feu = ShaderMaterial.new()
	_feu.shader = load("res://shaders/feu.gdshader")
	f.material = _feu
	c.add_child(f)
	_voile = f
	_hud = IntroHud.new()
	_hud.intro = self
	c.add_child(_hud)
	_blanc = ColorRect.new()
	_blanc.color = Color(1, 0.97, 0.90, 0)
	_blanc.set_anchors_preset(Control.PRESET_FULL_RECT)
	_blanc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var h := CanvasLayer.new()
	h.layer = 8
	h.add_child(_blanc)
	add_child(h)
	_dialogue = Dialogue.new()
	add_child(_dialogue)


func _sonoriser() -> void:
	Sons.ambiance.volume_db = -80.0
	Sons.vent.volume_db = -80.0
	_musique = AudioStreamPlayer.new()
	_musique.stream = load("res://sons/intro_musique.ogg")
	_musique.bus = &"Musique"
	add_child(_musique)
	_musique.play(t)
	for b in [["reacteur", -80.0], ["respire", -80.0], ["rentree", -80.0], ["halete", -10.0]]:
		var v := AudioStreamPlayer.new()
		v.stream = Sons.boucle(b[0])
		v.volume_db = b[1]
		v.bus = &"Effets"
		add_child(v)
		v.play()
		_boucles[b[0]] = v


func _exit_tree() -> void:
	Sons.ambiance.volume_db = -19.0


func _chauffer() -> void:
	Sons.muet = true
	_tir_rouge()
	_barre(0.0)
	_mine()
	_missile()
	for d in ["d_tole", "d_caisse", "d_reacteur", "d_aile"]:
		_debris(d)
	for o in _obst:
		o.n.position = Vector3(randf_range(-4, 4), randf_range(-2, 2), -30)
		o.v = Vector3.ZERO
	Etincelles.creer(self, Vector3(0, 0, -20), Color("ffb070"), 10, 4.0, 0.2)
	Sons.muet = false


func _refroidir() -> void:
	for o in _obst:
		o.n.queue_free()
		if o.alerte:
			o.alerte.queue_free()
	_obst.clear()


# --- attaques, minutées --------------------------------------------------------------------
func _ecrire_attaques() -> void:
	var a := func(q: float, f: Callable): _attaques.append([q, f])
	for q in [22.5, 23.8, 25.1, 26.3]:
		a.call(q, _tir_rouge)
	for q in [28.0, 28.5, 30.0, 30.5]:
		a.call(q, func(): _tir_rouge(Vector2(randf_range(-3, 3), randf_range(-2, 2))))
	a.call(31.8, _barre.bind(0.0))
	for i in 6:
		a.call(34.6 + i * 1.05, _mine)
	a.call(42.6, _barre.bind(PI / 2.0))
	a.call(44.4, _barre.bind(0.78))
	a.call(46.0, _barre.bind(-0.78))
	a.call(47.6, _missile)
	a.call(49.4, _missile)
	for i in 9:
		a.call(50.8 + i * 0.4, func(): _tir_rouge(Vector2(randf_range(-2, 2), randf_range(-1.5, 1.5))))
	a.call(54.9, func(): _barre(0.0); _missile())
	a.call(56.2, _mine)
	a.call(56.7, _mine)
	a.call(57.3, _barre.bind(1.2))
	a.call(58.0, func(): _missile(); _missile())
	var l := ["d_tole", "d_caisse", "d_reacteur", "d_tole", "d_aile"]
	for s in 3:
		var pas: float = [0.66, 0.52, 0.44][s]
		var q0: float = SERIES[s][0]
		for i in int(10.6 / pas):
			a.call(q0 + i * pas, _debris.bind(l[(i * 3 + s) % 5]))
		a.call(q0 + 3.8, _grande_aile)
		a.call(q0 + 8.6, _grande_aile)
		if s > 0:
			a.call(q0 + 6.2, _grande_aile)
	_attaques.sort_custom(func(x, y): return x[0] < y[0])


func _ajouter(n: Node3D, v: Vector3, r: float, g: int) -> Obstacle:
	var o := Obstacle.new()
	o.n = n
	o.v = v
	o.r = r
	o.genre = g
	add_child(n)
	_obst.append(o)
	return o


## Là où Soren sera dans un instant.
func _visee(k := 0.35) -> Vector2:
	return Vector2(clampf(_p.x + _v.x * k, -11, 11), clampf(_p.y + _v.y * k, -6.5, 6.5))


func _tir_rouge(ecart := Vector2.ZERO) -> void:
	var c := _visee() + ecart
	var n := Node3D.new()
	var m := CapsuleMesh.new()
	m.radius = 0.26
	m.height = 3.4
	_maille(m, _lumineux(Color("ff4a2b")), n, Vector3.ZERO, Vector3(PI / 2.0, 0, 0))
	var h := CapsuleMesh.new()
	h.radius = 0.6
	h.height = 4.4
	_maille(h, _lumineux(Color("ff7a3a"), 0.35, true), n, Vector3.ZERO, Vector3(PI / 2.0, 0, 0))
	var p := _pirate.position + Vector3(0, -1.2, 7)
	var d := Vector3(c.x, c.y, 0) - p
	var o := _ajouter(n, d.normalized() * 66.0, 0.7, Genre.TIR)
	n.look_at_from_position(p, Vector3(c.x, c.y, 0), Vector3.UP)
	# un cercle rouge montre où il va passer
	var tore := TorusMesh.new()
	tore.inner_radius = 1.15
	tore.outer_radius = 1.38
	tore.rings = 28
	tore.ring_segments = 5
	o.alerte = _maille(tore, _lumineux(Color("ff4a2b"), 0.9), self, Vector3(c.x, c.y, -10), Vector3(PI / 2.0, 0, 0))
	Sons.jouer("tir_pirate", -12.0, 0.8)


func _barre(angle: float) -> void:
	var c := _visee(0.1)
	var n := Node3D.new()
	_maille(_cylindre(0.34, 0.34, 70), _lumineux(Color("ffd0b0")), n)
	_maille(_cylindre(0.85, 0.85, 70), _lumineux(Color("ff4a2b"), 0.42, true), n)
	n.position = Vector3(c.x, c.y, _pirate.position.z + 6.0)
	n.rotation.z = angle + PI / 2.0
	_ajouter(n, Vector3(0, 0, 31), 0.78, Genre.BARRE).angle = angle
	Sons.jouer("charge_elec", -8.0, 0.8)


func _mine() -> void:
	var c := _visee()
	var n := Node3D.new()
	_maille(_boule(1.0, 10), Bloc.materiau(Bloc.Matiere.SOMBRE), n)
	_maille(_boule(0.55), _lumineux(Color("ff4a2b")), n, Vector3(0, 0, 0.62))
	_maille(_boule(1.7), _lumineux(Color("ff4a2b"), 0.12, true), n)
	for i in 8:
		var d := Vector3(1 if i & 1 else -1, 1 if i & 2 else -1, 1 if i & 4 else -1).normalized()
		var p := _maille(_cylindre(0.02, 0.17, 0.9, 5), Bloc.materiau(Bloc.Matiere.ROUILLE), n, d * 1.25)
		p.quaternion = Quaternion(Vector3.UP, d)
	n.position = _pirate.position + Vector3(0, -1.5, 6)
	var o := _ajouter(n, Vector3((c.x + randf_range(-4, 4) - n.position.x) / 2.0, (c.y + randf_range(-3, 3) - n.position.y) / 2.0, 29), 1.7, Genre.MINE)
	o.vie = 2
	o.vrille = Vector3(randf_range(-1, 1), randf_range(-1, 1), 0)
	Sons.jouer("pince", -12.0, 0.7)


func _missile() -> void:
	var n := Node3D.new()
	_maille(_cylindre(0.05, 0.26, 2.4), Bloc.materiau(Bloc.Matiere.COQUE), n, Vector3.ZERO, Vector3(PI / 2.0, 0, 0))
	_maille(_boule(0.46), _lumineux(Color("ffd0a0")), n, Vector3(0, 0, -1.3))
	var fu := CPUParticles3D.new()
	fu.mesh = _boule(0.34, 6)
	fu.material_override = _lumineux(Color("ff8a4a"), 0.5, true)
	fu.amount = 26
	fu.lifetime = 0.55
	fu.local_coords = false
	fu.direction = Vector3.BACK
	fu.spread = 12.0
	fu.gravity = Vector3.ZERO
	fu.initial_velocity_min = 2.0
	fu.initial_velocity_max = 5.0
	fu.scale_amount_curve = Curve.new()
	fu.scale_amount_curve.add_point(Vector2(0, 1))
	fu.scale_amount_curve.add_point(Vector2(1, 0))
	n.add_child(fu)
	n.position = _pirate.position + Vector3(randf_range(-3, 3), 2, 4)
	_ajouter(n, Vector3(randf_range(-6, 6), 8, 27), 0.9, Genre.MISSILE).vie = 1
	Sons.jouer("dash", -9.0, 0.7)


func _debris(nom: String) -> void:
	var k := randf_range(1.0, 1.75)
	var c := _visee(0.3)
	var n: Node3D = load("res://modeles/%s.glb" % nom).instantiate()
	n.scale = Vector3.ONE * k
	n.position = Vector3(c.x + randf_range(-3.6, 3.6), c.y + randf_range(-2.4, 2.4), -160)
	n.rotation = Vector3(randf(), randf(), randf()) * TAU
	var o := _ajouter(n, Vector3(randf_range(-1.5, 1.5), randf_range(-1, 1), randf_range(50, 64)), {"d_aile": 1.15, "d_reacteur": 1.0, "d_caisse": 0.95, "d_tole": 0.95}[nom] * k, Genre.DEBRIS)
	o.vrille = Vector3(randf_range(-2, 2), randf_range(-2, 2), randf_range(-2, 2))


## L'aile du Créancier repasse devant lui : une longue lame qui tourne.
func _grande_aile() -> void:
	var c := _visee(0.1)
	var n: Node3D = load("res://modeles/d_aile.glb").instantiate()
	n.scale = Vector3.ONE * 4.6
	n.position = Vector3(c.x, c.y, -180)
	var o := _ajouter(n, Vector3(0, 0, 54), 1.5, Genre.BARRE)
	o.angle = randf() * PI
	n.rotation.z = o.angle
	o.long = 12.0
	o.tourne = randf_range(-0.7, 0.7)


# --- commandes ---------------------------------------------------------------------------------
func libre() -> bool:
	return t > PRISE_EN_MAIN and t < FIN_COMMANDES and not (t > GEL_A and t < PANNE)


func repos_tonneau() -> float:
	return _dash


func _input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and not DisplayServer.is_touchscreen_available():
		_souris += Vector2(e.relative.x, e.relative.y) * 0.11
	elif e.is_action_pressed("pause") or e is InputEventKey and e.pressed and e.physical_keycode == KEY_ENTER:
		passer()


func tonneau() -> void:
	if _dash > 0.0 or not libre():
		return
	var x := manche.x if absf(manche.x) > 0.2 else Input.get_axis("gauche", "droite")
	var s := signf(x) if absf(x) > 0.2 else (-1.0 if _v.x < 0.0 else 1.0)
	_v.x = s * 31.0
	var y := -manche.y if absf(manche.y) > 0.5 else Input.get_axis("reculer", "avancer")
	if absf(y) > 0.5:
		_v.y = y * 20.0
	_inv = maxf(_inv, 0.42)
	_dash = 1.0
	_tour = -s * TAU
	Sons.jouer("dash", -5.0)


func passer() -> void:
	if _fini:
		return
	_partir(false)


func _partir(entiere: bool) -> void:
	_fini = true
	_dialogue.couper()
	var b: Array = []
	if entiere:
		b = _sauves
	if not nouvelle_partie:
		nouvelle_partie = true
		if not entiere:
			get_tree().change_scene_to_file.call_deferred("res://scenes/titre.tscn")
			return
		Region.sans_partie = true
	Region.reveil = entiere
	Region.butin = b
	_blanc.color = Color(1, 0.97, 0.90, 1.0 if entiere else 0.0)
	var s: PackedScene = ResourceLoader.load_threaded_get("res://scenes/region/dunes_region.tscn")
	get_tree().change_scene_to_packed.call_deferred(s)


# --- le film ------------------------------------------------------------------------------------
func _touche(genre: int, f := 1.0) -> void:
	if _inv > 0.0 or t > FIN_COMMANDES:
		return
	_inv = 0.8
	_coups += 1
	coque = maxf(8.0, coque - (7.0 if genre == Genre.DEBRIS else 8.0) * f)
	_choc = 0.55
	Sons.jouer("choc_coque", -3.0)
	Sons.jouer("degat", -12.0, 0.7)
	_v += Vector2(randf_range(-7, 7), randf_range(-5, 5))
	if _fissures.size() < 6:
		_fendre(Vector2(randf_range(0.15, 0.85), randf_range(0.12, 0.62)), randf_range(0.10, 0.22))


func _fendre(p: Vector2, r: float) -> void:
	_fissures.append(Vector4(p.x, p.y, r, 0))
	var l := _fissures.duplicate()
	while l.size() < 6:
		l.append(Vector4.ZERO)
	_feu.set_shader_parameter("fissures", l)
	_feu.set_shader_parameter("nb_fissures", _fissures.size())


func _passage(t0: float, q: float) -> bool:
	return t0 < q and t >= q


func _process(dt_reel: float) -> void:
	if _fini:
		return
	var dr := minf(dt_reel, 0.1)
	# la musique fait foi : après un accroc, l'image accélère un peu pour la rattraper
	if _musique.playing and t < 120.0 and DisplayServer.get_name() != "headless":
		var ecart := _musique.get_playback_position() - t
		if absf(ecart) > 1.5:
			_musique.seek(t)
		elif ecart > 0.08:
			dr = minf(dr + ecart * 0.25, 0.12)
	var t0 := t
	t += dr
	if _passage(t0, depart + CHAUFFE):
		_refroidir()
	_lent = 1.0
	if t > GEL_A and t < GEL_B:
		_lent = 0.045
	elif t >= GEL_B and t < PANNE:
		_lent = lerpf(0.045, 1.0, (t - GEL_B) / (PANNE - GEL_B))
	var dt := dr * _lent
	_raconter(t0)
	_piloter(dt, dr)
	_montrer(dt, dr)
	_obstacles(dt)
	_mes_tirs(dt)
	_decorer(dt)
	_ambiance(dr)
	if t > FIN:
		_partir(true)


func _raconter(t0: float) -> void:
	while _parle < REPLIQUES.size() and t > REPLIQUES[_parle][0]:
		var r: Array = REPLIQUES[_parle]
		_parle += 1
		_dialogue.dire(r[1], r[2], r[3])
	while _attaque < _attaques.size() and t > _attaques[_attaque][0]:
		_attaques[_attaque][1].call()
		_attaque += 1
	_hud.ouverture = clampf((t - depart - 1.0) / 1.1, 0.0, 1.0)
	if _passage(t0, depart + 1.0):
		Sons.jouer("scan", -8.0, 0.8)
	var tact := DisplayServer.is_touchscreen_available()
	if _passage(t0, 12.5):
		Sons.jouer("survol", 0.0, 1.5)
	if t > 13.0 and t < 14.4:
		_choc = maxf(_choc, 0.12 * (1.0 - absf(t - 13.7) / 0.7))
	if _passage(t0, PRISE_EN_MAIN):
		_hud.consigne = "Pouce gauche : esquiver.   Tonneau : esquive rapide.   Tir : détruire mines et missiles." if tact else "ZQSD ou souris : esquiver.   A : tonneau.   Clic : détruire mines et missiles."
	if _passage(t0, 30.0):
		_hud.consigne = "Reste derrière lui"
	if _passage(t0, 36.0):
		_hud.consigne = ""
	if _passage(t0, CARCASSE_A):
		Sons.jouer("passe", 2.0, 0.5)
		Sons.jouer("grince", -6.0, 0.6)
	if _passage(t0, CARCASSE_B):
		Sons.jouer("passe", 0.0, 0.6)
	if _passage(t0, ONDE):
		Sons.jouer("scan", -2.0, 0.35)
		_suspendre()
	if _passage(t0, GEL_A):
		_hud.consigne = ""
		Sons.jouer("fige", 0.0)
	if _passage(t0, PANNE):
		_choc = 1.2
		coque = minf(coque, 72.0)
		Sons.jouer("explose", 0.0, 0.8)
		Sons.jouer("choc_coque", 0.0, 0.7)
		_fendre(Vector2(0.16, 0.30), 0.30)
		for i in 3:
			Etincelles.creer(self, Vector3(_p.x - 7.0 + i * 1.5, _p.y + 1.5, -13), Color("ff9a50"), 60, 14.0, 0.09)
		var n: Node3D = load("res://modeles/d_aile.glb").instantiate()
		n.scale = Vector3.ONE * 3.4
		n.position = Vector3(_p.x - 6.0, _p.y + 1.5, -5)
		var o := _ajouter(n, Vector3(-3.0, 5.0, -24.0), 0.0, Genre.DEBRIS)
		o.passe = true
		o.vrille = Vector3(1.4, 0.8, 2.6)
	if _passage(t0, SERIES[0][0] - 1.6):
		_hud.consigne = "Esquive les débris : chaque série bien passée sauve du matériel"
		for s in SERIES:
			_hud.objets.append([s[2], 0, 0.0, s[4], s[5]])
	if _passage(t0, SERIES[0][0] + 5.0):
		_hud.consigne = ""
	for i in 3:
		var s: Array = SERIES[i]
		if _passage(t0, s[0]):
			_coups = 0
			_hud.objets[i][1] = 1
		if t > s[0] and t < s[1]:
			_hud.objets[i][2] = (t - s[0]) / (s[1] - s[0])
		if _passage(t0, s[1]):
			var ok := _coups <= 2
			_hud.objets[i][1] = 2 if ok else 3
			if ok:
				_sauves.append(s[3])
			Sons.jouer("energie" if ok else "ricoche", -5.0, 1.0 if ok else 0.6)
	if _passage(t0, FIN_COMMANDES):
		_hud.alerte = "ESQUIVE"
		_hud.objets.clear()
		Sons.jouer("alerte", -2.0, 1.4)
	if _passage(t0, CRASH):
		Sons.jouer("crash", 3.0)
		_choc = 1.6
		for i in 3:
			_fendre(Vector2(0.3 + i * 0.2, 0.4 + 0.1 * (i % 2)), 0.5)
	_blanc.color.a = clampf((t - CRASH) / 0.12, 0.0, 1.0)


## L'anneau d'Oumara, vu de près : des rochers, des épaves, et la coque d'un cargo géant que l'on traverse.
func _ceinturer() -> void:
	_ceinture = Node3D.new()
	_ceinture.visible = false
	add_child(_ceinture)
	var g := RandomNumberGenerator.new()
	g.seed = 12
	# rochers : une boule cabossée, répétée
	var st := SurfaceTool.new()
	st.create_from(_boule(1.0, 9), 0)
	var am := st.commit_to_arrays()
	var v: PackedVector3Array = am[Mesh.ARRAY_VERTEX]
	for i in v.size():
		var p := v[i].normalized()
		v[i] = p * (0.80 + 0.17 * sin(p.x * 5.1 + 1.0) * cos(p.y * 4.3) + 0.11 * sin(p.z * 7.7 + p.x * 3.0))
	am[Mesh.ARRAY_VERTEX] = v
	var ro := ArrayMesh.new()
	ro.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, am)
	st = SurfaceTool.new()
	st.create_from(ro, 0)
	st.generate_normals()
	var pierre := StandardMaterial3D.new()
	pierre.albedo_color = Color("7a6350")
	pierre.roughness = 0.95
	pierre.vertex_color_use_as_albedo = true
	var debut := -(CARCASSE_A - 40.0) * VITESSE_CEINTURE       # abscisse de la proue du cargo quand t = 40
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = st.commit()
	mm.instance_count = 190
	for i in 190:
		var a := g.randf() * TAU
		var r := 20.0 + 95.0 * pow(g.randf(), 1.4)
		var z := debut + 780.0 - g.randf() * 1560.0
		if z < debut + 30.0 and z > debut - 640.0:
			r += 34.0
		var e := g.randf_range(1.2, 4.0) if g.randf() < 0.75 else g.randf_range(5.0, 13.0)
		r = maxf(r, 17.0 + e)
		mm.set_instance_transform(i, Transform3D(Basis.from_euler(Vector3(g.randf(), g.randf(), g.randf()) * TAU).scaled(Vector3(e, e * g.randf_range(0.6, 1.0), e * g.randf_range(0.7, 1.3))), Vector3(cos(a) * r, sin(a) * r * 0.62, z)))
		mm.set_instance_color(i, Color.WHITE * g.randf_range(0.55, 1.15))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = pierre
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_ceinture.add_child(mi)
	# morceaux de vaisseaux morts
	for i in 16:
		var n: Node3D = load("res://modeles/%s.glb" % ["d_aile", "d_reacteur", "d_tole", "d_aile"][i % 4]).instantiate()
		n.scale = Vector3.ONE * g.randf_range(7.0, 15.0)
		var a := g.randf() * TAU
		n.position = Vector3(cos(a) * g.randf_range(34, 58), sin(a) * g.randf_range(20, 36), debut + 740.0 - i * 44.0)
		n.rotation = Vector3(g.randf(), g.randf(), g.randf()) * TAU
		_ceinture.add_child(n)
	# le cargo : des membrures, et ce qu'il reste de ses tôles
	var long := (CARCASSE_B - CARCASSE_A) * VITESSE_CEINTURE
	var pas := 24.0
	var nb := int(long / pas) + 1
	var os := MultiMesh.new()
	os.transform_format = MultiMesh.TRANSFORM_3D
	os.mesh = BoxMesh.new()
	var to := MultiMesh.new()
	to.transform_format = MultiMesh.TRANSFORM_3D
	to.use_colors = true
	to.mesh = BoxMesh.new()
	var lo: Array = []
	var lt: Array = []
	for k in nb:
		var z := debut - k * pas
		for c in 10:
			var a0 := TAU * c / 10.0
			var a1 := TAU * (c + 1) / 10.0
			var rx := 21.0
			var ry := 15.5
			var p0 := Vector3(cos(a0) * rx, sin(a0) * ry, z)
			var p1 := Vector3(cos(a1) * rx, sin(a1) * ry, z)
			var d := p1 - p0
			var b := Basis(d.normalized(), Vector3.BACK.cross(d.normalized()), Vector3.BACK)
			lo.append(Transform3D(b.scaled_local(Vector3(d.length() * 1.06, 1.5, 1.1)), (p0 + p1) * 0.5))
			if k % 2 == 0 and c % 2 == 0:
				lo.append(Transform3D(Basis().scaled(Vector3(0.7, 0.7, pas * 2.0)), p0 * Vector3(1.02, 1.02, 1) - Vector3(0, 0, pas)))
			if k < nb - 1 and g.randf() < (0.80 if k > 1 else 0.40):
				var b2 := Basis(d.normalized().rotated(Vector3.BACK, g.randf_range(-0.05, 0.05)), Vector3.BACK.cross(d.normalized()), Vector3.BACK)
				lt.append(Transform3D(b2.scaled_local(Vector3(d.length() * g.randf_range(0.8, 1.0), 0.35, pas * g.randf_range(0.7, 0.98))), (p0 + p1) * 0.5 * Vector3(1.05, 1.05, 1) - Vector3(0, 0, pas * 0.5)))
	# poutres tombées en travers, hors du passage
	for k in 9:
		var z := debut - 40.0 - k * 60.0
		var cote := -1.0 if k % 2 else 1.0
		lo.append(Transform3D(Basis.from_euler(Vector3(g.randf_range(-0.3, 0.3), g.randf_range(-0.5, 0.5), g.randf_range(0.9, 1.3) * cote)).scaled_local(Vector3(22, 0.9, 0.9)), Vector3(cote * 17.5, g.randf_range(-6, 6), z)))
	os.instance_count = lo.size()
	for i in lo.size():
		os.set_instance_transform(i, lo[i])
	to.instance_count = lt.size()
	for i in lt.size():
		to.set_instance_transform(i, lt[i])
		to.set_instance_color(i, [Color("b9ab90"), Color("8f8674"), Color("3f7074"), Color("8a4a26")][g.randi() % 4] * g.randf_range(0.7, 1.0))
	var mo := StandardMaterial3D.new()
	mo.albedo_color = Color("5a4638")
	mo.roughness = 0.8
	var mt := StandardMaterial3D.new()
	mt.vertex_color_use_as_albedo = true
	mt.roughness = 0.85
	for q in [[os, mo], [to, mt]]:
		var n := MultiMeshInstance3D.new()
		n.multimesh = q[0]
		n.material_override = q[1]
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_ceinture.add_child(n)
	for cote in [-1.0, 1.0]:
		var nom := Label3D.new()
		nom.text = "CONVOI 7   PÉNINSULE"
		nom.font_size = 220
		nom.pixel_size = 0.045
		nom.outline_size = 0
		nom.modulate = Color("e8dcc0")
		nom.position = Vector3(cote * 24.5, 5.0, debut - 46.0)
		nom.rotation.y = -cote * PI / 2.0 + cote * 0.02
		nom.double_sided = false
		_ceinture.add_child(nom)
	_phare = SpotLight3D.new()
	_phare.light_color = Color("e8f2ff")
	_phare.spot_range = 130.0
	_phare.spot_angle = 38.0
	_phare.spot_attenuation = 0.6
	_phare.light_energy = 0.0
	_phare.light_cull_mask = 1
	_cam.add_child(_phare)
	# l'onde qui monte de la planète, juste avant que le temps se fige
	var mo2 := ShaderMaterial.new()
	mo2.shader = load("res://shaders/onde.gdshader")
	_onde = _maille(_boule(1.0, 48), mo2, self)
	_onde.visible = false


## Ce que l'on survole : des nuages, un temple, les lumières d'un camp.
func _paysage() -> void:
	_nuages = Node3D.new()
	_nuages.visible = false
	add_child(_nuages)
	var tache := GradientTexture2D.new()
	tache.width = 96
	tache.height = 96
	tache.fill = GradientTexture2D.FILL_RADIAL
	tache.fill_from = Vector2(0.5, 0.5)
	tache.fill_to = Vector2(1.0, 0.5)
	tache.gradient = Gradient.new()
	tache.gradient.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
	tache.gradient.colors = PackedColorArray([Color(1, 1, 1, 0.55), Color(1, 1, 1, 0.26), Color(1, 1, 1, 0)])
	var mn := _lumineux(Color("f6cdb0"), 0.8).duplicate() as StandardMaterial3D
	mn.albedo_texture = tache
	mn.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	mn.billboard_keep_scale = true
	var q := QuadMesh.new()
	for i in 26:
		var n := _maille(q, mn, _nuages, Vector3(randf_range(-60, 60), randf_range(-26, 26), -i * 30.0))
		n.scale = Vector3(randf_range(60, 120), randf_range(26, 46), 1)
	_reliefs = Node3D.new()
	_reliefs.visible = false
	add_child(_reliefs)
	var pierre := StandardMaterial3D.new()
	pierre.albedo_color = Color("d8b884")
	pierre.roughness = 0.9
	pierre.emission_enabled = true
	pierre.emission = Color("6a4a38")
	pierre.emission_energy_multiplier = 0.5
	for k in 7:
		var b := BoxMesh.new()
		b.size = Vector3(70 - k * 9.0, 17, 70 - k * 9.0)
		_maille(b, pierre, _reliefs, Vector3(-125, 6 + k * 16.5, -(116.4 - 100.0) * VITESSE_SOL))
	var tole := StandardMaterial3D.new()
	tole.albedo_color = Color("6e3a24")
	tole.roughness = 0.8
	for k in 11:
		var b := BoxMesh.new()
		b.size = Vector3(randf_range(9, 16), randf_range(5, 9), randf_range(18, 30))
		var x := 58.0 + (k % 4) * 22.0
		var z := -(115.0 - 100.0) * VITESSE_SOL - (k / 4) * 40.0
		_maille(b, tole, _reliefs, Vector3(x, 12, z), Vector3(0, randf(), 0))
		if k % 2 == 0:
			_maille(_cylindre(4.5, 0.5, 90, 14), _lumineux(Color("ffe2b0"), 0.20, true), _reliefs, Vector3(x, 58, z), Vector3(randf_range(-0.4, 0.4), 0, randf_range(-0.4, 0.4)))
			_maille(_boule(1.6), _lumineux(Color("fff0c8")), _reliefs, Vector3(x, 17, z))
	for k in 6:
		var n := _maille(q, mn, _reliefs, Vector3(100 + k * 7, 34 + k * 24, -(115.4 - 100.0) * VITESSE_SOL - k * 5))
		n.material_override = mn.duplicate()
		n.material_override.albedo_color = Color(0.30, 0.20, 0.17, 0.75)
		n.scale = Vector3.ONE * (24 + k * 9)


## Une mine éclate au moment où l'onde arrive : ses éclats restent pendus en l'air.
func _suspendre() -> void:
	Sons.jouer("explose", -8.0, 1.2)
	for i in 34:
		var b := BoxMesh.new()
		b.size = Vector3(randf_range(0.05, 0.34), randf_range(0.03, 0.2), randf_range(0.05, 0.4))
		var a := randf() * TAU
		var r := randf_range(1.0, 7.0)
		var n := _maille(b, _lumineux(Color("ff9a50")) if i % 3 else Bloc.materiau(Bloc.Matiere.SOMBRE), self, Vector3(_p.x + cos(a) * r, _p.y + sin(a) * r * 0.7, -44.0 - randf() * 12.0), Vector3(randf(), randf(), randf()) * 6.0)
		_suspendus.append([n, Vector3(cos(a) * r * 0.5, sin(a) * r * 0.4, randf_range(38, 56)), Vector3(randf(), randf(), randf()) * 5.0])


func _decorer(dt: float) -> void:
	_ceinture.visible = t > 41.0 and t < 60.8 or t < depart + CHAUFFE
	_ceinture.position.z = (t - 40.0) * VITESSE_CEINTURE if t > depart + CHAUFFE else 1300.0
	var dans := smoothstep(CARCASSE_A - 0.4, CARCASSE_A + 0.3, t) * (1.0 - smoothstep(CARCASSE_B - 0.4, CARCASSE_B + 0.1, t))
	_phare.light_energy = 5.0 * dans
	_soleil.light_energy = 1.5 - 0.95 * dans
	if t > ONDE and t < GEL_A + 0.3:
		_onde.visible = true
		var k := clampf((t - ONDE) / (GEL_A - ONDE), 0.0, 1.0)
		_onde.position = _planete.position
		_onde.scale = Vector3.ONE * lerpf(101.0, _planete.position.length() * 1.08, k * k)
	else:
		_onde.visible = false
	for e in _suspendus:
		e[0].position += e[1] * dt
		e[0].rotation += e[2] * dt
		if e[0].position.z > 6.0:
			e[0].visible = false
	_nuages.visible = t > 88.0 and t < 98.5 or t < depart + CHAUFFE
	_nuages.position = Vector3(_p.x * 0.3, lerpf(-14.0, 10.0, (t - 88.0) / 10.0), (t - 90.6) * VITESSE_SOL)
	_reliefs.visible = t > 104.0 or t < depart + CHAUFFE
	_reliefs.position = Vector3(0, _sol.position.y + 6.0, (t - 100.0) * VITESSE_SOL)


func _piloter(dt: float, dr: float) -> void:
	_inv -= dt
	_dash -= dt
	_cadence -= dt
	if Input.is_action_just_pressed("dash") or Input.is_action_just_pressed("sauter") or Input.is_action_just_pressed("glisser"):
		tonneau()
	var c := 1.0 if libre() or t > GEL_A and t < PANNE else 0.0
	var m := manche + Input.get_vector("gauche", "droite", "avancer", "reculer")
	m = m.limit_length(1.0)
	_souris = _souris.limit_length(14.0)
	var veut := Vector2(m.x * 13.5 + _souris.x, -m.y * 11.0 - _souris.y) * c
	_souris *= exp(-7.0 * dr)
	_v = _v.lerp(veut, 1.0 - exp(-(1.5 if _dash > 0.7 else 7.0) * dt))
	_p += _v * dt
	if absf(_p.x) > 12.0:
		_p.x = clampf(_p.x, -12.0, 12.0)
		_v.x *= -0.2
	if absf(_p.y) > 7.0:
		_p.y = clampf(_p.y, -7.0, 7.0)
		_v.y *= -0.2
	_tour = lerpf(_tour, 0.0, 1.0 - exp(-6.5 * dt))
	_roulis = lerpf(_roulis, -_v.x * 0.024, 1.0 - exp(-6.0 * dt))
	_choc = maxf(0.0, _choc - dr * 1.2)
	if t < GEL_A:
		allure = 2140 + int(_v.length() * 9.0)
	elif t < PANNE:
		allure = 3
	else:
		allure = int(lerpf(1900.0, 860.0, clampf((t - PANNE) / 54.0, 0.0, 1.0)))


func _montrer(dt: float, dr: float) -> void:
	var tombe := t > PANNE
	var ch := clampf((t - PANNE - 3.0) / 16.0, 0.0, 1.0)
	_plonge = smoothstep(FIN_COMMANDES - 1.5, CRASH, t)
	var q := _choc + ((0.07 + 0.15 * ch) if tombe else 0.012) * _lent
	if t > CRASH - 1.2:
		q += 0.5
	var r := func(k: float) -> float: return randf_range(-k, k)
	_cam.position = Vector3(_p.x + r.call(q) * 0.5, _p.y + r.call(q) * 0.5, 0)
	_cam.rotation = Vector3(_v.y * 0.006 - (0.10 * ch if tombe else 0.0) - 0.13 * _plonge + r.call(q) * 0.02, -_v.x * 0.006, _roulis + _tour + r.call(q) * 0.03 + (sin(t * 1.3) * 0.10 * ch if tombe else 0.0))
	_poste.position = Vector3(-_v.x * 0.0016 + r.call(q) * 0.012, 0.045 - _v.y * 0.0016 + r.call(q) * 0.012 + sin(t * 2.0) * 0.002, 0)
	_poste.rotation = Vector3(0, _v.x * 0.0012, -_roulis * 0.25)
	# la planète grossit, puis avale l'horizon
	var ap := clampf(t / PANNE, 0.0, 1.35)
	_planete.position = Vector3(44.0 - ap * 34.0, -78.0 - ap * 50.0, -560.0 + ap * 330.0)
	_planete.rotation.y = t * 0.012
	_air = clampf((t - PANNE - 5.0) / 15.0, 0.0, 1.0)
	_planete.visible = _air < 1.0
	_ciel.set_shader_parameter("air", smoothstep(0.0, 1.0, _air))
	_env.fog_light_color = Color("0b2b38").lerp(Color("e8a184"), _air)
	_env.fog_density = lerpf(0.0016, 0.0030, _air)
	_env.ambient_light_color = Color("5d8f96").lerp(Color("d9a58c"), _air)
	# les dunes montent
	var a_sol := 88.0
	_sol.visible = t > a_sol or t < depart + CHAUFFE
	if _sol.visible:
		var u := clampf((t - a_sol) / (CRASH - a_sol), 0.0, 1.0)
		_sol.position.y = lerpf(lerpf(-330.0, -34.0, 1.0 - pow(1.0 - u, 1.7)), -20.0, _plonge)
		_chute.set_shader_parameter("avance", (t - a_sol) * VITESSE_SOL)
		_defiler_aiguilles(u)
		_chute.set_shader_parameter("brume", Color("e8a184"))
	# le vaisseau pirate
	if t < PANNE + 4.0:
		_pirate.visible = true
		var loin := 54.0
		var haut := 0.0
		if t < 15.6:
			# il passe juste au-dessus de la verrière, venu de derrière
			var k := clampf((t - 12.6) / 3.0, 0.0, 1.0)
			loin = lerpf(-46.0, 54.0, 1.0 - pow(1.0 - k, 1.6))
			haut = 6.5 * (1.0 - k)
		elif t > PANNE:
			loin = 54.0 + pow(t - PANNE, 2.0) * 44.0
		_hz += dt
		_pirate.position = Vector3(sin(_hz * 0.55) * 9.0 + sin(_hz * 1.3) * 2.0, sin(_hz * 0.8) * 4.0 + 0.5 + haut, -loin)
		_pirate.rotation = Vector3(0, PI, cos(_hz * 0.55) * 0.35)
		for f in _flammes:
			f.scale.y = 0.8 + randf() * 0.5 * _lent + 0.2
	else:
		_pirate.visible = false
	# défilement
	_avance += (78.0 if not tombe else 60.0) * dt * 1.3
	_traits.set_shader_parameter("avance", _avance)
	_traits.set_shader_parameter("centre", Vector2(_p.x, _p.y))
	_traits.set_shader_parameter("longueur", lerpf(1.1 + 2.0 * _lent, 5.0, ch))
	_traits.set_shader_parameter("teinte", Color("fff3d2").lerp(Color("ff9a5a"), ch))
	# feu, givre du temps, alarme
	var feu := smoothstep(PANNE + 4.0, PANNE + 12.0, t) * (1.0 - 0.86 * smoothstep(93.0, 104.0, t))
	# plein écran : on ne le dessine que s'il y a quelque chose à voir
	_voile.visible = feu > 0.0 or t > GEL_A and t < PANNE or not _fissures.is_empty() or t < depart + CHAUFFE
	_feu.set_shader_parameter("force", feu * randf_range(0.85, 1.0))
	_feu.set_shader_parameter("t", t)
	_feu.set_shader_parameter("gel", smoothstep(GEL_A, GEL_A + 0.12, t) * (1.0 - smoothstep(GEL_B, PANNE, t)))
	_rouge.light_energy = (1.5 + 1.5 * sin(t * 9.0)) if tombe else 0.0
	_bord.light_energy = (0.12 + 0.25 * float(randf() < 0.3)) if tombe else 0.7
	_ecran_t -= dr
	if _ecran_t <= 0.0:
		_ecran_t = 0.2
		for e in _ecrans:
			e[1].queue_redraw()
			e[0].render_target_update_mode = SubViewport.UPDATE_ONCE


func _defiler_aiguilles(u: float) -> void:
	for a in _aiguilles:
		a[0].visible = u > 0.45 or t < depart + CHAUFFE
		a[0].position.z = fposmod(a[1] + (t - 88.0) * VITESSE_SOL, 700.0) - 660.0
	_mur.visible = t > CRASH - 5.6 or t < depart + CHAUFFE
	_mur.position = Vector3(_p.x * 0.6, 4.0, -(CRASH - t) * VITESSE_SOL - 62.0)


func _obstacles(dt: float) -> void:
	accroche = false
	for i in range(_obst.size() - 1, -1, -1):
		var o := _obst[i]
		var p := o.n.position
		if o.genre == Genre.MISSILE and p.z < -9.0:
			var k := 1.0 - exp(-4.0 * dt)
			o.v.x = lerpf(o.v.x, (_p.x - p.x) * 2.2, k)
			o.v.y = lerpf(o.v.y, (_p.y - p.y) * 2.2, k)
			o.n.look_at(p - o.v, Vector3.UP)
		if o.vrille != Vector3.ZERO:
			o.n.rotation += o.vrille * dt
		if o.tourne != 0.0:
			o.angle += o.tourne * dt
			o.n.rotation.z = o.angle
		var z0 := p.z
		p += o.v * dt
		o.n.position = p
		if o.alerte:
			o.alerte.scale = Vector3.ONE * clampf(-p.z / 40.0, 0.35, 1.6)
			o.alerte.visible = p.z < -6.0
		if o.vie > 0 and p.z < -6.0 and Vector2(p.x - _p.x, p.y - _p.y).length() < 5.5:
			accroche = true
		if z0 <= 1.0 and p.z > -1.6 and not o.passe:
			var d := 0.0
			var e := Vector2(_p.x - p.x, _p.y - p.y)
			if o.genre == Genre.BARRE:
				var u := Vector2.from_angle(o.angle)
				d = 99.0 if o.long > 0.0 and absf(e.dot(u)) > o.long else absf(e.cross(u))
			else:
				d = e.length()
			if d < o.r + 0.85:
				o.passe = true
				if _inv <= 0.0:
					_touche(o.genre)
					Etincelles.creer(self, Vector3(p.x, p.y, -3), Color("ffb070"), 24, 10.0, 0.14)
					o.mort = o.genre != Genre.BARRE
			elif p.z > 0.0:
				o.passe = true
				if d < o.r + 3.4:
					Sons.jouer("passe", -7.0, randf_range(0.8, 1.2))
		if p.z > 14.0 or p.z < -420.0 or o.mort:
			o.n.queue_free()
			if o.alerte:
				o.alerte.queue_free()
			_obst.remove_at(i)


func _mes_tirs(dt: float) -> void:
	if (tire or Input.is_action_pressed("tirer")) and _cadence <= 0.0 and libre() and t < GEL_A:
		_cadence = 0.15
		_cote = -_cote
		var o := Vector3(_p.x + _cote * 1.5, _p.y - 1.2, -3)
		var but := Vector3(_p.x, _p.y, -120)
		var pres := 5.5
		for x in _obst:
			if x.vie > 0 and x.n.position.z < -6.0:
				var e := Vector2(x.n.position.x - _p.x, x.n.position.y - _p.y).length()
				if e < pres:
					pres = e
					but = x.n.position + x.v * 0.25
		if pres == 5.5 and Vector2(_pirate.position.x - _p.x, _pirate.position.y - _p.y).length() < 6.0:
			but = _pirate.position
		var n := Node3D.new()
		var m := CapsuleMesh.new()
		m.radius = 0.13
		m.height = 2.6
		_maille(m, _lumineux(Color("f4e26a")), n, Vector3.ZERO, Vector3(PI / 2.0, 0, 0))
		add_child(n)
		n.look_at_from_position(o, but, Vector3.UP)
		_tirs.append([n, (but - o).normalized() * 175.0, 0.9])
		Sons.jouer("tir", -10.0, 0.85)
	for i in range(_tirs.size() - 1, -1, -1):
		var q: Array = _tirs[i]
		q[0].position += q[1] * dt
		q[2] -= dt
		var fin: bool = q[2] < 0.0
		for x in _obst:
			if x.vie > 0 and x.n.position.distance_to(q[0].position) < x.r + 1.6:
				x.vie -= 1
				fin = true
				Etincelles.creer(self, q[0].position, Color("f4e26a"), 8, 8.0, 0.12)
				if x.vie <= 0:
					x.mort = true
					Etincelles.creer(self, x.n.position, Color("ff8a4a"), 40, 18.0, 0.3)
					Sons.jouer("explose", -7.0, 1.3)
				break
		if _pirate.visible and not fin and q[0].position.distance_to(_pirate.position) < 5.5:
			fin = true
			Etincelles.creer(self, q[0].position, Color("ffd0a0"), 10, 10.0, 0.16)
			Sons.jouer("impact", -16.0)
		if fin:
			q[0].queue_free()
			_tirs.remove_at(i)


func _ambiance(dr: float) -> void:
	var tombe := t > PANNE
	var ch := clampf((t - PANNE - 3.0) / 16.0, 0.0, 1.0)
	_boucles["reacteur"].volume_db = lerpf(-60.0, -15.0, smoothstep(depart, depart + 1.5, t)) if t < GEL_A else -80.0
	_boucles["reacteur"].pitch_scale = 1.0 + _v.length() * 0.006
	_boucles["rentree"].volume_db = lerpf(-50.0, -7.0, ch) if tombe and t < CRASH else -80.0
	# sa respiration : courte en sortant du couloir, elle se calme, revient quand tout se tait, s'affole dans la chute
	var calme := smoothstep(depart + 4.0, depart + 14.0, t)
	var peur := smoothstep(84.0, 100.0, t)
	_boucles["respire"].volume_db = lerpf(-60.0, -25.0, calme) if t < GEL_A else -10.0 if t < PANNE else lerpf(-20.0, -60.0, peur) if t < CRASH else -80.0
	_boucles["halete"].volume_db = lerpf(-11.0, -60.0, calme) if t < GEL_A else lerpf(-60.0, -13.0, peur) if t > PANNE and t < CRASH else -80.0
	_boucles["halete"].pitch_scale = lerpf(0.98, 0.78, calme) if t < GEL_A else lerpf(0.9, 1.15, peur)
	if tombe and t < CRASH:
		_alarme -= dr
		if _alarme < 0.0:
			_alarme = 1.15
			Sons.jouer("bip", -19.0)


# --- écrans du tableau de bord --------------------------------------------------------------
func _dessiner_ecran(o: Control, k: int) -> void:
	var s := o.size
	var f := o.get_theme_default_font()
	o.draw_rect(Rect2(Vector2.ZERO, s), Color("06181d"))
	if t < depart + 1.2 or t > PANNE + 1.0 and fmod(t * 1.7 + k, 3.1) < 0.35:
		return
	var or_ := Color("f4e26a")
	var rouge := Color("ff7a59")
	var lignes: Array = []
	if k == 0:
		var m := Vector2(s.x / 2.0, s.y * 0.62)
		for r in [24, 48, 72]:
			o.draw_arc(m, r, 0, TAU, 32, Color("2c7480"), 2.0)
		o.draw_circle(m + Vector2(_p.x * 1.5, 26.0 - _p.y * 1.5), 5, Color("8fe9ff"))
		for x in _obst:
			var d := -x.n.position.z
			if d > 0.0 and d < 180.0:
				o.draw_circle(m + Vector2(x.n.position.x * 1.5, 26.0 - d * 0.55), 3.5, Color("ff4a2b"))
		if _pirate.visible:
			o.draw_rect(Rect2(m.x - 7 + _pirate.position.x * 1.5, 12, 14, 14), Color("ff4a2b"))
		return
	if k == 1:
		if t < GEL_A:
			# les factures défilent
			var n := 3 + int(t / 9.0)
			var fact := ["Port de la Péninsule", "Amarrage : 8 200", "Carburant : 19 400", "Pénalités : 11 750", "Assurance : résiliée", "DERNIER AVIS", "Dernier avis (bis)", "Ultime dernier avis", "Total : 41 200"]
			var y0 := -fmod(t * 15.0, 27.0)
			o.draw_rect(Rect2(0, 0, s.x, 30), Color("0d3038"))
			for i in 7:
				var j := int(t * 15.0 / 27.0) + i
				var l: String = fact[j % fact.size()]
				o.draw_string(f, Vector2(12, 58 + y0 + i * 27), l, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, rouge if "avis" in l.to_lower() or "Total" in l else or_)
			o.draw_rect(Rect2(0, 0, s.x, 30), Color("0d3038"))
			o.draw_string(f, Vector2(12, 22), "RELANCE N° %d" % n, HORIZONTAL_ALIGNMENT_LEFT, -1, 20, rouge)
			return
		lignes = [["HORLOGE", or_], ["-- : -- : --", rouge], ["Écart : 11 min", rouge], ["Cause : inconnue", or_]]
	elif t < PANNE:
		lignes = [["RÉACTEUR 94 %", Color("8fe9ff")], ["POUSSÉE 100 %", Color("8fe9ff")], ["COQUE %d %%" % ceili(coque), rouge if coque < 50.0 else Color("8fe9ff")], ["CARTE : AUCUNE", or_]]
	else:
		lignes = [["RÉACTEUR 0 %", rouge], ["AILE G. ABSENTE", rouge], ["SOUTE OUVERTE", rouge], ["COQUE %d %%" % ceili(coque), rouge]]
	for i in lignes.size():
		o.draw_string(f, Vector2(12, 34 + i * 34), lignes[i][0], HORIZONTAL_ALIGNMENT_LEFT, -1, 25, lignes[i][1])
