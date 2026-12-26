class_name Cristaux
extends Node3D
## Les cristaux chanteurs. La stèle joue une suite de sons ; il faut la rejouer en tirant sur les bons cristaux.
## À l'oreille, ou en scannant : la visière montre alors quel cristal répond.

const MANCHES := [[2, 0, 3], [1, 4, 2, 0], [3, 1, 4, 0, 2]]
@export var stele := Vector3.ZERO
var manche := 0
var fini := false
var _joues: Array = []
var _joue := false                            # la stèle est en train de chanter
var _repos := 0.0
var _silence := 0.0
var _dit := 0.0
var _region: Region
var _anneaux: Array = []
var _cristaux := {}


func _ready() -> void:
	_region = _trouver()
	for c in get_children():
		if c is CristalChanteur:
			_cristaux[c.note] = c
			c.chante.connect(_note)
	# trois anneaux au-dessus de la stèle : un par suite réussie
	for i in 3:
		var a := MeshInstance3D.new()
		a.mesh = TorusMesh.new()
		a.mesh.inner_radius = 0.50 + i * 0.34
		a.mesh.outer_radius = 0.60 + i * 0.34
		a.mesh.rings = 28
		a.mesh.ring_segments = 6
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = Color(0.24, 0.2, 0.14)
		a.material_override = m
		a.position = stele + Vector3(0, 3.9, 0)
		add_child(a)
		_anneaux.append(a)
	await get_tree().process_frame
	if _region.montecharge:
		fini = true
		manche = 3
	_afficher()


func _trouver() -> Region:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	return p


func _afficher() -> void:
	for i in 3:
		_anneaux[i].material_override.albedo_color = Color(1.0, 0.80, 0.36) if i < manche else Color(0.24, 0.2, 0.14)


func _process(dt: float) -> void:
	for i in 3:
		_anneaux[i].rotation = Vector3(sin(Time.get_ticks_msec() * 0.0004 + i) * 0.7, Time.get_ticks_msec() * 0.0005 * (1 + i), cos(Time.get_ticks_msec() * 0.0003 + i * 2.0) * 0.7) if i < manche else _anneaux[i].rotation.lerp(Vector3.ZERO, dt)
	_repos -= dt
	_silence -= dt
	_dit -= dt
	var j := _region.joueur
	if j == null or fini or not j.actif:
		return
	var d := j.global_position.distance_to(to_global(stele))
	if d > 22.0:
		_joues.clear()
		return
	if not j.ecoute:
		if d < 9.0 and _dit <= 0.0:
			_dit = 12.0
			j.message.emit("La stèle vibre, mais la visière n'entend qu'un souffle. Il lui manque de quoi écouter.", 5.0)
		return
	if not _joue and _joues.is_empty() and _repos <= 0.0 and d < 16.0:
		_demontrer()
	elif not _joue and not _joues.is_empty() and _silence <= 0.0:
		# trop longtemps sans tirer : la stèle recommence
		_joues.clear()
		_repos = 0.5


func _demontrer() -> void:
	_joue = true
	if manche == 0 and _dit <= 0.0:
		_dit = 30.0
		_region.joueur.message.emit("La stèle chante. Rejoue la suite en tirant sur les cristaux. Le scan montre lesquels répondent.", 6.0)
	for n in MANCHES[manche]:
		if not is_inside_tree() or fini:
			return
		_cristaux[n].sonner(_region.joueur.scan)
		var s := to_global(stele) + Vector3(0, 2.2, 0)
		Etincelles.creer(self, s, CristalChanteur.TEINTES[n] if _region.joueur.scan else Color(1, 0.85, 0.5), 8, 3.0, 0.08)
		await get_tree().create_timer(0.72 - manche * 0.06).timeout
	_joue = false
	_joues.clear()
	_repos = 6.5
	_silence = 0.0


func _note(n: int) -> void:
	if fini or _joue or not _region.joueur.ecoute:
		return
	var m: Array = MANCHES[manche]
	if n != m[_joues.size()]:
		_joues.clear()
		_repos = 1.6
		Sons.jouer("grince", -9.0, 0.7)
		_region.joueur.message.emit("Fausse note. La stèle reprend.", 2.0)
		return
	_joues.append(n)
	_silence = 6.0
	if _joues.size() < m.size():
		return
	manche += 1
	_joues.clear()
	_repos = 1.8
	_afficher()
	Sons.jouer("scan", -6.0, 0.7 + manche * 0.15)
	Etincelles.creer(self, to_global(stele) + Vector3(0, 3.9, 0), Color(1.0, 0.80, 0.36), 34, 7.0, 0.12)
	if manche >= MANCHES.size():
		fini = true
		_reussir()


func _reussir() -> void:
	for i in 5:
		_cristaux[i].sonner(true)
		await get_tree().create_timer(0.14).timeout
	_region.reparer_montecharge()
