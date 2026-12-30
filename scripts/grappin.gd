class_name Grappin
extends Node3D
## Le Grappin : le dévidoir d'un fileur oumé, monté sur le canon-bras. Il lance un fil sur les anneaux d'or (scripts/anneau.gd).
## Le fil tire Soren, puis il se balance. Le joystick donne de l'élan. Sauter (ou rappuyer) lâche le fil, avec un coup de pouce.
## Joueur l'appelle pendant qu'il tient (balancer) ; il choisit tout seul l'anneau le plus près du viseur.

const PORTEE := 27.0
const MINI := 3.0
## Part de la distance qu'il garde : le reste est ravalé.
const PART := 0.60
const COURT := 4.2
const LONG := 13.5
const PESANTEUR := 20.0
const VITE := 18.0
const OR := Color(1.0, 0.78, 0.34)
var j: Joueur
var anneau: Anneau                # celui qui tient le fil
var vise: Anneau                  # celui qu'il prendrait
var _l := 0.0
var _but := 0.0
var _t := 0.0
var _t_vise := 0.0
var _repos := 0.0
var _voulu := 0.0                 # l'appui est venu un peu trop tôt : on accroche dès qu'un anneau se présente
var _cache := 0.0
var _corde: MeshInstance3D


func _ready() -> void:
	j = get_parent()
	_corde = MeshInstance3D.new()
	_corde.mesh = CylinderMesh.new()
	# mince près de l'œil, plus épais au loin : à l'écran, il a la même épaisseur partout
	_corde.mesh.top_radius = 0.045
	_corde.mesh.bottom_radius = 0.007
	_corde.mesh.height = 1.0
	_corde.mesh.radial_segments = 5
	_corde.mesh.rings = 1
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/fil.gdshader")
	_corde.material_override = m
	_corde.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_corde.top_level = true
	_corde.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_corde.visible = false
	add_child(_corde)


func tient() -> bool:
	return anneau != null


func _physics_process(dt: float) -> void:
	_repos -= dt
	_t_vise -= dt
	if anneau and (not j.actif or not anneau.libre):
		lacher(false)
	if _t_vise <= 0.0:
		_t_vise = 0.08
		vise = _chercher() if anneau == null and j.actif else null
	if Input.is_action_just_pressed("grappin"):
		appuyer()
	if _voulu > 0.0 and anneau == null:
		_voulu -= dt
		if vise and _repos <= 0.0 and j.actif and j.paralysie <= 0.0:
			accrocher(vise)


## L'anneau le plus près du viseur, à portée, plus haut que Soren, et sans rien devant. En l'air, on est moins exigeant.
func _chercher() -> Anneau:
	var o := j.camera.global_position
	var f := -j.camera.global_basis.z
	var plat := Vector3(f.x, 0, f.z).normalized()
	var large := 0.62 if j.au_sol() else 0.95
	var mieux: Anneau = null
	var note := 99.0
	for a: Anneau in get_tree().get_nodes_in_group("anneaux"):
		var d := a.centre() - o
		var l := d.length()
		if not a.libre or l > PORTEE or l < MINI or a.centre().y < j.global_position.y + 2.2 or not a.is_visible_in_tree():
			continue
		# on regarde surtout de quel côté il est : trop haut dans l'écran, il compte quand même
		var h := Vector3(d.x, 0, d.z)
		var e := h.normalized().angle_to(plat) if h.length() > 1.0 else 0.0
		if e > large or f.angle_to(d) > 1.25:
			continue
		var n := e + 0.35 * f.angle_to(d) + l * 0.012
		if n < note and j._rayon(o, a.centre()).is_empty():
			note = n
			mieux = a
	return mieux


## Le bouton : il accroche, ou il lâche.
func appuyer() -> void:
	if anneau:
		lacher(true)
	elif vise and _repos <= 0.0 and j.actif and j.paralysie <= 0.0:
		accrocher(vise)
	else:
		_voulu = 0.35
		if vise == null:
			Sons.jouer("pince", -12.0, 0.7)


func accrocher(a: Anneau) -> void:
	anneau = a
	vise = null
	_voulu = 0.0
	_t = 0.0
	_cache = 0.0
	if j.prise:
		j.prise.decrocher()
	var d := a.centre() - _corps()
	_l = d.length()
	_but = clampf(_l * PART, COURT, LONG)
	j.accrocher_fil()
	# un départ franc : vers l'anneau, et vers le haut si Soren a les pieds par terre
	var h := Vector3(d.x, 0, d.z).normalized()
	var v := Vector3(j.velocity.x, 0, j.velocity.z) + h * 5.0
	v = v.limit_length(14.0)
	j.velocity = Vector3(v.x, maxf(j.velocity.y, 6.5 if j.au_sol() else 1.0), v.z)
	Sons.jouer("claque", -9.0, 1.5)
	Sons.jouer("dash", -12.0, 1.35)
	Effets.ici(self).gerbe(a.centre(), -d.normalized(), OR, 12, 6.0, 60.0, 0.05, 0.3)


func _corps() -> Vector3:
	return j.global_position + Vector3(0, 1.1, 0)


## À chaque pas, tant que le fil tient. w : ce que demande le joystick, dans le monde.
func balancer(dt: float, w: Vector3) -> void:
	_t += dt
	var a := anneau.centre()
	var r := _corps() - a
	var d := maxf(r.length(), 0.01)
	var u := r / d
	_l = move_toward(_l, _but, 15.0 * dt)
	var v := j.velocity
	v.y -= PESANTEUR * dt
	v += (w - u * w.dot(u)) * 11.0 * dt
	var rappel := Vector3.ZERO
	if d > _l:
		v -= u * maxf(0.0, v.dot(u))
		rappel = -u * minf((d - _l) / dt, 16.0)
	# en haut du balancement, l'élan s'épuise : il redescend au lieu de passer par-dessus l'anneau. C'est Soren qui choisit de lâcher.
	if u.y > -0.35 and v.y > 0.0:
		v *= exp(-dt * 9.0 * (u.y + 0.35))
	v = v.limit_length(VITE)
	j.velocity = v + rappel
	j.move_and_slide()
	var touche := j.get_slide_collision_count() > 0
	j.velocity = j.velocity - rappel if not touche else j.velocity.limit_length(9.0)
	# un rebord à sa hauteur, une paroi : le fil casse net si l'anneau n'est plus en vue
	_cache = _cache + dt if not j._rayon(_corps() + Vector3(0, 0.4, 0), a).is_empty() else 0.0
	if j._tampon > 0.0 or u.y > 0.45 and _t > 0.3:
		lacher(true)
	elif _cache > 0.3 or j.is_on_floor() and _t > 0.4 and d < _l + 0.5:
		lacher(false)


## Vrai : avec l'élan du balancement, et un coup de pouce vers le haut.
func lacher(pousse: bool) -> void:
	anneau = null
	_repos = 0.16
	_t_vise = 0.0
	_corde.visible = false
	var h := Vector3(j.velocity.x, 0, j.velocity.z)
	if pousse:
		h = (h * 1.05).limit_length(15.0)
		j.velocity = Vector3(h.x, clampf(maxf(j.velocity.y, 0.0) * 0.8 + 6.4, 6.4, 12.5), h.z)
		Sons.jouer("saut", -9.0, 1.15)
	j.lacher_fil(pousse)


## Un doigt touche l'anneau à l'écran.
func toucher(p: Vector2) -> bool:
	if anneau or vise == null or j.camera.is_position_behind(vise.centre()):
		return false
	if j.camera.unproject_position(vise.centre()).distance_to(p) > 110.0:
		return false
	appuyer()
	return true


func _process(_dt: float) -> void:
	_corde.visible = anneau != null
	if anneau == null:
		return
	var o := j.noyau.global_position
	var but := anneau.centre()
	but = o.lerp(but, clampf(_t / 0.09, 0.05, 1.0))
	var d := but - o
	var y := d.normalized()
	var x := y.cross(Vector3.UP if absf(y.y) < 0.95 else Vector3.RIGHT).normalized()
	(_corde.material_override as ShaderMaterial).set_shader_parameter("longueur", d.length())
	_corde.global_transform = Transform3D(Basis(x, y * d.length(), x.cross(y)), (o + but) * 0.5)
