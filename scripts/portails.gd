class_name Portails
extends Node3D
## Les deux passages de Soren : les blocs que tire le canon, et la traversée. À poser dans une zone, à côté de Joueur et HUD.
## Une paire ne sert que quelques fois : sa couronne s'éteint, puis les deux iris se referment.

signal change
signal traverse(j: Joueur)
const BRAS := 1 << 14                 # le canon de Soren, invisible dans les vues
const TEINTES := [Color("ffe27a"), Color("3fcf8e")]     # or clair et jade, jamais orange et bleu
const VITESSE := 52.0                  # du bloc, en mètres par seconde
const SEUIL := 0.10                    # on passe un rien avant la surface : l'image ne la traverse jamais
@export var charges := 4              # les blocs en réserve
@export var charges_max := 6
@export var passages_max := 4
var passages := 4
var prochain := 0
var vise := false                     # le viseur est sur de la pierre claire
var paire: Array[Portail] = []
var _j: Joueur
var _suivis := {}                     # corps -> sa place à l'image d'avant, dans le repère de chaque portail
var _exceptions := {}
var _corps: Node3D
var _anime: AnimationPlayer
var _vols: Array = []
var _roulis := 0.0
var _refus := 0.0


func _ready() -> void:
	process_priority = 10
	process_physics_priority = 10
	for i in 2:
		var p := Portail.new()
		add_child(p)
		p.preparer(TEINTES[i])
		paire.append(p)
	paire[0].autre = paire[1]
	paire[1].autre = paire[0]
	passages = passages_max
	_lier.call_deferred()


func _lier() -> void:
	_j = get_tree().get_first_node_in_group("joueur")
	_j.portails = self
	_j.camera.cull_mask = (_j.camera.cull_mask | BRAS | Portail.FENETRE) & ~(Portail.REFLET | Portail.SECONDE | Portail.FOND)
	for m in _j.canon.find_children("*", "VisualInstance3D", true, false):
		m.layers = BRAS
	# Soren se voit lui-même par les portails
	_corps = load("res://modeles/soren.glb").instantiate()
	add_child(_corps)
	for m in _corps.find_children("*", "VisualInstance3D", true, false):
		m.layers = Portail.REFLET
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var a := _corps.find_children("*", "AnimationPlayer", true, false)
	if not a.is_empty():
		_anime = a[0]
		for n in ["repos", "course"]:
			_anime.get_animation(n).loop_mode = Animation.LOOP_LINEAR


func recharger(n: int) -> bool:
	if charges >= charges_max:
		return false
	charges = mini(charges_max, charges + n)
	change.emit()
	return true


## Les deux iris sont assez ouverts pour passer.
func pret() -> bool:
	return paire[0].ouvert and paire[1].ouvert and paire[0].iris > 0.5 and paire[1].iris > 0.5


## Un tir : le bloc ne s'accroche qu'à la pierre claire. Ailleurs il rebondit et revient dans le canon.
func tirer() -> void:
	if _j == null or _refus > 0.0:
		return
	_refus = 0.28
	if charges <= 0:
		_j.message.emit("Plus de bloc de passage. Il y en a à ramasser.", 2.0)
		Sons.jouer("pince", -8.0, 0.6)
		return
	if not _j.depenser_charge("Le portail a"):
		return
	var c := _j.camera
	var o := c.global_position
	var f := -c.global_basis.z
	var q := PhysicsRayQueryParameters3D.create(o, o + f * 80.0, 1)
	var r := get_world_3d().direct_space_state.intersect_ray(q)
	_j.canon.tir("frein")
	Sons.jouer("pince", -5.0, 0.75)
	Sons.jouer("frein", -12.0, 1.35 if prochain == 0 else 1.6)
	charges -= 1
	change.emit()
	if r.is_empty():
		_voler(o + f * 45.0, Vector3.ZERO, null, Transform3D())
		return
	if not r.collider is DallePortail or r.normal.dot(r.collider.global_basis.z) < 0.9:
		_voler(r.position, r.normal, null, Transform3D())
		_j.message.emit("Le bloc ne tient que sur la pierre claire. Il te revient, et sa charge aussi.", 2.0)
		return
	var haut: Vector3 = f - r.normal * f.dot(r.normal)
	var t: Transform3D = r.collider.place(r.position, haut)
	var voisin := paire[1 - prochain]
	if voisin.ouvert and voisin.dalle == r.collider and voisin.global_position.distance_to(t.origin) < Portail.TAILLE.x + 2.0 * Portail.COURONNE:
		_voler(r.position, r.normal, null, Transform3D())
		_j.message.emit("Trop près de l'autre passage.", 1.6)
		return
	_voler(t * Vector3(Portail.CENTRE.x, Portail.CENTRE.y, 0), r.normal, r.collider, t)
	prochain = 1 - prochain
	change.emit()


## Le bloc sort du canon et file droit, en tournant sur lui-même.
func _voler(but: Vector3, n: Vector3, d: DallePortail, t: Transform3D) -> void:
	var m := Portail.bloc(TEINTES[prochain])
	m.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(m)
	for q in m.find_children("*", "MeshInstance3D", true, false):
		q.layers = 1
	m.global_position = _j.noyau.global_position
	_vols.append({"n": m, "de": m.global_position, "a": but, "k": 0.0, "duree": maxf(0.06, m.global_position.distance_to(but) / VITESSE),
		"etat": 0, "normale": n, "dalle": d, "place": t, "i": prochain, "v": Vector3.ZERO, "tour": 0.0})


func _bouger(b: Dictionary, dt: float) -> void:
	var m: Node3D = b.n
	b.k += dt / b.duree
	b.tour += dt * (17.0 if b.etat == 0 else 9.0)
	var ou := m.global_position
	match b.etat:
		0:
			ou = (b.de as Vector3).lerp(b.a, minf(1.0, b.k))
		1:
			b.v.y -= 16.0 * dt
			ou += b.v * dt
		2:
			ou = (b.de as Vector3).lerp(_j.noyau.global_position, minf(1.0, b.k * b.k))
	# la face vers Soren ; à l'arrivée, il se met à plat contre la pierre
	var z: Vector3 = (_j.camera.global_position - ou).normalized()
	if b.etat == 0 and b.dalle:
		z = z.lerp(b.normale, smoothstep(0.75, 1.0, b.k)).normalized()
	var x := (Vector3.UP if absf(z.y) < 0.95 else Vector3.RIGHT).cross(z).normalized()
	m.global_transform = Transform3D(Basis(x, z.cross(x), z) * Basis(Vector3.BACK, b.tour) * Basis.from_scale(Vector3.ONE * 1.25 * (clampf(b.k * 4.0, 0.35, 1.0) if b.etat == 0 else (1.0 if b.etat == 1 else clampf((1.0 - b.k) * 4.0, 0.3, 1.0)))), ou)
	if b.k < 1.0:
		return
	if b.etat == 0 and b.dalle:
		_vols.erase(b)
		m.queue_free()
		_ouvrir(b.i, b.dalle, b.place)
	elif b.etat == 0 and b.normale != Vector3.ZERO:
		var f: Vector3 = (b.a - b.de).normalized()
		b.v = f.bounce(b.normale) * 4.0 + b.normale * 2.0 + Vector3.UP * 2.0
		b.etat = 1
		b.k = 0.0
		b.duree = 0.45
		Sons.jouer("pince", -4.0, 1.3)
		Etincelles.creer(get_parent(), b.a, TEINTES[b.i], 8, 4.0, 0.06)
	elif b.etat < 2:
		b.etat = 2
		b.de = ou
		b.k = 0.0
		b.duree = clampf(ou.distance_to(_j.noyau.global_position) / 45.0, 0.3, 0.9)
	else:
		_vols.erase(b)
		m.queue_free()
		recharger(1)
		_j.rendre_charge()
		Sons.jouer("pince", -9.0, 0.9)


func fermer() -> void:
	for p in paire:
		_degager(p)
		p.fermer()
	passages = passages_max
	prochain = 0
	change.emit()


func _process(dt: float) -> void:
	if _j == null:
		return
	_refus -= dt
	for b in _vols.duplicate():
		_bouger(b, dt)
	_roulis = lerpf(_roulis, 0.0, 1.0 - exp(-7.0 * dt))
	_j.roulis_libre = _roulis
	var g := _j.get_global_transform_interpolated().origin
	_corps.global_transform = Transform3D(Basis(Vector3.UP, _j.tete.rotation.y).scaled(Vector3(1, 0.62 if _j.bas else 1.0, 1)), g)
	if _anime:
		var v := Vector2(_j.velocity.x, _j.velocity.z).length()
		var n := "course" if v > 1.0 else "repos"
		if _anime.current_animation != n:
			_anime.play(n, 0.15)
		_anime.speed_scale = clampf(v / 6.0, 0.6, 1.7) if n == "course" else 1.0
	_menager(dt)
	for p in paire:
		p.regarder(_j.camera, dt)
		p.reste(float(passages) / passages_max if paire[0].ouvert and paire[1].ouvert else 1.0)


## Si une vue ralentit le téléphone, elle perd un peu de finesse, par petites marches. On compare au rythme sans vue.
func _menager(dt: float) -> void:
	if not menager:
		return
	dt = clampf(dt, 0.004, 0.06)
	if not paire.any(func(p): return p._vue.render_target_update_mode == SubViewport.UPDATE_ALWAYS):
		_calme = lerpf(_calme, dt, 0.02)
		_rythme = _calme
		_lent = 0.0
		return
	_rythme = lerpf(_rythme, dt, 0.06)
	_lent = _lent + dt if _rythme > maxf(0.0190, _calme * 1.2) else 0.0
	if _lent < 0.6 or Portail.qualite <= 0.65:
		return
	_lent = 0.0
	if Portail.qualite < 1.1 and Portail.profond:
		Portail.profond = false
	else:
		Portail.qualite -= 0.1


var menager := OS.has_feature("mobile")
var _calme := 1.0 / 60.0              # durée d'une image quand aucune vue n'est dessinée
var _rythme := 1.0 / 60.0
var _lent := 0.0


func _ouvrir(i: int, d: DallePortail, t: Transform3D) -> void:
	# un nouveau portail, une nouvelle paire : elle repart avec tous ses passages
	passages = passages_max
	for q in paire:
		_degager(q)              # l'autre iris se referme un instant, lui aussi
	paire[i].ouvrir(d, t)
	_suivis.clear()
	Etincelles.creer(get_parent(), t * Vector3(Portail.CENTRE.x, Portail.CENTRE.y, 0.2), TEINTES[i], 16, 5.0, 0.07)
	Sons.jouer("pince", -2.0, 0.55)
	Sons.jouer("energie", -9.0, 1.2 if i == 0 else 1.5)
	change.emit()


func _physics_process(_dt: float) -> void:
	if _j == null:
		return
	var oeil := _j.camera.global_position
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(oeil, oeil - _j.camera.global_basis.z * 80.0, 1))
	vise = not r.is_empty() and r.collider is DallePortail and r.normal.dot(r.collider.global_basis.z) > 0.9
	if pret():
		_attirer(_dt)
		_suivre(_j, _j.global_position + Vector3(0, _j._oeil, 0))
		for o in get_tree().get_nodes_in_group("agrippables"):
			if not o.tenu:
				_suivre(o, o.global_position)
	elif not _exceptions.is_empty():
		for c in _exceptions.keys():
			_boucher(c)
		_suivis.clear()


## Soren tombe vers un portail ouvert au sol : le passage le ramène doucement au milieu, pour ne pas rater l'entrée de peu.
func _attirer(dt: float) -> void:
	if _j.velocity.y > -6.0 or _j.au_sol():
		return
	for q in paire:
		if q.global_basis.z.y < 0.7:
			continue
		var d := q.global_position - _j.global_position
		if d.y > 0.0 or d.y < -40.0:
			continue
		d.y = 0.0
		if d.length() < 2.8:
			var k := 1.0 - exp(-5.0 * dt)
			_j.velocity.x = lerpf(_j.velocity.x, d.x * 3.5, k)
			_j.velocity.z = lerpf(_j.velocity.z, d.z * 3.5, k)
			return


## Corps qui approche d'une ouverture : la dalle le laisse passer, et il ressort de l'autre côté dès que son centre la franchit.
func _suivre(c: PhysicsBody3D, p: Vector3) -> void:
	var avant: Array = _suivis.get(c, [Vector3.INF, Vector3.INF])
	var libres: Array = []
	var ici := []
	for i in 2:
		var q := paire[i]
		var l := q.global_transform.affine_inverse() * p
		ici.append(l)
		var sol := absf(q.global_basis.z.y) > 0.7
		var profond := 2.3 if sol else 1.3
		# déjà engagé l'instant d'avant : même lancé de côté, il ne peut pas filer sous la pierre
		var tenu: bool = c is Joueur and avant[i].is_finite() and l.z > -0.5 and l.z < _engage(q) and avant[i].z < _engage(q) and q.accueille(avant[i], 0.06)
		if ((q.accueille(l, 0.06) if c is Joueur else q.dedans(l, 0.06)) or tenu) and l.z > -2.2 and l.z < profond:
			libres.append(q.dalle)
			if c is Joueur:
				# à moitié dans la pierre : l'encadrement le garde dans l'ouverture
				if l.z < _engage(q):
					_border(q, l, sol)
					l = q.global_transform.affine_inverse() * (c.global_position + Vector3(0, c._oeil, 0))
					ici[i] = l
				c._libre = c.global_position
	_ouvrir_dalles(c, libres)
	for i in 2:
		var a: Vector3 = avant[i]
		var l: Vector3 = ici[i]
		if not a.is_finite():
			# un portail vient de changer : s'il était déjà au bord, il passe quand même
			if l.z <= SEUIL and l.z > -0.5 and paire[i].accueille(l, 0.02):
				_passer(c, p, paire[i])
				return
			continue
		if a.z > SEUIL and l.z <= SEUIL and a.z - l.z < 3.0:
			var k := (a.z - SEUIL) / (a.z - l.z)
			if paire[i].accueille(a.lerp(l, k), 0.02):
				_passer(c, p, paire[i])
				return
	_suivis[c] = ici


## À quelle distance de l'œil le corps commence à entrer dans la pierre : les pieds d'abord par un sol, la tête par un plafond.
func _engage(q: Portail) -> float:
	return _j._oeil if q.global_basis.z.y > 0.7 else (0.28 if q.global_basis.z.y < -0.7 else 0.42)


## Là où l'œil doit se tenir pour que le corps entier passe dans l'ouverture ronde.
func _au_large(l: Vector3, sol: bool) -> Vector2:
	var p := Vector2(l.x, l.y) - Portail.CENTRE
	var bas := -Portail.TAILLE.y * 0.5 - Portail.CENTRE.y
	if sol:
		p = p.limit_length(Portail.RAYON - 0.38)
		p.y = maxf(p.y, bas + 0.38)
	else:
		p.y = minf(p.y, Portail.RAYON - 0.28)
		var x := maxf(0.25, sqrt(Portail.RAYON * Portail.RAYON - p.y * p.y) - 0.38)
		p.x = clampf(p.x, -x, x)
	return p + Portail.CENTRE


func _border(q: Portail, l: Vector3, sol: bool) -> void:
	var trop := Vector2(l.x, l.y) - _au_large(l, sol)
	if trop.length() < 0.0001:
		return
	var d := (q.global_basis * Vector3(trop.x, trop.y, 0)).normalized()
	# doucement s'il y a la place, d'un coup si le corps touche déjà le bord
	_j.global_position -= d * maxf(minf(trop.length(), 0.05), trop.length() - 0.20)
	var v := _j.velocity.dot(d)
	if v > 0.0:
		_j.velocity -= d * v


## Une ouverture va se refermer : si Soren est dedans, elle le repousse du côté où il a la tête.
func _degager(q: Portail) -> void:
	if _j == null or not q.ouvert:
		return
	var l := q.global_transform.affine_inverse() * (_j.global_position + Vector3(0, _j._oeil, 0))
	var e := _engage(q)
	if not q.accueille(l, -0.35) or l.z < -0.5 or l.z >= e:
		return
	var n := q.global_basis.z
	_j.global_position += n * (e + 0.03 - l.z)
	if n.y > 0.7:
		_j._affaisse = minf(1.2, e - l.z)
	if _j.velocity.dot(n) < 0.0:
		_j.velocity -= n * _j.velocity.dot(n)
	_j._libre = _j.global_position        # sinon il croit avoir traversé la pierre, et y retourne
	_j.reset_physics_interpolation()


func _ouvrir_dalles(c: PhysicsBody3D, l: Array) -> void:
	var e: Array = _exceptions.get(c, [])
	for d in e:
		if not d in l and is_instance_valid(d):
			c.remove_collision_exception_with(d)
	for d in l:
		if not d in e:
			c.add_collision_exception_with(d)
	if l.is_empty():
		_exceptions.erase(c)
	else:
		_exceptions[c] = l


func _boucher(c) -> void:
	if is_instance_valid(c):
		_ouvrir_dalles(c, [])
	else:
		_exceptions.erase(c)


func _passer(c: PhysicsBody3D, p: Vector3, a: Portail) -> void:
	var b := a.autre
	var m := a.passage()
	var n := b.global_basis.z
	var l := b.global_transform.affine_inverse() * (m * p)
	l.z = maxf(l.z, SEUIL + 0.01)
	if c is Joueur:
		# le corps entier doit tenir dans l'ouverture
		var large := _au_large(l, absf(n.y) > 0.7)
		l.x = large.x
		l.y = large.y
	var o := b.global_transform * l
	if c is Joueur:
		var v: Vector3 = m.basis * c.velocity
		# on ressort toujours franchement, et d'un sol, assez haut pour poser le pied à côté
		var mini_ := 8.2 if n.y > 0.7 else 2.6
		if v.dot(n) < mini_:
			v += n * (mini_ - v.dot(n))
		var f: Vector3 = m.basis * -c.camera.global_basis.z
		var u: Vector3 = m.basis * c.camera.global_basis.y
		var plat := Vector3(f.x, 0, f.z)
		if plat.length() < 0.2:
			plat = Vector3(u.x, 0, u.z) * -signf(f.y)
		var lacet := atan2(-plat.x, -plat.z)
		var tang := asin(clampf(f.y, -1.0, 1.0))
		var droit := Basis(Vector3.UP, lacet) * Basis(Vector3.RIGHT, tang)
		_roulis = clampf(atan2(-u.dot(droit.x), u.dot(droit.y)), -PI, PI)
		c.orienter(lacet, clampf(tang, -1.4, 1.4))
		var pied := o - Vector3(0, c._oeil, 0)
		# sorti trop bas dans un mur : on le relève jusqu'au sol, la caméra rattrape en douceur
		var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o + n * 0.45, pied + n * 0.45, 1))
		if absf(n.y) < 0.7 and not r.is_empty() and r.normal.y > 0.6:
			var h: float = r.position.y + 0.02 - pied.y
			pied.y += h
			c._affaisse = h
		# les pieds ne sortent pas plus bas que la dalle : dessous, il y a le mur
		if absf(n.y) < 0.7:
			var bas: float = b.dalle.global_position.y - b.dalle.taille.y * 0.5 + 0.02
			if pied.y < bas:
				c._affaisse = bas - pied.y
				pied.y = bas
		c.global_position = pied
		c.velocity = v
		c._libre = pied
		c._surs.clear()
		c._escalade = {}
		c._mur = Vector3.ZERO
		c._sourd = 1.0 if v.length() > 11.0 else 0.12
		c._esquive = 0.0
		c.liberer(false)
		c.replacer(_roulis)
		passages -= 1
		Sons.jouer("dash", -6.0, 0.7)
		traverse.emit(c)
		if passages <= 0:
			_epuiser()
	else:
		c.global_transform = Transform3D((m.basis * c.global_basis).orthonormalized(), o)
		c.linear_velocity = m.basis * c.linear_velocity
		if c.linear_velocity.dot(n) < 2.0:
			c.linear_velocity += n * (2.0 - c.linear_velocity.dot(n))
		c.angular_velocity = m.basis * c.angular_velocity
		c.reset_physics_interpolation()
		Sons.jouer("dash", -14.0, 1.1)
	var ou: Vector3 = c.global_position + (Vector3(0, c._oeil, 0) if c is Joueur else Vector3.ZERO)
	_suivis[c] = [paire[0].global_transform.affine_inverse() * ou, paire[1].global_transform.affine_inverse() * ou]
	_ouvrir_dalles(c, [b.dalle])


## La dernière traversée : les deux ouvertures se referment derrière Soren.
func _epuiser() -> void:
	await get_tree().create_timer(0.55).timeout
	if passages > 0:
		return
	_j.message.emit("Les deux passages sont épuisés.", 1.8)
	Sons.jouer("coupure", -8.0, 1.3)
	fermer()


## L'ouverture où tombe ce point d'une dalle, si l'on peut passer.
func ouverture(d: Object, p: Vector3) -> Portail:
	return (d as DallePortail).portail_en(p) if d is DallePortail and pret() else null


## Le viseur est-il dans une ouverture ? Rend le portail, et le point visé de l'autre côté ramené de ce côté-ci,
## comme s'il n'y avait pas de mur : le tir qui part vers lui passe l'ouverture sans tourner.
func vise_au_travers(cam: Transform3D, angle: float, masque: int) -> Dictionary:
	var f := -cam.basis.z
	var r := _j._rayon(cam.origin, cam.origin + f * 60.0, masque)
	var q := ouverture(r.collider, r.position) if not r.is_empty() else null
	if q == null:
		return {}
	var m := q.passage()
	var s: Vector3 = m * r.position
	var g := m.basis * f
	var but := s + g * 60.0
	var mieux := angle
	var cible: Node3D = null
	for c in get_tree().get_nodes_in_group("cibles"):
		var p: Vector3 = c.centre()
		var d := p - m * cam.origin
		var a := d.angle_to(g)
		var aide = c.get("aide_max")
		if a > mieux or aide != null and a > aide or d.length() > 75.0 or (p - q.autre.global_position).dot(q.autre.global_basis.z) < 0.0:
			continue
		if _entre(q, cam.origin, m.affine_inverse() * p) and _voit(q.autre.dalle, m * cam.origin, p, _j._rayon_cible(c)):
			mieux = a
			cible = c
	if cible:
		but = cible.centre()
	else:
		var u := PhysicsRayQueryParameters3D.create(s, but, masque, [q.autre.dalle.get_rid()])
		var w := get_world_3d().direct_space_state.intersect_ray(u)
		if not w.is_empty():
			but = w.position
	return {"portail": q, "but": m.affine_inverse() * but}


## La droite de a vers b passe-t-elle dans l'ouverture ?
func _entre(q: Portail, a: Vector3, b: Vector3, marge := 0.05) -> bool:
	var i := q.global_transform.affine_inverse()
	var la := i * a
	var lb := i * b
	if la.z <= 0.0 or lb.z >= 0.0:
		return false
	return q.dedans(la.lerp(lb, la.z / (la.z - lb.z)), marge)


func _voit(sauf: DallePortail, a: Vector3, b: Vector3, gros: float) -> bool:
	# on part de la sortie, pas de derrière le mur
	var i := sauf.global_transform.affine_inverse()
	var k := (i * a).z / minf(-0.001, (i * a).z - (i * b).z)
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a.lerp(b, clampf(k, 0.0, 1.0)), b, 1, [sauf.get_rid()]))
	return r.is_empty() or r.position.distance_to(b) < gros + 0.6
