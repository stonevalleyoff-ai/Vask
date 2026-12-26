class_name Bord
extends Node3D
## Première partie de l'introduction, à bord du Créancier : le réveil, la routine, l'attaque, la course jusqu'au cockpit.
## Le film est écrit dans l'ordre, scène par scène, dans _film(). Ensuite vient scenes/intro.tscn.
## Repère : l'avant du vaisseau est vers -z. La cabine va de z = 3.2 à -3.2, le couloir de -3.5 à -46.5.

const VOIX := {
	"bo_six": ["creancier", "Il est six heures... quelque part."],
	"bo_minutes": ["soren", "Mmh... Cinq minutes."],
	"bo_hier": ["creancier", "Vous me les devez depuis hier !"],
	"bo_cafe": ["creancier", "Le café est prêt ! Enfin... c'est un grand mot."],
	"bo_buvez": ["creancier", "Un jour, vous me direz comment vous buvez, avec ce casque ?"],
	"bo_lentement": ["soren", "Très... lentement."],
	"in_relances": ["creancier", "Trois relances de paiement ! Dois-je... les lire ?"],
	"in_non": ["soren", "Non !"],
	"in_creatives": ["creancier", "Dommage. Elles sont de plus en plus créatives !"],
	"bo_matins": ["creancier", "Vous la regardez... tous les matins."],
	"bo_clou": ["soren", "Je... Je vérifie le clou."],
	"bo_jamais": ["creancier", "Vous ne m'avez jamais dit... ce qu'il y avait, ici ?"],
	"bo_carte": ["soren", "Une carte. Vendue."],
	"bo_bras": ["creancier", "Canon-bras, connecté ! Moral... introuvable."],
	"bo_conserves": ["creancier", "Hé ! Pas sur les conserves ! C'est le dîner !"],
	"bo_etait": ["creancier", "C'était... le dîner."],
	"bo_monsieur": ["creancier", "Monsieur ? On vient... de frapper."],
	"bo_porte": ["soren", "À la porte ?"],
	"bo_coque": ["creancier", "Non... À la coque."],
	"bo_gravite": ["creancier", "Gravité perdue ! Éclairage perdu ! Oh non... Café perdu."],
	"bo_qui": ["soren", "Qui c'est, ça ?"],
	"bo_sonner": ["creancier", "La Main Noire ! Ils n'ont même pas sonné !"],
	"bo_arrive": ["soren", "J'arrive... J'arrive !"],
	"bo_couloir": ["creancier", "Le cockpit est au bout du couloir ! Le couloir est encore là ! Dépêchez-vous !"],
	"bo_pont": ["creancier", "Décompression au pont deux ! Évitez le pont deux !"],
	"bo_ysuis": ["soren", "J'y suis ! J'y suis !"],
	"bo_remarque": ["creancier", "J'avais remarqué !"],
	"bo_allez": ["soren", "Allez... Allez !"],
	"bo_assis": ["soren", "C'est bon... Je suis là."],
}
const DEHORS := Vector3(0, 900, 0)          # le plateau des plans extérieurs
const ETOILE := Vector3(-0.80, 0.42, -0.36)
const OEIL := Vector3(0, 1.28, -47.7)        # l'œil du pilote, une fois assis
const DEBOUT := Vector3(-1.15, 0.02, 1.35)
const LIT := Vector3(-2.02, 1.02, 2.50)

var joueur: Joueur
var hud: CanvasLayer
var _ecran: BordHud
var _dialogue: Dialogue
var _cine: Camera3D
var _poing: Node3D
var _tasse: Node3D
var _lum_bras: DirectionalLight3D
var _mats := {}                             # nom -> [matériaux]
var _modules: Array = []
var _tex := {}
var _planete: Node3D
var _exterieur: Node3D
var _creancier: Node3D
var _raider: Node3D
var _flammes: Array = []
var _porte: Node3D
var _coupe_feu: Node3D
var _coupe_feu_corps: StaticBody3D
var _porte_corps: StaticBody3D
var _panneau: Node3D
var _volet: Node3D
var _photo: Node3D
var _ecrou: Node3D
var _canon_pose: Node3D
var _ecran_courrier: Control
var _vue_courrier: SubViewport
var _musique: AudioStreamPlayer
var _radio: AudioStreamPlayer3D
var _boucles := {}
var _choses := {}                           # nom -> {p, texte, faire, main}
var _faits := {}
var _flottants: Array = []                  # [nœud, vitesse, rotation, rayon]
var _boites: Array = []
var _t := 0.0
var _phase := "noir"
var _gyro: SpotLight3D
var _k_jour := 1.0
var _k_secours := 0.0
var _vacille := 0.0
var _fixe := 0.0
var _vise := ""
var _apesanteur := false
var _derive := Vector3.ZERO
var _penche := 0.0
var _aspire := 0.0
var _pas := 0
var _passe := {}
var _reprise := Vector3.ZERO
var _fini := false
var _bras_y := -0.6
var _boit := 0.0
var _courrier := 0
var _suites := 0
var _effort := 0.0
var _etait_bas := false


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	Sons.ambiance.volume_db = -80.0
	_monde()
	_cabine()
	_couloir()
	_dehors()
	_soren()
	_interface()
	_sonoriser()
	ResourceLoader.load_threaded_request("res://scenes/intro.tscn")
	_film()


func _exit_tree() -> void:
	Sons.ambiance.volume_db = -19.0


func _notification(quoi: int) -> void:
	if quoi == NOTIFICATION_WM_GO_BACK_REQUEST:
		passer()


# ================================================================ décor
func _monde() -> void:
	var w := WorldEnvironment.new()
	var e := Environment.new()
	var ciel := Sky.new()
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/espace.gdshader")
	m.set_shader_parameter("direction_etoile", ETOILE)
	ciel.sky_material = m
	ciel.radiance_size = Sky.RADIANCE_SIZE_32
	e.sky = ciel
	e.background_mode = Environment.BG_SKY
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("5d8f96")
	e.ambient_light_energy = 0.35
	e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	e.tonemap_white = 6.0
	w.environment = e
	add_child(w)


func _texture(n: String) -> Texture2D:
	if not _tex.has(n):
		_tex[n] = load("res://modeles/bord/%s.jpg" % n)
	return _tex[n]


## Donne à un modèle importé la matière « éclairage calculé » de sa planche.
func _habiller(racine: Node, planche: String) -> Array:
	var l: Array = []
	var deux := []
	for k in 2:
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/bord.gdshader")
		m.set_shader_parameter("couleur", _texture(planche + "_c"))
		if k == 0:
			for t in ["orm", "jour", "secours"]:
				m.set_shader_parameter(t, _texture(planche + "_" + t))
		m.set_shader_parameter("lampes", k == 1)
		deux.append(m)
	for i in [racine] + racine.find_children("*", "MeshInstance3D", true, false):
		if i is MeshInstance3D:
			i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			for s in i.mesh.get_surface_count():
				i.set_surface_override_material(s, deux[1 if i.mesh.surface_get_material(s).resource_name.ends_with("_lum") else 0])
	l.append_array(deux)
	return l


func _bloc(p: Vector3, t: Vector3, rot := 0.0) -> StaticBody3D:
	var b := StaticBody3D.new()
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = t
	b.add_child(f)
	b.position = p
	b.rotation.y = rot
	add_child(b)
	return b


func _maille(m: Mesh, mat: Material, parent: Node3D, p := Vector3.ZERO, rot := Vector3.ZERO) -> MeshInstance3D:
	var i := MeshInstance3D.new()
	i.mesh = m
	i.material_override = mat
	i.position = p
	i.rotation = rot
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(i)
	return i


func _lumineux(c: Color, a := 1.0, add := false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(c, a)
	if a < 1.0 or add:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	if add:
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	return m


func _image(n: String, p: Vector3, t: Vector2, rot: Vector3) -> MeshInstance3D:
	var q := QuadMesh.new()
	q.size = t
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/bord.gdshader")
	m.set_shader_parameter("couleur", _texture(n))
	var gris := GradientTexture2D.new()
	gris.width = 4
	gris.height = 4
	gris.gradient = Gradient.new()
	gris.gradient.colors = PackedColorArray([Color(0.42, 0.40, 0.37), Color(0.42, 0.40, 0.37)])
	m.set_shader_parameter("jour", gris)
	var r := GradientTexture2D.new()
	r.width = 4
	r.height = 4
	r.gradient = Gradient.new()
	r.gradient.colors = PackedColorArray([Color(0.30, 0.09, 0.07), Color(0.30, 0.09, 0.07)])
	m.set_shader_parameter("secours", r)
	m.set_shader_parameter("orm", _texture("cabine_orm"))
	_mats["cabine"].append(m)
	return _maille(q, m, self, p, rot)


func _cabine() -> void:
	var c: Node3D = load("res://modeles/bord/cabine.glb").instantiate()
	add_child(c)
	_mats["cabine"] = _habiller(c, "cabine")
	# sol, plafond, murs, meubles
	for b in [[Vector3(0, -0.25, 0), Vector3(6, 0.5, 7.4)], [Vector3(0, 2.75, 0), Vector3(6, 0.5, 7.4)], [Vector3(2.85, 1.2, 0), Vector3(0.5, 3, 7)], [Vector3(-2.85, 1.2, 0), Vector3(0.5, 3, 7)], [Vector3(0, 1.2, 3.45), Vector3(6, 3, 0.5)], [Vector3(-1.68, 1.2, -3.4), Vector3(2.0, 3, 0.45)], [Vector3(1.68, 1.2, -3.4), Vector3(2.0, 3, 0.45)], [Vector3(0, 2.6, -3.4), Vector3(1.6, 0.9, 0.45)], [Vector3(-2.05, 0.4, 1.95), Vector3(1.1, 0.8, 2.4)], [Vector3(2.22, 0.5, 2.28), Vector3(0.84, 1.0, 1.9)], [Vector3(2.3, 0.7, 0), Vector3(0.6, 1.4, 1.2)], [Vector3(2.16, 0.45, -1.95), Vector3(0.9, 0.9, 1.75)], [Vector3(-2.2, 0.35, -0.35), Vector3(0.7, 0.7, 0.75)], [Vector3(-1.75, 1.0, -3.0), Vector3(0.95, 2, 0.4)], [Vector3(-1.95, 0.26, 0.52), Vector3(0.65, 0.52, 0.5)]]:
		_bloc(b[0], b[1])
	# images accrochées : la photo pliée, les avis de recherche, l'emplacement vide de la carte
	_photo = Node3D.new()
	_photo.position = Vector3(-2.545, 1.62, 0.18)
	_photo.rotation = Vector3(0, PI / 2.0, 0)
	add_child(_photo)
	var ph := _image("photo", Vector3.ZERO, Vector2(0.26, 0.34), Vector3.ZERO)
	ph.reparent(_photo, false)
	ph.position = Vector3(0, -0.17, 0)
	_photo.rotation.z = 0.13
	_image("avis1", Vector3(-0.72, 1.62, 3.138), Vector2(0.34, 0.46), Vector3(0, PI, 0.05))
	_image("avis2", Vector3(-0.30, 1.52, 3.136), Vector2(0.30, 0.42), Vector3(0, PI, -0.07))
	_image("avis3", Vector3(-1.13, 1.50, 3.134), Vector2(0.32, 0.44), Vector3(0, PI, -0.02))
	_image("carte", Vector3(1.62, 1.46, -3.135), Vector2(0.86, 0.60), Vector3.ZERO)
	# le courrier
	_vue_courrier = SubViewport.new()
	_vue_courrier.size = Vector2i(512, 330)
	_vue_courrier.disable_3d = true
	_vue_courrier.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(_vue_courrier)
	_ecran_courrier = Control.new()
	_ecran_courrier.size = _vue_courrier.size
	_ecran_courrier.draw.connect(_dessiner_courrier)
	_vue_courrier.add_child(_ecran_courrier)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_texture = _vue_courrier.get_texture()
	var q := QuadMesh.new()
	q.size = Vector2(0.76, 0.49)
	_mats["courrier"] = [m]
	_maille(q, m, self, Vector3(2.326, 1.43, 0), Vector3(0, -PI / 2.0, 0)).rotation.x = 0.0
	get_child(-1).rotate_object_local(Vector3.RIGHT, -0.175)
	# rayon de l'étoile par le hublot, et la poussière dedans
	var dir := -ETOILE.normalized()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 33:
		var a := TAU * i / 32.0
		var p := Vector3(-2.75, 1.38 + sin(a) * 0.62, -1.80 + cos(a) * 0.62)
		for k in 2:
			st.set_uv(Vector2(i / 32.0, k))
			st.add_vertex(p + dir * 4.2 * k)
	for i in 32:
		for j in [0, 1, 2, 2, 1, 3]:
			st.add_index(i * 2 + j)
	st.generate_normals()
	var r := ShaderMaterial.new()
	r.shader = load("res://shaders/rayon.gdshader")
	_mats["rayon"] = [r]
	_maille(st.commit(), r, self)
	var po := CPUParticles3D.new()
	po.mesh = SphereMesh.new()
	po.mesh.radius = 0.0045
	po.mesh.height = 0.009
	po.mesh.radial_segments = 5
	po.mesh.rings = 3
	po.material_override = _lumineux(Color("ffe8c0"), 0.55, true)
	po.amount = 70
	po.lifetime = 9.0
	po.preprocess = 9.0
	po.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	po.emission_box_extents = Vector3(1.3, 0.8, 0.8)
	po.gravity = Vector3.ZERO
	po.direction = Vector3(0.3, 0.2, 1)
	po.spread = 180.0
	po.initial_velocity_min = 0.01
	po.initial_velocity_max = 0.05
	po.position = Vector3(-1.1, 0.9, -1.2)
	add_child(po)
	# vapeur du café
	var va := CPUParticles3D.new()
	va.mesh = QuadMesh.new()
	va.mesh.size = Vector2(0.09, 0.09)
	var vm := _lumineux(Color(1, 0.96, 0.9), 0.05, true)
	vm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	va.material_override = vm
	va.amount = 14
	va.lifetime = 1.8
	va.gravity = Vector3(0, 0.12, 0)
	va.direction = Vector3.UP
	va.spread = 14.0
	va.initial_velocity_min = 0.06
	va.initial_velocity_max = 0.14
	va.scale_amount_min = 0.6
	va.scale_amount_max = 1.7
	va.position = Vector3(2.34, 1.57, 2.46)
	add_child(va)
	_choses["_vapeur"] = {"n": va}
	# l'écrou pendu au-dessus de la couchette
	var pm: Node3D = load("res://modeles/bord/main.glb").instantiate()
	_ecrou = Node3D.new()
	_ecrou.position = Vector3(-2.02, 1.74, 2.02)
	add_child(_ecrou)
	_maille(_cyl(0.0025, 0.26), _lumineux(Color("2a2622")), _ecrou, Vector3(0, -0.13, 0))
	var ec := pm.find_child("ecrou", true, false) as MeshInstance3D
	pm.remove_child(ec) if ec.get_parent() == pm else ec.get_parent().remove_child(ec)
	ec.owner = null
	ec.position = Vector3(0, -0.288, 0)
	_ecrou.add_child(ec)
	# les conserves
	var bo := pm.find_child("boite", true, false) as MeshInstance3D
	for i in 3:
		var b := BoiteTir.new()
		var d := MeshInstance3D.new()
		d.mesh = bo.mesh
		b.add_child(d)
		b.position = Vector3(0.24 + i * 0.38, 1.305, 3.06)
		add_child(b)
		b.tombee.connect(_boite_tombee)
		_boites.append(b)
	pm.queue_free()
	_mats["objets"] = _habiller_objets([ec] + _boites)
	# le canon-bras sur son berceau
	_canon_pose = load("res://modeles/canon.glb").instantiate()
	_canon_pose.scale = Vector3.ONE * 0.62
	_canon_pose.position = Vector3(2.0, 1.17, -1.98)
	add_child(_canon_pose)
	for i in _canon_pose.find_children("*", "VisualInstance3D", true, false):
		i.layers = 2
	# gyrophare de secours, au plafond
	_gyro = SpotLight3D.new()
	_gyro.light_color = Color("ff3a1c")
	_gyro.light_energy = 7.0
	_gyro.spot_range = 7.5
	_gyro.spot_angle = 42.0
	_gyro.spot_attenuation = 0.7
	_gyro.position = Vector3(0, 2.25, 0.2)
	_gyro.visible = false
	add_child(_gyro)
	# porte de la cabine
	_porte = _vantail(Vector3(0, 0, -3.36))
	_porte_corps = _bloc(Vector3(0, 1.05, -3.36), Vector3(1.6, 2.1, 0.2))


func _cyl(r: float, h: float, r2 := -1.0) -> CylinderMesh:
	var c := CylinderMesh.new()
	c.top_radius = r if r2 < 0.0 else r2
	c.bottom_radius = r
	c.height = h
	c.radial_segments = 10
	c.rings = 1
	return c


func _habiller_objets(l: Array) -> Array:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/bord.gdshader")
	m.set_shader_parameter("couleur", _texture("main_c"))
	m.set_shader_parameter("orm", _texture("main_orm"))
	for k in [["jour", Color(0.44, 0.41, 0.36)], ["secours", Color(0.34, 0.12, 0.09)]]:
		var t := GradientTexture2D.new()
		t.width = 4
		t.height = 4
		t.gradient = Gradient.new()
		t.gradient.colors = PackedColorArray([k[1], k[1]])
		m.set_shader_parameter(k[0], t)
	for n in l:
		for i in [n] + n.find_children("*", "MeshInstance3D", true, false):
			if i is MeshInstance3D:
				i.material_override = m
				i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return [m]


var _pieces := {}


func _piece(n: String) -> MeshInstance3D:
	if _pieces.is_empty():
		var g: Node3D = load("res://modeles/bord/couloir.glb").instantiate()
		for i in g.find_children("*", "MeshInstance3D", true, false):
			_pieces[String(i.name)] = i.mesh
		g.queue_free()
	var m := MeshInstance3D.new()
	m.mesh = _pieces[n]
	return m


func _module(n: String, p: Vector3, tourne := false) -> MeshInstance3D:
	var m := _piece(n)
	m.position = p
	if tourne:
		m.rotation.y = PI
	add_child(m)
	_modules.append([_habiller(m, "couloir"), p.z, randf() * 10.0])
	return m


func _vantail(p: Vector3) -> Node3D:
	return _module("vantail", p)


func _couloir() -> void:
	for k in 21:
		var z := -4.5 - 2.0 * k
		if z == -34.5:
			_module("trou", Vector3(0, 0, z))
			_module("trou", Vector3(0, 0, z - 1.5)).scale.z = 0.5
			_module("bord", Vector3(0, 0, -33.45))
			_module("bord", Vector3(0, 0, -36.55), true)
		elif z == -36.5:
			_module("plein", Vector3(0, 0, -37.0)).scale.z = 0.5
		elif z < -12.0 and z > -24.0:
			_module("vitre", Vector3(0, 0, z))
		elif z == -28.5:
			_module("breche", Vector3(0, 0, z))
			_panneau = _module("panneau", Vector3(1.1, 0, z))
			_volet = _module("volet", Vector3(1.05, 2.3, z))
			_volet.visible = false
		else:
			_module("plein", Vector3(0, 0, z), k % 2 == 1)
	for z in [-11.5, -45.5]:
		_module("cadre", Vector3(0, 0, z))
	_coupe_feu = _vantail(Vector3(0, 2.16, -11.5))
	_coupe_feu_corps = _bloc(Vector3(0, 4.0, -11.5), Vector3(1.7, 2.1, 0.2))
	for b in [[Vector3(0, -0.25, -18.6), Vector3(3, 0.5, 30.4)], [Vector3(0, -0.25, -42.2), Vector3(3, 0.5, 12.4)], [Vector3(0, 2.65, -25), Vector3(3, 0.5, 46)], [Vector3(-1.32, 1.2, -25), Vector3(0.4, 6, 46)], [Vector3(1.32, 1.2, -25), Vector3(0.4, 6, 46)], [Vector3(-1.0, 1.2, -11.5), Vector3(0.4, 3, 0.46)], [Vector3(1.0, 1.2, -11.5), Vector3(0.4, 3, 0.46)], [Vector3(0, -2.6, -35), Vector3(3, 0.4, 4)]]:
		_bloc(b[0], b[1])
	# le poste de pilotage, au bout
	var ck: Node3D = load("res://modeles/cockpit.glb").instantiate()
	ck.position = OEIL
	ck.rotation.y = PI
	add_child(ck)
	for v in ck.find_children("*", "VisualInstance3D", true, false):
		v.layers = 2
	var nuit := _lumineux(Color("05080a"))
	for b in [[Vector3(0, 0.30, -48.75), Vector3(2.6, 0.75, 0.3)], [Vector3(0, 2.28, -47.6), Vector3(2.8, 0.62, 2.1)], [Vector3(-1.32, 0.55, -47.6), Vector3(0.3, 1.3, 2.4)], [Vector3(1.32, 0.55, -47.6), Vector3(0.3, 1.3, 2.4)], [Vector3(0, -0.1, -47.6), Vector3(2.8, 0.2, 2.4)]]:
		var bm := BoxMesh.new()
		bm.size = b[1]
		_maille(bm, nuit, self, b[0])
	# lueur du feu, sous le plancher crevé
	var f := OmniLight3D.new()
	f.light_color = Color("ff7a2a")
	f.light_energy = 1.6
	f.omni_range = 4.5
	f.position = Vector3(0, -1.5, -35)
	add_child(f)
	_choses["_feu"] = {"n": f}
	var fu := CPUParticles3D.new()
	fu.mesh = QuadMesh.new()
	fu.mesh.size = Vector2(0.7, 0.7)
	var m2 := _lumineux(Color("ff8a3a"), 0.10, true)
	m2.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m2.albedo_texture = _rond()
	fu.material_override = m2
	fu.amount = 26
	fu.lifetime = 1.1
	fu.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	fu.emission_box_extents = Vector3(0.9, 0.1, 1.3)
	fu.gravity = Vector3(0, 1.6, 0)
	fu.direction = Vector3.UP
	fu.initial_velocity_min = 0.6
	fu.initial_velocity_max = 1.6
	fu.scale_amount_min = 0.5
	fu.scale_amount_max = 1.5
	fu.position = Vector3(0, -2.1, -35)
	add_child(fu)


var _tache: GradientTexture2D


func _rond() -> GradientTexture2D:
	if _tache == null:
		_tache = GradientTexture2D.new()
		_tache.width = 64
		_tache.height = 64
		_tache.fill = GradientTexture2D.FILL_RADIAL
		_tache.fill_from = Vector2(0.5, 0.5)
		_tache.fill_to = Vector2(1.0, 0.5)
		_tache.gradient = Gradient.new()
		_tache.gradient.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0)])
	return _tache


func _dehors() -> void:
	_planete = Node3D.new()
	add_child(_planete)
	for k in 2:
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/planete.gdshader")
		m.set_shader_parameter("halo", k == 1)
		var s := SphereMesh.new()
		s.radius = 100.0 if k == 0 else 107.0
		s.height = s.radius * 2.0
		s.radial_segments = 80
		s.rings = 40
		s.flip_faces = k == 1
		_maille(s, m, _planete)
	var q := PlaneMesh.new()
	q.size = Vector2(440, 440)
	var ma := ShaderMaterial.new()
	ma.shader = load("res://shaders/anneau.gdshader")
	_maille(q, ma, _planete, Vector3.ZERO, Vector3(0.42, 0, 0.30))
	_planete.position = Vector3(-430, -120, -300)
	_exterieur = Node3D.new()
	_exterieur.position = DEHORS
	add_child(_exterieur)
	_creancier = load("res://modeles/bord/creancier.glb").instantiate()
	_creancier.scale = Vector3.ONE * 3.2
	_exterieur.add_child(_creancier)
	var mc := StandardMaterial3D.new()
	mc.albedo_texture = _texture("creancier_c")
	mc.orm_texture = null
	mc.roughness = 0.6
	mc.metallic_specular = 0.4
	var ml := StandardMaterial3D.new()
	ml.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ml.albedo_texture = _texture("creancier_c")
	ml.albedo_color = Color(1.5, 1.4, 1.2)
	for i in _creancier.find_children("*", "MeshInstance3D", true, false):
		for s in i.mesh.get_surface_count():
			i.set_surface_override_material(s, ml if i.mesh.surface_get_material(s).resource_name.ends_with("_lum") else mc)
	_raider = load("res://modeles/raider.glb").instantiate()
	_raider.scale = Vector3.ONE * 1.75
	add_child(_raider)
	for f in [[-0.62, 0.18, 0.5], [0.58, 0.05, 0.66], [0.0, 0.92, 0.33]]:
		for k in 2:
			_flammes.append(_maille(_cyl(f[2] * (0.8 - 0.35 * k), 3.6 - k, 0.02), _lumineux(Color("ff8a4a") if k == 0 else Color("fff0cf"), 0.62, true), _raider, Vector3(f[0], f[1], -5.8 + 0.4 * k), Vector3(-PI / 2.0, 0, 0)))
	_raider.visible = false
	var so := DirectionalLight3D.new()
	so.light_color = Color("ffe6c0")
	so.light_energy = 1.7
	so.look_at_from_position(ETOILE * 10.0, Vector3.ZERO)
	so.light_cull_mask = 4             # les vaisseaux seulement : il ne doit pas entrer dans la cabine
	for v in _creancier.find_children("*", "VisualInstance3D", true, false) + _raider.find_children("*", "VisualInstance3D", true, false):
		v.layers = 4
	add_child(so)
	_choses["_soleil"] = {"n": so}
	_exterieur.visible = false


func _soren() -> void:
	joueur = load("res://scenes/joueur.tscn").instantiate()
	joueur.name = "Joueur"
	joueur.position = DEBOUT
	add_child(joueur)
	joueur.actif = false
	joueur.vitesse_base = 3.1
	joueur.vitesse_elan = 0.4
	joueur.accroches_max = 0
	joueur.calme = true
	joueur.desarme = true
	joueur.canon.visible = false
	hud = load("res://scenes/hud.tscn").instantiate()
	hud.name = "HUD"
	add_child(hud)
	hud.visible = false
	hud.get_node("Tactile").masques = ["Tir", "Saut", "Glisse", "Dash", "Scan"]
	_poing = load("res://modeles/bord/main.glb").instantiate()
	_poing.rotation.y = PI
	_poing.scale.x = -1.0              # la main gauche, donc à gauche de l'écran
	_poing.visible = false
	joueur.camera.add_child(_poing)
	for n in ["boite", "ecrou"]:
		_poing.find_child(n, true, false).free()
	_tasse = _poing.find_child("tasse", true, false)
	for n in [_tasse, _poing.find_child("cafe", true, false)]:
		n.position += Vector3(-0.10, -0.22, 0.42)
	_habiller_objets([_poing])
	for i in _poing.find_children("*", "VisualInstance3D", true, false) + joueur.canon.find_children("*", "VisualInstance3D", true, false):
		i.layers = 2
	# les bras et les petits objets ont leur propre lampe
	_lum_bras = DirectionalLight3D.new()
	_lum_bras.light_cull_mask = 2
	_lum_bras.light_color = Color("ffd9a8")
	_lum_bras.light_energy = 0.9
	_lum_bras.look_at_from_position(Vector3(1.2, 2.5, 1.0), Vector3.ZERO)
	add_child(_lum_bras)
	_cine = Camera3D.new()
	_cine.near = 0.03
	_cine.far = 1400.0
	_cine.fov = 55.0
	add_child(_cine)
	joueur.camera.far = 1400.0


func _interface() -> void:
	var c := CanvasLayer.new()
	c.layer = 7
	add_child(c)
	_ecran = BordHud.new()
	_ecran.bord = self
	c.add_child(_ecran)
	_dialogue = Dialogue.new()
	add_child(_dialogue)
	_dialogue.layer = 8


func _sonoriser() -> void:
	_musique = AudioStreamPlayer.new()
	_musique.bus = &"Musique"
	add_child(_musique)
	for b in [["reacteur", -80.0], ["respire", -80.0], ["fuite", -80.0], ["aspire", -80.0], ["klaxon", -80.0], ["halete", -80.0]]:
		var v := AudioStreamPlayer.new()
		v.stream = Sons.boucle(b[0])
		v.volume_db = b[1]
		v.bus = &"Effets"
		add_child(v)
		v.play()
		_boucles[b[0]] = v
	for b in [["radio", Vector3(2.3, 1.76, 2.3)], ["cafe_bout", Vector3(2.3, 1.2, 2.46)]]:
		var v := AudioStreamPlayer3D.new()
		if b[0] == "radio":
			var s: AudioStreamOggVorbis = load("res://sons/radio_cuisine.ogg")
			s.loop = true
			v.stream = s
			_radio = v
		else:
			v.stream = Sons.boucle(b[0])
			_boucles[b[0]] = v
		v.bus = &"Effets"
		v.position = b[1]
		v.unit_size = 1.6
		v.max_distance = 30.0
		v.volume_db = -80.0
		add_child(v)
		v.play()


func _jouer_musique(n: String, db := 0.0, boucle := false) -> void:
	var s: AudioStreamOggVorbis = load("res://sons/%s.ogg" % n)
	s.loop = boucle
	_musique.stream = s
	_musique.volume_db = db
	_musique.play()


# ================================================================ outils du metteur en scène
func _attendre(s: float) -> void:
	await get_tree().create_timer(s, false).timeout


func _glisser(objet: Object, prop: String, a, duree: float, courbe := Tween.TRANS_SINE) -> Tween:
	var w := create_tween()
	w.tween_property(objet, prop, a, duree).set_trans(courbe).set_ease(Tween.EASE_IN_OUT)
	return w


## Dit une réplique et attend la fin (plus un silence).
func _dire(n: String, apres := 0.0) -> void:
	while _dialogue.occupe():
		await get_tree().process_frame
	_dialogue.dire(VOIX[n][0], n, VOIX[n][1])
	while _dialogue.occupe():
		await get_tree().process_frame
	if apres > 0.0:
		await _attendre(apres)


## Dit une suite sans bloquer le jeu.
func _suite(l: Array) -> void:
	await _silence()
	_suites += 1
	for n in l:
		await _dire(n)
	_suites -= 1


## Attend que tout le monde ait fini de parler.
func _silence() -> void:
	while _suites > 0 or _dialogue.occupe():
		await get_tree().process_frame


## Soren s'arrête et regarde quelque chose.
func _regarder(p: Vector3, duree := 0.9, place := Vector3.INF) -> void:
	joueur.actif = false
	joueur.velocity = Vector3.ZERO
	var d := (p - ((place if place != Vector3.INF else joueur.global_position) + Vector3(0, 1.6, 0))).normalized()
	var l0 := joueur._lacet
	var t0 := joueur._tangage
	var p0 := joueur.global_position
	var l1 := atan2(-d.x, -d.z)
	var t1 := asin(d.y)
	var w := create_tween()
	w.tween_method(func(k: float):
		joueur.orienter(lerp_angle(l0, l1, k), lerpf(t0, t1, k))
		if place != Vector3.INF:
			joueur.global_position = p0.lerp(place, k)
			joueur.reset_physics_interpolation(), 0.0, 1.0, duree).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await w.finished


func _plan(p: Vector3, vers: Vector3, fov := 55.0, roulis := 0.0) -> void:
	_cine.look_at_from_position(p, vers, Vector3.UP)
	_cine.rotate_object_local(Vector3.BACK, roulis)
	_cine.fov = fov


func _eclairer(j: float, s: float) -> void:
	for l in ["cabine", "objets"]:
		for m in _mats[l]:
			m.set_shader_parameter("k_jour", j)
			m.set_shader_parameter("k_secours", s)
	_mats["rayon"][0].set_shader_parameter("force", 0.17 * maxf(j, 0.55))
	_mats["courrier"][0].albedo_color = Color.WHITE * (1.0 if _k_jour > 0.4 else 0.0 if randf() < 0.7 else 0.5)


# ================================================================ le film
func _film() -> void:
	await get_tree().process_frame
	await _ouverture()
	await _reveil()
	await _routine()
	await _menace()
	await _impact()
	await _course()


# ---- 1. Dehors : l'étoile, la planète, et un tout petit vaisseau fatigué
func _ouverture() -> void:
	_phase = "dehors"
	_exterieur.visible = true
	_cine.make_current()
	_ecran.bandes = 1.0
	_ecran.paupieres = 1.0
	_planete.position = DEHORS + Vector3(-250, -70, -400)
	_creancier.position = Vector3(62, 7, -96)
	_creancier.rotation = Vector3(0.02, 1.25, -0.06)
	var o := DEHORS + Vector3(0, 0, 30)
	_plan(o, o + Vector3(-0.66, 0.09, -1.0) * 100.0, 56.0)
	_jouer_musique("bord_ouverture")
	await _attendre(0.7)
	_glisser(_ecran, "noir", 0.0, 2.2)
	var vol := _glisser(_creancier, "position", Vector3(-112, -1, -150), 9.6, Tween.TRANS_LINEAR)
	_glisser(_cine, "rotation:y", _cine.rotation.y + 0.10, 9.0)
	await _attendre(2.3)
	_ecran.legende = ["LE CRÉANCIER", "Vaisseau de chasse, troisième main. Solde du compte : moins 41 200."]
	_ecran.t_legende = 0.0
	await _attendre(4.3)
	# plus près : la coque rapiécée, un écrou qui s'en va, une fenêtre allumée
	vol.kill()
	_creancier.position = Vector3.ZERO
	_creancier.rotation = Vector3.ZERO
	var fen := DEHORS + Vector3(-4.12, 1.34, -2.9)
	_plan(fen + Vector3(-13, 3.4, -15), fen + Vector3(0, 0, 2.0), 46.0)
	var w := create_tween().set_parallel()
	var p1 := fen + Vector3(-1.9, 0.10, -0.35)
	w.tween_property(_cine, "global_position", p1, 5.6).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	w.tween_method(func(k: float): _cine.look_at(fen + Vector3(0, 0, 2.0 * (1.0 - k)), Vector3.UP), 0.0, 1.0, 5.6)
	_boulon_perdu(fen + Vector3(-3.0, 1.6, -4.0))
	Sons.jouer("grince", -20.0, 0.7)
	await _attendre(4.5)
	_glisser(_ecran, "noir", 1.0, 1.0)
	await _attendre(1.15)
	_exterieur.visible = false
	_ecran.bandes = 0.0
	_ecran.t_legende = -1.0
	_planete.position = Vector3(-430, -120, -300)


func _boulon_perdu(p: Vector3) -> void:
	var n := _ecrou.duplicate()
	n.get_child(0).visible = false
	add_child(n)
	n.global_position = p
	n.scale = Vector3.ONE * 5.0
	var w := create_tween().set_parallel()
	w.tween_property(n, "global_position", p + Vector3(-5.5, 2.0, -1.5), 5.4)
	w.tween_property(n, "rotation", Vector3(9, 5, 7), 5.4)
	w.chain().tween_callback(n.queue_free)


# ---- 2. Le réveil : des sons, deux paupières, un plafond trop bas
func _reveil() -> void:
	_phase = "reveil"
	_ecran.paupieres = 0.0
	_plan(LIT, LIT + Vector3(0.05, 1.0, -0.62), 70.0, 0.05)
	_ecran.noir = 0.0
	_boucles["respire"].volume_db = -8.0
	_glisser(_boucles["reacteur"], "volume_db", -22.0, 2.0)
	_glisser(_radio, "volume_db", -2.0, 3.0)
	_glisser(_boucles["cafe_bout"], "volume_db", -4.0, 3.0)
	await _attendre(1.6)
	await _dire("bo_six", 0.2)
	await _glisser(_ecran, "paupieres", 0.30, 0.9).finished
	await _attendre(0.7)
	_glisser(_ecran, "paupieres", 0.0, 0.7)
	await _attendre(0.5)
	await _dire("bo_minutes", 0.5)
	await _dire("bo_hier", 0.1)
	Sons.jouer("baille", -5.0)
	await _glisser(_ecran, "paupieres", 0.42, 1.3).finished
	await _glisser(_ecran, "paupieres", 0.12, 0.35).finished
	await _glisser(_ecran, "paupieres", 1.0, 1.0).finished
	# la visière s'allume, puis Soren s'assoit et se lève
	await _attendre(0.5)
	Sons.jouer("scan", -8.0, 0.8)
	_ecran.teinte = Color("f4e26a")
	_ecran.eclair = 0.22
	hud.visible = true
	await _attendre(0.7)
	var a := _cine.global_transform
	Sons.jouer("grince", -22.0, 1.5)
	await _aller(a, Transform3D(Basis.from_euler(Vector3(-0.32, -0.55, 0.10)), Vector3(-1.72, 1.36, 1.95)), 1.7)
	await _attendre(0.35)
	joueur.global_position = DEBOUT
	joueur.reset_physics_interpolation()
	joueur.orienter(-1.95, -0.05)
	Sons.jouer("pas1", -8.0, 0.8)
	await _aller(_cine.global_transform, Transform3D(Basis.from_euler(Vector3(-0.05, -1.95, 0)), DEBOUT + Vector3(0, 1.6, 0)), 1.5)
	Sons.jouer("pas2", -8.0, 0.8)
	joueur.camera.make_current()
	joueur.actif = true
	_glisser(_boucles["respire"], "volume_db", -27.0, 4.0)


func _aller(a: Transform3D, b: Transform3D, duree: float) -> void:
	var f := _cine.fov
	var w := create_tween()
	w.tween_method(func(k: float):
		_cine.global_transform = a.interpolate_with(b, k)
		_cine.fov = lerpf(f, 78.0, k), 0.0, 1.0, duree).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await w.finished


# ---- 3. La routine : café, courrier, canon-bras. On va où l'on veut.
func _routine() -> void:
	_phase = "routine"
	var tact := DisplayServer.is_touchscreen_available()
	_ecran.consigne = "Pouce gauche : marcher.   Pouce droit : regarder." if tact else "ZQSD : marcher.   Souris : regarder.   E : agir."
	_choses["cafe"] = {"p": Vector3(2.02, 1.22, 2.46), "texte": "Se servir un café", "faire": _cafe, "main": true}
	_choses["courrier"] = {"p": Vector3(2.30, 1.43, 0), "texte": "Lire le courrier", "faire": _lire_courrier, "main": true}
	_choses["canon"] = {"p": Vector3(2.0, 1.17, -1.98), "texte": "Fixer le canon-bras", "faire": _prendre_canon, "main": true}
	_choses["photo"] = {"p": Vector3(-2.5, 1.46, 0.18), "texte": "Regarder la photo", "faire": _voir_photo, "main": false}
	_choses["carte"] = {"p": Vector3(1.62, 1.46, -3.1), "texte": "Un cadre vide", "faire": _voir_carte, "main": false}
	_suite(["bo_cafe"])
	var t0 := _t
	while not (_faits.has("cafe") and _faits.has("courrier") and _faits.has("canon")):
		if _t - t0 > 9.0:
			_ecran.consigne = ""
		hud.objectif("" if not joueur.actif else "Le café refroidit" if not _faits.has("cafe") else "Trois nouveaux messages" if not _faits.has("courrier") else "Le canon-bras est sur l'établi")
		await get_tree().process_frame
	hud.objectif("")
	# un peu de tir, le temps de vexer le cuisinier
	hud.get_node("Tactile").masques = ["Saut", "Glisse", "Dash", "Scan"]
	_ecran.consigne = "Bouton Tir : vise les boîtes, sur l'étagère du fond." if tact else "Clic gauche : vise les boîtes, sur l'étagère du fond."
	t0 = _t
	while _t - t0 < 16.0 and _tombees() < 3:
		await get_tree().process_frame
	_ecran.consigne = ""
	await _silence()
	await _attendre(1.2)


func _tombees() -> int:
	return _boites.filter(func(b): return b._touchee).size()


func _boite_tombee() -> void:
	if _phase != "routine":
		return
	if _tombees() == 1:
		_suite(["bo_conserves"])
	elif _tombees() == 3:
		_suite(["bo_etait"])


## Le joueur touche le repère, ou le regarde assez longtemps de près.
func agir() -> void:
	if _vise == "" or not joueur.actif or _phase != "routine":
		return
	var n := _vise
	_faits[n] = false
	_vise = ""
	_ecran.repere = {}
	Sons.jouer("verrou", -26.0, 1.8)
	_choses[n].faire.call()


func _cafe() -> void:
	await _regarder(Vector3(2.12, 1.10, 2.46), 0.9, Vector3(1.28, 0.02, 2.30))
	_poing.visible = true
	_bras_y = -0.55
	Sons.jouer("tasse", -9.0)
	await _glisser(self, "_bras_y", 0.05, 0.9).finished
	Sons.jouer("cafe_verse", -5.0)
	_boucles["cafe_bout"].volume_db = -80.0
	await _attendre(2.0)
	_choses["_vapeur"].n.emitting = false
	await _glisser(self, "_bras_y", 0.0, 0.5).finished
	joueur.actif = true
	_faits["cafe"] = true
	await _attendre(0.5)
	# il boit. Personne ne sait comment.
	_glisser(self, "_boit", 1.0, 0.7)
	await _attendre(0.65)
	Sons.jouer("paille", -7.0)
	await _attendre(1.5)
	await _glisser(self, "_boit", 0.0, 0.7).finished
	_suite(["bo_buvez", "bo_lentement"])


func _lire_courrier() -> void:
	await _regarder(Vector3(2.33, 1.40, 0), 0.9, Vector3(1.38, 0.02, 0.0))
	await _silence()          # une conversation à la fois
	_suites += 1
	_courrier = 1
	Sons.jouer("bip", -14.0, 1.2)
	await _dire("in_relances", 0.1)
	await _dire("in_non", 0.0)
	_courrier = 2
	Sons.jouer("ricoche", -14.0, 0.8)
	await _dire("in_creatives", 0.2)
	_courrier = 3
	_suites -= 1
	Sons.jouer("bip", -14.0, 0.8)
	await _attendre(1.6)
	joueur.actif = true
	_faits["courrier"] = true


func _voir_photo() -> void:
	await _regarder(_photo.global_position - Vector3(0, 0.17, 0), 1.0, Vector3(-1.2, 0.02, 0.12))
	await _attendre(0.8)
	await _silence()          # une conversation à la fois
	_suites += 1
	await _dire("bo_matins", 0.3)
	Sons.jouer("toc", -16.0, 1.6)
	_glisser(_photo, "rotation:z", 0.0, 0.35)
	await _dire("bo_clou", 0.3)
	_suites -= 1
	joueur.actif = true
	_faits["photo"] = true


func _voir_carte() -> void:
	await _regarder(Vector3(1.62, 1.46, -3.13), 1.0)
	await _attendre(0.5)
	await _silence()          # une conversation à la fois
	_suites += 1
	await _dire("bo_jamais", 0.4)
	await _dire("bo_carte", 0.6)
	_suites -= 1
	joueur.actif = true
	_faits["carte"] = true


func _prendre_canon() -> void:
	await _regarder(Vector3(2.0, 1.12, -2.05), 0.9, Vector3(1.28, 0.02, -1.62))
	Sons.jouer("outils", -12.0)
	await _attendre(0.5)
	var w := create_tween().set_parallel()
	w.tween_property(_canon_pose, "position", Vector3(1.86, 0.92, -1.72), 0.55).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	w.tween_property(_canon_pose, "rotation", Vector3(0.3, 0.5, 0), 0.55)
	Sons.jouer("servo", -6.0)
	await w.finished
	_canon_pose.visible = false
	joueur.canon.visible = true
	joueur._recul = 2.4
	joueur.secouer(0.3)
	Sons.jouer("verrou", -2.0, 1.1)
	Sons.jouer("pince", -8.0)
	Etincelles.creer(self, joueur.camera.global_position + joueur.camera.global_basis * Vector3(0.3, -0.3, -0.7), Color("ffd070"), 22, 3.0, 0.02)
	_ecran.teinte = Color("8fe9ff")
	_ecran.eclair = 0.2
	await _attendre(0.5)
	joueur.desarme = false
	joueur.actif = true
	_faits["canon"] = true
	_suite(["bo_bras"])


# ---- 4. La menace : le spectateur sait, Soren pas encore
func _menace() -> void:
	_phase = "menace"
	joueur.actif = false
	joueur.velocity = Vector3.ZERO
	_ecran.repere = {}
	hud.visible = false
	_exterieur.visible = true
	_planete.position = DEHORS + Vector3(-330, -90, -430)
	_creancier.position = Vector3(0, 0, -70)
	_creancier.rotation = Vector3(0, 0.25, 0.05)
	_raider.visible = true
	_raider.global_position = DEHORS + Vector3(9, 5, 20)
	_raider.rotation = Vector3(0, PI + 0.12, 0.35)
	for f in _flammes:
		f.visible = false
	_plan(DEHORS + Vector3(17, 11.5, 41), DEHORS + Vector3(1, 0, -40), 48.0, 0.06)
	_cine.make_current()
	_ecran.bandes = 1.0
	var vr := _radio.volume_db
	_radio.volume_db = -80.0
	_boucles["reacteur"].volume_db = -80.0
	_glisser(_cine, "global_position", _cine.global_position + Vector3(-2.5, -1.2, -5), 4.4)
	_glisser(_raider, "rotation:z", -0.05, 4.0)
	Sons.jouer("survol", -10.0, 0.5)
	for i in 3:
		await _attendre(0.95 if i == 0 else 0.7)
		_flammes[i * 2].visible = true
		_flammes[i * 2 + 1].visible = true
		Sons.jouer("coupure", -9.0 + i * 2.0, 1.7 + i * 0.25)
	await _attendre(0.75)
	create_tween().tween_property(_raider, "global_position", DEHORS + Vector3(2, 1, -34), 1.0).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_CUBIC)
	await _attendre(0.55)
	# retour dedans : tout est calme, sauf le café
	_exterieur.visible = false
	_raider.visible = false
	_planete.position = Vector3(-430, -120, -300)
	_ecran.bandes = 0.0
	hud.visible = true
	joueur.camera.make_current()
	joueur.actif = true
	_radio.volume_db = vr
	_boucles["reacteur"].volume_db = -22.0
	await _attendre(1.1)
	Sons.jouer("toc", 2.0, 0.55)
	joueur.secouer(0.12)
	_passe["ecrou"] = 1.0
	await _attendre(0.75)
	Sons.jouer("toc", 0.0, 0.5)
	await _attendre(0.5)
	await _dire("bo_monsieur", 0.25)
	await _dire("bo_porte", 0.25)
	await _dire("bo_coque", 0.0)


# ---- 5. L'impact : plus de lumière, plus de poids
func _impact() -> void:
	_phase = "impact"
	Sons.jouer("impact_coque", 5.0)
	Sons.jouer("explose", -1.0, 0.7)
	Sons.jouer("inspire", -1.0)
	_ecran.teinte = Color("fff3dc")
	_ecran.eclair = 1.0
	joueur.actif = false
	joueur.velocity = Vector3.ZERO
	joueur.secouer(1.6)
	_k_jour = 0.0
	_boucles["reacteur"].volume_db = -80.0
	_glisser(_radio, "pitch_scale", 0.42, 1.3)
	Sons.jouer("coupure", -2.0)
	for p in [Vector3(-0.3, 2.3, -1.3), Vector3(2.3, 1.7, 0.0), Vector3(1.3, 2.3, 2.0)]:
		Etincelles.creer(self, p, Color("ffd9a0"), 40, 7.0, 0.035)
	_apesanteur = true
	_derive = Vector3(-0.55, 0.42, 0.30)
	_semer()
	_poing.visible = false
	await _attendre(0.5)
	_photo.visible = false
	_jouer_musique("bord_derive")
	_boucles["respire"].volume_db = -8.0
	await _attendre(0.9)
	Sons.jouer("grince", -8.0, 0.8)
	_vacille = 1.0
	_glisser(self, "_k_secours", 1.0, 1.1)
	_gyro.visible = true
	await _attendre(1.0)
	await _dire("bo_gravite", 0.1)
	# leur vaisseau passe devant le hublot
	_raider.visible = true
	for f in _flammes:
		f.visible = true
	_raider.global_position = Vector3(-34, 3, 40)
	_raider.rotation = Vector3(0, PI, 0.5)
	create_tween().tween_property(_raider, "global_position", Vector3(-20, 0.5, -60), 2.6)
	Sons.jouer("survol", 0.0, 1.0)
	_eclat_passant(Vector3(-3.4, 1.6, 2.5), Vector3(-3.4, 1.6, -6.0), 1.3)
	await _attendre(0.3)
	await _dire("bo_qui", 0.1)
	await _dire("bo_sonner", 0.1)
	_eclat_passant(Vector3(-3.4, 1.8, -6.0), Vector3(-3.4, 1.2, 3.0), 1.0)
	await _dire("bo_arrive", 0.1)
	_raider.visible = false
	await _dire("bo_couloir", 0.2)
	# le poids revient d'un coup
	_apesanteur = false
	joueur.roulis_libre = 0.0
	Sons.jouer("servo", -4.0, 0.6)
	joueur.actif = true
	joueur.velocity = Vector3(0, -2.0, 0)
	_musique.stop()
	_radio.stop()
	await _attendre(0.32)
	Sons.jouer("claque", 2.0, 0.8)
	Sons.jouer("tasse_tombe", -2.0)
	Sons.jouer("boite", -4.0, 0.8)
	joueur.secouer(0.5)


func _eclat_passant(a: Vector3, b: Vector3, duree: float) -> void:
	var l := OmniLight3D.new()
	l.light_color = Color("ff9a55")
	l.light_energy = 2.4
	l.omni_range = 7.0
	l.position = a
	add_child(l)
	var w := create_tween()
	w.tween_property(l, "position", b, duree)
	w.tween_callback(l.queue_free)


## Tout ce qui n'était pas vissé se met à flotter : factures, café, boîtes, écrous.
func _semer() -> void:
	var q := QuadMesh.new()
	q.size = Vector2(0.21, 0.29)
	for i in 20:
		var m := ShaderMaterial.new()
		var n := _image("facture%d" % (1 + i % 3), Vector3(2.0, 1.2, 0.4) + Vector3(randf_range(-1.6, 0), randf_range(-0.4, 0.7), randf_range(-1.6, 1.6)), q.size, Vector3(randf(), randf(), randf()) * TAU)
		(n.material_override as ShaderMaterial).shader = _recto_verso()
		_flottants.append([n, Vector3(randf_range(-0.5, 0.3), randf_range(-0.1, 0.35), randf_range(-0.4, 0.4)), Vector3(randf(), randf(), randf()) * 1.6, 0.02])
	var cafe := StandardMaterial3D.new()
	cafe.albedo_color = Color("2b1206")
	cafe.roughness = 0.08
	cafe.rim_enabled = true
	cafe.rim = 1.0
	cafe.emission_enabled = true
	cafe.emission = Color("2a0d06")
	var o := joueur.camera.global_position + joueur.camera.global_basis * Vector3(-0.1, -0.12, -0.55)
	for i in 11:
		var s := SphereMesh.new()
		s.radius = randf_range(0.010, 0.036)
		s.height = s.radius * 2.0
		s.radial_segments = 14
		s.rings = 8
		var n := _maille(s, cafe, self, o + Vector3(randf_range(-0.1, 0.1), randf_range(-0.05, 0.12), randf_range(-0.1, 0.1)))
		n.layers = 2
		_flottants.append([n, joueur.camera.global_basis * Vector3(randf_range(-0.10, 0.16), randf_range(0.02, 0.20), randf_range(-0.22, -0.05)), Vector3.ZERO, s.radius])
	var t := MeshInstance3D.new()
	t.mesh = (_tasse as MeshInstance3D).mesh
	add_child(t)
	_habiller_objets([t])
	t.global_position = o + Vector3(0, -0.02, 0)
	_flottants.append([t, joueur.camera.global_basis * Vector3(-0.12, 0.06, -0.25), Vector3(1.2, 0.4, 0.9), 0.05])
	for b in _boites:
		b.gravity_scale = 0.0
		b.valser(Vector3(randf_range(-0.6, 0.3), randf_range(0.1, 0.5), randf_range(-0.9, -0.2)))
	for i in 16:
		var n := _maille(_cyl(0.012, 0.012), _mats["objets"][0], self, Vector3(2.0 + randf_range(-0.5, 0.2), 1.0, -1.5 + randf_range(-0.6, 0.4)))
		_flottants.append([n, Vector3(randf_range(-0.7, 0.0), randf_range(0.1, 0.5), randf_range(-0.2, 0.7)), Vector3(randf(), randf(), randf()) * 4.0, 0.01])


var _rv: Shader


func _recto_verso() -> Shader:
	if _rv == null:
		_rv = Shader.new()
		_rv.code = (load("res://shaders/bord.gdshader") as Shader).code.replace("ambient_light_disabled,", "ambient_light_disabled, cull_disabled,")
	return _rv


# ---- 6. La course : le vaisseau se défait pendant qu'on le traverse
func _course() -> void:
	_phase = "course"
	var tact := DisplayServer.is_touchscreen_available()
	_vacille = 1.0
	_faits["canon"] = true
	# il court : le souffle devient court, et de plus en plus fort
	_boucles["respire"].volume_db = -80.0
	_boucles["halete"].volume_db = -22.0
	_boucles["halete"].pitch_scale = 0.92
	_glisser(_boucles["halete"], "volume_db", -9.0, 9.0)
	_glisser(_boucles["halete"], "pitch_scale", 1.12, 14.0)
	_boucles["klaxon"].volume_db = -30.0
	joueur.vitesse_base = 5.0
	joueur.vitesse_elan = 0.7
	# la gravité revient à moitié : les sauts sont longs et bas, sous le plafond du couloir
	joueur.gravite = 11.4
	joueur.gravite_saut_court = 11.4
	joueur.force_saut = 3.7
	_glisser(_porte, "position:y", 2.12, 0.9, Tween.TRANS_BACK)
	Sons.jouer("servo", -3.0, 0.8)
	_porte_corps.position.y = 5.0
	_jouer_musique("bord_course", -2.0, true)
	hud.objectif("Rejoins le cockpit")
	_reprise = Vector3(0, 0.02, -2.6)
	while true:
		await get_tree().process_frame
		joueur.reprise = _reprise
		var z := joueur.global_position.z
		if z < -4.0 and _une("vapeur"):
			_jet(Vector3(1.02, 1.05, -6.3), Vector3(-1, 0.1, 0.1))
			_jet(Vector3(-0.98, 1.7, -7.6), Vector3(1, -0.5, 0))
			_boucles["fuite"].volume_db = -16.0
		if z < -5.6 and _une("tirs"):
			_salve()
		if z < -7.6 and _une("porte"):
			Sons.jouer("claque", 1.0, 0.7)
			_coupe_feu_corps.position.y = 1.14 + 1.05
			create_tween().tween_property(_coupe_feu, "position:y", 1.14, 0.38).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
			joueur.secouer(0.3)
			hud.get_node("Tactile").masques = ["Saut", "Dash", "Scan"]
			_ecran.consigne = "Glisse sous la porte : lance-toi, puis bouton Glisse." if tact else "Glisse sous la porte : lance-toi, puis Maj."
		if z < -8.4 and _une("pont"):
			_suite(["bo_pont"])
		if z < -12.4 and _une("galerie"):
			_ecran.consigne = ""
			_boucles["fuite"].volume_db = -80.0
			_reprise = Vector3(0, 0.02, -13.2)
			_strafe()
		if z < -25.9 and _une("breche"):
			_reprise = Vector3(0, 0.02, -26.0)
			_arracher()
		if z < -31.4 and _une("saut"):
			_reprise = Vector3(0, 0.02, -30.6)
			hud.get_node("Tactile").masques = ["Dash", "Scan"]
			_ecran.consigne = "Saute !" if tact else "Saute : Espace."
			Sons.jouer("grince", -6.0, 0.7)
			if _suites == 0:
				_suite(["bo_allez"])
		if joueur.global_position.y < -1.3:
			joueur.reprise = _reprise
			joueur.reapparaitre()
			Sons.jouer("degat", -6.0)
		if z < -36.8 and _une("passe"):
			_reprise = Vector3(0, 0.02, -37.4)
			Sons.jouer("impact_coque", -4.0, 1.2)
			joueur.secouer(0.6)
			_pluie(Vector3(0, 2.3, -38.6))
			# deux conduites crèvent à hauteur de poitrine : il faut passer dessous
			_ecran.consigne = "Glisse dessous !"
			for k in 2:
				_jet(Vector3(1.02 - 2.04 * k, 1.28, -40.6 - k * 0.8), Vector3(-1.0 + 2.0 * k, 0, 0), Color("ff9a4a"), 0.34)
			_boucles["fuite"].volume_db = -10.0
		if z < -40.2 and z > -41.9 and not joueur.bas:
			joueur.blesser(9.0, Vector3(0, 0, -44.0))
		if z < -42.2 and _une("fin"):
			_ecran.consigne = ""
			_boucles["fuite"].volume_db = -20.0
			_pluie(Vector3(0.4, 2.3, -43.2))
		if z < -43.6:
			break
	_asseoir()


func _une(n: String) -> bool:
	if _passe.has(n):
		return false
	_passe[n] = true
	return true


func _jet(p: Vector3, d: Vector3, couleur := Color(1.0, 0.82, 0.76), dense := 0.10) -> void:
	var v := CPUParticles3D.new()
	v.mesh = QuadMesh.new()
	v.mesh.size = Vector2(0.5, 0.5)
	var m := _lumineux(couleur, dense, true)
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.albedo_texture = _rond()
	v.material_override = m
	v.amount = 34
	v.lifetime = 0.75
	v.direction = d
	v.spread = 11.0
	v.gravity = Vector3(0, 0.8, 0)
	v.initial_velocity_min = 3.0
	v.initial_velocity_max = 4.6
	v.scale_amount_min = 0.4
	v.scale_amount_max = 1.6
	v.position = p
	add_child(v)


func _pluie(p: Vector3) -> void:
	Etincelles.creer(self, p, Color("ffd9a0"), 46, 6.0, 0.03)
	Sons.jouer("decharge", -10.0, 1.2)


## Trois tirs traversent le couloir de part en part.
func _salve() -> void:
	for i in 3:
		var z := -8.3 - i * 1.05
		var y: float = [1.35, 0.9, 1.6][i]
		var m := CapsuleMesh.new()
		m.radius = 0.09
		m.height = 7.0
		var n := _maille(m, _lumineux(Color("ff5a34")), self, Vector3(-16, y, z - 0.2), Vector3(0, 0, PI / 2.0))
		_maille(_boule(0.3, 7.6), _lumineux(Color("ff7a3a"), 0.4, true), n)
		var w := create_tween()
		w.tween_property(n, "position:x", 18.0, 0.30)
		w.tween_callback(n.queue_free)
		Sons.jouer("tir_pirate", -3.0, 0.7)
		get_tree().create_timer(0.13).timeout.connect(_percer.bind(y, z))
		await _attendre(0.34)


func _boule(r: float, h: float) -> CapsuleMesh:
	var c := CapsuleMesh.new()
	c.radius = r
	c.height = h
	return c


func _percer(y: float, z: float) -> void:
	joueur.secouer(0.22)
	Sons.jouer("choc_coque", -6.0, 1.3)
	for s in [-1.0, 1.0]:
		var p := Vector3(s * 1.045, y, z - 0.2 * (1.0 - s) * 0.5)
		Etincelles.creer(self, p - Vector3(s * 0.1, 0, 0), Color("ffb070"), 26, 6.0, 0.03)
		var q := QuadMesh.new()
		q.size = Vector2(0.5, 0.5)
		var m := _lumineux(Color("ff9a4a"), 1.0, true)
		m.albedo_texture = _rond()
		var n := _maille(q, m, self, p, Vector3(0, -s * PI / 2.0, 0))
		create_tween().tween_property(m, "albedo_color", Color("7a1c08"), 3.5)
		var c := SphereMesh.new()
		c.radius = 0.075
		c.height = 0.02
		_maille(c, _lumineux(Color("0a0608")), n, Vector3(0, 0, 0.004), Vector3(PI / 2.0, 0, 0))
	var l := OmniLight3D.new()
	l.light_color = Color("ff8a4a")
	l.light_energy = 3.0
	l.omni_range = 4.0
	l.position = Vector3(0, y, z)
	add_child(l)
	var w := create_tween()
	w.tween_property(l, "light_energy", 0.0, 0.5)
	w.tween_callback(l.queue_free)


## Leur vaisseau longe la galerie vitrée et arrose les vitres.
func _strafe() -> void:
	_raider.visible = true
	_raider.rotation = Vector3(0, PI + 0.18, -0.35)
	_raider.global_position = Vector3(-26, 2.0, 14)
	var w := create_tween()
	w.tween_method(func(k: float):
		_raider.global_position = Vector3(lerpf(-30.0, -14.5, smoothstep(0.0, 0.45, k)), 1.7 + sin(k * 5.0) * 0.7, joueur.global_position.z + lerpf(16.0, -11.0, k)), 0.0, 1.0, 4.4)
	w.tween_callback(func(): Sons.jouer("survol", 0.0, 1.4))
	w.tween_property(_raider, "global_position", Vector3(-46, 18, -170), 1.9).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	w.tween_callback(func(): _raider.visible = false)
	Sons.jouer("survol", 1.0, 0.9)
	await _attendre(0.9)
	for i in 8:
		if _phase != "course":
			return
		var but := Vector3(-1.12, randf_range(0.9, 1.7), clampf(joueur.global_position.z - randf_range(0.4, 2.6), -23.0, -13.4))
		var o := _raider.global_position + Vector3(2, -0.6, -4)
		var m := _maille(_boule(0.10, 3.0), _lumineux(Color("ff5a34")), self)
		m.look_at_from_position(o, but, Vector3.UP)
		m.rotate_object_local(Vector3.RIGHT, PI / 2.0)
		var t := create_tween()
		t.tween_property(m, "global_position", but, 0.16)
		t.tween_callback(func():
			m.queue_free()
			Etincelles.creer(self, but + Vector3(0.12, 0, 0), Color("bfefff"), 22, 5.0, 0.03)
			_eclat_passant(but + Vector3(0.4, 0, 0), but + Vector3(0.6, 0, 0), 0.12)
			_fendre(but)
			joueur.secouer(0.2)
			Sons.jouer("choc_coque", -8.0, 1.5))
		Sons.jouer("tir_pirate", -6.0, 0.75)
		await _attendre(0.30)


## Une étoile de fêlures sur la vitre.
func _fendre(p: Vector3) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_LINES)
	for i in 13:
		var a := TAU * i / 13.0 + randf() * 0.3
		var o := Vector3.ZERO
		var r := randf_range(0.15, 0.55)
		for k in 3:
			var q := Vector3(0, sin(a), cos(a)) * r * (k + 1) / 3.0 + Vector3(0, randf_range(-0.02, 0.02), randf_range(-0.02, 0.02))
			st.add_vertex(o)
			st.add_vertex(q)
			o = q
	_maille(st.commit(), _lumineux(Color("e8fbff"), 0.8, true), self, Vector3(-1.06, p.y, p.z))


## Le pont deux s'ouvre sur le vide.
func _arracher() -> void:
	Sons.jouer("impact_coque", 4.0, 1.1)
	joueur.secouer(0.9)
	_ecran.teinte = Color("fff3dc")
	_ecran.eclair = 0.5
	_pluie(Vector3(0.9, 1.6, -28.5))
	var w := create_tween().set_parallel()
	w.tween_property(_panneau, "position", _panneau.position + Vector3(30, 5, -14), 1.7).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	w.tween_property(_panneau, "rotation", Vector3(4, 2, 7), 1.7)
	w.chain().tween_callback(func(): _panneau.visible = false)
	_boucles["aspire"].volume_db = 1.0
	_boucles["klaxon"].volume_db = -80.0
	_musique.volume_db = -14.0
	_aspire = 1.0
	joueur.vitesse_base = 2.7
	joueur.vitesse_elan = 0.0
	# ce que le vide emporte
	for i in 26:
		var n: Node3D
		if i % 3 == 0:
			n = _image("facture%d" % (1 + i % 3), Vector3.ZERO, Vector2(0.21, 0.29), Vector3.ZERO)
			(n.material_override as ShaderMaterial).shader = _recto_verso()
		else:
			n = _maille(_cyl(randf_range(0.01, 0.05), randf_range(0.02, 0.2)), _mats["objets"][0], self)
		var z := -28.5 + randf_range(-5, 7) * (0.4 + 0.6 * randf())
		n.position = Vector3(randf_range(-0.9, 0.9), randf_range(0.2, 2.1), z)
		var t := create_tween()
		t.tween_interval(randf() * 2.0)
		t.tween_property(n, "position", Vector3(1.0, randf_range(0.6, 1.5), -28.5 + randf_range(-0.5, 0.5)), 0.42).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		t.tween_property(n, "position", Vector3(16, randf_range(-3, 5), -28.5 + randf_range(-8, 8)), 0.7)
		t.parallel().tween_property(n, "rotation", Vector3(9, 7, 5), 0.7)
		t.tween_callback(n.queue_free)
	Sons.jouer("effort2", -3.0, 0.9)
	_suite(["bo_ysuis", "bo_remarque"])
	await _attendre(3.4)
	_volet.visible = true
	Sons.jouer("claque", 4.0, 0.9)
	create_tween().tween_property(_volet, "position:y", 0.0, 0.16).set_ease(Tween.EASE_IN)
	await _attendre(0.16)
	joueur.secouer(0.6)
	_aspire = 0.0
	joueur.vitesse_base = 5.0
	joueur.vitesse_elan = 0.7
	_boucles["aspire"].volume_db = -80.0
	await _attendre(0.7)
	_boucles["klaxon"].volume_db = -30.0
	_glisser(_musique, "volume_db", -2.0, 0.5)


# ---- 7. Le siège
func _asseoir() -> void:
	_phase = "fin"
	hud.objectif("")
	_ecran.consigne = ""
	joueur.actif = false
	joueur.velocity = Vector3.ZERO
	var p0 := joueur.global_position
	var l0 := joueur._lacet
	var t0 := joueur._tangage
	Sons.jouer("servo", -4.0, 0.9)
	var w := create_tween()
	w.tween_method(func(k: float):
		joueur.global_position = p0.lerp(OEIL - Vector3(0, 1.6 + 0.30 * (1.0 - smoothstep(0.6, 1.0, k)), 0), k)
		joueur.reset_physics_interpolation()
		joueur.orienter(lerp_angle(l0, 0.0, minf(1.0, k * 2.0)), lerpf(t0, -0.12, k)), 0.0, 1.0, 1.15).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	for n in _boucles:
		if n != "halete":
			create_tween().tween_property(_boucles[n], "volume_db", -80.0, 1.6)
	create_tween().tween_property(_boucles["halete"], "pitch_scale", 0.9, 2.0)
	create_tween().tween_property(_musique, "volume_db", -40.0, 1.3)
	await _attendre(1.15)
	Sons.jouer("claque", -4.0, 0.9)
	Sons.jouer("effort3", -4.0, 0.9)
	joueur.secouer(0.12)
	# assis, il reprend son souffle devant la verrière avant de rallumer sa visière
	await _silence()
	await _attendre(0.25)
	Sons.jouer("verrou", -2.0, 1.2)
	await _dire("bo_assis", 0.1)
	_glisser(_ecran, "noir", 1.0, 0.4)
	Sons.jouer("scan", -8.0, 0.7)
	await _attendre(0.45)
	passer()


func passer() -> void:
	if _fini:
		return
	_fini = true
	_dialogue.couper()
	Intro.depart = Intro.ENTREE
	var s: PackedScene = ResourceLoader.load_threaded_get("res://scenes/intro.tscn")
	get_tree().change_scene_to_packed.call_deferred(s)


# ================================================================ chaque image
func _process(dt: float) -> void:
	if _fini:
		return
	_t += dt
	_planete.rotation.y = _t * 0.006
	_lumiere(dt)
	_bras(dt)
	if _phase == "routine":
		_reperer(dt)
	_flotter(dt)
	# l'écrou se balance ; quand on frappe à la coque, il le sent le premier
	var am := 0.05 + 0.5 * float(_passe.get("ecrou", 0.0))
	_ecrou.rotation = Vector3(sin(_t * 2.1) * am, sin(_t * 0.4) * 0.6, cos(_t * 1.7) * am * 0.6) if not _apesanteur else _ecrou.rotation.lerp(Vector3(2.4, 0.5, 0.6), dt * 0.7)
	if _passe.has("ecrou"):
		_passe["ecrou"] = maxf(0.0, _passe["ecrou"] - dt * 0.3)
	if _phase == "course" and _t > _effort:
		if joueur.bas and not _etait_bas or not joueur.au_sol() and joueur.velocity.y > 2.5:
			_effort = _t + 1.3
			Sons.jouer("effort%d" % (1 + randi() % 3), -5.0, randf_range(0.88, 0.96))
	_etait_bas = joueur.bas
	# bruits de pas sur la tôle
	if joueur.actif and joueur.au_sol() and not joueur.bas:
		var k := int(joueur._balancement / PI)
		if k != _pas:
			_pas = k
			Sons.jouer("pas%d" % (1 + randi() % 3), -17.0 if joueur.vitesse_base < 4.0 else -11.0)
	if _phase == "routine" or _phase == "reveil":
		_ecran_courrier.queue_redraw()


func _physics_process(dt: float) -> void:
	if _aspire > 0.0 and joueur.actif:
		# plus on est près du trou, plus il tire
		var d := Vector3(1.0, 0, -28.5) - joueur.global_position
		d.y = 0.0
		var f := clampf(1.4 - d.length() / 4.0, 0.0, 1.0) * _aspire
		joueur.vitesse_base = lerpf(5.0, 2.6, f)
		joueur.velocity.x += 34.0 * f * dt
		joueur.velocity.z += clampf(d.z, -1.0, 1.0) * 16.0 * f * dt
		joueur.secouer(0.10 + 0.12 * f)
		joueur.roulis_libre = lerpf(joueur.roulis_libre, -0.20 * f, dt * 5.0)
	elif not _apesanteur:
		joueur.roulis_libre = lerpf(joueur.roulis_libre, 0.0, dt * 6.0)


func _lumiere(dt: float) -> void:
	var j := _k_jour
	var s := _k_secours
	if _vacille > 0.0:
		s *= 0.84 + 0.16 * sin(_t * 5.2)
		if fmod(_t, 2.9) < 0.12 or fmod(_t, 4.7) < 0.07:
			j = maxf(j, 0.35 * randf())
	_eclairer(j, s * 2.3)
	var z := joueur.global_position.z
	for m in _modules:
		var q: float = m[2]
		var jm := 0.0
		if _phase == "course" or _phase == "fin":
			# quelques néons tiennent encore, mal
			var b := sin(_t * (9.0 + q) + q * 7.0) + sin(_t * 23.0 + q)
			jm = (0.55 if b > 0.6 else 0.10) if int(q) % 3 != 0 else 0.0
		for k in m[0]:
			k.set_shader_parameter("k_jour", jm if m[1] < -3.4 else j)
			k.set_shader_parameter("k_secours", (1.0 + 0.55 * sin(_t * 5.2 + m[1] * 0.45)) if m[1] < -3.4 else s)
	_lum_bras.light_color = Color("ffd9a8").lerp(Color("ff6a4a"), clampf(s, 0.0, 1.0) * 0.8)
	_lum_bras.light_energy = 0.16 + 0.75 * j + 0.75 * s
	if _gyro.visible:
		_gyro.rotation = Vector3(-0.42, _t * 3.4, 0)
		if joueur.global_position.z < -4.2:
			_gyro.position = Vector3(0, 2.2, joueur.global_position.z - 3.0)
	_choses["_feu"].n.light_energy = 1.3 + randf() * 0.8
	_choses["_soleil"].n.visible = _exterieur.visible or _raider.visible


func _bras(_dt: float) -> void:
	if not _poing.visible:
		return
	var a := joueur._balancement
	var vit := minf(1.0, joueur.velocity.length() / 3.0)
	_poing.position = Vector3(cos(a) * 0.008 * vit + 0.085 * _boit, _bras_y + absf(sin(a)) * 0.010 * vit + sin(_t * 1.6) * 0.003 + 0.06 * _boit, 0.10 * _boit)
	_poing.rotation = Vector3(0.30 * _boit, PI, 0.05 * _boit)


## Le repère le plus proche du regard ; on le garde des yeux et l'anneau se remplit.
func _reperer(dt: float) -> void:
	_ecran.repere = {}
	if not joueur.actif:
		_fixe = 0.0
		return
	var cam := joueur.camera
	var o := cam.global_position
	var mieux := ""
	var note := 99.0
	var loin := ""
	var dloin := 99.0
	for n in _choses:
		var c: Dictionary = _choses[n]
		if not c.has("p") or _faits.has(n) or n == "canon" and not (_faits.has("cafe") or _faits.has("courrier")):
			continue
		var d: float = o.distance_to(c.p)
		var a := (-cam.global_basis.z).angle_to(c.p - o)
		if d < 2.0 and a < 0.75 and d + a * 2.0 < note:
			note = d + a * 2.0
			mieux = n
		if a < 1.1 and d < dloin and c.main:
			dloin = d
			loin = n
	if mieux != _vise:
		_fixe = 0.0
	_vise = mieux
	if mieux == "":
		if loin != "" and not cam.is_position_behind(_choses[loin].p):
			_ecran.repere = {"p": cam.unproject_position(_choses[loin].p), "pres": false}
		return
	var ang := (-cam.global_basis.z).angle_to(_choses[mieux].p - o)
	_fixe = _fixe + dt if ang < 0.34 and not _dialogue.occupe() else maxf(0.0, _fixe - dt * 2.0)
	_ecran.repere = {"p": cam.unproject_position(_choses[mieux].p), "pres": true, "texte": _choses[mieux].texte, "avance": clampf(_fixe / 1.3, 0.0, 1.0)}
	if _fixe >= 1.3 or Input.is_action_just_pressed("scanner"):
		agir()


func _flotter(dt: float) -> void:
	if _apesanteur:
		# Soren dérive ; le joystick le pousse un peu, il rebondit doucement sur les murs
		var w := joueur._souhait()
		_derive += w * 0.9 * dt
		_derive *= exp(-0.12 * dt)
		var p := joueur.global_position + _derive * dt
		if absf(p.x) > 1.5:
			_derive.x *= -0.5
			p.x = clampf(p.x, -1.5, 1.5)
		if p.y > 0.62 or p.y < 0.05:
			_derive.y *= -0.45
			p.y = clampf(p.y, 0.05, 0.62)
		if p.z > 2.3 or p.z < -2.2:
			_derive.z *= -0.5
			p.z = clampf(p.z, -2.2, 2.3)
		joueur.global_position = p
		joueur.reset_physics_interpolation()
		joueur.roulis_libre = lerpf(joueur.roulis_libre, sin(_t * 0.37) * 0.42, dt * 0.8)
	for f in _flottants:
		var n: Node3D = f[0]
		if not is_instance_valid(n):
			continue
		var v: Vector3 = f[1]
		if not _apesanteur:
			if v == Vector3.ZERO:
				continue
			v.y -= 13.0 * dt
		var p := n.position + v * dt
		if absf(p.x) > 2.45:
			v.x *= -0.6
			p.x = clampf(p.x, -2.45, 2.45)
		if p.z > 3.05 or p.z < -3.05:
			v.z *= -0.6
			p.z = clampf(p.z, -3.05, 3.05)
		if p.y > 2.38:
			v.y = -absf(v.y) * 0.6
			p.y = 2.38
		if p.y < f[3]:
			p.y = f[3]
			v.y = absf(v.y) * 0.4
			if not _apesanteur:
				v = Vector3.ZERO
				if n.mesh is QuadMesh:
					n.rotation = Vector3(-PI / 2.0, randf() * TAU, 0)
				elif n.mesh is SphereMesh:
					n.scale = Vector3(2.6, 0.08, 2.6)
		n.position = p
		n.rotation += f[2] * dt * (1.0 if _apesanteur else 2.0 if v != Vector3.ZERO else 0.0)
		if n.mesh is SphereMesh and _apesanteur:
			n.scale = Vector3(1.0 + 0.12 * sin(_t * 6.0 + p.x * 9.0), 1.0 + 0.12 * sin(_t * 6.0 + 2.0 + p.x * 9.0), 1.0 + 0.12 * sin(_t * 6.0 + 4.0 + p.x * 9.0))
		f[1] = v
	if not _apesanteur and _phase == "course" and not _passe.has("boites"):
		_passe["boites"] = true
		for b in _boites:
			b.gravity_scale = 1.0


func _dessiner_courrier() -> void:
	var o := _ecran_courrier
	var f := o.get_theme_default_font()
	var s := o.size
	var or_ := Color("f4e26a")
	var rouge := Color("ff7a59")
	var bleu := Color("8fe9ff")
	o.draw_rect(Rect2(Vector2.ZERO, s), Color("06181d"))
	if _courrier < 3:
		o.draw_rect(Rect2(0, 0, s.x, 46), Color("0d3038"))
		o.draw_string(f, Vector2(20, 33), "COURRIER", HORIZONTAL_ALIGNMENT_LEFT, -1, 26, bleu)
		o.draw_string(f, Vector2(0, 33), "%d non lus" % (3 if _courrier < 2 else 0), HORIZONTAL_ALIGNMENT_RIGHT, s.x - 20, 22, rouge)
	if _courrier < 2:
		var l := [["Port de la Péninsule", "DERNIER AVIS", "8 200"], ["Carburants Oldo", "Dernier avis (bis)", "19 400"], ["Assurances du Large", "Ultime dernier avis", "13 600"]]
		for i in 3:
			var y := 62 + i * 78
			o.draw_rect(Rect2(14, y, s.x - 28, 68), Color("0d3038") if i != int(_t * 1.5) % 3 or _courrier == 0 else Color("1a4a52"))
			o.draw_string(f, Vector2(28, y + 29), l[i][0], HORIZONTAL_ALIGNMENT_LEFT, -1, 24, or_)
			o.draw_string(f, Vector2(28, y + 56), l[i][1], HORIZONTAL_ALIGNMENT_LEFT, -1, 19, rouge)
			o.draw_string(f, Vector2(0, y + 42), l[i][2], HORIZONTAL_ALIGNMENT_RIGHT, s.x - 30, 27, Color.WHITE)
		if fmod(_t, 1.0) < 0.55:
			o.draw_circle(Vector2(s.x - 26, 316), 6, rouge)
	elif _courrier == 2:
		o.draw_string(f, Vector2(0, 170), "3 messages effacés.", HORIZONTAL_ALIGNMENT_CENTER, s.x, 30, or_)
		o.draw_string(f, Vector2(0, 212), "Ils reviendront.", HORIZONTAL_ALIGNMENT_CENTER, s.x, 20, bleu)
	else:
		# la prime du jour : le vaisseau que l'on va croiser
		o.draw_texture_rect(_texture("avis_ecran"), Rect2(Vector2.ZERO, s), false)
