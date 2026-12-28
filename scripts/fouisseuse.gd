class_name Fouisseuse
extends Node3D
## La Fouisseuse : foreuse géante de la Main Noire. Elle plonge dans le sable et bondit.
## Sa carapace dévie tout tant qu'elle va vite. Le Frein la ralentit, et là elle se blesse.
## Le nœud se place au centre de l'arène, au niveau du sol. Trois phases, une par tiers de vie.

signal reveillee
signal phase_changee(n: int)
signal detruite(p: Vector3)

enum Etat { DORT, SOUS_TERRE, ALERTE, BOND, MORTE }

@export_group("Résistance")
@export var vie_max := 90.0
@export var duree_frein := 4.5
@export_range(0.05, 1.0) var allure_ralentie := 0.16
@export var bonus_noyau := 2.0
@export_group("Attaque")
@export var rayon_arene := 20.5
@export var vitesse := 26.0
@export var degats := 20.0
@export var alerte := 1.0
@export var repos := 1.7
@export_group("Corps")
@export var echelle := 4.0
@export_range(1, 8) var anneaux := 5

const TETE := preload("res://modeles/f_tete.glb")
const FORET := preload("res://modeles/f_foret.glb")
const ANNEAU := preload("res://modeles/f_anneau.glb")
const QUEUE := preload("res://modeles/f_queue.glb")
# load et non preload : ces scènes et ces scripts se citent en rond, et le premier lu se retrouverait sans son script
var ORBE: PackedScene = load("res://scenes/orbe.tscn")
const PLONGEE := 3.5
const HAUTEUR := 12.0
const ROUGE := Color("ff4a2b")
const GEL := Color("8fe9ff")
const SABLE := Color("d9ab74")

var rayon_cible := 3.0             # pour le ciblage au doigt
var etat := Etat.DORT
var vie := 90.0
var phase := 1
var morceaux: Array[Morceau] = []
var marge_frein := 1.0

var _foret: Node3D
var _t := 0.0
var _lent := 0.0
var _flash := 0.0
var _t_conseil := 0.0
var _bonds := 0
var _enchaine := 0
var _sortie := Vector3.ZERO
var _entree := Vector3.ZERO
var _sous_pieds := false
var _pts := PackedVector3Array()
var _longs := PackedFloat32Array()
var _s := 0.0
var _s_sortie := 0.0
var _s_entree := 0.0
var _s_fin := 0.0
var _replongee := false
var _a_blesse := false      # un seul coup par bond
var _poussiere := 0.0
var _teinte := ""
var _dit_ralentie := false
var _dit_noyau := false
var _longueur := 0.0
var _rond_sortie: MeshInstance3D
var _rond_entree: MeshInstance3D
var _voiles := {}
var _temps := 0.0


func _ready() -> void:
	vie = vie_max
	add_to_group("boss")
	var tete := _morceau(TETE, 2.5, 0.25 * echelle, 0.0)
	_foret = FORET.instantiate()
	_foret.position.z = -0.02 * echelle
	_foret.scale = Vector3.ONE * echelle
	tete.add_child(_foret)
	for m in _foret.find_children("*", "MeshInstance3D", true, false):
		tete.dessins.append(m)
	for i in anneaux:
		var a := _morceau(ANNEAU, 2.4, 0.3 * echelle, (0.7 + 0.62 * i) * echelle)
		a.modele.rotation.z = i * PI / 3.0
	var q := _morceau(QUEUE, 2.0, 0.55 * echelle, (0.7 + 0.62 * anneaux) * echelle)
	q.noyau = true
	_longueur = q.decalage + 1.5 * echelle
	_rond_sortie = _rond(ROUGE, 2.6, 3.3)
	_rond_entree = _rond(Color("ffb22e"), 2.3, 2.9)
	var teintes := {"gel": Color(0.12, 0.66, 1.0, 0.38), "coup": Color(1, 1, 1, 0.75), "brule": Color(0.02, 0.02, 0.025, 0.72)}
	for c in teintes:
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.albedo_color = teintes[c]
		_voiles[c] = m
	for m in morceaux:
		m.montrer(false)


func _exit_tree() -> void:
	Engine.time_scale = 1.0


func _morceau(scene: PackedScene, r: float, recul: float, dec: float) -> Morceau:
	var m := Morceau.new()
	add_child(m)
	m.preparer(self, scene, echelle, r, recul)
	m.decalage = dec
	morceaux.append(m)
	return m


func _rond(c: Color, r0: float, r1: float) -> MeshInstance3D:
	var t := TorusMesh.new()
	t.inner_radius = r0
	t.outer_radius = r1
	t.rings = 40
	t.ring_segments = 4
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = c
	var o := MeshInstance3D.new()
	o.mesh = t
	o.material_override = m
	o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	o.visible = false
	add_child(o)
	return o


# --- ce que voient les autres scripts ------------------------------------------
func en_combat() -> bool:
	return etat != Etat.DORT and etat != Etat.MORTE


func ralentie() -> bool:
	return _lent > 0.0


func sol() -> float:
	return global_position.y


## Le tronçon visible le plus proche de l'axe du regard, pour l'aide à la visée.
func centre() -> Vector3:
	var cam := get_viewport().get_camera_3d()
	var mieux := _sortie
	var amin := 99.0
	for m in morceaux:
		if not m.visible:
			continue
		var c := m.centre()
		if c.y < sol() - 0.5:
			continue
		var a := (c - cam.global_position).angle_to(-cam.global_basis.z) if cam else 0.0
		if a < amin:
			amin = a
			mieux = c
	return mieux


func centre_proche(p: Vector3) -> Vector3:
	var mieux := _sortie
	var dmin := 1e9 if etat == Etat.BOND else 0.0
	for m in morceaux:
		if m.visible and m.centre().distance_to(p) < dmin:
			dmin = m.centre().distance_to(p)
			mieux = m.centre()
	return mieux


# --- combat --------------------------------------------------------------------
func reveiller() -> void:
	if etat != Etat.DORT:
		return
	etat = Etat.SOUS_TERRE
	_t = 1.4
	Sons.jouer("creuse", -3.0, 0.8)
	_joueur().message.emit("Quelque chose creuse sous tes pieds.", 3.0)
	_joueur().mort.connect(_joueur_tombe)
	reveillee.emit()


## Soren vient de réapparaître : elle lui laisse le temps de se remettre.
func _joueur_tombe() -> void:
	if en_combat():
		_cacher()
		etat = Etat.SOUS_TERRE
		_t = 2.2
		_enchaine = 0


func freiner(_duree: float) -> void:
	if etat != Etat.BOND and etat != Etat.ALERTE:
		return
	_lent = duree_frein
	if etat == Etat.BOND and not _dit_ralentie:
		_dit_ralentie = true
		_joueur().message.emit("Elle ralentit. Tire ! Le noyau de sa queue est fragile.", 3.5)


func touche(m: Morceau, n: float, p: Vector3) -> void:
	if not en_combat():
		return
	if _lent <= 0.0:
		Etincelles.creer(get_parent(), p, Color("fff3d2"), 6, 9.0, 0.06)
		Sons.jouer("ricoche", -9.0)
		if _t_conseil <= 0.0:
			_t_conseil = 8.0
			_joueur().message.emit("Sa carapace dévie les tirs. Touche-la avec le Frein.", 3.0)
		return
	vie -= n * (bonus_noyau if m.noyau else 1.0)
	_flash = 0.09
	Sons.jouer("impact", -7.0, 0.7 if m.noyau else 0.85)
	Etincelles.creer(get_parent(), p, Color("ffcf5a") if m.noyau else GEL, 14 if m.noyau else 8, 8.0, 0.1)
	if m.noyau and not _dit_noyau:
		_dit_noyau = true
		_joueur().message.emit("Le noyau ! Il encaisse deux fois plus.", 2.5)
	var seuil := vie_max * (3 - phase) / 3.0
	if vie <= 0.0:
		_mourir()
	elif vie <= seuil:
		vie = seuil
		_changer_phase()


## À chaque tiers de vie, elle s'arrache au Frein et devient plus dangereuse.
func _changer_phase() -> void:
	phase += 1
	_lent = 0.0
	_enchaine = 0
	Sons.jouer("fouisseuse1", 1.0, 0.95 + 0.08 * (phase - 2))
	_joueur().secouer(0.6)
	for m in morceaux:
		if m.visible:
			Etincelles.creer(get_parent(), m.centre(), GEL, 12, 11.0, 0.14)
	_joueur().message.emit("Elle s'arrache au Frein. Elle crache des orbes en plongeant." if phase == 2 else "Elle s'emballe. Saute par-dessus l'onde de choc.", 3.5)
	phase_changee.emit(phase)


func _joueur() -> Joueur:
	return get_tree().get_first_node_in_group("joueur")


func _dans_arene(p: Vector3, marge := 0.0) -> Vector3:
	var d := Vector3(p.x - global_position.x, 0, p.z - global_position.z).limit_length(rayon_arene - marge)
	return global_position + d


func _physics_process(dt_reel: float) -> void:
	if etat == Etat.DORT or etat == Etat.MORTE:
		return
	var j := _joueur()
	if j == null or not j.actif:
		return
	_temps += dt_reel
	_lent -= dt_reel
	_flash -= dt_reel
	_t_conseil -= dt_reel
	var dt := dt_reel * (allure_ralentie if ralentie() else 1.0)
	_t -= dt
	_teinter("coup" if _flash > 0.0 else "gel" if ralentie() else "")
	_foret.rotation.z += dt * 17.0
	match etat:
		Etat.SOUS_TERRE:
			if _t <= 0.0:
				_viser(j)
		Etat.ALERTE:
			_alerter(j, dt)
		Etat.BOND:
			_bondir(j, dt)


func _viser(j: Joueur) -> void:
	etat = Etat.ALERTE
	_t = alerte * [1.0, 0.85, 0.62][phase - 1]
	_bonds += 1
	# phase 2 et plus : un bond sur deux part droit sous les pieds de Soren
	_sous_pieds = phase >= 2 and _bonds % 2 == 0
	if _bonds == 1:
		# entrée en scène : elle traverse l'arène devant lui, sans le viser
		var d := (j.global_position - global_position)
		d.y = 0.0
		var cote := d.normalized().cross(Vector3.UP)
		_sortie = _dans_arene(global_position - cote * 14.0 - d.normalized() * 4.0)
	elif _sous_pieds:
		_sortie = _dans_arene(j.global_position)
	else:
		var loin := Vector3.ZERO
		for i in 12:
			var a := randf() * TAU
			var p := _dans_arene(j.global_position + Vector3(cos(a), 0, sin(a)) * randf_range(14.0, 19.0))
			if p.distance_to(j.global_position) > loin.distance_to(j.global_position) or i == 0:
				loin = p
			if p.distance_to(_au_sol(j)) > 13.0:
				break
		_sortie = loin
	_poser(_rond_sortie, _sortie)
	add_to_group("freinable")
	Sons.jouer("creuse", -4.0, 1.0 + 0.1 * phase)


func _au_sol(j: Joueur) -> Vector3:
	return Vector3(j.global_position.x, sol(), j.global_position.z)


func _poser(r: MeshInstance3D, p: Vector3) -> void:
	r.global_position = Vector3(p.x, sol() + 0.12, p.z)
	r.scale = Vector3(1, 0.25, 1)
	r.visible = true
	r.reset_physics_interpolation()


func _alerter(j: Joueur, dt: float) -> void:
	# sous les pieds : le rond suit Soren, puis se fige juste avant le bond
	if _sous_pieds and _t > 0.5:
		_sortie = _dans_arene(_sortie.move_toward(_au_sol(j), 11.0 * dt))
		_rond_sortie.global_position = Vector3(_sortie.x, sol() + 0.12, _sortie.z)
	var e := 1.0 + sin(_temps * 22.0) * 0.12
	_rond_sortie.scale = Vector3(e, 0.25, e)
	_poussiere -= dt
	if _poussiere <= 0.0:
		_poussiere = 0.07
		var a := randf() * TAU
		Etincelles.creer(get_parent(), _sortie + Vector3(cos(a) * 1.8, 0.3, sin(a) * 1.8), SABLE, 4, 6.0, 0.16)
	if _t <= 0.0:
		_lancer(j)


func _lancer(j: Joueur) -> void:
	etat = Etat.BOND
	_replongee = false
	_a_blesse = false
	_rond_sortie.visible = false
	if _bonds == 1:
		var c := 2.0 * global_position - _sortie
		_entree = _dans_arene(Vector3(c.x, 0, c.z))
	elif _sous_pieds:
		# elle retombe à l'opposé, en passant par le centre
		var v := global_position - _sortie
		v.y = 0.0
		_entree = _dans_arene(_sortie + (v.normalized() if v.length() > 2.0 else Vector3.RIGHT.rotated(Vector3.UP, randf() * TAU)) * 23.0)
	else:
		_entree = _dans_arene(_au_sol(j) + Vector3(j.velocity.x, 0, j.velocity.z) * 0.55)
	if _entree.distance_to(_sortie) < 11.0:
		_entree = _dans_arene(_sortie + (_entree - _sortie + Vector3(0.01, 0, 0)).normalized() * 11.0)
	if _entree.distance_to(_sortie) < 9.0:
		_entree = _dans_arene(_sortie + (global_position - _sortie).normalized() * 16.0)
	_poser(_rond_entree, _entree)
	_tracer()
	_s = _s_sortie - 1.0
	add_to_group("cibles")
	Sons.jouer("explose", -7.0, 1.35)
	if _bonds == 1 or _bonds % 4 == 0:
		Sons.jouer("fouisseuse2", -2.0)
	_gerbe(_sortie, 34)
	j.secouer(0.45)
	if not ralentie() and _au_sol(j).distance_to(_sortie) < 3.3 and j.global_position.y < sol() + 4.0:
		_frapper(j, _sortie)


## Trajectoire du bond : une arche, avec les longueurs cumulées pour espacer les tronçons.
func _tracer() -> void:
	var u0 := asin(PLONGEE / HAUTEUR) / PI
	var d := (_entree - _sortie) / (1.0 - 2.0 * u0)
	var a := _sortie - d * u0
	_pts.clear()
	_longs.clear()
	var l := 0.0
	for i in 141:
		var u := -1.4 + i * 0.03
		var p := a + d * u
		p.y = sol() - PLONGEE + sin(clampf(u, -0.32, 1.32) * PI) * HAUTEUR
		if i > 0:
			l += p.distance_to(_pts[i - 1])
			if _pts[i - 1].y < sol() and p.y >= sol():
				_s_sortie = l
			elif _pts[i - 1].y >= sol() and p.y < sol():
				_s_entree = l
		_pts.append(p)
		_longs.append(l)
	_s_fin = _s_entree + _longueur + 2.0


func _point(s: float) -> Vector3:
	var i := clampi(_longs.bsearch(s), 1, _pts.size() - 1)
	return _pts[i - 1].lerp(_pts[i], clampf((s - _longs[i - 1]) / maxf(0.001, _longs[i] - _longs[i - 1]), 0.0, 1.0))


func _placer() -> void:
	var plat := (_entree - _sortie)
	plat.y = 0.0
	var x := Vector3.UP.cross(plat.normalized()).normalized()
	for m in morceaux:
		var p := _point(_s - m.decalage)
		var z := (p - _point(_s - m.decalage - 0.6 * echelle))
		z = z.normalized() if z.length() > 0.01 else plat.normalized()
		var vu := p.y > sol() - 6.0
		if vu != m.visible:
			m.montrer(vu)
		m.global_transform = Transform3D(Basis(x, z.cross(x), z), p)
		if m != morceaux[0]:
			m.rotate_object_local(Vector3.BACK, sin(_s * 0.16 - m.decalage * 0.2) * 0.5)


func _bondir(j: Joueur, dt: float) -> void:
	_s += dt * vitesse * [1.0, 1.12, 1.25][phase - 1]
	_placer()
	var torse := j.global_position + Vector3(0, 0.5 if j.bas else 0.95, 0)
	for m in morceaux:
		if not m.visible:
			continue
		var c := m.centre()
		_briser(c)
		var d := torse - c
		if d.length() > m.rayon + 0.45 or c.y < sol() - 2.0:
			continue
		if ralentie():
			d.y = 0.0
			j.velocity += d.normalized() * 60.0 * get_physics_process_delta_time()
		elif not _a_blesse:
			_frapper(j, c)
	# sable soulevé là où le corps traverse le sol
	_poussiere -= dt
	if _poussiere <= 0.0:
		_poussiere = 0.09
		if _s - _longueur < _s_sortie:
			_gerbe(_sortie, 6)
		if _s > _s_entree:
			_gerbe(_entree, 6)
	if _s > _s_entree and not _replongee:
		_replongee = true
		_rond_entree.visible = false
		_gerbe(_entree, 30)
		j.secouer(0.4)
		Sons.jouer("explose", -8.0, 1.6)
		if not ralentie():
			if phase == 2:
				_cracher()
			elif phase == 3:
				_onde()
	if _s > _s_fin:
		_cacher()
		etat = Etat.SOUS_TERRE
		_lent = 0.0
		if phase == 3 and _enchaine < 1:
			_enchaine += 1
			_t = 0.15
		else:
			_enchaine = 0
			_t = repos * [1.0, 0.8, 0.9][phase - 1]


func _frapper(j: Joueur, origine: Vector3) -> void:
	if j.invulnerable <= 0.0:
		_a_blesse = true
		j.blesser(degats, origine)


func _cacher() -> void:
	for m in morceaux:
		m.montrer(false)
	_rond_sortie.visible = false
	_rond_entree.visible = false
	remove_from_group("cibles")
	remove_from_group("freinable")


func _gerbe(p: Vector3, n: int) -> void:
	Etincelles.creer(get_parent(), p + Vector3(0, 0.4, 0), SABLE, n, 13.0 if n > 10 else 8.0, 0.3 if n > 10 else 0.2)


## Couronne d'orbes au ras du sol : on passe entre deux, ou on saute.
func _cracher() -> void:
	for i in 10:
		var a := TAU * i / 10.0
		var o := ORBE.instantiate()
		get_parent().add_child(o)
		o.lancer(_entree + Vector3(cos(a) * 2.5, 0.8, sin(a) * 2.5), Vector3(cos(a), 0, sin(a)) * 9.5, 10.0)


func _onde() -> void:
	var o := Onde.new()
	get_parent().add_child(o)
	o.global_position = Vector3(_entree.x, sol(), _entree.z)


func _briser(c: Vector3) -> void:
	for a in get_tree().get_nodes_in_group("cassable"):
		var d: Vector3 = a.global_position - c
		if Vector2(d.x, d.z).length() < 3.0 and c.y < a.global_position.y + a.hauteur + 1.0:
			for k in 3:
				Etincelles.creer(get_parent(), a.global_position + Vector3(0, 1.5 + k * 2.4, 0), Color("9fe0cf"), 18, 9.0, 0.28)
			Sons.jouer("bulle", -4.0, 1.5)
			Sons.jouer("explose", -14.0, 2.0)
			a.queue_free()


func _teinter(t: String) -> void:
	if t == _teinte:
		return
	_teinte = t
	for m in morceaux:
		m.teinter(_voiles.get(t))


# --- fin -------------------------------------------------------------------------
func _mourir() -> void:
	etat = Etat.MORTE
	vie = 0.0
	remove_from_group("cibles")
	remove_from_group("freinable")
	_rond_entree.visible = false
	for o in get_tree().get_nodes_in_group("freinable"):
		if o is Orbe:
			o.queue_free()
	Engine.time_scale = 0.25
	Sons.jouer("fouisseuse1", 2.0, 0.75)
	_joueur().secouer(0.8)
	_joueur().invulnerable = 6.0
	_teinter("coup")
	var restes: Array[Morceau] = []
	for m in morceaux:
		m.collision_layer = 0
		if m.visible and m.centre().y > sol() - 2.0:
			restes.append(m)
		else:
			m.montrer(false)
	restes.reverse()
	for m in restes:
		Etincelles.creer(get_parent(), m.centre(), Color("ff7a59"), 26, 13.0, 0.3)
		Etincelles.creer(get_parent(), m.centre(), GEL, 12, 9.0, 0.16)
		Sons.jouer("explose", -5.0, randf_range(0.9, 1.4))
		m.teinter(_voiles.brule)
		_tomber(m)
		await get_tree().create_timer(0.26, true, false, true).timeout
		if not is_inside_tree():
			return
	Engine.time_scale = 1.0
	await get_tree().create_timer(1.6).timeout
	detruite.emit(_dans_arene(_entree, 3.0))


## La carcasse retombe et reste à moitié enfouie dans le sable.
func _tomber(m: Morceau) -> void:
	var p := m.global_position
	var bas := Vector3(p.x + randf_range(-1.5, 1.5), sol() + randf_range(0.3, 1.0), p.z + randf_range(-1.5, 1.5))
	var h := maxf(0.1, p.y - bas.y)
	var w := create_tween().set_parallel()
	var d := sqrt(2.0 * h / 20.0) + 0.05
	w.tween_property(m, "global_position", bas, d).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	w.tween_property(m, "rotation", Vector3(randf_range(-0.25, 0.25), m.rotation.y + randf_range(-0.7, 0.7), randf_range(-0.9, 0.9)), d)
	w.chain().tween_callback(func(): _gerbe(bas, 16); Sons.jouer("explose", -12.0, 1.7))
