class_name CanonBras
extends Node3D
## Le canon-bras vu par Soren : recul et ballant à ressorts, pinces, bobines, volets, boule de charge et éclair de bouche.
## Rien n'est une animation enregistrée : tout réagit à la visée, à la course, aux tirs et à ce que tiennent les pinces.

const OR := Color(1.0, 0.74, 0.28)
const VIOLET := Color(0.66, 0.46, 1.0)
const GEL := Color(0.36, 0.86, 1.0)
const ROUGE := Color(1.0, 0.26, 0.10)
const BLANC := Color(1.0, 0.92, 0.70)      # la Fusion : du métal chauffé à blanc
const BRAISE := Color(1.0, 0.46, 0.18)      # le Percuteur
const JADE := Color(0.36, 1.0, 0.62)
const FORCES := {"normal": 1.0, "charge": 2.7, "eclats": 2.0, "eclats_forts": 2.8, "frein": 1.7, "percuteur": 3.0, "percuteur_fort": 4.0, "ricochet": 1.3, "ricochet_fort": 2.4, "fusion": 0.9, "fusion_forte": 2.0, "lancer": 1.8}
const BOUCHE := Vector3(0, 0, -0.385)         # là où la boule grossit, entre les pinces
const POUSSIERES := 40
@onready var j: Joueur = owner
var _an: AnimeOs
var _doigts: Array = []
var _energie: ShaderMaterial
var _pos := Ressort.new(250.0, 19.0)
var _rot := Ressort.new(215.0, 16.0)
var _fut := Ressort.new(780.0, 30.0)
var _bob := Vector3.ZERO
var _vit_bob := 2.0
var _debit := 0.0
var _chaleur := 0.0
var _volet := 0.0
var _tour := 0.0
var _tour_but := 0.0
var _lac := 0.0
var _tan := 0.0
var _v_avant := Vector3.ZERO
var _arme := "normal"
var _teinte := OR
var _plein := false
var _souffle := 0.0
var _port := 0.0
var _baisse := 0.0
var _flash: MeshInstance3D
var _langue: MeshInstance3D
var _onde: MeshInstance3D
var _t_flash := 1.0
var _t_onde := 1.0
var _d_flash := 0.06
var _boule: MeshInstance3D
var _halo: MeshInstance3D
var _arcs: MeshInstance3D
var _trait := ImmediateMesh.new()
var _t_arc := 0.0
var _mm: MultiMesh
var _poussiere: MultiMeshInstance3D
var _phase := PackedFloat32Array()


class Ressort:
	var x := Vector3.ZERO
	var v := Vector3.ZERO
	var k := 200.0
	var c := 16.0

	func _init(raideur: float, amorti: float) -> void:
		k = raideur
		c = amorti

	func pas(dt: float) -> Vector3:
		var n := clampi(ceili(dt / 0.007), 1, 12)
		var h := minf(dt, 0.08) / n
		for i in n:
			v += (-k * x - c * v) * h
			x += v * h
		return x


class Doigt:
	var a := ""
	var b := ""
	var axe := Vector3.RIGHT
	var x := 0.0                                # ouverture de la phalange du fond
	var y := 0.0                                # et de celle du bout
	var vx := 0.0
	var vy := 0.0
	var bout := Vector3.ZERO


func _ready() -> void:
	_an = AnimeOs.new($Modele)
	$Noyau.visible = false
	$Noyau.position = Vector3(0, 0, -0.30)
	_energie = ShaderMaterial.new()
	_energie.shader = load("res://shaders/energie.gdshader")
	for m in $Modele.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var q: Material = m.mesh.surface_get_material(i)
			if q and q.resource_name.ends_with("_lum"):
				m.set_surface_override_material(i, _energie)
	for i in 3:
		var t := deg_to_rad(90.0 + 120.0 * i)
		var d := Doigt.new()
		d.a = "pinceA%d" % (i + 1)
		d.b = "pinceB%d" % (i + 1)
		d.axe = Vector3(sin(t), -cos(t), 0)
		d.bout = _an.sq.get_bone_global_rest(_an.os[d.b]).affine_inverse() * Vector3(cos(t) * 0.080, sin(t) * 0.080, -0.570)
		_doigts.append(d)
	_flash = Effets.carre(0, true)
	_flash.position = Vector3(0, 0, -0.335)
	_halo = Effets.carre(2, true)
	_halo.position = BOUCHE
	_onde = Effets.carre(1, false)
	_onde.position = Vector3(0, 0, -0.37)
	_langue = MeshInstance3D.new()
	_langue.mesh = Projectile.fuseau()
	_langue.material_override = Projectile.plasma("normal").duplicate()
	_boule = MeshInstance3D.new()
	_boule.mesh = SphereMesh.new()
	_boule.mesh.radius = 1.0
	_boule.mesh.height = 2.0
	_boule.mesh.radial_segments = 28
	_boule.mesh.rings = 14
	_boule.material_override = ShaderMaterial.new()
	_boule.material_override.shader = load("res://shaders/boule.gdshader")
	_boule.position = BOUCHE
	_arcs = MeshInstance3D.new()
	_arcs.mesh = _trait
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.disable_fog = true
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.vertex_color_use_as_albedo = true
	m.vertex_color_is_srgb = true
	_arcs.material_override = m
	_mm = MultiMesh.new()
	_mm.transform_format = MultiMesh.TRANSFORM_3D
	_mm.use_colors = true
	var p := BoxMesh.new()
	p.size = Vector3(0.0034, 0.0034, 0.040)
	_mm.mesh = p
	_mm.instance_count = POUSSIERES
	_poussiere = MultiMeshInstance3D.new()
	_poussiere.multimesh = _mm
	_poussiere.material_override = m
	_poussiere.custom_aabb = AABB(Vector3(-1, -1, -2), Vector3(2, 2, 3))
	for i in POUSSIERES:
		_phase.append(randf())
	for n in [_flash, _halo, _onde, _langue, _boule, _arcs, _poussiere]:
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.visible = false
		add_child(n)


func bouche() -> Vector3:
	return $Noyau.global_position


## Un tir part : genre comme pour les projectiles, ou « lancer » quand les pinces jettent un objet.
func tir(genre: String) -> void:
	var g: float = FORCES[genre]
	var teinte := GEL if genre == "frein" else VIOLET if genre.begins_with("eclats") else BRAISE if genre.begins_with("percuteur") else JADE if genre.begins_with("ricochet") else BLANC if genre.begins_with("fusion") else OR
	_pos.v += Vector3(randf_range(-0.3, 0.3), 0.30, 2.0) * g
	_rot.v += Vector3(2.4, randf_range(-0.8, 0.8), randf_range(-2.4, 2.4)) * g
	_fut.v.z += 1.25 * g
	_chaleur = minf(1.0, _chaleur + (0.06 if genre == "normal" else 0.55))
	_vit_bob += 6.0 * g
	for d: Doigt in _doigts:
		d.vx += randf_range(3.0, 5.0) * minf(g, 2.0)
		d.vy += randf_range(3.0, 6.0) * minf(g, 2.0)
	if genre == "lancer":
		return
	_t_flash = 0.0
	_d_flash = 0.055 + 0.022 * g
	_flash.scale = Vector3.ONE * (0.42 + 0.24 * g) * randf_range(0.85, 1.15)
	var v := Vector3(teinte.r, teinte.g, teinte.b)
	for n in [_flash, _onde]:
		n.material_override.set_shader_parameter("teinte", v)
		n.material_override.set_shader_parameter("graine", randf())
	_langue.material_override.set_shader_parameter("teinte", v)
	_langue.material_override.set_shader_parameter("graine", randf() * 9.0)
	var l := (0.26 + 0.13 * g) * randf_range(0.85, 1.2)
	_langue.transform = Transform3D(Basis(Vector3.RIGHT * (0.030 + 0.014 * g), Vector3.BACK * -1.0 * l, Vector3.UP * (0.030 + 0.014 * g)), Vector3(0, 0, -0.30 - l * 0.40))
	if g > 1.5:
		_t_onde = 0.0
		_onde.scale = Vector3.ONE * 0.24 * g
	var e := Effets.ici(self)
	var b := j.camera.global_basis
	var p := to_global(Vector3(0, 0, -0.36))
	e.gerbe(p, -b.z, teinte.lightened(0.12), 8 if g < 1.5 else 24, 5.0 + 3.5 * g, 24.0 + 5.0 * g, 0.014 + 0.002 * g, 0.28 + 0.07 * g)
	e.eclairer(p - b.z * 0.4, teinte, 0.9 * g, 5.0 + 2.2 * g)
	if g > 1.5:
		e.fumee(p, -b.z + Vector3(0, 0.3, 0), 6, 0.16, 1.3, 0.9)
	if genre == "charge" or genre.begins_with("percuteur"):
		# la cellule vidée saute de la chambre et rebondit par terre
		e.douille(to_global(Vector3(0.10, 0.02, -0.26)), b * Vector3(randf_range(0.7, 1.1), randf_range(1.5, 1.9), randf_range(-1.9, -1.3)) + j.velocity * 0.8, teinte)


## Trop chaud : tout s'ouvre et crache de la vapeur, le bras tombe un peu.
func surchauffer() -> void:
	_chaleur = 1.0
	_pos.v += Vector3(0, -0.5, 1.4)
	_rot.v += Vector3(-3.0, randf_range(-1, 1), 3.0)
	for d: Doigt in _doigts:
		d.vx += 9.0
		d.vy += 7.0
	var e := Effets.ici(self)
	for c in [-0.10, 0.10]:
		e.fumee(to_global(Vector3(c, 0.13, 0.02)), j.camera.global_basis * Vector3(signf(c) * 0.9, 1, 0), 7, 0.16, 1.4, 1.2)
	e.eclairer(to_global(BOUCHE), Color(1.0, 0.35, 0.12), 1.6, 6.0)


## Les pinces claquent : prise, changement d'arme.
func claquer() -> void:
	for d: Doigt in _doigts:
		d.vx -= 5.0
		d.vy -= 5.0
	_rot.v += Vector3(-1.0, 0, 2.5)


## Appelé à chaque image par le joueur, avec la place de repos du bras.
func animer(dt: float, place: Vector3, angle: Vector3) -> void:
	dt = minf(dt, 0.1)
	if j.arme != _arme:
		_arme = j.arme
		_tour_but += TAU / 3.0
		claquer()
	var c := j.charge if j.tenu == null else 0.0
	# --- ballant : le bras a du poids, il traîne derrière la visée et tasse à la réception
	var dl := wrapf(j._lacet - _lac, -PI, PI)
	var dt_ := j._tangage - _tan
	_lac = j._lacet
	_tan = j._tangage
	var poids := 1.8 if j.tenu else 1.0
	_rot.v += Vector3(clampf(-dt_, -0.2, 0.2) * 9.0, clampf(-dl, -0.25, 0.25) * 9.0, clampf(dl, -0.25, 0.25) * 6.0) * poids
	_pos.v += Vector3(clampf(dl, -0.25, 0.25) * 1.1, clampf(-dt_, -0.2, 0.2) * 0.9, 0) * poids
	var acc := j.camera.global_basis.inverse() * (j.velocity - _v_avant)
	_v_avant = j.velocity
	_pos.v += Vector3(clampf(-acc.x, -6, 6) * 0.020, clampf(-acc.y, -9, 9) * 0.045, clampf(-acc.z, -6, 6) * 0.020)
	# --- charge : le bras tremble de plus en plus
	if c > 0.0:
		_pos.v += Vector3(randfn(0, 1), randfn(0, 1), randfn(0, 1)) * c * c * 2.4 * sqrt(dt)
		_rot.v += Vector3(randfn(0, 1), randfn(0, 1), randfn(0, 1)) * c * c * 9.0 * sqrt(dt)
	var x := _pos.pas(dt)
	var r := _rot.pas(dt)
	# une prise encombre : le bras s'écarte et s'allonge pour dégager la vue
	_port = move_toward(_port, 1.0 if j.tenu else 0.0, dt * 4.5)
	place += Vector3(0.10, -0.07, -0.16) * smoothstep(0.0, 1.0, _port)
	_baisse = move_toward(_baisse, 1.0 if j.surchauffe else 0.0, dt * 4.0)
	place += Vector3(0.02, -0.055, 0.03) * smoothstep(0.0, 1.0, _baisse)
	angle += Vector3(-0.16, 0, 0.10) * smoothstep(0.0, 1.0, _baisse)
	position = place + x.clamp(Vector3(-0.12, -0.14, -0.10), Vector3(0.12, 0.12, 0.24)) + Vector3(0, 0, 0.035 * c)
	rotation = angle + r.clamp(Vector3.ONE * -0.55, Vector3.ONE * 0.55)
	# --- fût, bobines, volets
	var f := clampf(_fut.pas(dt).z, -0.006, 0.046)
	_tour = lerpf(_tour, _tour_but, 1.0 - exp(-11.0 * dt))
	_glisser_os("fut", Vector3(0, 0, f + 0.010 * c))
	_an.fixer("fut", Quaternion(Vector3.BACK, _tour))
	_vit_bob += ((1.4 + 34.0 * c * c + 5.0 * _chaleur) - _vit_bob) * (1.0 - exp(-(5.0 if c > 0.0 else 1.5) * dt))
	_bob += Vector3(1.0, -0.8, 1.25) * _vit_bob * dt
	for i in 3:
		_an.fixer("bobine%d" % (i + 1), Quaternion(Vector3.BACK, _bob[i]))
	_chaleur = maxf(j.chaleur, _chaleur - dt * 0.30)
	var vo := clampf(maxf(c * 1.1, (_chaleur - 0.30) * 2.2), 0.0, 1.0)
	if vo < 0.05 and _volet > 0.4 and _souffle <= 0.0:
		_souffle = 0.35
	_volet = move_toward(_volet, vo, dt * (7.0 if vo > _volet else 2.2))
	_an.fixer("voletD", Quaternion(Vector3(-sin(deg_to_rad(48)), cos(deg_to_rad(48)), 0), _volet * 0.62))
	_an.fixer("voletG", Quaternion(Vector3(-sin(deg_to_rad(132)), cos(deg_to_rad(132)), 0), _volet * 0.62))
	if _chaleur > 0.45 and c <= 0.0:
		_souffle -= dt
		if _souffle <= 0.0:
			_souffle = 0.28 if not j.surchauffe else 0.09
			var cote := 0.10 if randf() < 0.5 else -0.10
			Effets.ici(self).fumee(to_global(Vector3(cote, 0.13, 0.02)), j.camera.global_basis * Vector3(signf(cote) * 0.5, 1, 0), 2, 0.09, 0.9, 0.7)
	_pincer(dt, c)
	# --- énergie : la couleur suit l'arme
	# plus il chauffe, plus il rougit
	_teinte = _teinte.lerp((VIOLET if _arme == "eclats" else BRAISE if _arme == "percuteur" else JADE if _arme == "ricochet" else BLANC if _arme == "fusion" else OR).lerp(ROUGE, 0.85 * smoothstep(0.62, 0.95, j.chaleur)), 1.0 - exp(-9.0 * dt))
	_debit += dt * (0.6 + 3.2 * c + 1.5 * _chaleur)
	var ec := maxf(0.0, 1.0 - _t_flash / 0.18)
	var bat := 0.06 * sin(Time.get_ticks_msec() * 0.0032)
	_energie.set_shader_parameter("teinte", Vector3(_teinte.r, _teinte.g, _teinte.b))
	_energie.set_shader_parameter("force", 0.30 + bat + 0.95 * c + 0.25 * _chaleur + 0.6 * ec)
	_energie.set_shader_parameter("debit", _debit)
	_eclairs(dt, c)


## Déplace un os dans les axes du modèle, par rapport à sa place de repos.
func _glisser_os(n: String, d: Vector3) -> void:
	var i: int = _an.os[n]
	var p := _an.sq.get_bone_parent(i)
	var b := _an.sq.get_bone_global_rest(p).basis if p >= 0 else Basis()
	_an.sq.set_bone_pose_position(i, _an.sq.get_bone_rest(i).origin + b.inverse() * d)


func _pincer(dt: float, c: float) -> void:
	var ax := 0.0
	var by := 0.0
	var k := 260.0
	if j.tenu:
		# les doigts s'écartent selon la taille de la prise, et serrent
		ax = clampf(j.tenu.rayon * 2.6, 0.30, 0.85)
		by = -0.18
		k = 420.0
	elif j.objet_vise:
		ax = 0.42
		by = 0.30
	elif j.surchauffe:
		ax = 0.62
		by = 0.42
	elif c > 0.0:
		ax = 0.16 + 0.46 * c
		by = 0.34 * c
	elif j.scan:
		ax = -0.10
		by = -0.25
	var t := Time.get_ticks_msec() * 0.001
	for i in 3:
		var d: Doigt = _doigts[i]
		var fin := sin(t * 1.1 + i * 2.1) * 0.02 + c * c * sin(t * 57.0 + i * 1.7) * 0.030
		var n := clampi(ceili(dt / 0.008), 1, 12)
		var h := dt / n
		for q in n:
			d.vx += ((ax + fin - d.x) * k - d.vx * 21.0) * h
			d.vy += ((by + fin - d.y) * k * 0.9 - d.vy * 18.0) * h
			d.x += d.vx * h
			d.y += d.vy * h
		d.x = clampf(d.x, -0.30, 1.05)
		d.y = clampf(d.y, -0.55, 0.80)
		_an.fixer(d.a, Quaternion(d.axe, d.x))
		_an.fixer(d.b, Quaternion(d.axe, d.y))


func _eclairs(dt: float, c: float) -> void:
	_t_flash += dt
	_t_onde += dt
	var a := _t_flash / _d_flash
	_flash.visible = a < 1.0
	_langue.visible = a < 0.8
	if a < 1.0:
		_flash.material_override.set_shader_parameter("age", a)
		_langue.material_override.set_shader_parameter("vie", 1.0 - a)
	var o := _t_onde / 0.24
	_onde.visible = o < 1.0
	if o < 1.0:
		_onde.material_override.set_shader_parameter("age", o)
	# --- boule de charge
	var en := c > 0.02
	_boule.visible = en
	_halo.visible = en
	_poussiere.visible = en
	_arcs.visible = c > 0.22
	if not en:
		_plein = false
		return
	var v := Vector3(_teinte.r, _teinte.g, _teinte.b)
	var t := Time.get_ticks_msec() * 0.001
	var r := (0.014 + 0.066 * smoothstep(0.0, 1.0, c)) * (1.0 + 0.10 * c * sin(t * 31.0))
	_boule.scale = Vector3.ONE * r
	_boule.rotation += Vector3(1.3, 2.1, 0.7) * dt * (1.0 + 3.0 * c)
	_boule.material_override.set_shader_parameter("teinte", v)
	_boule.material_override.set_shader_parameter("force", 0.62 + 0.22 * c)
	_boule.material_override.set_shader_parameter("bouillon", 0.12 + 0.30 * c)
	_halo.scale = Vector3.ONE * (0.12 + 0.52 * c) * (1.0 + 0.06 * sin(t * 23.0))
	_halo.material_override.set_shader_parameter("teinte", v)
	_halo.material_override.set_shader_parameter("force", 0.22 + 0.20 * c)
	# --- poussières aspirées en spirale vers la boule
	for i in POUSSIERES:
		var u := fposmod(_phase[i] + t * (0.75 + 0.6 * _phase[(i * 7) % POUSSIERES]) * (0.7 + 0.9 * c), 1.0)
		var ang := _phase[(i * 5) % POUSSIERES] * TAU + u * u * 5.0
		var ray := 0.36 * pow(1.0 - u, 1.35) + r * 0.5
		var p := BOUCHE + Vector3(cos(ang) * ray, sin(ang) * ray, -0.22 * (1.0 - u) * sin(_phase[i] * 9.0))
		var vers := (BOUCHE - p).normalized()
		var e := smoothstep(0.0, 0.25, u) * (0.5 + 0.8 * c)
		_mm.set_instance_transform(i, Transform3D(Basis.looking_at(vers, Vector3.UP if absf(vers.y) < 0.95 else Vector3.RIGHT).scaled_local(Vector3(e, e, e * (0.5 + 1.6 * u))), p))
		_mm.set_instance_color(i, Color(_teinte.r * 0.62, _teinte.g * 0.52, _teinte.b * 0.62).lerp(Color.WHITE, u * u * u * 0.6) * smoothstep(1.0, 0.86, u))
	# --- arcs entre les pinces et la boule
	_t_arc -= dt
	if c > 0.22 and _t_arc <= 0.0:
		_t_arc = 0.035
		_dessiner_arcs(r, c)
	if c >= 1.0 and not _plein:
		_plein = true
		_t_onde = 0.0
		_onde.scale = Vector3.ONE * 0.42
		_onde.material_override.set_shader_parameter("teinte", v)
		_rot.v += Vector3(1.2, 0, 1.6)
	Effets.ici(self).eclairer(to_global(BOUCHE), _teinte, 0.10 + 0.55 * c * c, 4.0 + 3.0 * c)


func _dessiner_arcs(r: float, c: float) -> void:
	_trait.clear_surfaces()
	_trait.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	var rep := global_transform.affine_inverse() * _an.sq.global_transform
	for d: Doigt in _doigts:
		if randf() > 0.35 + 0.65 * c:
			continue
		var a: Vector3 = rep * _an.sq.get_bone_global_pose(_an.os[d.b]) * d.bout
		var b := BOUCHE + (a - BOUCHE).normalized() * r * 0.8
		var avant := a
		var cote := (b - a).cross(Vector3.BACK).normalized()
		for i in range(1, 6):
			var u := i / 5.0
			var p := a.lerp(b, u) + (cote * randf_range(-1, 1) + Vector3(0, 0, randf_range(-1, 1))) * 0.020 * sin(u * PI)
			var l := ((p - avant).cross(Vector3.BACK)).normalized() * 0.0034 * (0.6 + 0.6 * c)
			for q in [avant - l, avant + l, p + l, avant - l, p + l, p - l]:
				_trait.surface_set_color(_teinte.lerp(Color.WHITE, 0.35))
				_trait.surface_add_vertex(q)
			avant = p
	# au moins un triangle : une surface vide est refusée
	for q in 3:
		_trait.surface_set_color(Color.BLACK)
		_trait.surface_add_vertex(BOUCHE)
	_trait.surface_end()
