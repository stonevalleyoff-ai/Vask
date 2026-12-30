class_name Gardien
extends Node3D
## Le gardien oumé : la plus grande statue d'un Oumé jamais faite, en morceaux qui flottent. Il a l'air en panne.
## Son cœur est caché par trois plaques qui tournent trop vite : le Frein les ralentit, et là il s'ouvre.
## Le nœud se place au centre de sa salle, au niveau du sol. Trois phases, une par tiers de vie.

signal vaincu(p: Vector3)

enum Etat { DORT, EVEIL, LIBRE, POING, BALAI, DISQUE, TOUPIE, SONNE, MORT }

@export var vie_max := 84.0
@export var rayon_salle := 11.0
@export var duree_frein := 4.6
@export var allure_ralentie := 0.14
## Une fois sorti du Frein, il s'en méfie : autant de secondes sans pouvoir le reprendre, à chaque phase.
@export var mefiance := [4.5, 5.0, 5.5]
var marge_frein := 1.5
var rayon_cible := 2.2
var vie := 66.0
var phase := 1
var etat := Etat.DORT
var _t := 0.0                         # temps passé dans l'état, à son propre rythme
var _lent := 0.0
var _mefie := 0.0
var attend := false                   # Soren est tombé : il reste au milieu, bras croisés
var _ouvert := 0.0                    # plaques écartées, de 0 à 1
var _tour := 0.0                      # angle des plaques
var _spin := 6.5
var _p := Vector3.ZERO                # où il flotte, dans la salle
var _lacet := PI
var _pieces := {}
var _pose := {}                       # où chaque pièce veut aller, dans le repère de la salle
var _coeur: Zone
var _mains: Array[Zone] = []
var _main := 0
var _reste := 0                       # coups encore à donner dans la série
var _vise := Vector3.ZERO
var _touche := false
var _derniere := Etat.LIBRE
var _ronds: Array[MeshInstance3D] = []
var _lueur: OmniLight3D
var _mat: ShaderMaterial
var _flash := 0.0
var _conseil := 0.0
var _dit := {}
var _temps := 0.0
var _a0 := 0.0
var _disque_p := Vector3.ZERO
var _bruit: AudioStreamPlayer3D


## Ce que les tirs touchent.
class Zone:
	extends Area3D
	var corps: Gardien
	var genre := ""
	var rayon := 1.0

	func preparer(c: Gardien, g: String, r: float) -> Zone:
		corps = c
		genre = g
		rayon = r
		collision_layer = 4
		collision_mask = 0
		monitoring = false
		var f := CollisionShape3D.new()
		f.shape = SphereShape3D.new()
		f.shape.radius = r
		add_child(f)
		return self

	func toucher(n: float, p: Vector3) -> void:
		corps.touche(self, n, p)

	## Une plaque lancée à pleine vitesse renvoie le tir. Rend la direction où il repart, ou zéro.
	func toucher_tir(tir: String, p: Vector3, _dir: Vector3) -> Vector3:
		if genre != "plaque" or corps._ouvert > 0.45 or not corps.en_combat():
			corps.touche(self, {"charge": 5.0, "percuteur": 3.0, "percuteur_fort": 8.0, "eclats": 0.75, "eclats_forts": 1.1}.get(tir, 1.0), p)
			return Vector3.ZERO
		corps.touche(self, 0.0, p)
		var n := p - corps.centre()
		n.y *= 0.4
		return n.normalized()


const REPOS := {
	"robe": Vector3(0, 0.42, 0), "coeur": Vector3(0, 3.05, 0), "buste": Vector3(0, 4.42, 0), "tete": Vector3(0, 5.66, -0.30), "disque": Vector3(0, 6.75, 0.95),
	"main_g": Vector3(-3.3, 2.7, -1.3), "main_d": Vector3(3.3, 2.7, -1.3),
}
## Éparpillé sur son socle, avant de se réveiller : place et angles.
const RUINE := {
	"robe": [Vector3(0.4, 0.55, 0.3), Vector3(0.35, 0.4, 1.15)], "coeur": [Vector3(-0.3, 0.75, 2.4), Vector3.ZERO], "buste": [Vector3(-2.6, 0.7, 0.8), Vector3(1.2, 0.3, 0.5)],
	"tete": [Vector3(1.9, 0.55, -1.9), Vector3(0.5, 2.6, 1.3)], "disque": [Vector3(3.2, 1.35, 1.7), Vector3(-0.45, -0.7, 0.2)],
	"main_g": [Vector3(-3.4, 0.4, -2.1), Vector3(0.1, 0.8, 0.1)], "main_d": [Vector3(3.9, 0.45, -1.0), Vector3(PI, -0.6, 0.15)],
	"plaque0": [Vector3(-1.4, 0.65, -2.7), Vector3(0, 0.5, 1.45)], "plaque1": [Vector3(-4.0, 0.9, 1.6), Vector3(0.2, 1.8, 1.0)], "plaque2": [Vector3(1.4, 0.6, 3.6), Vector3(0.1, -1.1, 1.5)],
}


func _ready() -> void:
	vie = vie_max
	add_to_group("boss")
	add_to_group("scannables")
	_mat = Temple.matiere(Vector3(0.90, 0.86, 0.76))
	for n in ["robe", "coeur", "buste", "tete", "disque", "main_g", "main_d", "plaque0", "plaque1", "plaque2"]:
		var q := Node3D.new()
		q.name = n
		var m := MeshInstance3D.new()
		m.mesh = Temple.forme("g_" + n.rstrip("0123456789"))
		m.material_override = _mat
		m.scale *= {"tete": 1.45, "disque": 1.2}.get(n, 1.0)
		q.add_child(m)
		add_child(q)
		_pieces[n] = q
		q.position = RUINE[n][0]
		q.rotation = RUINE[n][1]
	_coeur = Zone.new().preparer(self, "coeur", 1.15)
	_pieces.coeur.add_child(_coeur)
	for n in ["main_g", "main_d"]:
		var z: Zone = Zone.new().preparer(self, "main", 0.95)
		_pieces[n].add_child(z)
		_mains.append(z)
	for i in 3:
		var z: Zone = Zone.new().preparer(self, "plaque", 1.05)
		z.position = Vector3(1.75, 0, 0)
		_pieces["plaque%d" % i].add_child(z)
	for i in 2:
		var o := MeshInstance3D.new()
		o.mesh = TorusMesh.new()
		o.mesh.inner_radius = 1.75
		o.mesh.outer_radius = 2.15
		o.mesh.rings = 36
		o.mesh.ring_segments = 4
		o.scale.y = 0.15
		o.material_override = Portail._lueur(Lisere.DANGER)
		o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		o.visible = false
		add_child(o)
		_ronds.append(o)
	_lueur = OmniLight3D.new()
	_lueur.omni_range = 16.0
	_lueur.light_color = Color("66ffe0")
	_lueur.light_energy = 0.0
	_pieces.coeur.add_child(_lueur)
	_bruit = AudioStreamPlayer3D.new()
	_bruit.bus = &"Effets"
	_bruit.stream = Sons.boucle("bourdon")
	_bruit.unit_size = 9.0
	_bruit.volume_db = -60.0
	_pieces.coeur.add_child(_bruit)
	_bruit.play()


# --- ce que voient les autres scripts ------------------------------------------
func en_combat() -> bool:
	return etat not in [Etat.DORT, Etat.EVEIL, Etat.MORT]


func ralentie() -> bool:
	return _lent > 0.0


func centre() -> Vector3:
	return _pieces.coeur.global_position


## Le Frein peut prendre n'importe quel morceau.
func centre_proche(p: Vector3) -> Vector3:
	var mieux := centre()
	for n in _pieces:
		var c: Vector3 = _pieces[n].global_position
		if c.distance_to(p) < mieux.distance_to(p):
			mieux = c
	return mieux


func fiche() -> Array:
	if etat == Etat.MORT:
		return []
	if etat == Etat.DORT:
		return ["gardien_dort", "Statue en morceaux", "Une machine oumée, en panne depuis mille ans. Son cœur est encore tiède."]
	return ["gardien", "Gardien oumé", "La plus grande statue d'un Oumé, par un Oumé. Ses plaques tournent trop vite pour les tirs : ralenties, elles s'ouvrent sur son cœur."]


func _joueur() -> Joueur:
	return get_tree().get_first_node_in_group("joueur")


# --- son histoire ---------------------------------------------------------------
func reveiller() -> void:
	if etat != Etat.DORT:
		return
	_aller(Etat.EVEIL)
	add_to_group("cibles")
	add_to_group("freinable")
	Sons.jouer_ici("grince", centre(), 0.0, 0.5)


## Soren est tombé : le gardien reprend sa pose, toutes ses forces, et attend qu'il revienne.
func souffler() -> void:
	if not en_combat():
		return
	vie = vie_max
	phase = 1
	_lent = 0.0
	_mefie = 0.0
	_p = Vector3.ZERO
	attend = true
	_aller(Etat.LIBRE)


## Soren revient dans la salle.
func reprendre() -> void:
	attend = false
	_t = -0.8
	Sons.jouer_ici("trompe", centre(), -4.0, 0.6)


func freiner(_duree: float) -> void:
	if not en_combat() or ralentie():
		return
	if _mefie > 0.0:
		Sons.jouer_ici("ricoche", centre(), 0.0, 0.6)
		Etincelles.creer(get_parent(), centre(), Color("ffcf5a"), 24, 10.0, 0.12)
		if _conseil <= 0.0:
			_conseil = 6.0
			_joueur().message.emit("Il se méfie du Frein. Attends que ses plaques redeviennent claires.", 3.0)
		return
	_lent = duree_frein * (1.25 if etat == Etat.TOUPIE else 1.0)
	Sons.jouer_ici("fige", centre(), -2.0, 0.7)
	_une_fois("ralenti", "Ses plaques s'écartent. Tire dans le cœur !", 3.0)


func _une_fois(cle: String, texte: String, d := 3.0) -> void:
	if not _dit.has(cle):
		_dit[cle] = true
		_joueur().message.emit(texte, d)


func touche(z: Zone, n: float, p: Vector3) -> void:
	if not en_combat():
		return
	if z.genre != "coeur" or _ouvert < 0.45:
		Etincelles.creer(get_parent(), p, Color("fff3d2"), 6, 9.0, 0.06)
		Sons.jouer("ricoche", -10.0)
		if _conseil <= 0.0 and z.genre != "main":
			_conseil = 9.0
			_joueur().message.emit("Ses plaques arrêtent les tirs. Ralentis-le avec le Frein.", 3.0)
		return
	vie -= n
	_flash = 0.10
	Sons.jouer("impact", -6.0, 0.8)
	Etincelles.creer(get_parent(), p, Color("7ff5dc"), 12, 8.0, 0.1)
	var seuil := vie_max * (3 - phase) / 3.0
	if vie <= 0.0:
		_mourir()
	elif vie <= seuil:
		vie = seuil
		_changer_phase()


## À chaque tiers de vie, il se referme d'un coup et souffle Soren au loin.
func _changer_phase() -> void:
	phase += 1
	_lent = 0.0
	_mefie = mefiance[phase - 1]
	_aller(Etat.SONNE)
	Sons.jouer_ici("decharge", centre(), 2.0, 0.6)
	Sons.jouer_ici("trompe", centre(), -4.0, 0.7)
	var j := _joueur()
	j.secouer(0.6)
	var d := j.global_position - global_position - _p
	d.y = 0.0
	if d.length() < 11.0:
		j.pousser(d.normalized() * 11.0 + Vector3(0, 6.0, 0))
	Etincelles.creer(get_parent(), centre(), Color("7ff5dc"), 50, 14.0, 0.16)
	j.message.emit("Il se vexe. Son disque se décroche : baisse-toi." if phase == 2 else "Il tourne sur lui-même. Seul le Frein peut l'arrêter.", 3.5)


func _aller(e: Etat) -> void:
	etat = e
	_t = 0.0
	_touche = false
	for r in _ronds:
		r.visible = false


func _physics_process(dt_reel: float) -> void:
	if etat == Etat.MORT:
		return
	_temps += dt_reel
	_conseil -= dt_reel
	if _lent > 0.0 and _lent - dt_reel <= 0.0:
		_mefie = mefiance[phase - 1]
	_lent -= dt_reel
	_mefie -= dt_reel
	_flash -= dt_reel
	var dt := dt_reel * (allure_ralentie if ralentie() else 1.0)
	_t += dt
	var j := _joueur()
	if j == null:
		return
	var lum := Vector3(0.90, 0.86, 0.76)
	if _flash > 0.0:
		lum = Vector3(2.4, 2.6, 2.4)
	elif ralentie():
		lum = Vector3(0.62, 0.94, 1.05)
	elif _mefie > 0.0:
		lum = Vector3(1.25, 0.72, 0.42)
	_mat.set_shader_parameter("lumiere", lum)
	if etat == Etat.DORT:
		_lueur.light_energy = 0.5 + 0.3 * sin(_temps * 1.3)
		return
	var ici := j.global_position - global_position       # Soren, dans le repère de la salle
	_ouvert = move_toward(_ouvert, 1.0 if ralentie() else 0.0, dt_reel * (3.2 if ralentie() else 5.0))
	_spin = lerpf(_spin, 0.35 if ralentie() else (6.5 + 1.3 * phase) * (2.0 if etat == Etat.TOUPIE else 1.0), 1.0 - exp(-7.0 * dt_reel))
	_tour = fposmod(_tour + _spin * dt_reel, TAU)
	_lueur.light_energy = 1.2 + 2.4 * _ouvert
	_bruit.volume_db = lerpf(-22.0, -8.0, clampf(_spin / 14.0, 0.0, 1.0))
	_bruit.pitch_scale = 0.35 + _spin * 0.07
	var vers := ici - _p
	vers.y = 0.0
	if etat not in [Etat.EVEIL, Etat.TOUPIE]:
		_lacet = lerp_angle(_lacet, atan2(-vers.x, -vers.z), 1.0 - exp(-3.0 * dt))
	_poses(ici)
	match etat:
		Etat.EVEIL:
			_eveil(j)
		Etat.LIBRE:
			_libre(dt, ici, vers)
		Etat.POING:
			_poing(j, ici)
		Etat.BALAI:
			_balai(j, ici)
		Etat.DISQUE:
			_disque(j, ici, dt)
		Etat.TOUPIE:
			_toupie(j, ici, dt)
		Etat.SONNE:
			if _t > 1.2:
				_aller(Etat.LIBRE)
	_placer(dt_reel, dt)
	# il ne se laisse pas traverser
	if vers.length() < 2.3 and etat != Etat.EVEIL and ici.y < 4.0:
		var s := vers.normalized() if vers.length() > 0.05 else Vector3(0, 0, 1)
		j.global_position += s * (2.3 - vers.length()) * 0.5


## Les places de repos, qui flottent un peu.
func _poses(_ici: Vector3) -> void:
	var b := Basis(Vector3.UP, _lacet)
	for n in REPOS:
		var h := sin(_temps * 1.7 + n.length() * 1.3) * 0.10
		_pose[n] = [_p + b * REPOS[n] + Vector3(0, h, 0), Vector3(0, _lacet, 0)]
	for i in 3:
		var a := _tour + TAU * i / 3.0
		_pose["plaque%d" % i] = [_pose.coeur[0] + Vector3(cos(a), 0, -sin(a)) * _ouvert * 1.5, Vector3(0, a, -0.45 * _ouvert)]
	if _ouvert > 0.0:
		# ralenti, il ouvre les bras malgré lui
		for s in [["main_g", -1.0], ["main_d", 1.0]]:
			_pose[s[0]][0] += b * Vector3(s[1] * 0.9, -0.5, 0.6) * _ouvert


func _placer(dt_reel: float, dt: float) -> void:
	var doux := 1.0 - exp(-9.0 * dt)
	for n in _pieces:
		var q: Node3D = _pieces[n]
		var k := doux
		if n.begins_with("plaque"):
			k = 1.0 - exp(-24.0 * dt_reel) if etat != Etat.EVEIL else k
		if etat == Etat.EVEIL:
			var i := ["coeur", "robe", "plaque0", "plaque1", "plaque2", "buste", "main_g", "main_d", "tete", "disque"].find(n)
			k = 1.0 - exp(-5.0 * dt) if _t > 0.5 + i * 0.28 else 0.0
			if k == 0.0:
				q.position.y += sin(_temps * 40.0 + i) * 0.004
				continue
		q.position = q.position.lerp(_pose[n][0], k)
		q.quaternion = q.quaternion.normalized().slerp(Quaternion.from_euler(_pose[n][1]), k)


func _eveil(j: Joueur) -> void:
	for i in 10:
		var a := 0.5 + i * 0.28
		if _t >= a and _t - get_physics_process_delta_time() < a:
			Sons.jouer_ici("presse", centre(), -8.0, 1.1 + i * 0.05)
			j.secouer(0.12)
	if _t > 3.9:
		_une_fois("debout", "Il ajuste son disque. Puis il te regarde. De haut.", 3.5)
	if _t > 5.2:
		Sons.jouer_ici("trompe", centre(), 0.0, 0.6)
		_aller(Etat.LIBRE)


func _libre(dt: float, ici: Vector3, vers: Vector3) -> void:
	# il garde ses distances, sans quitter le milieu de la salle
	if attend:
		_t = 0.0
		_p = _p.move_toward(Vector3.ZERO, 2.0 * dt)
		return
	var l := vers.length()
	var but := _p + vers.normalized() * clampf(l - 7.0, -1.0, 1.0) * 3.0
	but.y = 0.0
	_p = _p.move_toward(but.limit_length(5.5), 2.6 * dt)
	if _t < [1.5, 1.15, 0.85][phase - 1]:
		return
	var choix := [Etat.POING, Etat.BALAI]
	if phase >= 2:
		choix.append(Etat.DISQUE)
	if phase >= 3:
		choix.append(Etat.TOUPIE)
	choix.erase(_derniere)
	var e: Etat = choix[randi() % choix.size()]
	_derniere = e
	_aller(e)
	_reste = phase if e == Etat.POING else (3 if e == Etat.TOUPIE else 1)
	_main = 0 if (Basis(Vector3.UP, _lacet).inverse() * vers).x < 0.0 else 1
	_vise = ici
	_a0 = atan2(vers.z, vers.x)
	if e == Etat.DISQUE:
		_disque_p = _pose.disque[0]
		Sons.jouer_ici("servo", centre(), 0.0, 0.7)
	elif e == Etat.BALAI:
		Sons.jouer_ici("servo", centre(), -2.0, 0.9)
	elif e == Etat.TOUPIE:
		Sons.jouer_ici("alerte", centre(), -4.0, 0.6)


func _nom_main(i: int) -> String:
	return "main_g" if i == 0 else "main_d"


func _rond(i: int, p: Vector3, c: Color, e := 1.0) -> void:
	_ronds[i].visible = true
	_ronds[i].position = Vector3(p.x, 0.10, p.z)
	_ronds[i].scale = Vector3(e, 0.15, e)
	(_ronds[i].material_override as StandardMaterial3D).albedo_color = c


## Une main se place au-dessus de Soren, puis s'abat.
func _poing(j: Joueur, ici: Vector3) -> void:
	var n := _nom_main(_main)
	var vise := 0.80 - 0.08 * phase
	if _t < vise:
		if _t < vise - 0.28:
			_vise = _borne(ici + j.velocity * 0.10)
		_pose[n] = [_vise + Vector3(0, 6.4, 0), Vector3(0.15, _lacet, 0)]
		_rond(0, _vise, Color("ffb22e").lerp(Lisere.DANGER, _t / vise), lerpf(1.5, 1.0, _t / vise))
	elif _t < vise + 0.13:
		_pose[n] = [_vise + Vector3(0, 0.45, 0), Vector3(0, _lacet, 0)]
		_pieces[n].position = _pieces[n].position.lerp(_pose[n][0], 0.35 if not ralentie() else 0.06)
	else:
		_pose[n] = [_vise + Vector3(0, 0.45, 0), Vector3(0, _lacet, 0)]
		if not _touche:
			_touche = true
			_ronds[0].visible = false
			_pieces[n].position = _pose[n][0]
			_coup(j, _vise, 2.1, 1.7, 16.0)
			Sons.jouer_ici("presse", _pieces[n].global_position, 2.0, 0.6)
			j.secouer(0.30)
			Effets.ici(self).debris(global_position + _vise + Vector3(0, 0.2, 0), Vector3.UP, Color("a08a63"), 14, 6.0, 0.12)
			Effets.ici(self).fumee(global_position + _vise, Vector3.UP, 8, 0.7, 3.0, 0.9)
		if _t > vise + 0.60:
			_reste -= 1
			_main = 1 - _main
			_t = 0.0
			_touche = false
			if _reste <= 0:
				_aller(Etat.LIBRE)


## Une main rase le sol, d'un bord à l'autre : il faut sauter.
func _balai(j: Joueur, ici: Vector3) -> void:
	var n := _nom_main(_main)
	var s := 1.0 if _main == 0 else -1.0
	var arme := 0.95 - 0.10 * phase
	var dure := 1.20 - 0.10 * phase
	var r := clampf(Vector2(ici.x - _p.x, ici.z - _p.z).length(), 3.4, 12.5)
	if _t < arme:
		_vise = Vector3(r, 0, 0)
	var k := clampf((_t - arme) / dure, 0.0, 1.0)
	var a := _a0 + s * lerpf(-1.7, 1.7, k)
	var p := _p + Vector3(cos(a), 0, sin(a)) * _vise.x
	p = Vector3(p.x, 0.62, p.z)
	_pose[n] = [p, Vector3(0, atan2(-(p.x - _p.x), -(p.z - _p.z)), s * 1.35)]
	if _t < arme:
		_pose[n][0].y = 1.6
		_une_fois("balai", "Sa main va raser le sol. Saute par-dessus.", 2.5)
		return
	_pieces[n].position = _pieces[n].position.lerp(_pose[n][0], 0.5)
	if k < 1.0 and Engine.get_physics_frames() % 6 == 0:
		Effets.ici(self).fumee(global_position + p - Vector3(0, 0.5, 0), Vector3.UP, 1, 0.5, 1.4, 0.6)
	var d: Vector3 = ici - _pieces[n].position
	if not _touche and k < 1.0 and Vector2(d.x, d.z).length() < 1.45 and ici.y < 0.72:
		_touche = true
		_frapper(j, 12.0, Vector3(-sin(a) * s, 0, cos(a) * s) * 9.0)
	if k >= 1.0:
		_aller(Etat.LIBRE)


## Son disque part à hauteur de tête et revient : il faut se baisser.
func _disque(j: Joueur, ici: Vector3, dt: float) -> void:
	var arme := 0.85
	var tete: Vector3 = _pose.disque[0]
	if _t < arme:
		var k := smoothstep(0.0, arme, _t)
		_disque_p = tete.lerp(_p + Basis(Vector3.UP, _lacet) * Vector3(0, 1.55, -3.2), k)
		_vise = _borne(ici + (ici - _p).normalized() * 5.0)
		_vise.y = 1.55
		_une_fois("disque", "Le disque ! Baisse-toi, ou glisse dessous.", 2.5)
	else:
		var retour := _t > arme + 0.95
		_disque_p = _disque_p.move_toward(tete if _t > arme + 1.9 else (_p + Vector3(0, 1.55, 0) if retour else _vise), (19.0 + 3.0 * phase) * dt)
		var d := ici - _disque_p
		var h := 0.95 if j.bas else 1.75
		if not _touche and Vector2(d.x, d.z).length() < 2.1 and ici.y < 1.75 and ici.y + h > 1.25:
			_touche = true
			_frapper(j, 12.0, Vector3(d.x, 0, d.z).normalized() * 8.0)
	var pivot := Vector3(PI / 2.0, _temps * (4.0 if ralentie() else 22.0), 0)
	_pose.disque = [_disque_p, pivot]
	_pieces.disque.position = _disque_p
	_pieces.disque.basis = Basis(Vector3.UP, pivot.y) * Basis(Vector3.RIGHT, PI / 2.0)
	if _t > arme + 2.5:
		_aller(Etat.LIBRE)


## Il devient toupie et fonce, trois fois.
func _toupie(j: Joueur, ici: Vector3, dt: float) -> void:
	var arme := 0.75
	_lacet += _spin * dt * 0.8
	for s in [["main_g", 0.0], ["main_d", PI]]:
		var a: float = _lacet * 1.0 + s[1]
		_pose[s[0]] = [_p + Vector3(cos(a) * 2.9, 1.3, sin(a) * 2.9), Vector3(0, -a, 0)]
		_pieces[s[0]].position = _pose[s[0]][0]
	if _t < arme:
		_vise = _borne(ici + (ici - _p).normalized() * 3.0, 9.6)
		_rond(0, _vise, Lisere.DANGER, 1.4)
		return
	_ronds[0].visible = false
	_p = _p.move_toward(Vector3(_vise.x, 0, _vise.z), 13.5 * dt)
	var d := ici - _p
	if not _touche and Vector2(d.x, d.z).length() < 3.1 and ici.y < 3.4 and not ralentie():
		_touche = true
		_frapper(j, 16.0, Vector3(d.x, 0, d.z).normalized() * 12.0)
	if Vector2(_p.x - _vise.x, _p.z - _vise.z).length() < 0.1 or _t > arme + 1.6:
		_reste -= 1
		_t = 0.15
		_touche = false
		if _reste <= 0:
			_aller(Etat.LIBRE)


func _borne(p: Vector3, r := 0.0) -> Vector3:
	return Vector3(p.x, 0, p.z).limit_length(r if r > 0.0 else rayon_salle + 0.6)


func _coup(j: Joueur, p: Vector3, r: float, h: float, n: float) -> void:
	var d := j.global_position - global_position - p
	if Vector2(d.x, d.z).length() < r and d.y < h:
		_frapper(j, n, (Vector3(d.x, 0, d.z).normalized() if Vector2(d.x, d.z).length() > 0.1 else Vector3(1, 0, 0)) * 8.0)


func _frapper(j: Joueur, n: float, v: Vector3) -> void:
	if j.invulnerable > 0.0:
		return
	j.blesser(n, global_position + _p)
	j.velocity = v + Vector3(0, 4.0, 0)


func _mourir() -> void:
	etat = Etat.MORT
	vie = 0.0
	remove_from_group("cibles")
	remove_from_group("freinable")
	for r in _ronds:
		r.visible = false
	for z in find_children("*", "Area3D", true, false):
		z.collision_layer = 0
	_mat.set_shader_parameter("lumiere", Vector3(1.8, 2.0, 1.9))
	Engine.time_scale = 0.3
	Sons.jouer_ici("trompe", centre(), 2.0, 0.45)
	var j := _joueur()
	j.secouer(0.7)
	j.invulnerable = 5.0
	create_tween().tween_property(_bruit, "volume_db", -60.0, 1.0)
	await get_tree().create_timer(0.9, true, false, true).timeout
	Engine.time_scale = 1.0
	if not is_inside_tree():
		return
	_mat.set_shader_parameter("lumiere", Vector3(0.90, 0.86, 0.76))
	# il redevient ce qu'il était : une statue en morceaux. Le cœur roule vers le milieu
	var i := 0
	for n in ["disque", "tete", "main_g", "main_d", "buste", "plaque0", "plaque1", "plaque2", "robe", "coeur"]:
		_tomber(n, i * 0.13)
		i += 1
	await get_tree().create_timer(2.6).timeout
	if is_inside_tree():
		vaincu.emit(global_position + Vector3(_pieces.coeur.position.x, 0, _pieces.coeur.position.z))
		_pieces.coeur.visible = false


func _tomber(n: String, attente: float) -> void:
	var q: Node3D = _pieces[n]
	var bas: Vector3 = RUINE[n][0] + Vector3(_p.x, 0, _p.z) * 0.6
	var t := create_tween()
	t.tween_interval(attente)
	t.tween_property(q, "position", bas, 0.55).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	t.parallel().tween_property(q, "quaternion", Quaternion.from_euler(RUINE[n][1]), 0.55)
	t.tween_callback(func():
		Sons.jouer_ici("presse", q.global_position, -4.0, randf_range(0.8, 1.2))
		Effets.ici(self).fumee(q.global_position, Vector3.UP, 5, 0.6, 2.0, 0.9))


## Partie où il est déjà tombé.
func deja_vaincu() -> void:
	etat = Etat.MORT
	_pieces.coeur.visible = false
	remove_from_group("scannables")
	for z in find_children("*", "Area3D", true, false):
		z.collision_layer = 0
	remove_from_group("boss")


func _exit_tree() -> void:
	Engine.time_scale = 1.0
