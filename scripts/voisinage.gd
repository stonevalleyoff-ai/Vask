class_name Voisinage
extends Node
## La zone d'à côté. Elle se charge pendant que Soren approche d'une porte, se monte derrière les vantaux fermés,
## puis les deux zones restent là, l'une contre l'autre, tant que la porte est ouverte.
## Une seule est en marche : la zone active. Elle a Soren, la visière, la lampe et l'air. L'autre se laisse voir, et marcher dessus.

enum Etape { RIEN, LECTURE, MONTAGE, PRETE, PERDUE }
## Temps qu'on s'accorde par image pour préparer la zone, en microsecondes.
const BUDGET := 3500
const TRANCHE := 9000
static var _moi: Voisinage
## Les collisions préparées d'avance : numéro du maillage -> [maillage, formes].
static var _formes := {}

var zone := ""
var etape := Etape.RIEN
var active: Region
var _scene: PackedScene
var _noeud: Region
var _tailles: Array[Mesh] = []        # les maillages dont il reste à préparer la collision
var _faces := PackedVector3Array()
var _coupe := 0
var _fait: Array = []
var _autre: Region                    # la zone laissée derrière la porte ouverte
var _porte: Porte                     # la porte ouverte, côté actif
var _dormeuse: Porte                  # la même, dans l'autre zone
var _jour := 1.0                      # part de la lumière du dehors
var _loin := 0.0
var _adieu: Array[Node] = []


static func de(n: Node) -> Voisinage:
	if _moi == null or not is_instance_valid(_moi):
		_moi = Voisinage.new()
		_moi.name = "Voisinage"
		n.get_tree().root.add_child.call_deferred(_moi)
	return _moi


static func existe() -> bool:
	return is_instance_valid(_moi)


# --- charger sans qu'on le voie ---------------------------------------------------------------
## Soren approche de cette porte : on prépare ce qu'il y a derrière.
func approcher(p: Porte) -> void:
	_loin = 0.0
	if zone == p.vers or _autre:
		return
	oublier()
	zone = p.vers
	etape = Etape.LECTURE
	if ResourceLoader.load_threaded_request(Region.SCENES[zone]) != OK:
		etape = Etape.PERDUE


func pret(z: String) -> bool:
	return zone == z and etape == Etape.PRETE


func perdu(z: String) -> bool:
	return zone == z and etape == Etape.PERDUE


## On n'en a plus besoin.
func oublier() -> void:
	if _noeud:
		_noeud.free()
	_noeud = null
	_scene = null
	zone = ""
	etape = Etape.RIEN
	_tailles.clear()
	_faces = PackedVector3Array()
	_formes.clear()


func _process(dt: float) -> void:
	_menage()
	if etape != Etape.RIEN:
		_loin += dt
		if _loin > 6.0 and etape != Etape.LECTURE:
			oublier()
	match etape:
		Etape.LECTURE:
			var s := ResourceLoader.load_threaded_get_status(Region.SCENES[zone])
			if s == ResourceLoader.THREAD_LOAD_LOADED:
				_scene = ResourceLoader.load_threaded_get(Region.SCENES[zone])
				etape = Etape.MONTAGE if _scene else Etape.PERDUE
			elif s != ResourceLoader.THREAD_LOAD_IN_PROGRESS:
				etape = Etape.PERDUE
		Etape.MONTAGE:
			_monter()
	if _autre and is_instance_valid(active):
		_autre.veiller()
		_eclairer(dt)


func _monter() -> void:
	if _noeud == null:
		_noeud = _scene.instantiate()
		for n in ["Joueur", "HUD"]:
			var q := _noeud.get_node(n)
			_noeud.remove_child(q)
			q.free()
		for m in _noeud.find_children("Dessin", "MeshInstance3D", true, false):
			if m.get_parent() is Roche or m.get_parent() is Terrain:
				_tailles.append(m.mesh)
		return
	var t := Time.get_ticks_usec()
	while not _tailles.is_empty():
		if _faces.is_empty():
			_faces = _tailles[0].get_faces()
			_coupe = 0
			_fait = []
		else:
			_fait.append(_trancher(_faces, _coupe))
			_coupe += TRANCHE
			if _coupe >= _faces.size():
				_formes[_tailles[0].get_instance_id()] = [_tailles[0], _fait]
				_tailles.remove_at(0)
				_faces = PackedVector3Array()
		if Time.get_ticks_usec() - t > BUDGET:
			return
	etape = Etape.PRETE


static func _trancher(f: PackedVector3Array, d: int) -> ConcavePolygonShape3D:
	var s := ConcavePolygonShape3D.new()
	s.set_faces(f.slice(d, mini(d + TRANCHE, f.size())))
	return s


## La collision d'une paroi ou d'un sol : celle qu'on a préparée, sinon on la fait tout de suite.
static func solidifier(corps: StaticBody3D, m: Mesh) -> void:
	var l: Array = _formes[m.get_instance_id()][1] if _formes.has(m.get_instance_id()) else [m.create_trimesh_shape()]
	# sans passer par des CollisionShape3D : ils refont leur dessin de mise au point à chaque fois
	var o := corps.create_shape_owner(corps)
	for s in l:
		corps.shape_owner_add_shape(o, s)


# --- passer ------------------------------------------------------------------------------------
## La porte est encore fermée : c'est maintenant que tout change de place. Soren, sa visière et ce qu'il tient passent dans
## la nouvelle zone, sans bouger d'un cheveu. L'ancienne reste où elle est.
func ouvrir(p: Porte) -> void:
	var a := p.region()
	var b := _noeud
	_noeud = null
	etape = Etape.RIEN
	zone = ""
	_scene = null
	var d := a.ceder()
	_transplanter(a, b)
	b.seuil = b.porte(p.cle)
	a.seuil = p
	b.avec_pirates = a.avec_pirates
	Region.passage = d
	active = b
	_autre = a
	get_tree().root.add_child(b)
	get_tree().current_scene = b
	_formes.clear()
	p.dormir(true)
	_dormeuse = p
	_porte = b.seuil
	_jour = 1.0 if a.dehors() else 0.0
	_eclairer(0.0)
	_porte.prendre(p)
	b.s_ouvrir(p.m.temps)


## Soren est entré. Les bêtes de l'autre côté ne le suivent pas à l'intérieur.
func franchir() -> void:
	if _autre:
		for m in _autre.get_children():
			if m is Meute:
				m._souffler()


func _transplanter(a: Region, b: Region) -> void:
	var j := a.joueur
	var tenu := j.tenu if is_instance_valid(j.tenu) else null
	for n: Node in [j, a.hud]:
		a.remove_child(n)
		n.owner = null
		b.add_child(n)
	if tenu:
		tenu.get_parent().remove_child(tenu)
		tenu.owner = null
		(b.get_node("Libres") if b.has_node("Libres") else b).add_child(tenu)
	b.joueur = j
	b.hud = a.hud


## La porte vient de se refermer. Selon le côté où se trouve Soren, l'une des deux zones s'en va.
func refermee(p: Porte) -> void:
	if _autre == null or p != _porte:
		return
	var b := active
	var a := _autre
	if p.profondeur(b.joueur.global_position) < 0.0:
		# il est resté de ce côté-là : on lui rend sa zone, telle qu'il l'a laissée
		var d := b.ceder()
		_transplanter(b, a)
		active = a
		get_tree().current_scene = a
		a.reprendre(d)
		_dormeuse.reveiller()
		a = b
	else:
		b.installer()
	_ramasser(a)
	active.seuil = null
	active.eclairer(1.0)
	_autre = null
	_porte = null
	_dormeuse = null
	_quitter(a)


## Ce qui a roulé de ce côté-ci de la porte y reste.
func _ramasser(r: Region) -> void:
	var p := active.seuil
	for o in get_tree().get_nodes_in_group("agrippables"):
		if o is ObjetLibre and not o.fixe and r.is_ancestor_of(o) and p.profondeur(o.global_position) > 0.0 and absf(o.global_position.y - p.global_position.y) < 30.0:
			var v: Vector3 = o.linear_velocity
			o.get_parent().remove_child(o)
			(active.get_node("Libres") if active.has_node("Libres") else active).add_child(o)
			o.linear_velocity = v


## Une zone dont on n'a plus besoin : elle disparaît d'un coup, et se défait petit à petit.
func _quitter(r: Region) -> void:
	var j := active.joueur
	if j.lampe and r.is_ancestor_of(j.lampe):
		j.lampe = null
	elif j.lampe:
		j.lampe.oublier(r)
	for e in get_tree().get_nodes_in_group("effets"):
		if r.is_ancestor_of(e):
			e.remove_from_group("effets")
	r.visible = false
	r.process_mode = Node.PROCESS_MODE_DISABLED
	_adieu.append(r)


func _menage() -> void:
	if _adieu.is_empty():
		return
	var r := _adieu[0]
	if not is_instance_valid(r):
		_adieu.remove_at(0)
		return
	var t := Time.get_ticks_usec()
	while r.get_child_count() > 0:
		var n := r.get_child(r.get_child_count() - 1)
		# les gros morceaux partent pièce par pièce
		while n.get_child_count() > 12:
			n.get_child(n.get_child_count() - 1).free()
			if Time.get_ticks_usec() - t > BUDGET:
				return
		n.free()
		if Time.get_ticks_usec() - t > BUDGET:
			return
	r.free()
	_adieu.remove_at(0)


## La zone active quitte le jeu (menu, chute, terminal) : il ne doit rien rester autour.
func vider() -> void:
	for r: Node in _adieu + [_autre]:
		if r and is_instance_valid(r):
			r.process_mode = Node.PROCESS_MODE_DISABLED
			r.queue_free()
	_adieu.clear()
	_autre = null
	_porte = null
	_dormeuse = null
	oublier()


# --- l'air et la lumière ------------------------------------------------------------------------
## Une seule lumière à la fois. Dehors, c'est l'étoile ; elle entre par la porte tant qu'elle est ouverte.
func _eclairer(dt: float) -> void:
	var p := _porte.profondeur(active.joueur.global_position) if _porte else 1.0
	var ici := active if p > 0.0 else _autre
	if active.dehors() == _autre.dehors():
		# deux souterrains : la lumière suit Soren
		_jour = move_toward(_jour, 1.0 if p > 0.0 else 0.0, dt * 2.2)
		active.eclairer(_jour)
		_autre.eclairer(1.0 - _jour)
		return
	_jour = move_toward(_jour, 1.0 if ici.dehors() else smoothstep(0.0, 0.8, _porte.k if _porte else 0.0), dt * 1.8)
	for r: Region in [active, _autre]:
		r.eclairer(_jour if r.dehors() else 1.0 - _jour)
