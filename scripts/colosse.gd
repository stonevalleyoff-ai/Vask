class_name Colosse
extends CharacterBody3D
## Le Colosse de verre : mini-boss qui garde le Frein.
## Ses plaques renvoient les tirs. Seule la chair, dans les fentes entre deux plaques, le blesse.
## Attiré dans un mur ou un pilier pendant sa charge, il reste sonné et encaisse le double.

signal vaincu

enum Etat { SCENE, MARCHE, ELAN, CHARGE, SONNE, LANCER, FRAPPE, SAUT, MORT }

@export_group("Résistance")
@export var vie_max := 95.0
@export var bonus_sonne := 2.0
@export var part_cuir := 0.3          # peau nue loin des plaques : presque rien
@export_group("Attaque")
@export var vitesse := 3.6
@export var vitesse_charge := 17.0
@export var degats_charge := 22.0
@export var degats_pics := 14.0
@export var degats_lancer := 12.0
@export var duree_sonne := 2.8
@export_group("Corps")
@export var echelle := 1.3

const MODELE := preload("res://modeles/colosse.glb")
const BRAISE := Color("ff7a2e")
const VERRE := Color("9fe8d8")
## Aide à la visée réduite au minimum : c'est au joueur de trouver la fente.
const AIDE_TACTILE := 0.009
## Os, centre, normale et rayon des parties du crâne qui renvoient aussi les tirs.
const DURS := [
	["tete", Vector3(0.0, 1.90, 1.06), Vector3(0, 0.35, 1), 0.24],
	["tete", Vector3(0.0, 1.72, 1.24), Vector3(0, 0.1, 1), 0.17],
	["machoire", Vector3(0.0, 1.43, 1.10), Vector3(0, -0.1, 1), 0.16],
]

var rayon_cible := 1.8             # pour le ciblage au doigt
var visee_fine := true            # cible verrouillée : on vise quand même le point faible soi-même
var etat := Etat.SCENE
var vie := 95.0
var aide_max := AIDE_TACTILE
var arene := Vector3.ZERO             # centre de la cour, au niveau du sol

var _t := 0.0
var _duree := 1.0
var _dir := Vector3.FORWARD
var _derniere := -1
var _suite := 0
var _depart := Vector3.ZERO
var _arrivee := Vector3.ZERO
var _fait := false
var _touche := false
var _phase := 0.0
var _flash := 0.0
var _sursaut := 0.0
var _dit_verre := false
var _dit_chair := false
var _t_conseil := 0.0
var _modele: Node3D
var _sq: Skeleton3D
var _os := {}
var _repos := {}
var _pose := {}
var _haut := 0.0
var _plaques: Array[Dictionary] = []
var _fentes: Array[Dictionary] = []
var _dessins: Array[MeshInstance3D] = []
var _voile_mal: StandardMaterial3D
var _voile_sonne: StandardMaterial3D
var _rond: MeshInstance3D


class Zone extends Area3D:
	var corps: Colosse

	func toucher_tir(genre: String, p: Vector3, dir: Vector3) -> Vector3:
		return corps.recevoir(genre, p, dir)


func _ready() -> void:
	vie = vie_max
	collision_layer = 0
	collision_mask = 1
	add_to_group("boss")
	var f := CollisionShape3D.new()
	var c := CapsuleShape3D.new()
	c.radius = 1.15
	c.height = 2.6
	f.shape = c
	f.position.y = 1.35
	add_child(f)
	_modele = MODELE.instantiate()
	_modele.scale = Vector3.ONE * echelle
	add_child(_modele)
	_sq = _modele.find_children("*", "Skeleton3D", true, false)[0]
	for m in _modele.find_children("*", "MeshInstance3D", true, false):
		_dessins.append(m)
		AnimeOs.peindre(m, "colosse")
	for i in _sq.get_bone_count():
		_os[_sq.get_bone_name(i)] = i
		_repos[_sq.get_bone_name(i)] = _sq.get_bone_global_rest(i).basis.orthonormalized()
	for z in [["buste", 0.66], ["ventre", 0.52], ["bassin", 0.42], ["cou", 0.40], ["tete", 0.34], ["machoire", 0.20], ["epauleG", 0.46], ["epauleD", 0.46], ["brasG", 0.33], ["brasD", 0.33], ["avantG", 0.29], ["avantD", 0.29], ["mainG", 0.22], ["mainD", 0.22], ["cuisseG", 0.32], ["cuisseD", 0.32], ["tibiaG", 0.24], ["tibiaD", 0.24]]:
		_zone(z[0], z[1])
	_lire_plaques()
	_yeux()
	_voile_mal = _voile(Color(1.0, 0.25, 0.08, 0.42))
	_voile_sonne = _voile(Color(1.0, 0.5, 0.1, 0.16))
	_rond = MeshInstance3D.new()
	var t := TorusMesh.new()
	t.inner_radius = 2.5
	t.outer_radius = 3.0
	t.rings = 36
	t.ring_segments = 4
	_rond.mesh = t
	_rond.material_override = _voile(Color("ff4a2b"))
	_rond.top_level = true
	_rond.visible = false
	add_child(_rond)


func _voile(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = c
	return m


func _zone(os: String, r: float) -> void:
	var i: int = _os[os]
	var a := BoneAttachment3D.new()
	_sq.add_child(a)
	a.bone_name = os
	var z := Zone.new()
	z.corps = self
	z.collision_layer = 0
	z.collision_mask = 0
	z.monitoring = false
	a.add_child(z)
	var enfants := _sq.get_bone_children(i)
	var bout := Vector3.ZERO
	if os in ["brasG", "brasD", "avantG", "avantD", "cuisseG", "cuisseD", "tibiaG", "tibiaD"] and enfants.size() > 0:
		bout = _sq.get_bone_rest(enfants[0]).origin
	var f := CollisionShape3D.new()
	if bout.length() > 0.1:
		var c := CapsuleShape3D.new()
		c.radius = r
		c.height = bout.length() + r * 1.4
		f.shape = c
		var y := bout.normalized()
		var x := y.cross(Vector3.RIGHT if absf(y.x) < 0.9 else Vector3.BACK).normalized()
		f.transform = Transform3D(Basis(x, y, x.cross(y)), bout * 0.5)
	else:
		var s := SphereShape3D.new()
		s.radius = r
		f.shape = s
	z.add_child(f)
	z.add_to_group("zones_colosse")


## Deux yeux d'ambre qui restent lisibles de loin, avec leur pupille fendue.
func _yeux() -> void:
	var a := BoneAttachment3D.new()
	_sq.add_child(a)
	a.bone_name = "tete"
	var inv := _sq.get_bone_global_rest(_os["tete"]).affine_inverse()
	for d in [[0.0225, Color("ffa81c"), 1.100, Vector3.ONE], [0.0105, Color("140602"), 1.1175, Vector3(0.45, 1.5, 0.7)]]:
		var m := SphereMesh.new()
		m.radius = d[0]
		m.height = d[0] * 2.0
		m.radial_segments = 10
		m.rings = 6
		var c := StandardMaterial3D.new()
		c.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		c.albedo_color = d[1]
		m.material = c
		for x in [-0.099, 0.099]:
			var o := MeshInstance3D.new()
			o.mesh = m
			o.transform = inv * Transform3D(Basis.from_scale(d[3]), Vector3(x, 1.829, d[2]))
			a.add_child(o)


## Les plaques viennent du modèle : leur vrai contour, irrégulier, rattaché à l'os le plus proche.
## Les fentes sont des points de chair à nu relevés sur la sculpture.
func _lire_plaques() -> void:
	var l: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://modeles/colosse_plaques.json"))
	for p in l.plaques:
		var bord: Array[Vector3] = []
		for b in p.p:
			bord.append(_v3(b))
		_plaque(_os_proche(_v3(p.c)), _v3(p.c), _v3(p.n), bord)
	# le front, le museau et la mâchoire sont durs comme du verre
	for d in DURS:
		var n: Vector3 = d[2].normalized()
		var u := n.cross(Vector3.UP).normalized()
		var bord: Array[Vector3] = []
		for k in 10:
			bord.append(d[1] + (u * cos(k * TAU / 10.0) + n.cross(u) * sin(k * TAU / 10.0)) * d[3])
		_plaque(_os[d[0]], d[1], n, bord)
	for f in l.fentes:
		var os := _os_proche(_v3(f.c))
		var inv := _sq.get_bone_global_rest(os).affine_inverse()
		_fentes.append({"os": os, "c": inv * _v3(f.c), "n": (inv.basis * _v3(f.n)).normalized()})


func _v3(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])


func _plaque(os: int, c: Vector3, n: Vector3, bord: Array[Vector3]) -> void:
	n = n.normalized()
	var u := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT).normalized()
	var plan := Transform3D(Basis(u, n.cross(u), n), c)
	var contour := PackedVector2Array()
	for b in bord:
		var q := plan.affine_inverse() * b
		contour.append(Vector2(q.x, q.y))
	var t := _sq.get_bone_global_rest(os).affine_inverse() * plan
	_plaques.append({"os": os, "t": t, "c": t.origin, "n": t.basis.z.normalized(), "contour": contour})


func _os_proche(c: Vector3) -> int:
	var mieux := 0
	var dmin := 99.0
	for i in _sq.get_bone_count():
		var a := _sq.get_bone_global_rest(i).origin
		var e := _sq.get_bone_children(i)
		var b := _sq.get_bone_global_rest(e[0]).origin if e.size() > 0 else a
		var d := c.distance_to(Geometry3D.get_closest_point_to_segment(c, a, b))
		if d < dmin:
			dmin = d
			mieux = i
	return mieux


# --- ce que voient les autres scripts ------------------------------------------
func en_combat() -> bool:
	return etat != Etat.SCENE and etat != Etat.MORT


func ralentie() -> bool:
	return etat == Etat.SONNE


## Position de chaque os dans le monde, calculée une fois par appel.
func _os_monde() -> Array[Transform3D]:
	var l: Array[Transform3D] = []
	for i in _sq.get_bone_count():
		l.append(_sq.global_transform * _sq.get_bone_global_pose(i))
	return l


func _monde(d: Dictionary) -> Vector3:
	return _sq.global_transform * (_sq.get_bone_global_pose(d.os) * (d.c as Vector3))


## La fente visible la plus proche du viseur.
func centre() -> Vector3:
	var cam := get_viewport().get_camera_3d()
	var mieux := global_position + Vector3(0, 1.6 * echelle, 0)
	var amin := 9.0
	if cam == null:
		return mieux
	var os := _os_monde()
	for f in _fentes:
		var m := os[f.os]
		var p: Vector3 = m * (f.c as Vector3)
		var v := p - cam.global_position
		if (m.basis * (f.n as Vector3)).dot(v) > -0.35 * echelle * v.length():
			continue
		var a := v.angle_to(-cam.global_basis.z)
		if a < amin:
			amin = a
			mieux = p
	return mieux


# --- dégâts ----------------------------------------------------------------------
## Renvoie la normale de la plaque touchée si le tir doit ricocher, sinon zéro.
func recevoir(genre: String, p: Vector3, dir: Vector3) -> Vector3:
	if not en_combat():
		return -dir
	var tmin := 99.0
	var n_touche := Vector3.ZERO
	var os := _os_monde()
	for q in _plaques:
		var plan: Transform3D = os[q.os] * (q.t as Transform3D)
		var n := plan.basis.z.normalized()
		var face := dir.dot(n)
		if face > -0.08:
			continue
		var t := (plan.origin - p).dot(n) / face
		if t < -1.2 or t > 2.2 or t > tmin:
			continue
		var i := plan.affine_inverse() * (p + dir * t)
		if Geometry2D.is_point_in_polygon(Vector2(i.x, i.y), q.contour):
			tmin = t
			n_touche = n
	var proche := 99.0
	for f in _fentes:
		var m: Transform3D = os[f.os]
		if (m.basis * (f.n as Vector3)).dot(dir) < 0.2 * echelle:
			var d: Vector3 = m * (f.c as Vector3) - p
			proche = minf(proche, (d - dir * d.dot(dir)).length())
	var j := _joueur()
	if n_touche != Vector3.ZERO:
		var impact := p + dir * tmin
		Etincelles.creer(get_parent(), impact, VERRE, 7, 8.0, 0.07)
		Sons.jouer("ricoche", -8.0, randf_range(0.9, 1.15))
		if not _dit_verre:
			_dit_verre = true
			j.message.emit("Le verre renvoie les tirs. Vise les fentes, entre ses plaques.", 3.5)
		elif _t_conseil <= 0.0 and not _dit_chair:
			_t_conseil = 9.0
			j.message.emit("Ses plaques te renvoient tout. La chair rougeoie dans les fentes.", 3.0)
		return n_touche
	var degats: float = {"charge": 5.0, "percuteur": 3.0, "percuteur_fort": 8.0, "eclats": 0.4, "eclats_forts": 0.6}.get(genre, 1.0)
	if etat == Etat.SONNE:
		degats *= bonus_sonne
	if proche > 0.24 * echelle:
		degats *= part_cuir
	else:
		_flash = 0.13
		_sursaut = minf(1.0, _sursaut + (0.9 if genre == "charge" else 0.45))
		Etincelles.creer(get_parent(), p + dir * 0.4, BRAISE, 16 if genre == "charge" else 9, 8.0, 0.12)
		Sons.jouer("degat", -9.0, randf_range(0.5, 0.62))
		if genre == "charge" or randf() < 0.25:
			Sons.jouer("colosse_mal", -9.0, randf_range(0.9, 1.1))
		if not _dit_chair:
			_dit_chair = true
			j.message.emit("Là ! Entre les plaques, il a mal.", 2.5)
	vie -= degats
	Sons.jouer("impact", -10.0, 0.7)
	if vie <= 0.0:
		_mourir()
	return Vector3.ZERO


func _mourir() -> void:
	vie = 0.0
	etat = Etat.MORT
	_t = 0.0
	_rond.visible = false
	remove_from_group("cibles")
	for z in get_tree().get_nodes_in_group("zones_colosse"):
		z.collision_layer = 0
	Engine.time_scale = 0.3
	Sons.jouer("colosse1", 2.0, 0.8)
	_joueur().invulnerable = 5.0
	_joueur().secouer(0.6)
	for q in _plaques:
		if randf() < 0.5:
			Etincelles.creer(get_parent(), _monde(q), VERRE, 6, 7.0, 0.16)
	await get_tree().create_timer(1.3, true, false, true).timeout
	if not is_inside_tree():
		return
	Engine.time_scale = 1.0
	Sons.jouer("explose", -3.0, 0.9)
	_joueur().secouer(0.7)
	Etincelles.creer(get_parent(), global_position + Vector3(0, 0.6, 0), Color("c9b69a"), 40, 9.0, 0.3)
	await get_tree().create_timer(1.4).timeout
	if is_inside_tree():
		vaincu.emit()


func _exit_tree() -> void:
	Engine.time_scale = 1.0


func _joueur() -> Joueur:
	return get_tree().get_first_node_in_group("joueur")


# --- combat ------------------------------------------------------------------------
func attaquer() -> void:
	etat = Etat.MARCHE
	_t = 1.4
	add_to_group("cibles")
	for z in get_tree().get_nodes_in_group("zones_colosse"):
		z.collision_layer = 4


## Soren est tombé : le Colosse retourne au centre et lui laisse un instant.
func recommencer() -> void:
	if not en_combat():
		return
	etat = Etat.MARCHE
	_t = 2.4
	_rond.visible = false
	global_position = arene + Vector3(0, 0.05, -6)
	velocity = Vector3.ZERO
	reset_physics_interpolation()


func regarder(d: Vector3, dt: float, k := 6.0) -> void:
	if Vector2(d.x, d.z).length() > 0.05:
		rotation.y = lerp_angle(rotation.y, atan2(d.x, d.z), 1.0 - exp(-k * dt))


func _physics_process(dt: float) -> void:
	_flash -= dt
	_t_conseil -= dt
	_sursaut = maxf(0.0, _sursaut - dt * 3.2)
	for d in _dessins:
		d.material_overlay = _voile_mal if _flash > 0.0 else (_voile_sonne if etat == Etat.SONNE else null)
	if etat == Etat.SCENE:
		_animer(dt)
		return
	var j := _joueur()
	if etat != Etat.MORT and j and j.actif:
		_agir(j, dt)
	elif etat == Etat.MORT:
		_t += dt
		velocity = Vector3(0, velocity.y - 20.0 * dt, 0)
	if etat != Etat.SAUT:
		move_and_slide()
	_animer(dt)


func _agir(j: Joueur, dt: float) -> void:
	_t -= dt
	var vers := j.global_position - global_position
	vers.y = 0.0
	var dist := vers.length()
	var n := vers / maxf(dist, 0.01)
	velocity.y -= 22.0 * dt
	match etat:
		Etat.MARCHE:
			regarder(n, dt)
			var v := n * vitesse * (1.0 if dist > 6.0 else (0.0 if dist > 3.0 else -0.5))
			velocity.x = move_toward(velocity.x, v.x, 14.0 * dt)
			velocity.z = move_toward(velocity.z, v.z, 14.0 * dt)
			_phase += dt * (2.0 + Vector2(velocity.x, velocity.z).length() * 1.4)
			if _t <= 0.0:
				_choisir(dist)
		Etat.ELAN:
			regarder(n, dt, 7.0)
			velocity.x = 0.0
			velocity.z = 0.0
			if _t <= 0.0:
				_dir = Vector3(sin(rotation.y), 0, cos(rotation.y))
				_passer(Etat.CHARGE, 1.9)
				Sons.jouer("colosse1", -2.0)
		Etat.CHARGE:
			_charger(j, dt, dist)
		Etat.SONNE:
			velocity.x = 0.0
			velocity.z = 0.0
			if _t <= 0.0:
				if randf() < 0.5:
					Sons.jouer("colosse3", -7.0)
				_passer(Etat.MARCHE, 0.8)
		Etat.LANCER:
			regarder(n, dt, 8.0)
			velocity.x = 0.0
			velocity.z = 0.0
			if not _fait and _t <= 0.35:
				_fait = true
				_lancer(j)
			if _t <= 0.0:
				_passer(Etat.MARCHE, _pause())
		Etat.FRAPPE:
			velocity.x = 0.0
			velocity.z = 0.0
			if not _fait:
				regarder(n, dt, 4.0)
			if not _fait and _t <= 0.55:
				_fait = true
				var devant := global_position + Vector3(sin(rotation.y), 0, cos(rotation.y)) * 1.3
				_pics(devant, 4 if vie < vie_max * 0.5 else 3)
			if _t <= 0.0:
				_passer(Etat.MARCHE, _pause())
		Etat.SAUT:
			_sauter(j, dt)


func _pause() -> float:
	return randf_range(0.7, 1.2) if vie < vie_max * 0.5 else randf_range(1.0, 1.7)


func _passer(e: Etat, t: float) -> void:
	etat = e
	_t = t
	_duree = t
	_fait = false
	_touche = false


func _choisir(dist: float) -> void:
	var c: int
	if dist < 6.0:
		c = Etat.FRAPPE if randf() < 0.75 else Etat.ELAN
	elif vie < vie_max * 0.5 and randf() < 0.3:
		c = Etat.SAUT
	else:
		c = Etat.ELAN if randf() < 0.58 else Etat.LANCER
	if c == _derniere:
		_suite += 1
		if _suite >= 2:
			c = Etat.LANCER if c != Etat.LANCER else Etat.ELAN
			_suite = 0
	else:
		_suite = 0
	_derniere = c
	match c:
		Etat.FRAPPE:
			_passer(Etat.FRAPPE, 1.35)
			Sons.jouer("colosse%d" % randi_range(2, 3), -7.0)
		Etat.ELAN:
			_passer(Etat.ELAN, 0.95)
			Sons.jouer("creuse", -8.0, 1.5)
		Etat.LANCER:
			_passer(Etat.LANCER, 1.2)
			Sons.jouer("bulle", -8.0, 0.8)
		Etat.SAUT:
			bondir(_joueur().global_position, 1.05)


func _charger(j: Joueur, dt: float, dist: float) -> void:
	velocity.x = _dir.x * vitesse_charge
	velocity.z = _dir.z * vitesse_charge
	_phase += dt * 19.0
	if int(_t * 60.0) % 5 == 0:
		Etincelles.creer(get_parent(), global_position + Vector3(0, 0.2, 0), Color("c9b69a"), 2, 4.0, 0.16)
	if not _touche and dist < 2.1 and j.global_position.y - global_position.y < 2.6:
		_touche = true
		j.blesser(degats_charge, global_position)
		j.velocity += _dir * 8.0
	if is_on_wall() and get_wall_normal().dot(_dir) < -0.45:
		for i in get_slide_collision_count():
			var c := get_slide_collision(i).get_collider()
			if c is Bloc and c.is_in_group("pilier"):
				for k in 5:
					Etincelles.creer(get_parent(), c.global_position + Vector3(0, k * 1.1 - 2.4, 0), Color("b8623a"), 14, 9.0, 0.34)
				c.queue_free()
		Etincelles.creer(get_parent(), global_position + _dir * 1.3 + Vector3(0, 1.8, 0), VERRE, 30, 9.0, 0.2)
		Sons.jouer("explose", -2.0, 1.1)
		j.secouer(0.45)
		velocity = -_dir * 3.0
		_passer(Etat.SONNE, duree_sonne)
		if not _dit_chair or randf() < 0.4:
			j.message.emit("Il est sonné. Vise les fentes !", 2.0)
	elif _t <= 0.0:
		velocity = Vector3.ZERO
		_passer(Etat.MARCHE, _pause())


func _lancer(j: Joueur) -> void:
	var o := global_position + Vector3(0, 2.9, 0) + Vector3(sin(rotation.y), 0, cos(rotation.y)) * 1.2
	var but := j.global_position + Vector3(0, 0.9, 0) + Vector3(j.velocity.x, 0, j.velocity.z) * 0.25
	var d := (but - o).normalized()
	var n := 3 if vie < vie_max * 0.5 else 1
	for i in n:
		var p := PicVerre.new()
		get_parent().add_child(p)
		p.lancer(o, d.rotated(Vector3.UP, (i - (n - 1) / 2.0) * 0.16), 25.0, degats_lancer)
	Sons.jouer("lame", -3.0, 0.6)


## Couronnes de pics qui jaillissent du sol, de plus en plus loin. Un saut les évite.
func _pics(p: Vector3, n: int) -> void:
	Sons.jouer("explose", -3.0, 1.2)
	_joueur().secouer(0.4)
	for i in n:
		var c := CouronnePics.new()
		get_parent().add_child(c)
		c.jaillir(Vector3(p.x, arene.y, p.z), 2.0 + i * 2.3, i * 0.15, degats_pics)


func bondir(but: Vector3, duree: float) -> void:
	_depart = global_position
	_arrivee = Vector3(but.x, arene.y + 0.02, but.z)
	if etat != Etat.SCENE:
		var d := _arrivee - arene
		_arrivee = arene + Vector3(clampf(d.x, -15.5, 15.5), 0.02, clampf(d.z, -15.5, 15.5))
		_passer(Etat.SAUT, duree)
		_rond.visible = true
		_rond.global_position = _arrivee + Vector3(0, 0.12, 0)
		_rond.scale = Vector3(1, 0.25, 1)
		Sons.jouer("colosse2", -4.0)
	else:
		_t = duree
		_duree = duree


## Avance le bond. Renvoie vrai à l'atterrissage.
func avancer_bond(dt: float, haut := 5.0) -> bool:
	if etat == Etat.SCENE:
		_t -= dt
	var u := clampf(1.0 - _t / _duree, 0.0, 1.0)
	var p := _depart.lerp(_arrivee, u)
	p.y += sin(u * PI) * haut
	global_position = p
	regarder(_arrivee - _depart, dt, 12.0)
	return u >= 1.0


func _sauter(j: Joueur, dt: float) -> void:
	if not avancer_bond(dt):
		return
	_rond.visible = false
	velocity = Vector3.ZERO
	if j.global_position.distance_to(global_position) < 3.2:
		j.blesser(degats_charge, global_position)
	_pics(global_position, 2)
	_passer(Etat.MARCHE, _pause())


# --- animation, os par os -------------------------------------------------------------
## Angles voulus autour des axes du modèle. X négatif : le membre monte vers l'avant.
func _angles() -> Dictionary:
	var a := {}
	var t := Time.get_ticks_msec() / 1000.0
	var v := Vector2(velocity.x, velocity.z).length() if etat != Etat.SCENE else 0.0
	var k := clampf(v / 4.0, 0.0, 1.0)
	var souffle := sin(t * 2.1)
	a.buste = Vector3(souffle * 0.025, 0, 0)
	a.tete = Vector3(-souffle * 0.02, sin(t * 0.7) * 0.08, 0)
	_haut_voulu = 0.0
	match etat:
		Etat.MARCHE, Etat.CHARGE:
			var g := 1.5 if etat == Etat.CHARGE else 1.0
			var s := sin(_phase)
			var c := cos(_phase)
			var dec := 0.5 if etat == Etat.CHARGE else PI
			a.brasG = Vector3(s * 0.5 * k * g, 0, 0)
			a.brasD = Vector3(sin(_phase + dec) * 0.5 * k * g, 0, 0)
			a.avantG = Vector3(-maxf(0.0, c) * 0.55 * k * g, 0, 0)
			a.avantD = Vector3(-maxf(0.0, cos(_phase + dec)) * 0.55 * k * g, 0, 0)
			a.cuisseG = Vector3(sin(_phase + PI) * 0.45 * k * g, 0, 0)
			a.cuisseD = Vector3(sin(_phase + PI + dec) * 0.45 * k * g, 0, 0)
			a.tibiaG = Vector3(maxf(0.0, cos(_phase + PI)) * 0.6 * k * g, 0, 0)
			a.tibiaD = Vector3(maxf(0.0, cos(_phase + PI + dec)) * 0.6 * k * g, 0, 0)
			a.bassin = Vector3((0.16 if etat == Etat.CHARGE else 0.0) + sin(_phase * 2.0) * 0.05 * k, 0, s * 0.05 * k)
			if etat == Etat.CHARGE:
				a.tete = Vector3(0.35, 0, 0)
			_haut_voulu = absf(s) * 0.10 * k * g
		Etat.ELAN:
			# il se ramasse et gratte le sol
			var g := sin(_t * 16.0)
			a.bassin = Vector3(0.12, 0, 0)
			a.buste = Vector3(0.18, 0, 0)
			a.tete = Vector3(0.25, 0, 0)
			a.brasD = Vector3(0.25 + g * 0.35, 0, 0)
			a.avantD = Vector3(-0.3 - g * 0.3, 0, 0)
			_haut_voulu = -0.18
		Etat.SONNE:
			a.bassin = Vector3(0.10, 0, sin(t * 2.6) * 0.07)
			a.buste = Vector3(0.24, sin(t * 2.6) * 0.12, 0)
			a.tete = Vector3(0.45, sin(t * 3.4) * 0.35, 0.15)
			a.brasG = Vector3(-0.35, 0, 0.25)
			a.brasD = Vector3(-0.35, 0, -0.25)
			_haut_voulu = -0.28
		Etat.LANCER:
			var u := 1.0 - _t / _duree
			if u < 0.70:
				# il arrache un éclat de son dos
				a = _dresse(0.55)
				a.brasD = Vector3(-2.7, 0, 0.25)
				a.avantD = Vector3(-1.3, 0, 0)
				a.buste = Vector3(-0.1, -0.35, 0)
			else:
				a.brasD = Vector3(-0.9, 0, 0)
				a.avantD = Vector3(-0.1, 0, 0)
				a.buste = Vector3(0.28, 0.35, 0)
		Etat.FRAPPE:
			if not _fait:
				a = _dresse(1.0)
				a.brasG = Vector3(-2.5, 0, 0.12)
				a.brasD = Vector3(-2.5, 0, -0.12)
				a.avantG = Vector3(-0.5, 0, 0)
				a.avantD = Vector3(-0.5, 0, 0)
			else:
				a.bassin = Vector3(0.22, 0, 0)
				a.brasG = Vector3(-0.35, 0, 0)
				a.brasD = Vector3(-0.35, 0, 0)
				a.tete = Vector3(-0.2, 0, 0)
				_haut_voulu = -0.20
		Etat.SAUT:
			var u := 1.0 - _t / _duree
			a = _dresse(0.4)
			a.brasG = Vector3(-1.9, 0, 0.3)
			a.brasD = Vector3(-1.9, 0, -0.3)
			a.cuisseG = Vector3(0.5 - u, 0, 0)
			a.cuisseD = Vector3(0.5 - u, 0, 0)
		Etat.MORT:
			a.bassin = Vector3(0.55, 0, 0.25)
			a.buste = Vector3(0.35, 0, 0.1)
			a.tete = Vector3(0.5, 0.3, 0)
			a.brasG = Vector3(-0.9, 0, 0.5)
			a.brasD = Vector3(-0.8, 0, -0.6)
			a.avantG = Vector3(-0.7, 0, 0)
			a.avantD = Vector3(-0.7, 0, 0)
			a.cuisseG = Vector3(-0.9, 0, 0)
			a.cuisseD = Vector3(-0.9, 0, 0)
			a.tibiaG = Vector3(1.2, 0, 0)
			a.tibiaD = Vector3(1.2, 0, 0)
			_haut_voulu = -0.72
		Etat.SCENE:
			for o in pose_scene:
				a[o] = pose_scene[o]
			_haut_voulu = haut_scene
	# la gueule : entrouverte au repos, grande ouverte quand il attaque ou qu'il a mal
	if not a.has("machoire"):
		var g := -0.20 + souffle * 0.05
		match etat:
			Etat.ELAN, Etat.CHARGE, Etat.SAUT:
				g = 0.16
			Etat.FRAPPE:
				g = 0.05 if _fait else 0.24
			Etat.SCENE:
				g = 0.12 + souffle * 0.08
			Etat.SONNE, Etat.MORT:
				g = -0.02 + sin(t * 3.4) * 0.05
		a.machoire = Vector3(g + _sursaut * 0.22, 0, 0)
	if _sursaut > 0.0:
		a.buste = a.get("buste", Vector3.ZERO) + Vector3(-0.22, 0.12, 0.10) * _sursaut
		a.tete = a.get("tete", Vector3.ZERO) + Vector3(-0.35, -0.2, 0) * _sursaut
	return a


var _haut_voulu := 0.0
## Pose imposée par la scène d'arrivée.
var pose_scene := {}
var haut_scene := 0.0


## Debout sur ses jambes arrière, bras libres.
func _dresse(k: float) -> Dictionary:
	_haut_voulu = 0.22 * k
	return {
		"bassin": Vector3(-0.62 * k, 0, 0), "cuisseG": Vector3(0.62 * k, 0, 0), "cuisseD": Vector3(0.62 * k, 0, 0),
		"tete": Vector3(0.35 * k, 0, 0), "buste": Vector3(-0.08 * k, 0, 0),
	}


func dresse(k: float) -> Dictionary:
	return _dresse(k)


func _animer(dt: float) -> void:
	var a := _angles()
	for c in ["G", "D"]:
		var b: Vector3 = a.get("bras" + c, Vector3.ZERO)
		if absf(b.x) > 0.8:
			a["epaule" + c] = Vector3(b.x * 0.42, 0, b.z * 0.5)
			a["bras" + c] = Vector3(b.x * 0.58, b.y, b.z * 0.5)
	var k := 1.0 - exp(-(16.0 if etat in [Etat.FRAPPE, Etat.LANCER, Etat.SCENE] else 11.0) * dt)
	if etat == Etat.MORT:
		k = 1.0 - exp(-4.0 * dt)
	for n in _os:
		var but: Vector3 = a.get(n, Vector3.ZERO)
		var e: Vector3 = (_pose.get(n, Vector3.ZERO) as Vector3).lerp(but, k)
		_pose[n] = e
		var r: Basis = _repos[n]
		var m := Basis(Vector3.RIGHT, e.x) * Basis(Vector3.UP, e.y) * Basis(Vector3.BACK, e.z)
		_sq.set_bone_pose_rotation(_os[n], (_sq.get_bone_rest(_os[n]).basis.orthonormalized() * (r.inverse() * m * r)).get_rotation_quaternion())
	_haut = lerpf(_haut, _haut_voulu, k)
	_modele.position.y = _haut * echelle
