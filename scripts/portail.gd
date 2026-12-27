class_name Portail
extends Node3D
## Un passage oumé. Le canon tire un bloc, il s'accroche à la pierre claire, ses huit pierres s'écartent en couronne,
## et l'iris s'ouvre dès que l'autre passage est posé. L'ouverture est ronde, avec un seuil plat en bas.
## La vue vient d'une caméra posée derrière l'autre ouverture, dont le cadre épouse exactement la fenêtre.

const RAYON := 1.4
const CENTRE := Vector2(0, -0.15)     # le milieu du rond ; l'origine du portail est au milieu de TAILLE
const TAILLE := Vector2(2.8, 2.5)
const COURONNE := 0.27                # largeur des pierres autour
const PLI := 0.17                     # taille du bloc, repliée, par rapport à la couronne ouverte
const FENETRE := 1 << 15              # ce que seul Soren voit : la vue
const REFLET := 1 << 16               # ce que seules les vues montrent : un voile, et le corps de Soren
const DEMI_TOUR := Transform3D(Basis(Vector3(-1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, -1)), Vector3.ZERO)

static var _pierres: Array[ArrayMesh] = []
static var _filets: Array[ArrayMesh] = []

var autre: Portail
var dalle: DallePortail
var ouvert := false
var teinte := Color.WHITE
var iris := 0.0                       # 0 fermé, 1 grand ouvert
var usure := 0.0                      # part des passages déjà pris : l'iris se resserre un peu
var _pose := 0.0                      # 0 le bloc replié, 1 la couronne en place
var _t := 0.0
var _vue: SubViewport
var _oeil: Camera3D
var _mat: ShaderMaterial
var _voile: ShaderMaterial
var _fenetres: Array[MeshInstance3D] = []
var _bloc: Node3D
var _allume: StandardMaterial3D
var _eteint: StandardMaterial3D
var _lumiere: OmniLight3D


func preparer(c: Color) -> void:
	teinte = c
	_vue = SubViewport.new()
	_vue.size = Vector2i(560, 500)
	_vue.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_vue.positional_shadow_atlas_size = 0
	_vue.msaa_3d = Viewport.MSAA_DISABLED
	add_child(_vue)
	_oeil = Camera3D.new()
	_oeil.top_level = true
	_vue.add_child(_oeil)
	for k in 2:
		var m := MeshInstance3D.new()
		m.mesh = QuadMesh.new()
		m.mesh.size = TAILLE
		m.position.z = 0.02
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.layers = FENETRE if k == 0 else REFLET
		var s := ShaderMaterial.new()
		s.shader = load("res://shaders/portail.gdshader")
		s.set_shader_parameter("teinte", Vector3(c.r, c.g, c.b))
		s.set_shader_parameter("taille", TAILLE)
		s.set_shader_parameter("centre", CENTRE)
		s.set_shader_parameter("rayon", RAYON)
		s.set_shader_parameter("vue", _vue.get_texture())
		m.material_override = s
		add_child(m)
		_fenetres.append(m)
		if k == 0:
			_mat = s
		else:
			_voile = s
	_allume = _lueur(c)
	_eteint = _lueur(Color(0.17, 0.20, 0.28))
	_bloc = bloc(c)
	_bloc.position = Vector3(CENTRE.x, CENTRE.y, 0)
	add_child(_bloc)
	_lumiere = OmniLight3D.new()
	_lumiere.light_color = c
	_lumiere.omni_range = 5.0
	_lumiere.position.z = 0.9
	_lumiere.shadow_enabled = false
	add_child(_lumiere)
	visible = false


static func _lueur(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = c
	return m


## Le bloc de passage, replié : huit pierres serrées autour d'un noyau. C'est la munition, l'objet qu'on ramasse, et la couronne.
static func bloc(c: Color) -> Node3D:
	if _pierres.is_empty():
		for i in 8:
			_pierres.append(_pierre(i))
			_filets.append(_filet(i))
	var n := Node3D.new()
	for i in 8:
		var m := MeshInstance3D.new()
		m.mesh = _pierres[i]
		m.material_override = Bloc.materiau(Bloc.Matiere.SOMBRE)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var f := MeshInstance3D.new()
		f.mesh = _filets[i]
		f.material_override = _lueur(c)
		f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.add_child(f)
		n.add_child(m)
	# au milieu, un moyeu de lumière et son noyau : ils rentrent quand la couronne s'ouvre
	var o := MeshInstance3D.new()
	o.mesh = CylinderMesh.new()
	o.mesh.top_radius = 0.20
	o.mesh.bottom_radius = 0.20
	o.mesh.height = 0.27
	o.mesh.radial_segments = 8
	o.mesh.rings = 1
	o.position.z = 0.11
	o.rotation.x = PI * 0.5
	o.material_override = _lueur(c.darkened(0.18))
	o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var y := MeshInstance3D.new()
	y.mesh = SphereMesh.new()                 # huit faces : un octaèdre
	y.mesh.radial_segments = 4
	y.mesh.rings = 1
	y.mesh.radius = 0.15
	y.mesh.height = 0.44
	y.material_override = _lueur(c.lightened(0.6))
	y.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	o.add_child(y)
	n.add_child(o)
	deplier(n, 0.0)
	return n


## k de 0 (replié) à 1 (couronne ouverte) : les pierres partent l'une après l'autre, en tournant.
static func deplier(n: Node3D, k: float) -> void:
	for i in 8:
		var e := clampf(k * 1.4 - i * 0.05, 0.0, 1.0)
		var u := e - 1.0
		e = 1.0 + 2.2 * u * u * u + 1.2 * u * u      # dépasse un peu, puis se cale
		var g := lerpf(PLI, 1.0, e)
		n.get_child(i).transform = Transform3D(Basis(Vector3.BACK, (1.0 - e) * 1.5) * Basis.from_scale(Vector3(g, g, lerpf(1.25, 1.0, e))), Vector3.ZERO)
	n.get_child(8).scale = Vector3.ONE * maxf(0.001, 1.0 - k * 2.2)


## Les bornes d'une pierre de la couronne, en angle. La huitième est le seuil, tout droit.
static func _bornes(i: int, jeu: float) -> Vector2:
	var bas := asin((-TAILLE.y * 0.5 - CENTRE.y) / RAYON)
	var pas := (PI - 2.0 * bas) / 7.0
	return Vector2(bas + pas * i + jeu, bas + pas * (i + 1) - jeu)


## Une bande qui suit la couronne : profil = [écart au bord de l'ouverture, hauteur].
static func _bande(i: int, profil: Array, jeu: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rangs := []
	var n := 6 if i < 7 else 1
	for q in n + 1:
		var l := []
		for e in profil:
			if i < 7:
				var b := _bornes(i, jeu)
				var a := lerpf(b.x, b.y, float(q) / n)
				l.append(Vector3(cos(a) * (RAYON + e[0]), sin(a) * (RAYON + e[0]), e[1]))
			else:
				var b := _bornes(0, 0.0).x
				var x: float = cos(b) * RAYON + 0.12 - jeu * 1.5
				l.append(Vector3(lerpf(-x, x, float(q) / n), sin(b) * RAYON - e[0], e[1]))
		rangs.append(l)
	var faces := []
	for q in n:
		for k in profil.size() - 1:
			faces.append([k, rangs[q][k], rangs[q + 1][k], rangs[q + 1][k + 1], rangs[q][k + 1]])
	for t in faces:
		for v in [1, 2, 3, 1, 3, 4]:
			st.set_smooth_group(t[0])
			st.add_vertex(t[v])
	# les deux bouts
	if profil.size() > 2:
		for bout in 2:
			var l: Array = rangs[0 if bout == 0 else n]
			for k in range(1, profil.size() - 2):
				for v in ([0, k + 1, k] if bout == 0 else [0, k, k + 1]):
					st.set_smooth_group(20 + bout)
					st.add_vertex(l[v])
	st.generate_normals()
	return st.commit()


static func _pierre(i: int) -> ArrayMesh:
	return _bande(i, [[-0.02, 0.0], [-0.02, 0.13], [0.03, 0.18], [COURONNE - 0.08, 0.18], [COURONNE, 0.11], [COURONNE, 0.0], [-0.02, 0.0]], 0.012)


static func _filet(i: int) -> ArrayMesh:
	return _bande(i, [[0.075, 0.184], [0.145, 0.184]], 0.07)


func ouvrir(d: DallePortail, t: Transform3D) -> void:
	fermer()
	dalle = d
	dalle.portails.append(self)
	global_transform = t
	ouvert = true
	visible = true
	_pose = 0.0
	iris = 0.0


func fermer() -> void:
	if dalle:
		dalle.portails.erase(self)
	dalle = null
	ouvert = false


## p, dans le repère du portail, est-il dans l'ouverture ?
func dedans(p: Vector3, marge := 0.0) -> bool:
	return p.y > -TAILLE.y * 0.5 + marge and (Vector2(p.x, p.y) - CENTRE).length() < RAYON - marge


## Pareil pour l'œil de Soren, avec de l'indulgence : en sautant dans un mur, il peut arriver un peu trop haut.
func accueille(p: Vector3, marge := 0.0) -> bool:
	if absf(global_basis.z.y) < 0.7 and p.y > 1.0 and p.y < 1.65:
		p.y = 1.0
	return dedans(p, marge)


## Ce qui fait passer d'ici à l'autre côté.
func passage() -> Transform3D:
	return autre.global_transform * DEMI_TOUR * global_transform.affine_inverse()


## Les filets de lumière de la couronne s'éteignent deux par deux.
func reste(part: float) -> void:
	usure = 1.0 - part
	for i in 8:
		_bloc.get_child(i).get_child(0).material_override = _allume if i < ceili(part * 8.0 - 0.01) else _eteint


## Chaque image : l'animation, puis la caméra de la vue. Rien n'est dessiné si Soren ne regarde pas par ici.
func regarder(cam: Camera3D, dt: float) -> void:
	_t += dt
	var lie := ouvert and autre != null and autre.ouvert
	if ouvert:
		_pose = minf(1.0, _pose + dt / 0.45)
		var but := 0.0
		if _pose >= 1.0:
			but = 1.0 - 0.12 * usure if lie and autre._pose >= 1.0 else 0.10 + 0.02 * sin(_t * 3.0)
		iris = move_toward(iris, but, dt / 0.40)
	else:
		iris = move_toward(iris, 0.0, dt / 0.22)
		if iris <= 0.0:
			_pose = maxf(0.0, _pose - dt / 0.25)
	visible = ouvert or _pose > 0.0
	if not visible:
		_vue.render_target_update_mode = SubViewport.UPDATE_DISABLED
		return
	deplier(_bloc, _pose)
	for m in _fenetres:
		m.visible = _pose > 0.72
	var o := iris * iris * (3.0 - 2.0 * iris) if iris > 0.12 else iris * 0.33
	_mat.set_shader_parameter("iris", o)
	_mat.set_shader_parameter("lie", 1.0 if lie else 0.0)
	_voile.set_shader_parameter("iris", minf(o, 0.06))
	_lumiere.light_energy = 0.10 + 0.12 * iris
	var e := global_transform.affine_inverse() * cam.get_global_transform_interpolated().origin
	var vers := global_position - cam.global_position
	var vu := lie and iris > 0.12 and e.z > 0.0 and vers.length() < 60.0 and (vers.length() < 3.0 or vers.normalized().dot(-cam.global_basis.z) > 0.35)
	_vue.render_target_update_mode = SubViewport.UPDATE_ALWAYS if vu else SubViewport.UPDATE_DISABLED
	if not vu:
		return
	# de près, on ne dessine que le morceau de fenêtre qui est à l'écran : l'image reste nette
	var d := maxf(e.z, 0.05)
	var a := -TAILLE * 0.5
	var z := TAILLE * 0.5
	var pres := e.z < 2.2 and vers.length() < 3.5
	if pres:
		var k := _cadre(cam, e)
		a = k.position
		z = k.end
	var t := Vector2i(cam.get_viewport().size * 0.7).min(Vector2i(1120, 640)) if pres else (Vector2i(280, 250) if vers.length() > 13.0 else Vector2i(560, 500))
	if _vue.size != t:
		_vue.size = t
	if pres:
		# le morceau prend les proportions de l'image, sans se déplacer
		var l := z - a
		var r := float(t.x) / t.y
		var g := Vector2(maxf(l.x, l.y * r), maxf(l.y, l.x / r)) * 0.5
		var m := (a + z) * 0.5
		a = m - g
		z = m + g
	_mat.set_shader_parameter("coin", a / TAILLE + Vector2(0.5, 0.5))
	_mat.set_shader_parameter("part", (z - a) / TAILLE)
	var c := (a + z) * 0.5
	var b := autre.global_basis
	_oeil.global_transform = Transform3D(Basis(-b.x, b.y, -b.z), autre.global_transform * (DEMI_TOUR * Vector3(e.x, e.y, d)))
	_oeil.set_frustum(z.y - a.y, Vector2(c.x - e.x, c.y - e.y), d + 0.06, 260.0)
	_oeil.cull_mask = (cam.cull_mask | REFLET) & ~FENETRE & ~Portails.BRAS


## Le morceau de la fenêtre que la caméra de Soren peut voir, dans le repère du portail.
func _cadre(cam: Camera3D, e: Vector3) -> Rect2:
	var v := cam.get_viewport().get_visible_rect().size
	var m := global_basis.inverse()
	var lo := Vector2.INF
	var hi := -Vector2.INF
	for q in [Vector2.ZERO, Vector2(v.x, 0), Vector2(0, v.y), v]:
		var r: Vector3 = m * cam.project_ray_normal(q)
		var f := e.z / maxf(-r.z, 0.02)
		var p := Vector2(e.x + r.x * f, e.y + r.y * f)
		lo = lo.min(p)
		hi = hi.max(p)
	lo = (lo - Vector2(0.06, 0.06)).clamp(-TAILLE * 0.5, TAILLE * 0.5 - Vector2(0.2, 0.2))
	hi = (hi + Vector2(0.06, 0.06)).clamp(lo + Vector2(0.2, 0.2), TAILLE * 0.5)
	return Rect2(lo, hi - lo)
