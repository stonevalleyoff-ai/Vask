class_name Cassables
extends Node3D
## Les petits objets que les tirs cassent : vases, jarres, caissettes, bidons, lampes, livres, coffres.
## Un seul nœud par zone. Les objets sont dessinés par paquets (un MultiMesh par genre et par coin de salle), sans nœud à eux.
## Leurs morceaux sont découpés d'avance (outils/casse.py) : au premier instant ils forment encore l'objet entier, puis ils partent.

## Couche à part : seuls les tirs la voient. Soren, les ennemis et les objets lancés passent, et cassent selon leur élan.
const COUCHE := 16
const PESANTEUR := 19.0
const PORTEE := 26.0                 # au-delà, on ne dessine plus les petits objets de la surface
const LOIN := 46.0                   # au-delà, un objet cassé disparaît sans jeter de morceaux
const RESERVE := 40                  # morceaux d'une même forme, au plus ; le plus ancien laisse sa place
const SEUIL := 25                    # objets à casser dans une zone, en une visite, pour que l'éclat caché tombe
const REPOS := 6.0                   # secondes au sol avant de rentrer dans la poussière
const SONS := {"pot": ["casse_pot1", "casse_pot2", "casse_pot3", "casse_pot4"], "bois": ["casse_bois1", "casse_bois2", "casse_bois3"],
	"tole": ["casse_tole1", "casse_tole2"], "verre": ["casse_verre1"]}
const CHUTES := {"pot": ["tesson1", "tesson2", "tesson3"], "bois": ["eclisse1", "eclisse2"], "tole": ["ferraille1"], "verre": ["tesson3"]}
## Chance de laisser un peu d'énergie. Plus Soren est mal en point, plus elle monte.
const CHANCES := {"jarre": 0.30, "jarre_cassee": 0.08, "pot": 0.12, "pot_bleu": 0.12, "amphore": 0.16, "caissette": 0.18, "bidon": 0.14, "lampe": 0.0, "pile": 0.06, "coffre": 1.0}


class Piece:
	var genre := ""
	var t := Transform3D()
	var teinte := Color.WHITE
	var mm: MultiMesh
	var i := 0
	var flore: Material
	var corps := RID()
	var forme := RID()
	var vie := 1.0
	var bas := 0.0
	var haut := 0.0
	var rayon := 0.0
	var centre := Vector3.ZERO
	var pend := false                 # on a cassé ce qui la portait : elle tombe
	var chute := 0.0                  # et s'écrasera à cette hauteur
	var vy := 0.0


class Bris:
	var p := Vector3.ZERO
	var v := Vector3.ZERO
	var q := Quaternion()
	var but := Quaternion()
	var e := Vector3.ONE
	var axe := Vector3.UP
	var w := 0.0
	var r := 0.05
	var mince := 0.02
	var plat := -1
	var vie := 0.0
	var pose := 0.0
	var sol := false
	var ps := Vector3.ZERO
	var ns := Vector3.UP
	var tic := 0
	var bruit := ""
	var fini := false


class Tas:
	var mm: MultiMesh
	var mi: MultiMeshInstance3D
	var l: Array[Bris] = []
	var k := 0
	var vivants := 0


static var _boite: Resource
static var _peint: ShaderMaterial
static var _dernier_bruit := 0
var region: Node3D                   # la zone (pas de type Region : les deux scripts s'attendraient l'un l'autre)
var _arene := false
var pieces: Array[Piece] = []
var casses := 0
var _cases := {}                     # case de deux mètres -> objets
var _par_corps := {}
var _tas := {}
var _vivants := 0
var _a_faire := 0
var _tombent: Array[Piece] = []
var _retards: Array = []
var _tic := 0
var _prochaine := 0


static func genres() -> Dictionary:
	return _ouvrir().get_meta("genres")


static func mailles() -> Dictionary:
	return _ouvrir().get_meta("mailles")


static func _ouvrir() -> Resource:
	if _boite == null:
		_boite = load("res://modeles/casse.res")
	return _boite


static func peint() -> ShaderMaterial:
	if _peint == null:
		_peint = ShaderMaterial.new()
		_peint.shader = load("res://shaders/decor.gdshader")
		_peint.set_shader_parameter("grain", load("res://modeles/grain_grotte.png"))
		_peint.set_shader_parameter("facettes", load("res://modeles/facettes.png"))
	return _peint


func _ready() -> void:
	region = get_parent()
	_arene = region.scene_file_path.ends_with("/arene.tscn")
	add_to_group("cassables")
	top_level = true
	global_transform = Transform3D.IDENTITY
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_semer_habits()
	_semer_jarres()


func _enter_tree() -> void:
	for o in pieces:
		if o.corps.is_valid():
			PhysicsServer3D.body_set_space(o.corps, get_world_3d().space)


func _exit_tree() -> void:
	for o in pieces:
		if o.corps.is_valid():
			PhysicsServer3D.body_set_space(o.corps, RID())


func _notification(quoi: int) -> void:
	if quoi == NOTIFICATION_PREDELETE:
		for o in pieces:
			_oublier(o)


# --- mise en place -----------------------------------------------------------------------------
## Les objets du décor construit : habits.gd les a notés au lieu de les fondre dans les murs.
func _semer_habits() -> void:
	var h := region.get_node_or_null("Habits")
	if h == null or not h.has_meta("casse"):
		return
	var d: Dictionary = h.get_meta("casse")
	for g: String in d:
		var n: PackedFloat32Array = d[g]
		var cases := {}
		for i in n.size() / 16:
			var c := Vector3i(floori(n[i * 16 + 9] / 22.0), floori(n[i * 16 + 10] / 24.0), floori(n[i * 16 + 11] / 22.0))
			if not cases.has(c):
				cases[c] = PackedInt32Array()
			cases[c].append(i)
		for c in cases:
			var mi := _paquet(g, n, cases[c], self, peint(), null)
			mi.visibility_range_end = PORTEE + mi.get_aabb().size.length() * 0.5


## Les jarres et les pots semés dans les salles creusées : relevés d'avance par outils/jarres.gd, ils remplacent les paquets de la scène.
func _semer_jarres() -> void:
	var f := "res://scenes/region/%s_jarres.res" % region.scene_file_path.get_file().get_basename()
	if not ResourceLoader.exists(f):
		return
	for l: Array in load(f).get_meta("jarres"):
		var a := region.get_node_or_null(NodePath(l[1])) as MultiMeshInstance3D
		if a == null:
			continue
		var n: PackedFloat32Array = l[2]
		var mi := _paquet(l[0], n, PackedInt32Array(range(n.size() / 16)), a.get_parent(), a.material_override, a.multimesh.mesh)
		mi.visibility_range_end = a.visibility_range_end
		mi.visibility_range_end_margin = a.visibility_range_end_margin
		a.visible = false
		a.queue_free()


func _paquet(g: String, n: PackedFloat32Array, qui: PackedInt32Array, parent: Node, mat: Material, maille: Mesh) -> MultiMeshInstance3D:
	var fiche: Dictionary = genres()[g]
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = maille if maille else mailles()[fiche.maille]
	mm.instance_count = qui.size()
	var boite := AABB()
	for k in qui.size():
		var j := qui[k] * 16
		var o := Piece.new()
		o.genre = g
		o.t = Transform3D(Vector3(n[j], n[j + 1], n[j + 2]), Vector3(n[j + 3], n[j + 4], n[j + 5]), Vector3(n[j + 6], n[j + 7], n[j + 8]), Vector3(n[j + 9], n[j + 10], n[j + 11]))
		o.teinte = Color(n[j + 12], n[j + 13], n[j + 14], n[j + 15])
		o.mm = mm
		o.i = k
		o.vie = float(fiche.vie) * 0.7
		if maille:
			o.flore = mat
		mm.set_instance_transform(k, o.t)
		mm.set_instance_color(k, Color.WHITE)
		mm.set_instance_custom_data(k, o.teinte)
		var f: Array = fiche.forme
		var h: float = f[2]
		var r: float = f[1] if f[0] == "cyl" else maxf(f[1], f[3]) * 0.5
		o.rayon = r * maxf(o.t.basis.x.length(), o.t.basis.z.length())
		o.haut = h * o.t.basis.y.length()
		o.centre = o.t * Vector3(0, h * 0.5, 0)
		var b := AABB(o.centre, Vector3.ZERO).grow(maxf(o.rayon, o.haut * 0.5) + 0.05)
		boite = b if k == 0 else boite.merge(b)
		pieces.append(o)
		var c := _case(o.centre)
		if not _cases.has(c):
			_cases[c] = []
		_cases[c].append(o)
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = mat
	mi.custom_aabb = boite
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	mi.set_meta("cassable", true)
	parent.add_child(mi)
	return mi


func _case(p: Vector3) -> Vector3i:
	return Vector3i(floori(p.x * 0.5), floori(p.y * 0.5), floori(p.z * 0.5))


## Un corps immobile par objet, un peu plus large que lui : sur un petit écran, on vise gros.
func _solide(o: Piece) -> void:
	var f: Array = genres()[o.genre].forme
	var h := o.t.basis.y.length()
	if f[0] == "cyl":
		o.forme = PhysicsServer3D.cylinder_shape_create()
		PhysicsServer3D.shape_set_data(o.forme, {"radius": o.rayon + 0.04, "height": f[2] * h + 0.06})
	else:
		o.forme = PhysicsServer3D.box_shape_create()
		PhysicsServer3D.shape_set_data(o.forme, Vector3(f[1] * o.t.basis.x.length() * 0.5 + 0.03, f[2] * h * 0.5 + 0.03, f[3] * o.t.basis.z.length() * 0.5 + 0.03))
	o.corps = PhysicsServer3D.body_create()
	PhysicsServer3D.body_set_mode(o.corps, PhysicsServer3D.BODY_MODE_STATIC)
	PhysicsServer3D.body_attach_object_instance_id(o.corps, get_instance_id())
	PhysicsServer3D.body_set_collision_layer(o.corps, COUCHE)
	PhysicsServer3D.body_set_collision_mask(o.corps, 0)
	PhysicsServer3D.body_add_shape(o.corps, o.forme)
	PhysicsServer3D.body_set_state(o.corps, PhysicsServer3D.BODY_STATE_TRANSFORM, Transform3D(o.t.basis.orthonormalized(), o.centre))
	PhysicsServer3D.body_set_space(o.corps, get_world_3d().space)
	_par_corps[o.corps] = o


func _oublier(o: Piece) -> void:
	if o.corps.is_valid():
		_par_corps.erase(o.corps)
		PhysicsServer3D.free_rid(o.corps)
		PhysicsServer3D.free_rid(o.forme)
		o.corps = RID()
		o.forme = RID()


# --- les coups ---------------------------------------------------------------------------------
## Un tir vient de le toucher.
func frapper(corps: RID, force: float, p: Vector3, sens: Vector3) -> void:
	var o: Piece = _par_corps.get(corps)
	if o == null:
		return
	o.vie -= force
	if o.vie <= 0.0:
		casser(o, p, sens, clampf(force, 0.6, 3.0))
	else:
		Sons.jouer_ici(CHUTES[genres()[o.genre].son][0], o.centre, -4.0, 0.8)


## Tout ce qui est à moins de r de p.
func proches(p: Vector3, r: float) -> Array[Piece]:
	var l: Array[Piece] = []
	var a := _case(p - Vector3.ONE * (r + 0.7))
	var b := _case(p + Vector3.ONE * (r + 0.7))
	for x in range(a.x, b.x + 1):
		for y in range(a.y, b.y + 1):
			for z in range(a.z, b.z + 1):
				for o: Piece in _cases.get(Vector3i(x, y, z), []):
					if o.vie > 0.0 and o.centre.distance_to(p) < r + o.rayon:
						l.append(o)
	return l


## Souffle d'explosion ou grosse décharge : les vases éclatent en vague, du plus près au plus loin.
func souffler(p: Vector3, r: float) -> void:
	var espace := get_world_3d().direct_space_state
	for o in proches(p, r):
		var d := o.centre - p
		if d.length() > 0.5 and not espace.intersect_ray(PhysicsRayQueryParameters3D.create(p + d.normalized() * 0.15 + Vector3(0, 0.1, 0), o.centre + Vector3(0, o.haut * 0.3, 0), 1)).is_empty():
			continue
		_retards.append([d.length() / 16.0, o, p, d.normalized(), 2.4])


## Une caisse lancée, une glissade : on emporte ce qu'on frôle. Rend le nombre d'objets cassés.
func faucher(p: Vector3, r: float, sens: Vector3, force := 1.6) -> int:
	var n := 0
	for o in proches(p, r):
		casser(o, p, sens, force)
		n += 1
	return n


## L'objet le plus proche de la mire, à moins de cet angle de son bord. INF : aucun.
func viser(oeil: Vector3, dir: Vector3, loin: float, angle: float) -> Vector3:
	var mieux := angle
	var but := Vector3.INF
	for o in pieces:
		if o.mm == null:
			continue
		var d := o.centre - oeil
		var l := d.dot(dir)
		if l < 0.6 or l > loin:
			continue
		var e := ((d - dir * l).length() - minf(o.rayon, o.haut * 0.5) * 0.7) / l
		if e < mieux:
			mieux = e
			but = o.centre
	if but != Vector3.INF and not get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(oeil, but, 1)).is_empty():
		return Vector3.INF
	return but


# --- la casse ----------------------------------------------------------------------------------
func casser(o: Piece, p: Vector3, sens: Vector3, force := 1.0) -> void:
	if o.mm == null:
		return
	o.vie = 0.0
	casses += 1
	o.mm.set_instance_transform(o.i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), o.t.origin))
	o.mm = null
	_oublier(o)
	_cases[_case(o.centre)].erase(o)
	_faire_tomber(o, o.t.origin.y)
	var cam := get_viewport().get_camera_3d()
	var loin := cam.global_position.distance_to(o.centre) if cam else 0.0
	if loin > LOIN:
		return
	var fiche: Dictionary = genres()[o.genre]
	eclater(fiche, o.t, o.teinte, o.flore, p, sens, force)
	var c := Color(fiche.matiere[0], fiche.matiere[1], fiche.matiere[2])
	if o.flore == null and o.genre in ["amphore", "bidon"]:
		c = Color(o.teinte, 1.0)
	elif o.flore:
		# la lumière du lieu : au fond d'une salle sombre, les éclats ne brillent pas
		c = Color(c.r * clampf(o.teinte.r * 3.0, 0.25, 1.2), c.g * clampf(o.teinte.g * 3.0, 0.25, 1.2), c.b * clampf(o.teinte.b * 3.0, 0.25, 1.2))
	bruit(fiche.son, o.centre, o.rayon)
	var e := Effets.ici(self)
	var taille := clampf(o.rayon, 0.1, 0.7)
	e.debris(o.centre, (sens * 0.6 + Vector3.UP).normalized(), c.lightened(0.15), 9 + int(12.0 * taille), 4.4 + force * 0.7, 0.04 + 0.06 * taille)
	if fiche.son != "verre":
		e.fumee(o.centre, Vector3.UP, 5, 0.6 + 1.0 * taille, 1.9, 0.8, c.lerp(Color(0.85, 0.82, 0.78), 0.35) * 1.25)
	else:
		e.gerbe(o.centre, Vector3.UP, Color(1.0, 0.8, 0.45), 10, 5.0, 80.0, 0.05, 0.4)
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j:
		Ouie.faire(self, o.centre, 0.45)
		_recompenser(o, j, loin)


func bruit(son: String, p: Vector3, rayon: float) -> void:
	# dix vases d'un coup ne font pas dix fois le même fracas
	var t := Time.get_ticks_msec()
	var serre := t - _dernier_bruit < 45
	_dernier_bruit = t
	Sons.jouer_ici((SONS[son] as Array).pick_random(), p, 3.0 - (7.0 if serre else 0.0), clampf(1.22 - rayon * 0.42, 0.78, 1.25) * randf_range(0.95, 1.05))


func _recompenser(o: Piece, j: Joueur, loin: float) -> void:
	if o.genre == "coffre":
		Goutte.creer(region, o.centre + Vector3(0, 0.2, 0), 3, 8.0)
		return
	if casses >= SEUIL and region.has_node("Objets") and not _arene:
		_eclat(o, j, loin)
	var manque := 1.0 - j.energie / maxf(1.0, j.energie_max)
	var chance: float = CHANCES[o.genre]
	if chance > 0.0 and loin < 30.0 and Time.get_ticks_msec() > _prochaine and randf() < chance + 0.30 * manque:
		# dix vases d'un coup ne remplissent pas toute la jauge ; dans l'arène, encore moins
		_prochaine = Time.get_ticks_msec() + (5000 if _arene else 1500)
		Goutte.creer(region, o.centre + Vector3(0, 0.15, 0), 1)


## À force de tout casser, un éclat de réserve : un seul par zone, pour toute la partie. Il se pose devant Soren, jamais hors de portée.
func _eclat(o: Piece, j: Joueur, loin: float) -> void:
	var nom := "EclatVases_" + region.scene_file_path.get_file().get_basename()
	if loin > 9.0 or not j._au_sol or nom in region.get("_pris_noms") or region.get_node("Objets").has_node(nom):
		return
	var d := Vector3(o.centre.x - j.global_position.x, 0, o.centre.z - j.global_position.z)
	var p := j.global_position + d.limit_length(maxf(0.0, d.length() - 0.8)).limit_length(2.6)
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, 1.0, 0), p - Vector3(0, 1.2, 0), 1))
	var e: Objet = load("res://scenes/region/objet.tscn").instantiate()
	e.name = nom
	e.genre = Objet.Genre.ECLAT
	e.position = r.position if not r.is_empty() else j.global_position
	e.pris.connect(Callable(region, "_pris"))
	region.get_node("Objets").add_child(e)
	Sons.jouer_ici("scan", o.centre, -6.0, 1.3)


## Les caissettes sont empilées : celle qu'on casse fait tomber celles du dessus, qui se brisent à leur tour.
func _faire_tomber(o: Piece, base: float) -> void:
	if o.genre != "caissette":
		return
	for h in proches(o.centre + Vector3(0, o.haut, 0), 0.7):
		if h.genre == o.genre and not h.pend and absf(h.t.origin.y - o.t.origin.y - o.haut) < 0.06 and Vector2(h.centre.x - o.centre.x, h.centre.z - o.centre.z).length() < (h.rayon + o.rayon) * 0.8:
			h.pend = true
			h.chute = base
			_oublier(h)
			_tombent.append(h)
			_faire_tomber(h, base)


## Jette les morceaux d'un objet. Sert aussi aux caisses et aux bidons qu'on attrape (objet_libre.gd).
func eclater(fiche: Dictionary, t: Transform3D, teinte: Color, flore: Material, p: Vector3, sens: Vector3, force: float) -> void:
	var e := Vector3(t.basis.x.length(), t.basis.y.length(), t.basis.z.length())
	var rot := t.basis.orthonormalized()
	var milieu: Vector3 = t * Vector3(0, float(fiche.forme[2]) * 0.45, 0)
	for d: Array in fiche.pieces:
		var tas := _tas_de(d[0], flore)
		var m := tas.l[tas.k]
		var i := tas.k
		tas.k = (tas.k + 1) % RESERVE
		if m.vie <= 0.0:
			tas.vivants += 1
			_vivants += 1
		var b := Basis(Vector3(d[2][0], d[2][1], d[2][2]), Vector3(d[2][3], d[2][4], d[2][5]), Vector3(d[2][6], d[2][7], d[2][8]))
		m.p = t * Vector3(d[1][0], d[1][1], d[1][2])
		m.q = (rot * b).get_rotation_quaternion()
		m.e = Vector3(float(d[3][0]) * (e * b.x).length(), float(d[3][1]) * (e * b.y).length(), float(d[3][2]) * (e * b.z).length())
		var g: AABB = tas.mm.mesh.get_aabb()
		var s := g.size * m.e
		m.plat = int(d[4])
		m.r = maxf(0.03, (s.x + s.y + s.z - maxf(s.x, maxf(s.y, s.z))) * 0.25)
		m.mince = maxf(0.012, s[m.plat] * 0.5 if m.plat >= 0 else minf(s.x, minf(s.y, s.z)) * 0.5)
		var dehors := m.p - milieu
		var poids := clampf(1.25 - s.length() * 0.45, 0.45, 1.15)
		var pres := clampf(1.3 - m.p.distance_to(p) * 0.8, 0.3, 1.0)
		m.v = (dehors.normalized() * randf_range(1.8, 3.8) + sens * randf_range(0.2, 1.8) * force * pres + Vector3(0, randf_range(2.2, 4.6), 0)) * poids
		if d[4] == 1 and d[1][1] < 0.3:
			m.v *= 0.35                      # le fond du vase reste presque sur place
		m.axe = Vector3(randfn(0, 1), randfn(0, 1), randfn(0, 1)).normalized()
		m.w = randf_range(5.0, 15.0) * poids * (0.3 if d[4] == 1 and d[1][1] < 0.3 else 1.0)
		m.vie = REPOS + randf_range(0.0, 2.5)
		m.pose = 0.0
		m.sol = false
		m.fini = false
		m.tic = i % 3
		m.bruit = fiche.son
		tas.mm.set_instance_custom_data(i, teinte)
		tas.mm.set_instance_transform(i, Transform3D(Basis(m.q).scaled_local(m.e), m.p))
		tas.mi.visible = true


func _tas_de(nom: String, flore: Material) -> Tas:
	if not _tas.has(nom):
		var t := Tas.new()
		t.mm = MultiMesh.new()
		t.mm.transform_format = MultiMesh.TRANSFORM_3D
		t.mm.use_colors = true
		t.mm.use_custom_data = true
		t.mm.mesh = mailles()[nom]
		t.mm.instance_count = RESERVE
		for i in RESERVE:
			t.l.append(Bris.new())
			t.mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3(0, -900, 0)))
			t.mm.set_instance_color(i, Color.WHITE)
		t.mi = MultiMeshInstance3D.new()
		t.mi.multimesh = t.mm
		t.mi.material_override = flore if flore else peint()
		t.mi.custom_aabb = AABB(Vector3.ONE * -2000, Vector3.ONE * 4000)
		t.mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(t.mi)
		_tas[nom] = t
	return _tas[nom]


func _physics_process(dt: float) -> void:
	# les corps se posent peu à peu : cinq cents d'un coup feraient sauter une image
	if _a_faire < pieces.size():
		for k in 12:
			if _a_faire < pieces.size():
				if pieces[_a_faire].vie > 0.0 and not pieces[_a_faire].pend:
					_solide(pieces[_a_faire])
				_a_faire += 1
	_tic += 1
	for i in range(_retards.size() - 1, -1, -1):
		_retards[i][0] -= dt
		if _retards[i][0] <= 0.0:
			var a: Array = _retards[i]
			_retards.remove_at(i)
			casser(a[1], a[2], a[3], a[4])
	if _tic % 2 == 0:
		return
	dt *= 2.0
	_bousculer()
	for i in range(_tombent.size() - 1, -1, -1):
		var o := _tombent[i]
		if o.mm == null:
			_tombent.remove_at(i)
			continue
		o.vy += PESANTEUR * dt
		o.t.origin.y -= o.vy * dt
		o.centre.y -= o.vy * dt
		if o.t.origin.y <= o.chute:
			_tombent.remove_at(i)
			# elle a changé de case en tombant
			for c in _cases:
				if o in _cases[c]:
					_cases[c].erase(o)
					break
			var c2 := _case(o.centre)
			if not _cases.has(c2):
				_cases[c2] = []
			_cases[c2].append(o)
			casser(o, o.t.origin, Vector3.DOWN * 0.3, 0.8)
		else:
			o.mm.set_instance_transform(o.i, o.t)
	if _vivants > 0:
		_animer(dt)


## Une glissade, une esquive ou une grosse chute de Soren : il passe au travers en cassant tout.
func _bousculer() -> void:
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or not j.fonce():
		return
	var v := j.velocity
	for o in proches(j.global_position + Vector3(0, 0.6, 0), 0.75):
		casser(o, j.global_position + Vector3(0, 0.3, 0), v.normalized(), clampf(v.length() * 0.16, 1.0, 2.6))


func _animer(dt: float) -> void:
	var espace := get_world_3d().direct_space_state
	for nom: String in _tas:
		var tas: Tas = _tas[nom]
		if tas.vivants == 0:
			continue
		for i in RESERVE:
			var m := tas.l[i]
			if m.vie <= 0.0:
				continue
			m.vie -= dt
			if m.vie <= 0.0:
				tas.vivants -= 1
				_vivants -= 1
				tas.mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3(0, -900, 0)))
				continue
			if m.pose <= 0.0:
				_voler(m, dt, espace)
			elif m.pose < 1.0:
				# il se couche à plat
				var a := minf(1.0 - m.pose, dt * 6.0)
				m.pose += a
				m.q = m.q.slerp(m.but, clampf(dt * 14.0, 0.0, 1.0)) if m.pose < 1.0 else m.but
				m.p = m.p.lerp(m.ps, 0.35 if m.pose < 1.0 else 1.0)
			elif m.vie > 0.6:
				if m.fini:
					continue
				m.fini = true
			var e := smoothstep(0.0, 0.6, m.vie)
			tas.mm.set_instance_transform(i, Transform3D(Basis(m.q).scaled_local(m.e * maxf(e, 0.001)), m.p - m.ns * (1.0 - e) * m.mince))
		if tas.vivants == 0:
			tas.mi.visible = false


func _voler(m: Bris, dt: float, espace: PhysicsDirectSpaceState3D) -> void:
	m.v.y -= PESANTEUR * dt
	var s := m.p + m.v * dt
	m.tic += 1
	if m.tic % 3 == 0 and not m.sol:
		# un rayon pour trois pas : assez long pour les couvrir
		var r := espace.intersect_ray(PhysicsRayQueryParameters3D.create(m.p, m.p + m.v * dt * 3.5 + m.v.normalized() * m.r + Vector3(0, -0.02, 0), 1))
		if not r.is_empty():
			m.sol = true
			m.ps = r.position
			m.ns = r.normal
	if m.sol:
		var h := (s - m.ps).dot(m.ns)
		if h < m.r and m.v.dot(m.ns) < 0.0:
			s += m.ns * (m.r - h)
			var choc := -m.v.dot(m.ns)
			var n := m.ns * m.v.dot(m.ns)
			m.v = (m.v - n) * 0.62 - n * randf_range(0.22, 0.42)
			m.w *= 0.55
			m.sol = false
			if choc > 2.2:
				_tinter(m, choc)
			if m.ns.y > 0.6 and m.v.length() < 1.5:
				_coucher(m, s)
				return
		elif h > m.r + 1.2:
			m.sol = false
	m.p = s
	m.q = (Quaternion(m.axe, m.w * dt) * m.q).normalized()
	if m.p.y < -400.0:
		m.vie = 0.01


## Posé : il choisit la façon la plus proche de s'étendre à plat sur le sol.
func _coucher(m: Bris, s: Vector3) -> void:
	m.pose = 0.01
	m.ps = s - m.ns * (m.r - m.mince)
	if m.plat < 0:
		var a := m.q * Vector3.UP
		var b := (a - m.ns * a.dot(m.ns))
		if b.length() < 0.15:
			b = m.ns.cross(Vector3.RIGHT)
		m.but = (Quaternion(a, b.normalized()) * m.q).normalized()
		return
	var x := Vector3.ZERO
	x[m.plat] = 1.0
	var d := m.q * x
	var v := m.ns if d.dot(m.ns) >= 0.0 else -m.ns
	if d.dot(v) > 0.999:
		m.but = m.q
	else:
		m.but = (Quaternion(d, v) * m.q).normalized()


static var _tintement := 0


func _tinter(m: Bris, choc: float) -> void:
	var t := Time.get_ticks_msec()
	if t - _tintement < 70 or m.bruit == "":
		return
	_tintement = t
	Sons.jouer_ici((CHUTES[m.bruit] as Array).pick_random(), m.p, clampf(-20.0 + choc * 1.6, -18.0, -8.0), randf_range(0.85, 1.25))
	m.bruit = ""
