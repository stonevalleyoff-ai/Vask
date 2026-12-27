class_name Portail
extends Node3D
## Une ouverture oumée : un anneau de huit segments, et dedans ce qu'on voit depuis l'autre côté.
## La vue vient d'une caméra posée derrière l'autre ouverture, dont le cadre épouse exactement la fenêtre.

const TAILLE := Vector2(2.0, 2.7)
const FENETRE := 1 << 15              # ce que seul Soren voit : la vue
const REFLET := 1 << 16               # ce que seules les vues montrent : un voile, et le corps de Soren
const DEMI_TOUR := Transform3D(Basis(Vector3(-1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, -1)), Vector3.ZERO)

var autre: Portail
var dalle: DallePortail
var ouvert := false
var teinte := Color.WHITE
var _t := 0.0
var _vue: SubViewport
var _oeil: Camera3D
var _mat: ShaderMaterial
var _voile: ShaderMaterial
var _segments: Array[MeshInstance3D] = []
var _allume: StandardMaterial3D
var _eteint: StandardMaterial3D
var _lumiere: OmniLight3D


func preparer(c: Color) -> void:
	teinte = c
	_vue = SubViewport.new()
	_vue.size = Vector2i(400, 540)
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
		s.set_shader_parameter("rapport", TAILLE.x / TAILLE.y)
		s.set_shader_parameter("vue", _vue.get_texture())
		m.material_override = s
		add_child(m)
		if k == 0:
			_mat = s
		else:
			_voile = s
	_allume = _lueur(c)
	_eteint = _lueur(Color(0.20, 0.22, 0.30))
	for i in 8:
		var m := MeshInstance3D.new()
		m.mesh = _segment(i)
		m.material_override = _allume
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(m)
		_segments.append(m)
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


## Un point du contour : un ovale carré aux angles, entre le rond et la dalle.
static func contour(a: float, k: float) -> Vector2:
	var c := cos(a)
	var s := sin(a)
	var r := 1.0 / pow(pow(absf(c), 3.2) + pow(absf(s), 3.2), 1.0 / 3.2)
	return Vector2(c * r * (TAILLE.x * 0.5 + k), s * r * (TAILLE.y * 0.5 + k))


static func _segment(i: int) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 6
	var a0 := TAU * i / 8.0 + 0.05
	var a1 := TAU * (i + 1) / 8.0 - 0.05
	for q in n:
		var a := lerpf(a0, a1, float(q) / n)
		var b := lerpf(a0, a1, float(q + 1) / n)
		# plus large au milieu du segment, comme un pétale
		var ea := 0.05 + 0.065 * sin(PI * q / n)
		var eb := 0.05 + 0.065 * sin(PI * (q + 1) / n)
		var p := [contour(a, -0.04), contour(b, -0.04), contour(b, eb), contour(a, ea)]
		for t in [0, 1, 2, 0, 2, 3]:
			st.set_normal(Vector3.BACK)
			st.add_vertex(Vector3(p[t].x, p[t].y, 0.045))
	return st.commit()


func ouvrir(d: DallePortail, t: Transform3D) -> void:
	fermer()
	dalle = d
	dalle.portails.append(self)
	global_transform = t
	ouvert = true
	visible = true
	_t = 0.0


func fermer() -> void:
	if dalle:
		dalle.portails.erase(self)
	dalle = null
	ouvert = false


## p, dans le repère du portail, est-il dans la fenêtre ?
func dedans(p: Vector3, marge := 0.0) -> bool:
	return absf(p.x) < TAILLE.x * 0.5 - marge and absf(p.y) < TAILLE.y * 0.5 - marge


## Ce qui fait passer d'ici à l'autre côté.
func passage() -> Transform3D:
	return autre.global_transform * DEMI_TOUR * global_transform.affine_inverse()


func reste(part: float) -> void:
	for i in 8:
		_segments[i].material_override = _allume if i < ceili(part * 8.0 - 0.01) else _eteint


## Chaque image : place la caméra de la vue derrière l'autre ouverture. Rien n'est dessiné si Soren ne regarde pas par ici.
func regarder(cam: Camera3D, dt: float) -> void:
	_t = _t + dt if ouvert else maxf(0.0, minf(_t, 0.35) - dt)
	visible = ouvert or _t > 0.0
	if not visible:
		_vue.render_target_update_mode = SubViewport.UPDATE_DISABLED
		return
	var o := smoothstep(0.0, 0.35, _t)
	var lie := ouvert and autre != null and autre.ouvert
	for m: ShaderMaterial in [_mat, _voile]:
		m.set_shader_parameter("ouverture", o)
		m.set_shader_parameter("lie", 1.0 if lie and m == _mat else 0.0)
	_lumiere.light_energy = 0.22 * o
	var e := global_transform.affine_inverse() * cam.get_global_transform_interpolated().origin
	var vers := global_position - cam.global_position
	var vu := lie and e.z > 0.0 and vers.length() < 60.0 and (vers.length() < 3.0 or vers.normalized().dot(-cam.global_basis.z) > 0.35)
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
	var t := Vector2i(cam.get_viewport().size * 0.7).min(Vector2i(1120, 640)) if pres else (Vector2i(200, 270) if vers.length() > 13.0 else Vector2i(400, 540))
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
