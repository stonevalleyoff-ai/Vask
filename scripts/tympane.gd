class_name Tympane
extends Node3D
## La Tympane : salamandre aveugle de sept mètres, qui chasse au bruit. Elle marche au sol, aux murs et au plafond.
## Debout, rien ne passe : sa peau et ses cristaux renvoient les tirs. Attirée dans un cristal ou une paroi,
## elle reste sonnée, et les quatre grappes de cristaux de son dos se brisent. À la moitié, son cri souffle la lumière.

signal vaincue(p: Vector3)

enum Etat { DORT, TOMBE, RODE, ECOUTE, ALERTE, CHARGE, CHERCHE, MORD, SONNE, REPREND, CRI, QUEUE, GRIMPE, PLAFOND, MORT }

const MODELE := preload("res://modeles/tympane.glb")
const E := 1.9
const VIOLET := Color("b48cff")
const GRAPPE := 13.0                       # vie d'une grappe de cristaux
## Du cou au bout de la queue : distance entre deux os, dans le modèle.
const ECARTS := [0.0, 0.32, 0.84, 1.38, 1.74, 2.08, 2.44, 2.80, 3.14, 3.47]
const PAS_TRACE := 0.12
## Réglages du combat.
const DEGATS := {"charge": 20.0, "chute": 22.0, "morsure": 14.0, "queue": 13.0, "cri": 15.0}

var antre: Antre
var etat := Etat.DORT
var vie_max := GRAPPE * 4.0
var vie := GRAPPE * 4.0
var nuit := false                          # son cri a soufflé la lumière
var rayon_cible := 1.5
var visee_fine := true
var aide_max := 0.03

var _t := 0.0
var _duree := 1.0
var _fait := false
var _av := Vector3.BACK                    # sens de la marche, dans le plan de la surface
var _p := Vector3.ZERO                     # le cou, sur la surface
var _n := Vector3.UP
var _v := 0.0
var _tp := PackedVector3Array()            # le chemin parcouru : tout le corps passe par là
var _tn := PackedVector3Array()
var _noeuds: Array = []                    # [place, normale] de chaque os du dos
var _bruit := Vector3.ZERO
var _force := 0.0                          # du dernier bruit entendu, qui s'oublie
var _but := Vector3.ZERO
var _reste := 0.0
var _t_cri := 9.0
var _t_grimpe := 16.0
var _clics := 0.0
var _sonnes := 0
var _vol := {}
var _onde := -1.0
var _onde_o := Vector3.ZERO
var _onde_fait := false
var _doux := false                         # le cri d'accueil ne blesse pas
var _dits := {}
var _flash := 0.0
var _pas := 0.0                            # bruits de pas de Soren
var _vy := 0.0
var _sol_avant := true

var _modele: Node3D
var _sq: Skeleton3D
var _anime: AnimeOs
var _M := {}                               # repère de chaque os du dos, dans le modèle : [rotation, place]
var _pattes: Array[Patte] = []
var _phase := 0.0
var _ouvert := 0.0                         # éventail : 0 plié, 1 grand ouvert
var _haut := 0.0
var _regard := Vector2.ZERO
var _gueule := 0.0
var _cambre := 0.0
var _queue := 0.0
var _axes := {}
var _grappes: Array[Dictionary] = []
var _lum: Array[ShaderMaterial] = []
var _voix: AudioStreamPlayer3D
var _clic: AudioStreamPlayer3D
var _rond: MeshInstance3D
var _sphere: MeshInstance3D
var _anneaux: Array = []
var _ombres: Array[MeshInstance3D] = []
var _iann := 0


class Patte:
	var lache := false
	var c := ""
	var haut := ""
	var bas := ""
	var pied := ""
	var parent := ""
	var cote := 1.0
	var bout := Vector3.ZERO
	var l1 := 0.0
	var l2 := 0.0
	var plante := Vector3.ZERO
	var r1: Basis
	var r2: Basis
	var trio := 0
	var decal := 0.0
	var p := Vector3.ZERO
	var n := Vector3.UP
	var de := Vector3.ZERO
	var vers := Vector3.ZERO
	var nv := Vector3.UP
	var u := -1.0
	var duree := 0.2


class Zone extends Area3D:
	var bete: Tympane
	var genre := "corps"
	var i := 0

	func toucher_tir(g: String, p: Vector3, dir: Vector3) -> Vector3:
		return bete.recevoir(g, p, dir, self)


func _ready() -> void:
	add_to_group("boss")
	add_to_group("oreilles")
	add_to_group("scannables")
	add_to_group("lisse")
	top_level = true
	_modele = MODELE.instantiate()
	_modele.top_level = true
	add_child(_modele)
	_anime = AnimeOs.new(_modele)
	_sq = _anime.sq
	_anime.teinter("tympane", Color(0.90, 0.88, 0.94), 0.35, Color(0.62, 0.52, 0.95), 0.34)
	for d in _anime.dessins():
		d.custom_aabb = AABB(Vector3(-4, -3, -4), Vector3(8, 6, 8))
		for k in d.mesh.get_surface_count():
			var m: ShaderMaterial = d.get_surface_override_material(k)
			if m.get_shader_parameter("lueur") > 0.0:
				_lum.append(m)
	for c in [["G", 1.0], ["D", -1.0]]:
		for q in [["A", "buste", Vector3(0.65, 0, 0.76)], ["M", "ventre", Vector3(0.685, 0, -0.04)], ["R", "bassin", Vector3(0.635, 0, -1.0)]]:
			_patte(q[0] + c[0], q[1], Vector3(q[2].x * c[1], 0, q[2].z), c[1])
	for n in _anime.os:
		if n.begins_with("ev") or n.begins_with("ex"):
			var base: String = "ev" + n.substr(2)
			var r := _anime.origine("ex" + n.substr(2)) - _anime.origine(base)
			_axes[n] = r.cross(Vector3(0, -0.15, -1)).normalized()
	_poser_grappes()
	_poser_zones()
	_voix = _hp(24.0)
	_clic = _hp(9.0)
	_clic.stream = Sons.son("toc")
	_signes()
	_au_plafond()
	_squelette(0.0)
	_modele.reset_physics_interpolation()


func _hp(portee: float) -> AudioStreamPlayer3D:
	var a := AudioStreamPlayer3D.new()
	a.bus = &"Effets"
	a.unit_size = portee
	a.max_distance = 140.0
	add_child(a)
	return a


func _patte(c: String, parent: String, bout: Vector3, cote: float) -> void:
	var q := Patte.new()
	q.c = c
	q.haut = "haut" + c
	q.bas = "bas" + c
	q.pied = "pied" + c
	q.parent = parent
	q.bout = bout
	q.cote = cote
	var a := _anime.origine(q.haut)
	var g := _anime.origine(q.bas)
	var p := _anime.origine(q.pied)
	q.l1 = a.distance_to(g)
	q.l2 = g.distance_to(p)
	q.plante = bout - p
	q.r1 = _repere(g - a, Vector3(cote * 0.5, 1, 0)).inverse()
	q.r2 = _repere(p - g, Vector3(cote * 0.5, 1, 0)).inverse()
	# trois pattes portent pendant que les trois autres avancent
	q.trio = 0 if c in ["AG", "MD", "RG"] else 1
	q.decal = {"AG": 0.0, "MD": 0.08, "RG": 0.16, "AD": 0.5, "MG": 0.58, "RD": 0.66}[c]
	_pattes.append(q)


static func _repere(d: Vector3, pole: Vector3) -> Basis:
	var y := -d.normalized()
	var x := y.cross(pole).normalized()
	return Basis(x, y, x.cross(y))


## Quatre grappes de grands cristaux, plantées le long de l'échine. Ce sont elles qu'il faut briser.
func _poser_grappes() -> void:
	var forme: Mesh = load("res://scenes/region/grottes/cristal_chant.res")
	var r := RandomNumberGenerator.new()
	r.seed = 4
	for g in [["buste", Vector3(0, 0.64, 0.50), 1.0], ["ventre", Vector3(0, 0.55, -0.10), 1.12], ["bassin", Vector3(0, 0.53, -0.76), 1.0], ["queue1", Vector3(0, 0.40, -1.26), 0.66]]:
		var a := BoneAttachment3D.new()
		_sq.add_child(a)
		a.bone_name = g[0]
		var base := Node3D.new()
		base.transform = _sq.get_bone_global_rest(_anime.os[g[0]]).affine_inverse() * Transform3D(Basis.IDENTITY, g[1])
		a.add_child(base)
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/chanteur.gdshader")
		m.set_shader_parameter("teinte", Vector3(VIOLET.r, VIOLET.g, VIOLET.b))
		var l: Array[MeshInstance3D] = []
		for i in 6:
			var d := MeshInstance3D.new()
			d.mesh = forme
			d.material_override = m
			var h: float = (0.52 if i == 0 else r.randf_range(0.22, 0.40)) * g[2]
			d.scale = Vector3(h * 1.0, h, h * 1.0)
			var c := TAU * i / 5.0 + r.randf_range(-0.3, 0.3)
			var e := 0.0 if i == 0 else r.randf_range(0.10, 0.17)
			var serre: float = 1.0 if g[0] != "queue1" else 0.45
			d.position = Vector3(cos(c) * e * 0.8 * serre, -0.06, sin(c) * e * 1.3)
			d.basis = Basis(Vector3(sin(c), 0, -cos(c)), 0.0 if i == 0 else -r.randf_range(0.35, 0.75) * serre) * Basis(Vector3.RIGHT, -0.35) * Basis(Vector3.UP, r.randf() * TAU) * Basis.from_scale(d.scale)
			base.add_child(d)
			l.append(d)
		var z := _zone(base, Vector3(0, 0.16, -0.03), 0.30, "grappe")
		z.i = _grappes.size()
		_grappes.append({"vie": GRAPPE, "base": base, "mat": m, "dessins": l, "zone": z})


func _zone(parent: Node3D, p: Vector3, r: float, genre: String) -> Zone:
	var z := Zone.new()
	z.bete = self
	z.genre = genre
	z.collision_layer = 0
	z.collision_mask = 0
	z.monitoring = false
	z.position = p
	var f := CollisionShape3D.new()
	f.shape = SphereShape3D.new()
	f.shape.radius = r
	z.add_child(f)
	parent.add_child(z)
	z.add_to_group("zones_tympane")
	return z


func _poser_zones() -> void:
	for q in [["buste", Vector3(0, 0.40, 0.52), 0.30], ["ventre", Vector3(0, 0.36, 0.12), 0.29], ["ventre", Vector3(0, 0.36, -0.30), 0.27], ["bassin", Vector3(0, 0.36, -0.78), 0.26], ["queue1", Vector3(0, 0.34, -1.20), 0.19], ["queue2", Vector3(0, 0.30, -1.60), 0.15], ["queue4", Vector3(0, 0.22, -2.2), 0.11], ["tete", Vector3(0, 0.38, 1.10), 0.25], ["tete", Vector3(0, 0.35, 1.36), 0.17], ["cou", Vector3(0, 0.62, 0.90), 0.62]]:
		var a := BoneAttachment3D.new()
		_sq.add_child(a)
		a.bone_name = q[0]
		_zone(a, _sq.get_bone_global_rest(_anime.os[q[0]]).affine_inverse() * (q[1] as Vector3), q[2], "eventail" if q[0] == "cou" else "corps")


## Ce qui se lit dans l'air : le rond de chute, l'onde du cri, et un anneau là où elle a entendu quelque chose.
func _signes() -> void:
	_rond = _tore(0.86, 1.0, Color("ff4a2b"))
	# en pleine lumière, une couleur ajoutée devient blanche : celui-ci doit rester rouge
	_rond.material_override.blend_mode = BaseMaterial3D.BLEND_MODE_MIX
	_rond.visible = false
	for i in 4:
		var a := _tore(0.90, 1.0, VIOLET)
		a.visible = false
		_anneaux.append([a, 9.0, 1.0])
	_sphere = MeshInstance3D.new()
	_sphere.mesh = SphereMesh.new()
	_sphere.mesh.radius = 1.0
	_sphere.mesh.height = 2.0
	_sphere.mesh.radial_segments = 40
	_sphere.mesh.rings = 20
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.disable_fog = true
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = Color(VIOLET, 0.25)
	_sphere.material_override = m
	_sphere.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_sphere.top_level = true
	_sphere.visible = false
	add_child(_sphere)
	# une ombre douce sous le corps : la roche est éclairée d'avance, elle n'en porte pas
	var deg := GradientTexture2D.new()
	deg.fill = GradientTexture2D.FILL_RADIAL
	deg.fill_from = Vector2(0.5, 0.5)
	deg.fill_to = Vector2(0.5, 0.0)
	deg.width = 64
	deg.height = 64
	deg.gradient = Gradient.new()
	deg.gradient.set_color(0, Color(0, 0, 0.02, 0.62))
	deg.gradient.set_color(1, Color(0, 0, 0.02, 0.0))
	var mo := AnimeOs.voile(Color.WHITE)
	mo.albedo_texture = deg
	for i in 4:
		var q := MeshInstance3D.new()
		q.mesh = PlaneMesh.new()
		q.mesh.size = [Vector2(2.5, 2.4), Vector2(2.7, 2.6), Vector2(2.4, 2.4), Vector2(1.0, 3.4)][i]
		q.material_override = mo
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		q.top_level = true
		add_child(q)
		_ombres.append(q)


func _tore(a: float, b: float, c: Color) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = TorusMesh.new()
	m.mesh.inner_radius = a
	m.mesh.outer_radius = b
	m.mesh.rings = 36
	m.mesh.ring_segments = 4
	var v := AnimeOs.voile(c)
	v.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	v.disable_fog = true
	m.material_override = v
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.top_level = true
	add_child(m)
	return m


# --- ce que voient les autres scripts ------------------------------------------
func en_combat() -> bool:
	return etat != Etat.DORT and etat != Etat.MORT


func ralentie() -> bool:
	return etat == Etat.SONNE


func _joueur() -> Joueur:
	return antre._region.joueur


## Sonnée : la grappe intacte la plus proche du viseur. Sinon, le corps.
func centre() -> Vector3:
	var cam := get_viewport().get_camera_3d()
	if etat == Etat.SONNE and cam:
		var mieux := Vector3.INF
		var amin := 9.0
		for g in _grappes:
			if g.vie <= 0.0:
				continue
			var p: Vector3 = (g.zone as Node3D).global_position
			var a := (p - cam.global_position).angle_to(-cam.global_basis.z)
			if a < amin:
				amin = a
				mieux = p
		if mieux != Vector3.INF:
			return mieux
	if etat == Etat.CRI and not _fait:
		return _tete() + _n * 0.9
	return _modele.global_transform * Vector3(0, 0.45, 0.3)


func fiche() -> Array:
	if etat == Etat.MORT:
		return []
	return ["tympane", "Tympane", "Aucun œil. L'éventail entend un pas de course à vingt mètres, et rien quand tu marches. Debout, tout ricoche. Fais-la foncer dans un cristal ou un mur, puis brise les grappes de son dos."]


## Le devant de la tête, dans le monde.
func _tete() -> Vector3:
	var m: Array = _M.get("tete", [Quaternion.IDENTITY, Vector3(0, 0.4, 0.92)])
	return _modele.global_transform * ((m[1] as Vector3) + (m[0] as Quaternion) * Vector3(0, -0.02, 0.42))


func _dire(cle: String, texte: String, duree := 3.5, repos := 9999.0) -> void:
	var t := Time.get_ticks_msec() / 1000.0
	if t < float(_dits.get(cle, -1.0)):
		return
	_dits[cle] = t + repos
	_joueur().message.emit(texte, duree)


func _crier(nom: String, h: float, db := 0.0) -> void:
	_voix.stream = Sons.son(nom)
	_voix.pitch_scale = h * randf_range(0.95, 1.05)
	_voix.volume_db = db
	_voix.play()


# --- l'oreille --------------------------------------------------------------------
## Tout ce qui fait du bruit passe par ici (voir Ouie).
func entendre(p: Vector3, force: float) -> void:
	if not etat in [Etat.RODE, Etat.ECOUTE, Etat.ALERTE, Etat.CHERCHE, Etat.PLAFOND, Etat.GRIMPE]:
		return
	var plat := Vector2(p.x - antre.global_position.x, p.z - antre.global_position.z).length()
	if plat > 40.0:
		return
	var e := force - _p.distance_to(p) * 0.012
	if etat in [Etat.ECOUTE, Etat.CHERCHE]:
		e *= 1.35
	if e < 0.12 or e < _force:
		return
	_force = e
	_bruit = p
	_anneau(p, force)
	match etat:
		Etat.RODE, Etat.ECOUTE, Etat.CHERCHE:
			_passer(Etat.ALERTE, 0.48 if nuit else 0.64)
			_crier("tym_alerte", 1.0, -3.0)
		Etat.PLAFOND:
			if not _fait:
				_fait = true
				_t = 0.72
				_crier("tym_alerte", 0.9, -1.0)
				_montrer_chute()


## Un anneau à l'endroit du bruit : on voit ce qu'elle a entendu.
func _anneau(p: Vector3, force: float) -> void:
	var a: Array = _anneaux[_iann]
	_iann = (_iann + 1) % _anneaux.size()
	a[0].global_position = p + Vector3(0, 0.15, 0)
	a[0].reset_physics_interpolation()
	a[1] = 0.0
	a[2] = 1.2 + force * 2.6


## Les pas, les glissades et les sauts de Soren. Marcher ne s'entend pas.
func _ecouter_soren(j: Joueur, dt: float) -> void:
	_pas -= dt
	var sol := j.au_sol()
	var v := Vector2(j.velocity.x, j.velocity.z).length()
	if sol and not _sol_avant and _vy < -5.0:
		entendre(j.global_position, 0.45)
	_sol_avant = sol
	_vy = j.velocity.y
	if _pas <= 0.0 and v > 4.6 and (sol or j.sur_mur()):
		_pas = 0.34
		entendre(j.global_position, 0.42 if j.bas else lerpf(0.24, 0.42, clampf((v - 4.6) / 6.5, 0.0, 1.0)))


# --- dégâts -------------------------------------------------------------------------
## Renvoie la normale où le tir ricoche, ou zéro s'il porte.
func recevoir(genre: String, p: Vector3, dir: Vector3, z: Zone) -> Vector3:
	if not en_combat():
		return -dir
	var c := (z.get_child(0) as Node3D).global_position
	var n := (p - c).normalized()
	if z.genre == "eventail":
		if etat == Etat.CRI and not _fait and not _doux and genre == "charge":
			_t_cri = 14.0
			Etincelles.creer(get_parent(), p, Color("ff8fb0"), 26, 9.0, 0.14)
			_flash = 0.2
			_assommer(3.6)
			_dire("coupe", "En plein dans l'éventail. Son cri lui reste dans la gorge.", 3.0, 20.0)
		return Vector3.ZERO
	if etat != Etat.SONNE:
		Etincelles.creer(get_parent(), p, VIOLET, 6, 8.0, 0.07)
		Sons.jouer_ici("chant", p, -9.0, randf_range(1.7, 2.1))
		if z.genre == "corps" and etat != Etat.CHARGE:
			_dire("dure", "Debout, tout ricoche sur elle. Il faut la sonner : fais du bruit ailleurs, près d'un cristal.", 4.5, 16.0)
		return n if n.dot(dir) < -0.05 else -dir
	var d: float = {"charge": 5.0, "percuteur": 3.0, "percuteur_fort": 8.0, "eclats": 0.55, "eclats_forts": 0.8}.get(genre, 1.0)
	var i := z.i if z.genre == "grappe" else -1
	if i < 0 or _grappes[i].vie <= 0.0:
		# à côté : la grappe la plus proche en prend une part
		d *= 0.35
		var dmin := 1.6
		i = -1
		for k in _grappes.size():
			var e: float = (_grappes[k].zone as Node3D).global_position.distance_to(p)
			if _grappes[k].vie > 0.0 and e < dmin:
				dmin = e
				i = k
	if i < 0:
		return Vector3.ZERO
	var g := _grappes[i]
	g.vie -= d
	vie = 0.0
	for k in _grappes:
		vie += maxf(0.0, k.vie)
	_flash = 0.12
	Etincelles.creer(get_parent(), p, VIOLET.lightened(0.3), 16 if genre == "charge" else 7, 8.0, 0.11)
	Sons.jouer_ici("chant", p, -3.0, 1.2 + 0.7 * (1.0 - clampf(g.vie / GRAPPE, 0.0, 1.0)))
	if g.vie <= 0.0:
		_briser(g)
	return Vector3.ZERO


func _briser(g: Dictionary) -> void:
	var p: Vector3 = (g.zone as Node3D).global_position
	(g.zone as Area3D).collision_layer = 0
	for k in (g.dessins as Array).size():
		var d: MeshInstance3D = g.dessins[k]
		# il reste des chicots
		if k % 2 == 0:
			d.visible = false
		else:
			d.scale *= Vector3(1.0, 0.3, 1.0)
	Effets.ici(self).debris(p, _n, VIOLET, 22, 7.0, 0.2)
	Etincelles.creer(get_parent(), p, VIOLET, 34, 10.0, 0.22)
	Sons.jouer_ici("explose", p, 0.0, 1.6)
	_crier("tym_mal", 0.9, 3.0)
	_joueur().secouer(0.3)
	_flash = 0.3
	if vie <= 0.0:
		_mourir()
		return
	var reste := 0
	for k in _grappes:
		reste += 1 if k.vie > 0.0 else 0
	_dire("reste%d" % reste, "Une grappe de moins. Il en reste %s." % ["", "une", "deux", "trois"][reste], 2.5)
	_t = minf(_t, 1.4)


func _mourir() -> void:
	vie = 0.0
	etat = Etat.MORT
	_t = 0.0
	_onde = -1.0
	_rond.visible = false
	nuit = false
	for g in ["cibles", "oreilles", "scannables"]:
		remove_from_group(g)
	for z in get_tree().get_nodes_in_group("zones_tympane"):
		z.collision_layer = 0
	var j := _joueur()
	j.invulnerable = 4.0
	Engine.time_scale = 0.35
	_crier("tym_meurt", 1.0, 6.0)
	await get_tree().create_timer(1.2, true, false, true).timeout
	if not is_inside_tree():
		return
	Engine.time_scale = 1.0
	await get_tree().create_timer(1.6).timeout
	if not is_inside_tree():
		return
	# elle recrache ce qu'elle avait avalé
	Etincelles.creer(get_parent(), _tete(), Color("b2e386"), 30, 7.0, 0.14)
	Sons.jouer("energie", -6.0, 0.7)
	vaincue.emit(_tete() + _av * 1.4)


func _exit_tree() -> void:
	Engine.time_scale = 1.0


# --- la surface ------------------------------------------------------------------------
func _rayon(a: Vector3, b: Vector3) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(a, b, 1)
	q.exclude = _exclus()
	return get_world_3d().direct_space_state.intersect_ray(q)


var _rids: Array[RID] = []


## Les grands cristaux ne sont pas du sol : elle ne leur monte pas dessus.
func _exclus() -> Array[RID]:
	if _rids.is_empty():
		for c in antre.carillons():
			_rids.append(c.get_rid())
		if antre._herse:
			_rids.append(antre._herse.get_rid())
	return _rids


## Avance le cou le long de la surface, et l'incline avec elle.
func _avancer(v: float, dt: float) -> void:
	_v = v
	var q := _p + _av * v * dt
	var r := _rayon(q + _n * 1.4, q - _n * 2.4)
	var n: Vector3 = r.normal if not r.is_empty() else _n
	var devant := _rayon(_p + _n * 0.9, _p + _n * 0.9 + _av * 1.9)
	if not devant.is_empty():
		n = n.lerp(devant.normal, clampf(1.25 - (_p + _n * 0.9).distance_to(devant.position) / 1.9, 0.0, 1.0)).normalized()
	if not r.is_empty():
		_p = r.position
	elif not devant.is_empty():
		_p = devant.position
	_n = _n.slerp(n, 1.0 - exp(-(2.0 + absf(v) * 1.1) * dt)).normalized()
	_av = (_av - _n * _av.dot(_n)).normalized()
	if _tp.is_empty() or _tp[0].distance_to(_p) > PAS_TRACE:
		_tp.insert(0, _p)
		_tn.insert(0, _n)
		if _tp.size() > 72:
			_tp.resize(72)
			_tn.resize(72)


## Tourne vers une direction, d'un angle limité.
func _tourner(d: Vector3, taux: float, dt: float) -> float:
	d = d - _n * d.dot(_n)
	if d.length() < 0.05:
		return 0.0
	var a := _av.signed_angle_to(d.normalized(), _n)
	_av = _av.rotated(_n, clampf(a, -taux * dt, taux * dt)).normalized()
	return a


## Place et normale à une distance donnée derrière le cou, le long du chemin.
func _sur_trace(s: float) -> Array:
	var a := _p
	var na := _n
	for i in _tp.size():
		var l := a.distance_to(_tp[i])
		if l >= s and l > 0.001:
			return [a.lerp(_tp[i], s / l), na.slerp(_tn[i], s / l).normalized()]
		s -= l
		a = _tp[i]
		na = _tn[i]
	return [a - (_av if _tp.size() < 2 else (_tp[-2] - _tp[-1]).normalized()) * s, na]


## Étale le corps en ligne droite derrière un point, en suivant la surface.
func _tracer(p: Vector3, av: Vector3, n: Vector3) -> void:
	_tp.clear()
	_tn.clear()
	var q := p
	var m := n
	for i in 64:
		var r := _rayon(q + m * 2.0, q - m * 5.0)
		if not r.is_empty():
			q = r.position
			m = m.lerp(r.normal, 0.35).normalized()
		_tp.append(q)
		_tn.append(m)
		av = (av - m * av.dot(m)).normalized()
		q -= av * PAS_TRACE
	_p = _tp[0]
	_n = _tn[0]
	_av = (_tp[0] - _tp[4]).normalized()


func _sol(x: float, z: float) -> Vector3:
	var c := antre.global_position
	var r := _rayon(Vector3(x, c.y + 5.0, z), Vector3(x, c.y - 5.0, z))
	return r.position if not r.is_empty() else Vector3(x, c.y, z)


func _au_plafond() -> void:
	var c := antre.global_position
	var r := _rayon(c + Vector3(0, 6, 0), c + Vector3(0, 40, 0))
	var h: Vector3 = r.position if not r.is_empty() else c + Vector3(0, 18, 0)
	_tracer(h, Vector3(0.6, 0, 0.8), Vector3.DOWN)
	for q in _pattes:
		q.u = -1.0
		q.p = Vector3.ZERO


# --- le combat ---------------------------------------------------------------------------
func _passer(e: Etat, t: float) -> void:
	etat = e
	_t = t
	_duree = t
	_fait = false
	visee_fine = e != Etat.SONNE
	aide_max = 9.0 if e == Etat.SONNE or e == Etat.CRI else 0.03


## Soren est entré : elle se laisse tomber du plafond.
func eveiller() -> void:
	if etat != Etat.DORT:
		return
	add_to_group("cibles")
	for z in get_tree().get_nodes_in_group("zones_tympane"):
		z.collision_layer = 4 if z.genre != "grappe" or _grappes[z.i].vie > 0.0 else 0
	_force = 0.0
	_t_cri = 11.0
	_t_grimpe = 15.0
	_crier("tym_rage", 1.0, 5.0)
	var c := antre.global_position
	for i in 5:
		Etincelles.creer(get_parent(), _p + Vector3(randf_range(-3, 3), -0.5, randf_range(-3, 3)), Color("8a93b8"), 14, 2.0, 0.2)
	var d := _joueur().global_position - c
	_tomber(_sol(c.x, c.z), Vector3(d.x, 0, d.z).normalized(), 0.95, true)


## Soren est tombé ou parti : elle remonte. Les grappes brisées le restent.
func rendormir() -> void:
	remove_from_group("cibles")
	for z in get_tree().get_nodes_in_group("zones_tympane"):
		z.collision_layer = 0
	_passer(Etat.DORT, 0.0)
	_onde = -1.0
	_sphere.visible = false
	_rond.visible = false
	_vol = {}
	_v = 0.0
	_au_plafond()
	_squelette(0.0)
	_modele.reset_physics_interpolation()


func _assommer(t: float) -> void:
	_sonnes += 1
	_passer(Etat.SONNE, t)
	_v = 0.0
	_joueur().secouer(0.4)
	Sons.jouer("explose", -4.0, 0.9)
	_crier("tym_mal", 1.05, 3.0)
	_dire("sonnee", "Elle est sonnée ! Brise les cristaux de son dos.", 3.0, 25.0)


func _physics_process(dt: float) -> void:
	_flash -= dt
	_force = maxf(0.0, _force - dt * 0.55)
	var j := _joueur()
	if etat == Etat.DORT:
		if j.global_position.distance_to(antre.global_position) > 60.0:
			return
		_ouvert = 0.12 + 0.05 * sin(Time.get_ticks_msec() * 0.0011)
		_squelette(dt)
		_couleurs()
		return
	if etat == Etat.MORT:
		_t += dt
		_v = 0.0
		if _t > 8.0 and _vol.is_empty():
			set_physics_process(false)
	elif j.actif:
		_ecouter_soren(j, dt)
		_agir(j, dt)
	_onde_avance(j, dt)
	_signes_avance(dt)
	_postures(j, dt)
	_squelette(dt)
	_couleurs()


## Rend vrai si le coup a mis Soren à terre : elle est déjà remontée.
func _blesser(j: Joueur, n: float, origine: Vector3) -> bool:
	j.blesser(n, origine)
	return etat == Etat.DORT


## Son corps prend de la place : Soren ne passe pas au travers.
func _ecarter(j: Joueur, dt: float) -> void:
	for i in 5:
		var d: Vector3 = j.global_position - _noeuds[i][0]
		if d.dot(_noeuds[i][1]) > 1.3 or d.dot(_noeuds[i][1]) < -1.6:
			continue
		d.y = 0.0
		var l := d.length()
		if l < 1.05:
			d = d / l if l > 0.05 else _av.cross(Vector3.UP)
			var v := j.velocity.dot(d)
			j.velocity += d * (maxf(0.0, 3.0 - v) * minf(1.0, 14.0 * dt) + maxf(0.0, -v))
			return


func _agir(j: Joueur, dt: float) -> void:
	_t -= dt
	if _vol.is_empty() and etat != Etat.CHARGE:
		_ecarter(j, dt)
	_t_cri -= dt
	_t_grimpe -= dt
	_cliquer(dt)
	var tete := _tete()
	var c := antre.global_position
	match etat:
		Etat.TOMBE:
			_en_chute(j)
		Etat.RODE:
			if _p.distance_to(_but) < 2.6 or _but == Vector3.ZERO:
				_choisir_but()
			_marcher(_but, 3.9 if nuit else 3.2, 1.5, dt)
			_froler(j, tete)
			if _t <= 0.0 and etat == Etat.RODE:
				_decider()
		Etat.ECOUTE:
			_avancer(0.0, dt)
			_froler(j, tete)
			if _t <= 0.0 and etat == Etat.ECOUTE:
				_passer(Etat.RODE, randf_range(2.6, 4.2))
		Etat.ALERTE:
			var a := _tourner(_bruit - _p, 5.2, dt)
			_avancer(2.4 if absf(a) > 0.25 else 0.4, dt)
			if _t <= 0.0:
				_foncer(a)
		Etat.CHARGE:
			_charger(j, tete, dt)
		Etat.CHERCHE:
			_avancer(maxf(0.0, _v - 26.0 * dt), dt)
			if _v < 0.5:
				_froler(j, tete)
			if _t <= 0.0 and etat == Etat.CHERCHE:
				_passer(Etat.RODE, randf_range(1.6, 3.0))
				_choisir_but()
		Etat.MORD:
			if not _fait:
				_tourner(_bruit - _p, 4.0, dt)
			_avancer(7.0 if _fait and _t > 0.45 else 0.3, dt)
			if not _fait and _t <= 0.62:
				_fait = true
				Sons.jouer_ici("morsure", tete, 0.0, 0.6)
				if tete.distance_to(j.global_position + Vector3(0, 0.9, 0)) < 2.5:
					if _blesser(j, DEGATS.morsure, _p):
						return
			if _t <= 0.0:
				_passer(Etat.CHERCHE, 1.0)
		Etat.QUEUE:
			_avancer(0.0, dt)
			if not _fait and _t <= 0.42:
				_fait = true
				_v = 0.0
				Sons.jouer_ici("dash", _noeuds[3][0], 0.0, 0.55)
				var d: Vector3 = j.global_position - _noeuds[3][0]
				if d.length() < 5.6 and d.normalized().dot(_av) < 0.35 and d.dot(_n) < 1.3:
					if _blesser(j, DEGATS.queue, _noeuds[3][0]):
						return
			if _t <= 0.0:
				_passer(Etat.CHERCHE, 0.7)
		Etat.SONNE:
			_avancer(0.0, dt)
			if _t <= 0.0:
				_passer(Etat.REPREND, 0.9)
				_crier("tym_grogne", 1.0, 2.0)
		Etat.REPREND:
			_avancer(0.0, dt)
			if _t <= 0.0:
				if not nuit and vie <= vie_max * 0.5:
					_hurler(false)
				elif _t_grimpe <= 0.0:
					_grimper()
				else:
					_passer(Etat.RODE, randf_range(1.2, 2.2))
		Etat.CRI:
			_tourner(j.global_position - _p if _doux else _bruit - _p, 1.6, dt)
			_avancer(0.0, dt)
			if not _fait and _t <= 1.15:
				_fait = true
				_lacher_onde(tete)
			if _t <= 0.0:
				_passer(Etat.RODE, randf_range(1.5, 2.5))
		Etat.GRIMPE:
			_monter(dt)
		Etat.PLAFOND:
			if _fait:
				_avancer(0.0, dt)
				if _t <= 0.0:
					var b := _bruit
					_tomber(_dans(b, 17.0), _av - Vector3(0, _av.y, 0), 0.62, false)
			else:
				var d := (_force > 0.0 and _bruit != Vector3.ZERO)
				var vise := Vector3(_bruit.x if d else _but.x, _p.y, _bruit.z if d else _but.z)
				_tourner(vise - _p, 1.8, dt)
				_avancer(2.6, dt)
				if Vector2(_p.x - c.x, _p.z - c.z).length() > 11.0:
					_but = Vector3(c.x, _p.y, c.z)
				if _t <= 0.0:
					# rien entendu : elle se laisse tomber où elle est
					_bruit = _dans(_p, 12.0)
					_fait = true
					_t = 0.72
					_montrer_chute()


## Le même point, ramené au sol et dans l'antre.
func _dans(p: Vector3, rmax: float) -> Vector3:
	var c := antre.global_position
	var d := Vector2(p.x - c.x, p.z - c.z).limit_length(rmax)
	return _sol(c.x + d.x, c.z + d.y)


func _choisir_but() -> void:
	var c := antre.global_position
	if randf() < 0.45 and _bruit != Vector3.ZERO:
		_but = _dans(_bruit + Vector3(randf_range(-6, 6), 0, randf_range(-6, 6)), 15.0)
	else:
		var a := randf() * TAU
		var r := randf_range(4.0, 15.5)
		_but = _sol(c.x + sin(a) * r, c.z + cos(a) * r)


func _decider() -> void:
	if _t_cri <= 0.0:
		_hurler(false)
	elif _t_grimpe <= 0.0 and (_sonnes > 0 or nuit):
		_grimper()
	else:
		_passer(Etat.ECOUTE, randf_range(1.5, 2.3))


## Marche vers un point du sol, en contournant les grands cristaux.
func _marcher(but: Vector3, v: float, taux: float, dt: float) -> void:
	var d := but - _p
	d.y = 0.0
	d = d.normalized()
	for k in antre.carillons():
		if k.brise:
			continue
		var e := _p + _av * 1.6 - k.global_position
		e.y = 0.0
		if e.length() < 3.6:
			d += e.normalized() * (3.6 - e.length()) * 0.9
	var c := antre.global_position - _p
	c.y = 0.0
	if c.length() > 16.5:
		d += c.normalized() * (c.length() - 16.5)
	_tourner(d, taux, dt)
	_avancer(move_toward(_v, v, 6.0 * dt), dt)


## Un silencieux qu'elle touche du museau est un silencieux trouvé.
func _froler(j: Joueur, tete: Vector3) -> void:
	if tete.distance_to(j.global_position + Vector3(0, 0.8, 0)) < 2.0 and j.invulnerable <= 0.0:
		_bruit = j.global_position
		_passer(Etat.MORD, 1.0)
		_crier("tym_alerte", 1.15, 1.0)


## Fin de l'alerte : elle a tourné la tête vers le bruit, elle choisit comment l'atteindre.
func _foncer(a: float) -> void:
	var c := antre.global_position
	var plat := Vector2(_bruit.x - c.x, _bruit.z - c.z).length()
	var d := _p.distance_to(_bruit)
	if plat > 23.5:
		# caché dans un tunnel : son cri, lui, y entre
		_hurler(false)
	elif absf(a) > 1.9 and (_noeuds[3][0] as Vector3).distance_to(_bruit) < 5.6:
		_passer(Etat.QUEUE, 0.86)
	elif d < 3.4:
		_passer(Etat.MORD, 1.0)
	else:
		_passer(Etat.CHARGE, 3.0)
		_reste = d + 6.0
		_crier("tym_attaque", 1.0, 3.0)


func _charger(j: Joueur, tete: Vector3, dt: float) -> void:
	var vmax := 16.5 if nuit else 14.5
	var d := _bruit - _p
	if d.length() > 4.0 and d.dot(_av) > 0.0:
		_tourner(d, 0.9, dt)
	_avancer(move_toward(_v, vmax, 38.0 * dt), dt)
	_reste -= _v * dt
	if randf() < dt * 30.0:
		Etincelles.creer(get_parent(), _p - _av * 1.5, Color("8a93b8"), 2, 3.5, 0.16)
	if not _fait and tete.distance_to(j.global_position + Vector3(0, 0.9, 0)) < 1.9:
		_fait = true
		if _blesser(j, DEGATS.charge, _p):
			return
		j.velocity += _av * 7.0
	for k in antre.carillons():
		if not k.brise and Vector2(tete.x - k.global_position.x, tete.z - k.global_position.z).length() < 1.75:
			k.briser(_av)
			_choc(tete, 6.4)
			return
	# la paroi : elle s'y écrase
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(_p + Vector3(0, 1.1, 0), _p + Vector3(0, 1.1, 0) + _av * 3.0, 1))
	if not r.is_empty() and not r.collider is Carillon and r.normal.dot(_av) < -0.4 and absf(r.normal.y) < 0.8 and _v > 8.0:
		Effets.ici(self).debris(r.position, r.normal, Color(0.42, 0.46, 0.60), 22, 6.0, 0.24)
		_choc(r.position, 4.8)
		return
	var c := antre.global_position
	if _reste <= 0.0 or _t <= 0.0 or (Vector2(_p.x - c.x, _p.z - c.z).length() > 20.5 and Vector2(_av.x, _av.z).dot(Vector2(_p.x - c.x, _p.z - c.z)) > 0.0):
		_passer(Etat.CHERCHE, 1.9)
		_force = 0.0


func _choc(p: Vector3, t: float) -> void:
	Etincelles.creer(get_parent(), p, VIOLET, 30, 9.0, 0.2)
	_fait = true
	_assommer(t)


# --- murs et plafond --------------------------------------------------------------------
func _grimper() -> void:
	_t_grimpe = randf_range(17.0, 24.0) if nuit else randf_range(26.0, 34.0)
	_passer(Etat.GRIMPE, 11.0)
	_crier("tym_grogne", 1.1, 0.0)
	# le mur le plus proche, loin des deux tunnels
	var c := antre.global_position
	var a := clampf(fposmod(atan2(_p.x - c.x, _p.z - c.z), TAU), 1.7, 5.4)
	_but = c + Vector3(sin(a), 0, cos(a)) * 25.0


func _monter(dt: float) -> void:
	var c := antre.global_position
	if _n.y > 0.55 and not _fait:
		var d := (_but - _p).normalized()
		for k in antre.carillons():
			var e := _p + _av * 1.6 - k.global_position
			e.y = 0.0
			if not k.brise and e.length() < 3.6:
				d += e.normalized() * (3.6 - e.length()) * 0.9
		_tourner(d, 2.4, dt)
	else:
		_fait = true
		_tourner(c + Vector3(0, 19.0, 0) - _p, 1.6, dt)
	_avancer(move_toward(_v, 6.4, 9.0 * dt), dt)
	if _fait and _n.y < -0.72 and Vector2(_p.x - c.x, _p.z - c.z).length() < 9.5:
		_passer(Etat.PLAFOND, randf_range(4.0, 6.5))
		_but = c + Vector3(randf_range(-6, 6), 19, randf_range(-6, 6))
		_dire("plafond", "Elle est au-dessus. Elle tombera sur le premier bruit.", 3.5, 60.0)
	elif _t <= 0.0:
		_tomber(_dans(_p, 14.0), _av - Vector3(0, _av.y, 0), 0.62, false)


func _montrer_chute() -> void:
	_rond.visible = true
	_rond.global_position = _dans(_bruit, 17.0) + Vector3(0, 0.12, 0)
	_rond.scale = Vector3(3.4, 1.0, 3.4)
	_rond.reset_physics_interpolation()
	Etincelles.creer(get_parent(), _p + Vector3(0, -0.6, 0), Color("8a93b8"), 24, 2.5, 0.2)


## Chute : chaque os part de sa place au plafond et rejoint sa place au sol, en se retournant.
func _tomber(but: Vector3, av: Vector3, t: float, doux: bool) -> void:
	if _noeuds.is_empty():
		_mesurer()
	var de := _noeuds.duplicate(true)
	if av.length() < 0.2:
		av = Vector3(sin(_t * 7.0), 0, cos(_t * 7.0))
	var av0 := _av
	# la tête dépasse le point visé : c'est le ventre qui écrase
	_tracer(_dans(but + av.normalized() * 1.2, 18.5), av.normalized(), Vector3.UP)
	_mesurer()
	_vol = {"de": de, "vers": _noeuds.duplicate(true), "av0": av0, "av1": _av, "but": but, "doux": doux}
	_passer(Etat.TOMBE, t)
	_v = 0.0


func _en_chute(j: Joueur) -> void:
	if _vol.is_empty() or _t > 0.0:
		return
	var but: Vector3 = _vol.but
	var doux: bool = _vol.doux
	_vol = {}
	_rond.visible = false
	for q in _pattes:
		q.u = -1.0
		q.p = Vector3.ZERO
	j.secouer(0.5)
	Sons.jouer_ici("explose", but, 0.0, 0.6)
	for i in 5:
		Etincelles.creer(get_parent(), but + Vector3(randf_range(-2, 2), 0.3, randf_range(-2, 2)), Color("8a93b8"), 16, 6.0, 0.24)
	if doux:
		_doux = true
		_hurler(true)
		return
	for k in antre.carillons():
		for q in _noeuds.slice(0, 4):
			if not k.brise and Vector2(q[0].x - k.global_position.x, q[0].z - k.global_position.z).length() < 2.0:
				k.briser(Vector3.UP)
				_choc(q[0], 6.4)
				return
	if Vector2(j.global_position.x - but.x, j.global_position.z - but.z).length() < 3.4 and j.global_position.y - but.y < 2.2:
		if _blesser(j, DEGATS.chute, but):
			return
	_force = 0.0
	_passer(Etat.CHERCHE, 2.0)


# --- le cri -------------------------------------------------------------------------------
func _hurler(doux: bool) -> void:
	_doux = doux
	_t_cri = randf_range(13.0, 17.0) if nuit else randf_range(18.0, 24.0)
	_passer(Etat.CRI, 2.75)
	if _bruit == Vector3.ZERO:
		_bruit = _joueur().global_position
	_crier("tym_souffle", 1.0, 5.0)
	if doux:
		_joueur().message.emit("La Tympane\nElle n'a pas d'yeux. Elle écoute.", 5.0)
	else:
		_dire("cri", "Elle inspire. Mets un cristal entre vous, ou un tir chargé dans l'éventail !", 3.5, 30.0)


func _lacher_onde(tete: Vector3) -> void:
	_onde = 0.5
	_onde_o = tete
	_onde_fait = false
	_sphere.visible = true
	_crier("tym_cri", 1.0, 7.0)
	Sons.jouer("chant", -4.0, 0.42)
	_joueur().secouer(0.5)
	for k in antre.carillons():
		if not k.brise:
			k.sonner(true)
	if not _doux and not nuit and vie <= vie_max * 0.5:
		nuit = true
		Sons.jouer("coupure", -4.0, 0.6)
		_dire("nuit", "Son cri a soufflé la lumière. Il reste l'éventail, les cristaux, et tes tirs.", 4.5)


## L'onde passe partout, sauf derrière ce qui l'arrête.
func _onde_avance(j: Joueur, dt: float) -> void:
	if _onde < 0.0:
		return
	_onde += 30.0 * dt
	_sphere.global_transform = Transform3D(Basis.from_scale(Vector3.ONE * _onde), _onde_o)
	(_sphere.material_override as StandardMaterial3D).albedo_color.a = 0.22 * clampf(1.0 - _onde / 44.0, 0.0, 1.0)
	var o := j.global_position + Vector3(0, 1.0, 0)
	if not _onde_fait and _onde_o.distance_to(o) < _onde:
		_onde_fait = true
		var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(_onde_o, o, 1))
		if not r.is_empty():
			if not _doux:
				_dire("abri", "L'onde s'est cassée sur l'obstacle.", 2.0, 40.0)
		elif not _doux:
			j.blesser(DEGATS.cri, _onde_o)
			# l'écho lui a dit où il est
			_force = 0.0
			_bruit = j.global_position
		else:
			j.secouer(0.6)
	if _onde > 44.0:
		_onde = -1.0
		_sphere.visible = false


## Elle claque de la langue pour sonder le noir : plus vite quand elle a entendu quelque chose.
func _cliquer(dt: float) -> void:
	_clics -= dt
	if _clics > 0.0 or not etat in [Etat.RODE, Etat.ECOUTE, Etat.ALERTE, Etat.CHERCHE, Etat.PLAFOND, Etat.GRIMPE]:
		return
	_clics = 0.085 if etat == Etat.ALERTE or etat == Etat.PLAFOND and _fait else (0.12 if randf() < 0.55 else randf_range(0.5, 1.1))
	_clic.volume_db = -3.0
	_clic.pitch_scale = randf_range(1.5, 1.75)
	_clic.play()


func _signes_avance(dt: float) -> void:
	for a in _anneaux:
		if a[1] > 1.0:
			if a[0].visible:
				a[0].visible = false
			continue
		a[1] += dt / 0.7
		a[0].visible = true
		a[0].scale = Vector3.ONE * lerpf(0.3, a[2], 1.0 - pow(1.0 - minf(a[1], 1.0), 2.0))
		a[0].material_override.albedo_color.a = 0.55 * (1.0 - minf(a[1], 1.0))
	if _rond.visible:
		_rond.material_override.albedo_color.a = 0.65 + 0.3 * sin(Time.get_ticks_msec() * 0.02)


# --- le corps ----------------------------------------------------------------------------
## Éventail, gueule, tête, cambrure : ce que dit son corps avant qu'elle agisse.
func _postures(j: Joueur, dt: float) -> void:
	var t := Time.get_ticks_msec() / 1000.0
	var o := 0.55
	var g := 0.05 + 0.04 * sin(t * 2.0)
	var h := -0.02 + 0.012 * sin(t * 1.9)
	var r := Vector2(sin(t * 0.9) * 0.22, 0.0)
	var c := 0.0
	var q := 0.0
	var k := 7.0
	match etat:
		Etat.ECOUTE:
			o = 1.0
			r = Vector2(sin(t * 1.5) * 0.55, 0.10)
			c = 0.12
		Etat.ALERTE:
			o = 1.08
			k = 18.0
			h = -0.08
			g = 0.16
			r = Vector2(0, 0.05)
		Etat.CHARGE:
			o = 0.10
			g = 0.42
			h = 0.02
			r = Vector2.ZERO
			k = 14.0
		Etat.CHERCHE:
			o = 0.75
			r = Vector2(sin(t * 4.2) * 0.45, -0.22)
		Etat.MORD:
			o = 0.7
			k = 20.0
			g = 0.65 if not _fait else 0.0
			c = 0.30 if not _fait else -0.12
		Etat.QUEUE:
			k = 16.0
			o = 0.4
			q = -1.0 if not _fait else 1.0
		Etat.SONNE:
			o = 0.34 + 0.05 * sin(t * 3.0)
			h = -0.19
			g = 0.30 + 0.06 * sin(t * 2.6)
			r = Vector2(sin(t * 2.3) * 0.35, -0.28)
			k = 9.0
		Etat.REPREND:
			o = 0.8
			g = 0.4
			r = Vector2(sin(t * 14.0) * 0.3, 0.1)
		Etat.CRI:
			k = 6.0 if not _fait else 20.0
			o = 0.75 if not _fait else 1.18
			c = 0.42 if not _fait else 0.30
			g = 0.12 if not _fait else 0.72
			r = Vector2(0, 0.25 if not _fait else 0.0)
		Etat.TOMBE:
			o = 1.0
			g = 0.5
		Etat.GRIMPE:
			o = 0.3
			h = -0.05
		Etat.PLAFOND:
			o = 0.9
			r = Vector2(sin(t * 1.7) * 0.4, 0.0)
			h = -0.05
		Etat.MORT:
			o = 0.16
			h = -0.20
			g = 0.35
			r = Vector2(0.25, -0.30)
			k = 1.6
	var a := 1.0 - exp(-k * dt)
	_ouvert = lerpf(_ouvert, o, a)
	_gueule = lerpf(_gueule, g, a)
	_haut = lerpf(_haut, h, a)
	_regard = _regard.lerp(r, a)
	_cambre = lerpf(_cambre, c, a)
	_queue = lerpf(_queue, q, a)


func _mesurer() -> void:
	_noeuds.resize(ECARTS.size())
	for i in ECARTS.size():
		_noeuds[i] = _sur_trace(ECARTS[i] * E)


func _base(av: Vector3, n: Vector3) -> Basis:
	var x := n.cross(av).normalized()
	if x.length() < 0.5:
		x = Vector3.RIGHT
	var y := av.cross(x).normalized()
	return Basis(x, y, x.cross(y))


func _squelette(dt: float) -> void:
	_mesurer()
	var av := _av
	if not _vol.is_empty():
		var u := clampf(1.0 - _t / _duree, 0.0, 1.0)
		var w := smoothstep(0.0, 0.85, u)
		for i in _noeuds.size():
			var a: Array = _vol.de[i]
			var b: Array = _vol.vers[i]
			var p: Vector3 = (a[0] as Vector3).lerp(b[0], u)
			p.y = lerpf(a[0].y, b[0].y, u * u)
			# se retourner en roulant sur le flanc : jamais la tête la première
			var axe: Vector3 = _vol.av1
			_noeuds[i] = [p, (b[1] as Vector3).rotated(axe, PI * (1.0 - w))]
		av = (_vol.av0 as Vector3).slerp(_vol.av1, w).normalized() if (_vol.av0 as Vector3).dot(_vol.av1) > -0.95 else _vol.av1
	var t := Time.get_ticks_msec() / 1000.0
	_phase = fposmod(_phase + dt * (0.35 + _v * 0.36) * (1.0 if _v > 0.3 else 0.0), 1.0)
	var fw: Array[Vector3] = [av]
	for i in range(1, 4):
		fw.append((_noeuds[i - 1][0] - _noeuds[i][0]).normalized())
	for i in range(4, 9):
		fw.append((_noeuds[i][0] - _noeuds[i + 1][0]).normalized())
	var bv := _base(fw[2], _noeuds[2][1])
	# son dernier souffle : la respiration, la queue et l'éventail s'arrêtent peu à peu
	var vif := 1.0 if etat != Etat.MORT else clampf(1.0 - _t / 3.0, 0.0, 1.0)
	var souffle := 0.006 * sin(t * 2.2) * vif
	var inv := bv.transposed()
	var origine: Vector3 = _noeuds[2][0] + bv * (Vector3(0, _haut + souffle, 0.12) * E)
	var T := Transform3D(bv * Basis.from_scale(Vector3.ONE * E), origine)
	_modele.global_transform = T
	# l'échine : chaque os suit le chemin, plus l'ondulation de la marche
	var houle := clampf(_v / 4.0, 0.0, 1.0) * (0.10 if _v < 9.0 else 0.17)
	var d := {}
	d.ventre = Quaternion.IDENTITY
	var noms := ["cou", "buste", "ventre", "bassin", "queue1", "queue2", "queue3", "queue4", "queue5"]
	for i in noms.size():
		var ond := houle * sin(TAU * _phase - i * 0.75) * (1.0 + 0.25 * maxi(0, i - 3))
		if i > 3:
			ond += 0.05 * sin(t * 1.4 - i * 0.8) * vif + _queue * (0.30 + 0.06 * i)
			if etat == Etat.ALERTE and i > 6:
				ond += 0.16 * sin(t * 60.0 + i)
		var q := (inv * _base(fw[i], _noeuds[i][1])).get_rotation_quaternion() * Quaternion(Vector3.UP, ond)
		if i <= 1:
			q = q * Quaternion(Vector3.RIGHT, -_cambre * (0.9 if i == 1 else 1.1))
		d[noms[i]] = q
	var parents := {"buste": "ventre", "cou": "buste", "tete": "cou", "bassin": "ventre", "queue1": "bassin", "queue2": "queue1", "queue3": "queue2", "queue4": "queue3", "queue5": "queue4"}
	d.tete = (d.cou as Quaternion) * Quaternion(Vector3.UP, _regard.x) * Quaternion(Vector3.RIGHT, -_regard.y + _cambre * 1.2)
	d.cou = (d.cou as Quaternion) * Quaternion(Vector3.UP, _regard.x * 0.6)
	_M["ventre"] = [d.ventre, _anime.origine("ventre")]
	_anime.fixer("ventre", d.ventre)
	for n in ["buste", "cou", "tete", "bassin", "queue1", "queue2", "queue3", "queue4", "queue5"]:
		var pa: String = parents[n]
		var mp: Array = _M[pa]
		_M[n] = [d[n], (mp[1] as Vector3) + (mp[0] as Quaternion) * (_anime.origine(n) - _anime.origine(pa))]
		_anime.fixer(n, (d[pa] as Quaternion).inverse() * (d[n] as Quaternion))
	_anime.fixer("machoire", Quaternion(Vector3.RIGHT, _gueule))
	for i in 4:
		var k: int = [1, 2, 3, 6][i]
		_ombres[i].visible = _vol.is_empty()
		_ombres[i].global_transform = Transform3D(_base(fw[k], _noeuds[k][1]), _noeuds[k][0] + _noeuds[k][1] * (0.07 + 0.01 * i))
	_eventail(t)
	for q in _pattes:
		_jambe(q, T, dt)


## Les huit rayons de l'éventail : pliés vers la nuque, ou dressés. La membrane frémit au moindre son.
func _eventail(t: float) -> void:
	var f := 0.035 + 0.05 * clampf(_force, 0.0, 1.0) + (0.10 if etat == Etat.CRI and _fait else 0.0)
	if etat == Etat.MORT:
		f *= clampf(1.0 - _t / 3.0, 0.0, 1.0)
	var vit := 34.0 if etat == Etat.CRI and _fait else 9.0
	for n in _axes:
		var k := int(n.substr(2, 1)) + (4 if n.ends_with("D") else 0)
		var pli := 1.28 * (1.0 - _ouvert) + f * sin(t * vit + k * 1.9)
		_anime.fixer(n, Quaternion(_axes[n], pli if n.begins_with("ev") else pli * 0.30 + f * sin(t * vit * 1.3 + k)))


func _jambe(q: Patte, T: Transform3D, dt: float) -> void:
	var mp: Array = _M[q.parent]
	var dp: Quaternion = mp[0]
	var op := _anime.origine(q.parent)
	var large := 1.0 if etat != Etat.SONNE and etat != Etat.MORT else 1.22
	# où le pied se poserait si le corps s'arrêtait là
	var maison: Vector3 = T * ((mp[1] as Vector3) + dp * (Vector3(q.bout.x * large, 0, q.bout.z) - op))
	var n: Vector3 = (T.basis * (dp * Vector3.UP)).normalized()
	var av: Vector3 = (T.basis * (dp * Vector3.BACK)).normalized()
	if not _vol.is_empty():
		# en l'air : les pattes écartées
		q.p = maison - n * 0.25 * E + av * 0.12 * E * sin(_t * 22.0 + q.decal * TAU)
		q.n = n
		q.u = -1.0
	elif q.p == Vector3.ZERO:
		_au_sol(q, maison, n)
		q.p = q.vers
		q.n = q.nv
	elif etat == Etat.MORT:
		# les pattes lâchent une seule fois, sans un bruit, puis plus rien ne bouge
		if not q.lache:
			q.lache = true
			_au_sol(q, maison, n)
			q.de = q.p
		q.u = -1.0
		q.p = q.de.lerp(q.vers, smoothstep(0.2, 2.2, _t - q.decal * 0.4))
		q.n = q.n.lerp(q.nv, 1.0 - exp(-3.0 * dt)).normalized()
	elif _v > 7.0:
		# en pleine charge : une ruée, les pieds griffent le sol
		var c := fposmod(_phase * 1.0 + q.decal, 1.0)
		var x := lerpf(0.62, -0.62, c / 0.5) if c < 0.5 else lerpf(-0.62, 0.62, smoothstep(0.5, 1.0, c))
		var leve := 0.0 if c < 0.5 else sin((c - 0.5) * TAU) * 0.5
		q.p = maison + (av * x + n * leve) * 1.0
		q.n = n
		q.u = -1.0
		if c < 0.5 and q.duree != 1.0:
			q.duree = 1.0
			_griffer(q.p, -9.0)
		elif c >= 0.5:
			q.duree = 0.2
	elif q.u >= 0.0:
		q.u += dt / q.duree
		var s := smoothstep(0.0, 1.0, q.u)
		q.p = q.de.lerp(q.vers, s) + n * sin(PI * clampf(q.u, 0.0, 1.0)) * 0.34
		q.n = q.n.lerp(q.nv, s).normalized()
		if q.u >= 1.0:
			q.u = -1.0
			q.p = q.vers
			_griffer(q.p, -15.0)
	else:
		var loin := q.p.distance_to(maison)
		var libre := true
		for o in _pattes:
			if o.trio != q.trio and o.u >= 0.0:
				libre = false
		if (loin > 0.42 and libre) or loin > 1.3:
			q.duree = clampf(0.30 - _v * 0.022, 0.12, 0.3)
			_au_sol(q, maison + av * _v * q.duree * 1.5, n)
			q.de = q.p
			q.u = 0.0
	# le genou : deux os, le coude levé sur le côté
	var inv := T.affine_inverse()
	var hanche: Vector3 = (mp[1] as Vector3) + dp * (_anime.origine(q.haut) - op)
	var nm := (inv.basis * q.n).normalized()
	var d3 := _base_q(dp * Vector3.BACK, nm)
	if q.u >= 0.0:
		d3 = d3 * Quaternion(Vector3.RIGHT, 0.7 * sin(PI * q.u))
	var cheville := inv * q.p - d3 * q.plante
	var v := cheville - hanche
	var l := clampf(v.length(), 0.10, q.l1 + q.l2 - 0.004)
	v = v.normalized()
	var k := (q.l1 * q.l1 - q.l2 * q.l2 + l * l) / (2.0 * l)
	var h := sqrt(maxf(0.0, q.l1 * q.l1 - k * k))
	var pole: Vector3 = dp * Vector3(q.cote * 0.5, 1, 0)
	var perp := (pole - v * pole.dot(v)).normalized()
	var genou := hanche + v * k + perp * h
	var d1 := (_repere(genou - hanche, pole) * q.r1).get_rotation_quaternion()
	var d2 := (_repere(hanche + v * l - genou, pole) * q.r2).get_rotation_quaternion()
	_anime.fixer(q.haut, dp.inverse() * d1)
	_anime.fixer(q.bas, d1.inverse() * d2)
	_anime.fixer(q.pied, d2.inverse() * d3)


func _base_q(av: Vector3, n: Vector3) -> Quaternion:
	return _base(av, n).get_rotation_quaternion()


func _au_sol(q: Patte, p: Vector3, n: Vector3) -> void:
	var r := _rayon(p + n * 1.3, p - n * 1.3)
	q.vers = r.position if not r.is_empty() else p
	q.nv = r.normal if not r.is_empty() else n


func _griffer(p: Vector3, db: float) -> void:
	Sons.jouer_ici("patte", p, db, 0.55)


## Les grappes brillent quand elles sont à prendre. Dans le noir, l'éventail éclaire la roche autour de lui.
func _couleurs() -> void:
	var t := Time.get_ticks_msec() / 1000.0
	var s := 0.75 + 0.35 * sin(t * 9.0) if etat == Etat.SONNE else 0.06
	for g in _grappes:
		(g.mat as ShaderMaterial).set_shader_parameter("lueur", 0.0 if g.vie <= 0.0 else s + maxf(0.0, _flash) * 4.0)
	var noir := antre.noir
	var f := 0.52 + 0.75 * noir + 0.5 * clampf(_force, 0.0, 1.0) + maxf(0.0, _flash) * 6.0
	if etat == Etat.CRI:
		f += 1.4 if _fait else 0.8 * (1.0 - (_t - 1.15) / 1.6)
	if etat == Etat.MORT:
		f = maxf(0.05, 0.6 - _t * 0.25)
	for m in _lum:
		m.set_shader_parameter("lueur", f)
	if noir > 0.2 and etat != Etat.MORT:
		Effets.ici(self).eclairer(_p + _n * 1.6, Color("ff7fc0") if etat != Etat.SONNE else VIOLET, (1.5 + 1.1 * _ouvert) * noir, 13.0)
