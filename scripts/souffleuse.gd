class_name Souffleuse
extends Node3D
## La Souffleuse : la bête des Profondeurs. Elle mange du sable, elle le fait fondre dans la poche de sa gorge, elle souffle du verre.
## Son dos en est couvert : les tirs y ricochent. Sa gorge, gonflée, prend tout. Ses bulles sont dangereuses pour elle aussi :
## une bulle qui éclate contre elle la met à terre. L'Ancre les arrête où l'on veut. Le nœud se place au centre du four, au sol.

signal vaincue
signal phase_change(n: int)

enum Etat { DORT, EVEIL, MARCHE, BULLES, INSPIRE, FEU, VISE, CHARGE, PILON, CHAPELET, CENTRE, GRANDE, SONNE, TOMBE, FIN }

@export_group("Résistance")
@export var vie_max := 205.0
## Ce qu'une bulle lui enlève en éclatant contre elle, et combien de temps elle reste à terre, par phase.
@export var degats_bulle := 9.0
@export var duree_sonne := [3.8, 3.4, 3.0]
@export_group("Attaque")
@export var degats_feu := 10.0
@export var degats_charge := 20.0
@export var degats_onde := 12.0
@export var degats_grande := 36.0
@export var repos := [1.6, 1.15, 0.85]
@export var pas := [3.4, 4.0, 4.6]          # sa marche, en m/s
@export_group("Corps")
@export var echelle := 2.7
@export var rayon_salle := 16.6             # jusqu'où va son centre

const MODELE := preload("res://modeles/souffleuse.glb")
var ORBE: PackedScene = load("res://scenes/orbe.tscn")
const BRAISE := Color(1.0, 0.52, 0.16)
const MENTHE := Color(0.66, 0.95, 0.82)
const SUITES := [["bulles", "feu", "charge", "bulles", "pilon"], ["chapelet", "charge", "bulles", "pilon", "feu", "charge"], ["grande", "charge", "bulles", "feu", "chapelet", "pilon", "charge"]]

var etat := Etat.DORT
var vie := 205.0
var phase := 1
var rayon_cible := 2.4
var sortie := Vector3(14.5, 0, -4.0)        # où elle se couche, une fois battue
var _t := 0.0
var _temps := 0.0
var _flash := 0.0
var _conseil := 0.0
var _dit := {}
var _tour := 0
var _fait := 0                              # combien de gestes dans l'attaque en cours
var _cap := 0.0                             # où elle regarde
var _foulee := 0.0
var _allure := 0.0
var _gonfle := 0.0
var _veut_gonfle := 0.12
var _garde := 0.0                           # après un choc, elle se protège un moment
var _axe := Vector3.FORWARD
var _touche := false
var _encore := 0                            # charges à enchaîner
var _brule := 0.0
var _ondes: Array = []                      # [anneau, rayon, touché]
var _geante: BulleVerre
var _geante_pv := 0.0
var _corps: Node3D
var _anime: AnimeOs
var _dessins: Array
var _zones: Array[Zone] = []
var _bout: BoneAttachment3D
var _lum: OmniLight3D
var _dos: OmniLight3D
var _bande: MeshInstance3D
var _voile_mal := AnimeOs.voile(Color(1.0, 0.36, 0.16, 0.30))
var _tete := Vector2.ZERO                   # lacet et tangage de la tête


## Ce que les tirs touchent.
class Zone:
	extends Area3D
	var bete: Souffleuse
	var genre := ""

	func toucher_tir(tir: String, p: Vector3, dir: Vector3) -> Vector3:
		return bete.recevoir(genre, tir, p, dir)

	func toucher(n: float, p: Vector3) -> void:
		bete.recevoir(genre, "charge" if n >= 4.0 else "tir", p, Vector3.DOWN)


func _ready() -> void:
	vie = vie_max
	add_to_group("boss")
	add_to_group("scannables")
	add_to_group("souffles")
	_corps = Node3D.new()
	_corps.name = "Corps"
	add_child(_corps)
	var m: Node3D = MODELE.instantiate()
	m.scale = Vector3.ONE * echelle
	_corps.add_child(m)
	_anime = AnimeOs.new(m)
	_dessins = _anime.dessins()
	_anime.teinter("souffleuse", Color(1.30, 1.25, 1.22), 0.9, Color(1.0, 0.62, 0.36), 0.42)
	_zone("gorge", "gorge", Vector3(0, -0.06, 0.18), Vector3(0.62, 0.56, 0.62))
	_zone("tete", "tete", Vector3(0, 0.02, 0.22), Vector3(0.46, 0.42, 0.62))
	_zone("tete", "trompe", Vector3(0, -0.10, 0.26), Vector3(0.28, 0.32, 0.56))
	_zone("dos", "corps", Vector3(0, 0.34, 0.10), Vector3(0.86, 0.62, 1.30))
	_zone("flanc", "corps", Vector3(0, -0.12, 0.05), Vector3(0.98, 0.52, 1.20))
	for c in ["G", "D"]:
		_zone("patte", "avant" + c, Vector3(0, -0.12, 0.05), Vector3(0.40, 0.72, 0.44))
	_bout = BoneAttachment3D.new()
	_anime.sq.add_child(_bout)
	_bout.bone_name = "trompe"
	_lum = OmniLight3D.new()
	_lum.light_color = BRAISE
	_lum.omni_range = 9.0
	_lum.position = Vector3(0, 1.4, 3.6)
	_corps.add_child(_lum)
	_dos = OmniLight3D.new()
	_dos.light_color = Color(0.72, 0.95, 0.86)
	_dos.omni_range = 9.0
	_dos.light_energy = 0.9
	_dos.position = Vector3(0, 6.4, -1.0)
	_corps.add_child(_dos)
	_bande = MeshInstance3D.new()
	_bande.mesh = BoxMesh.new()
	_bande.mesh.size = Vector3(3.4, 0.04, 1.0)
	_bande.material_override = AnimeOs.voile(Color(1.0, 0.25, 0.12, 0.42))
	_bande.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_bande.visible = false
	add_child(_bande)
	_corps.position = Vector3(0, 0, -7.0)
	_cap = 0.0
	_corps.rotation.y = _cap
	_anime.poser(_couchee(), 1.0)
	_gonfler(1.0)


func _zone(genre: String, os: String, d: Vector3, t: Vector3) -> void:
	var a := BoneAttachment3D.new()
	_anime.sq.add_child(a)
	a.bone_name = os
	var z := Zone.new()
	z.bete = self
	z.genre = genre
	z.collision_layer = 4
	z.collision_mask = 0
	z.monitoring = false
	a.add_child(z)
	var r := _anime.sq.get_bone_global_rest(_anime.os[os])
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = t
	f.transform = r.affine_inverse() * Transform3D(Basis.IDENTITY, r.origin + d)
	z.add_child(f)
	_zones.append(z)


# --- ce que voient les autres scripts ------------------------------------------
func en_combat() -> bool:
	return etat > Etat.EVEIL and etat < Etat.TOMBE


func ralentie() -> bool:
	return false


func centre() -> Vector3:
	return _corps.global_position + _corps.global_basis.z * 2.2 + Vector3(0, 1.9, 0)


func centre_proche(p: Vector3) -> Vector3:
	return centre() + (p - centre()).limit_length(1.4)


## Le bout de la trompe, d'où tout sort.
func bouche() -> Vector3:
	var r := _anime.sq.get_bone_global_rest(_anime.os["trompe"])
	return _bout.global_transform * (r.affine_inverse() * Vector3(0, 0.72, 1.95))


func fiche() -> Array:
	if etat == Etat.DORT:
		return ["souffleuse_dort", "Quelque chose qui respire", "La forêt entière bouge avec lui. Chaque arbre est un souffle, et il y en a des centaines."]
	if etat == Etat.FIN:
		return ["souffleuse_fin", "La Souffleuse, à bout de souffle", "Sa poche est vide. Elle regarde la vitre, derrière elle. Ce n'est pas la forêt qu'elle gardait."]
	return ["souffleuse", "La Souffleuse", "Elle avale le sable de la cascade, le fait fondre dans sa gorge, et souffle du verre. Son dos ne craint rien. Sa gorge gonflée, si. Et une bulle qui éclate contre elle lui coupe le souffle."]


func _joueur() -> Joueur:
	return get_tree().get_first_node_in_group("joueur")


func _dire(cle: String, texte: String, duree := 3.2) -> void:
	if _dit.has(cle):
		return
	_dit[cle] = true
	_joueur().message.emit(texte, duree)


# --- son histoire ---------------------------------------------------------------
func reveiller() -> void:
	if etat != Etat.DORT:
		return
	_aller(Etat.EVEIL)
	add_to_group("cibles")
	Sons.jouer_ici("grogne2", _corps.global_position, 4.0, 0.42)


func _aller(e: Etat) -> void:
	etat = e
	_t = 0.0
	_fait = 0
	_touche = false
	_bande.visible = false
	_veut_gonfle = 0.12


## Soren est tombé au combat : elle reprend les forces de sa phase, et retourne au fond de la salle.
func souffler() -> void:
	if not en_combat():
		return
	vie = vie_max * (4 - phase) / 3.0
	_ranger()
	_corps.position = Vector3(0, 0, -10.0)
	_cap = 0.0
	_aller(Etat.MARCHE)
	_t = -3.0


func _ranger() -> void:
	for b in get_tree().get_nodes_in_group("bulles"):
		if b.get_parent() == get_parent() and not b.fixe:
			b.queue_free()
	for o in _ondes:
		o[0].queue_free()
	_ondes.clear()
	_geante = null
	for c: ColonneVerre in get_tree().get_nodes_in_group("colonnes"):
		if not c.debout:
			c.relever()


## Un tir l'atteint. Rend la direction où il repart, ou zéro.
func recevoir(genre: String, tir: String, p: Vector3, dir: Vector3) -> Vector3:
	if not en_combat():
		return Vector3.ZERO
	if genre == "geante":
		recevoir_geante({"charge": 5.0, "percuteur": 3.0, "percuteur_fort": 8.0, "eclats": 0.6, "eclats_forts": 0.9}.get(tir, 1.0))
		Etincelles.creer(get_parent(), p, MENTHE, 8, 7.0, 0.1)
		Sons.jouer("tesson1", -4.0, 0.8)
		return Vector3.ZERO
	var k: float = {"gorge": 0.36 + 0.74 * _gonfle, "tete": 0.40, "flanc": 0.28, "patte": 0.20}.get(genre, 0.0)
	if etat == Etat.SONNE and genre != "dos":
		k = 1.25 if genre == "gorge" else 0.7
	if genre == "dos" and tir.begins_with("percuteur"):
		k = 0.8
	if k == 0.0:
		Etincelles.creer(get_parent(), p, MENTHE, 7, 8.0, 0.08)
		Sons.jouer("ricoche", -10.0, randf_range(1.1, 1.3))
		if _conseil <= 0.0:
			_conseil = 12.0
			_joueur().message.emit("Le verre de son dos renvoie tout. Vise la gorge, quand elle gonfle.", 3.0)
		return (Vector3.UP * 0.6 - dir).normalized()
	_perdre({"charge": 5.0, "percuteur": 3.0, "percuteur_fort": 8.0, "eclats": 0.6, "eclats_forts": 0.9}.get(tir, 1.0) * k)
	Etincelles.creer(get_parent(), p, BRAISE if genre == "gorge" else Color("ff9a5a"), 14 if tir == "charge" else 7, 7.0, 0.11)
	Sons.jouer("impact", -7.0, 0.65)
	return Vector3.ZERO


func _perdre(n: float) -> void:
	vie -= n
	_flash = 0.08
	var seuil := vie_max * (3 - phase) / 3.0
	if vie <= 0.0:
		_finir()
	elif vie <= seuil:
		vie = seuil
		phase += 1
		_changer_phase()


## Une bulle éclate près d'elle.
func recevoir_souffle(p: Vector3, _f: float, b: Node) -> void:
	if not en_combat():
		return
	if b == _geante:
		return
	var d := p - (_corps.global_position + Vector3(0, 1.8, 0) + _corps.global_basis.z * 0.8)
	if d.length() > 4.7:
		return
	if etat == Etat.SONNE or _garde > 0.0:
		_perdre(degats_bulle * 0.35)
		return
	_perdre(degats_bulle)
	if etat < Etat.TOMBE and etat > Etat.EVEIL:
		_assommer()
		_dire("choc", "Son propre verre ! Elle a le souffle coupé : tire dans la gorge.", 3.4)


func _assommer() -> void:
	if etat in [Etat.SONNE, Etat.TOMBE, Etat.FIN]:
		return
	_aller(Etat.SONNE)
	Sons.jouer_ici("colosse_mal", _corps.global_position, 4.0, 0.85)
	_joueur().secouer(0.4)
	# le souffle coupé, elle lâche un peu de ce qu'elle gardait
	var o: Node3D = ORBE.instantiate()
	o.position = get_parent().to_local(_corps.global_position + _corps.global_basis.z * 5.4 + Vector3(0, 0.9, 0))
	get_parent().add_child(o)


func _changer_phase() -> void:
	_tour = 0
	_ranger_geante()
	_aller(Etat.MARCHE)
	_t = -1.6
	_garde = 2.0
	Sons.jouer_ici("rugit", _corps.global_position, 6.0, 0.55)
	var j := _joueur()
	j.secouer(0.7)
	var d := j.global_position - _corps.global_position
	d.y = 0.0
	if d.length() < 9.0:
		j.pousser((d.normalized() if d.length() > 0.2 else Vector3.RIGHT) * 9.0 + Vector3(0, 4.0, 0))
	for c: ColonneVerre in get_tree().get_nodes_in_group("colonnes"):
		if not c.debout:
			c.relever()
	j.message.emit("Elle souffle des chapelets, maintenant. Une bulle en emporte une autre." if phase == 2 else "Elle prend tout l'air de la salle. Garde une colonne entre elle et toi.", 4.0)
	phase_change.emit(phase)


# --- chaque image ---------------------------------------------------------------
func _physics_process(dt: float) -> void:
	_temps += dt
	_t += dt
	_flash -= dt
	_conseil -= dt
	_garde -= dt
	var j := _joueur()
	if j == null:
		return
	var ici := j.global_position - global_position
	var d := ici - _corps.position
	d.y = 0.0
	var l := d.length()
	var vers := d / l if l > 0.1 else _corps.basis.z
	_allure = move_toward(_allure, 0.0, dt * 6.0)
	match etat:
		Etat.DORT, Etat.TOMBE, Etat.FIN:
			_dormir(dt)
		Etat.EVEIL:
			_eveil(dt, j)
		Etat.MARCHE:
			_marcher(dt, vers, l)
		Etat.BULLES:
			_souffler_bulles(dt, vers)
		Etat.INSPIRE:
			_inspirer(dt, j, vers, l)
		Etat.FEU:
			_cracher(dt, j, ici, vers)
		Etat.VISE:
			_viser(dt, vers)
		Etat.CHARGE:
			_charger(dt, j, ici)
		Etat.PILON:
			_pilonner(dt, vers)
		Etat.CHAPELET:
			_enfiler(dt, ici, vers)
		Etat.CENTRE:
			_au_centre(dt)
		Etat.GRANDE:
			_grande(dt, j, vers)
		Etat.SONNE:
			_sonner(dt)
	_suivre_ondes(dt, j, ici)
	_gonfle = lerpf(_gonfle, _veut_gonfle, 1.0 - exp(-3.6 * dt))
	_gonfler(1.0 + 0.62 * _gonfle + 0.03 * sin(_temps * (2.0 + 9.0 * _gonfle)))
	if etat < Etat.TOMBE and etat != Etat.DORT:
		_lum.light_energy = lerpf(_lum.light_energy, 0.7 + 4.0 * _gonfle, 1.0 - exp(-6.0 * dt))
	for q in _dessins:
		q.material_overlay = _voile_mal if _flash > 0.0 else null
	# elle ne se laisse pas traverser
	if etat != Etat.DORT and l < 2.5 and ici.y < 2.6 and etat != Etat.CHARGE:
		j.global_position += vers * (2.5 - l) * 0.4


func _gonfler(k: float) -> void:
	_anime.sq.set_bone_pose_scale(_anime.os["gorge"], Vector3.ONE * k)


func _tourner(dt: float, vers: Vector3, vite: float) -> float:
	var but := atan2(vers.x, vers.z)
	var e := wrapf(but - _cap, -PI, PI)
	_cap = wrapf(_cap + clampf(e, -vite * dt, vite * dt), -PI, PI)
	_corps.rotation.y = _cap
	return absf(e)


func _avancer(dt: float, v: float) -> void:
	_allure = clampf(absf(v) / 6.0, 0.35, 1.3)
	var p := _corps.position + _corps.basis.z * v * dt
	p.y = 0.0
	# les colonnes l'arrêtent, sauf quand elle charge
	for c: ColonneVerre in get_tree().get_nodes_in_group("colonnes"):
		var q := p - (c.global_position - global_position)
		q.y = 0.0
		if c.debout and q.length() < 3.1:
			p += q.normalized() * (3.1 - q.length())
	_corps.position = p.limit_length(rayon_salle)
	var avant := _foulee
	_foulee += v * dt * 0.62
	if int(_foulee / PI) != int(avant / PI):
		Sons.jouer_ici("pas_lourd", _corps.global_position, -1.0, 0.7)
		_joueur().secouer(0.08)


# --- ses poses ------------------------------------------------------------------
## La marche : les pattes en diagonale. a : ampleur.
func _pose(a: float, tangage := 0.0, plus := {}) -> Dictionary:
	var s := sin(_foulee * 2.0)
	var c := cos(_foulee * 2.0)
	var r := sin(_temps * 1.6) * 0.02
	var p := {
		"corps": Vector3(tangage + 0.03 * c * a, 0.05 * s * a, 0.04 * s * a),
		"buste": Vector3(r, 0.05 * s * a, 0),
		"brasG": Vector3(-0.42 * s * a, 0, 0), "avantG": Vector3(-0.55 * maxf(0.0, c) * a, 0, 0), "mainG": Vector3(0.30 * maxf(0.0, c) * a + 0.3 * s * a, 0, 0),
		"brasD": Vector3(0.42 * s * a, 0, 0), "avantD": Vector3(-0.55 * maxf(0.0, -c) * a, 0, 0), "mainD": Vector3(0.30 * maxf(0.0, -c) * a - 0.3 * s * a, 0, 0),
		"cuisseG": Vector3(0.38 * s * a, 0, 0), "tibiaG": Vector3(0.45 * maxf(0.0, -c) * a, 0, 0), "piedG": Vector3(-0.4 * s * a, 0, 0),
		"cuisseD": Vector3(-0.38 * s * a, 0, 0), "tibiaD": Vector3(0.45 * maxf(0.0, c) * a, 0, 0), "piedD": Vector3(0.4 * s * a, 0, 0),
		"cou": Vector3(_tete.y * 0.5, _tete.x * 0.5, 0), "tete": Vector3(_tete.y * 0.4, _tete.x * 0.4, 0), "trompe": Vector3(_tete.y * 0.3 + 0.05 * sin(_temps * 2.3), _tete.x * 0.3 + 0.08 * sin(_temps * 1.7), 0),
		"queue1": Vector3(0.04 * sin(_temps * 1.1), 0.22 * sin(_temps * 0.9) - 0.1 * s * a, 0), "queue2": Vector3(0, 0.30 * sin(_temps * 0.9 - 0.8), 0),
	}
	for k in plus:
		p[k] = (p.get(k, Vector3.ZERO) as Vector3) + plus[k]
	return p


func _couchee() -> Dictionary:
	var r := sin(_temps * 0.8) * 0.04
	return {"corps": Vector3(0.0, 0, 0), "buste": Vector3(0.20 + r, 0, 0), "cou": Vector3(0.42, 0.25, 0), "tete": Vector3(0.12, 0.25, 0.1), "trompe": Vector3(-0.35, 0.3, 0),
		"brasG": Vector3(-0.95, 0, 0.35), "avantG": Vector3(-0.55, 0, 0), "mainG": Vector3(1.2, 0, 0), "brasD": Vector3(-0.95, 0, -0.35), "avantD": Vector3(-0.55, 0, 0), "mainD": Vector3(1.2, 0, 0),
		"cuisseG": Vector3(-0.9, 0, 0.3), "tibiaG": Vector3(1.3, 0, 0), "piedG": Vector3(-0.5, 0, 0), "cuisseD": Vector3(-0.9, 0, -0.3), "tibiaD": Vector3(1.3, 0, 0), "piedD": Vector3(-0.5, 0, 0), "queue1": Vector3(0, 0.5, 0), "queue2": Vector3(0, 0.6, 0)}


## La tête suit Soren, dans ce que le cou permet.
func _regarder(dt: float, vite := 5.0) -> void:
	var c := _joueur().global_position + Vector3(0, 1.0, 0) - (_corps.global_position + _corps.basis.z * 3.0 + Vector3(0, 2.6, 0))
	var y := clampf(wrapf(atan2(c.x, c.z) - _cap, -PI, PI), -0.9, 0.9)
	var x := clampf(-atan2(c.y, Vector2(c.x, c.z).length()) - 0.38, -0.7, 0.5)
	_tete = _tete.lerp(Vector2(y, x), 1.0 - exp(-vite * dt))


func _poser(p: Dictionary, vite: float, dt: float) -> void:
	_anime.poser(p, 1.0 - exp(-vite * dt))


# --- le réveil, la marche ---------------------------------------------------------
func _dormir(dt: float) -> void:
	_corps.position.y = lerpf(_corps.position.y, -1.05, 1.0 - exp(-3.0 * dt))
	_poser(_couchee(), 2.0, dt)
	var r := 0.5 + 0.5 * sin(_temps * 0.8)
	_veut_gonfle = 0.45 * r if etat == Etat.DORT else 0.0
	_lum.light_energy = lerpf(_lum.light_energy, 0.4 + 1.8 * r if etat == Etat.DORT else 0.25 + 0.2 * r, 1.0 - exp(-2.0 * dt))


func _eveil(dt: float, j: Joueur) -> void:
	_corps.position.y = lerpf(_corps.position.y, 0.0, 1.0 - exp(-2.6 * dt))
	_regarder(dt, 2.0)
	var u := smoothstep(1.5, 2.0, _t) * (1.0 - smoothstep(3.0, 3.5, _t))
	_veut_gonfle = u
	_poser(_pose(0.0, -0.12 * u, {"cou": Vector3(-0.35 * u, 0, 0), "tete": Vector3(-0.3 * u, 0, 0), "trompe": Vector3(-0.35 * u, 0, 0)}), 4.0, dt)
	if _t > 1.9 and not _touche:
		_touche = true
		Sons.jouer_ici("rugit", _corps.global_position, 7.0, 0.5)
		Sons.jouer_ici("trompe", _corps.global_position, 3.0, 0.5)
		j.secouer(0.8)
		for k in 5:
			ExplosionFigee.souffler(get_parent(), bouche() + Vector3(0, 0.8 + k * 1.1, 0), 1.0 + 0.3 * k)
	if _t > 3.7:
		_aller(Etat.MARCHE)
		_t = 0.6


func _marcher(dt: float, vers: Vector3, l: float) -> void:
	_regarder(dt)
	if _t < 0.0:
		var u := smoothstep(-1.6, -1.2, _t) * (1.0 - smoothstep(-0.5, 0.0, _t))
		_veut_gonfle = u
		_poser(_pose(0.0, -0.10 * u, {"cou": Vector3(-0.3 * u, 0, 0), "trompe": Vector3(-0.4 * u, 0.2 * sin(_temps * 16.0) * u, 0)}), 8.0, dt)
		return
	var e := _tourner(dt, vers, 1.5 + 0.25 * phase)
	if l > 8.0:
		_avancer(dt, pas[phase - 1] * clampf(1.2 - e, 0.2, 1.0))
	elif l < 5.0:
		_avancer(dt, -2.2)
	_poser(_pose(_allure), 12.0, dt)
	if _t > repos[phase - 1] and e < 0.5 and _joueur().actif:
		_attaquer(l)


func _attaquer(l: float) -> void:
	var s: Array = SUITES[phase - 1]
	var quoi: String = s[_tour % s.size()]
	_tour += 1
	# trop près pour charger ou pour souffler : elle frappe le sol
	if l < 5.5 and quoi in ["charge", "chapelet"]:
		quoi = "pilon"
	match quoi:
		"bulles":
			_aller(Etat.BULLES)
		"feu":
			_aller(Etat.INSPIRE)
			Sons.jouer_ici("aspire", bouche(), 4.0, 0.6)
			_dire("feu", "Elle aspire : le feu vient après. Derrière une colonne, vite.")
		"charge":
			_encore = 1 if phase == 3 else 0
			_aller(Etat.VISE)
			Sons.jouer_ici("grogne1", _corps.global_position, 4.0, 0.5)
		"pilon":
			_aller(Etat.PILON)
		"chapelet":
			_aller(Etat.CHAPELET)
		"grande":
			_aller(Etat.CENTRE)


# --- les bulles -------------------------------------------------------------------
func _faire_bulle(p: Vector3, v: Vector3, g: float) -> BulleVerre:
	var b := BulleVerre.new()
	b.fixe = false
	b.grosseur = g
	b.vive = v
	b.degats = 15.0
	b.part = 0.55
	b.position = get_parent().to_local(p) if get_parent() is Node3D else p
	get_parent().add_child(b)
	b.reset_physics_interpolation()
	return b


func _souffler_bulles(dt: float, vers: Vector3) -> void:
	_regarder(dt)
	_tourner(dt, vers, 1.4)
	var nb: int = [2, 3, 4][phase - 1]
	var cadence: float = [0.95, 0.80, 0.62][phase - 1]
	var prochain := 1.1 + _fait * cadence
	var u := clampf(1.0 - (prochain - _t) / 0.9, 0.0, 1.0)
	_veut_gonfle = u if _fait < nb else 0.1
	_poser(_pose(0.0, -0.10 * u, {"cou": Vector3(-0.25 * u, 0, 0), "trompe": Vector3(-0.15 * u, 0, 0)}), 9.0, dt)
	if _fait < nb and _t >= prochain:
		var o := bouche()
		var but := _joueur().global_position + Vector3(0, 1.0, 0)
		var cote := (float(_fait) - (nb - 1) * 0.5) * 0.24
		var v := (but - o).normalized().rotated(Vector3.UP, cote)
		var b := _faire_bulle(o, v * [6.2, 7.2, 8.2][phase - 1], 1.15)
		b.tendre = true
		b.poursuit = [0.8, 1.0, 1.15][phase - 1]
		b.duree = 7.0
		_gonfle = 0.0
		_fait += 1
		Sons.jouer_ici("trompe", o, 2.0, 0.7)
		Sons.jouer_ici("bulle", o, 2.0, 0.6)
		_dire("bulle", "Ses bulles éclatent au contact. L'Ancre en fige une ; près d'elle, un tir suffit.", 4.0)
	if _fait >= nb and _t > prochain - cadence + 0.7:
		_aller(Etat.MARCHE)


## Un chapelet de bulles, en travers de la salle, entre elle et lui. Elles se tiennent toutes : la première emporte les autres.
func _enfiler(dt: float, ici: Vector3, vers: Vector3) -> void:
	_regarder(dt)
	_tourner(dt, vers, 1.2)
	var u := smoothstep(0.0, 0.9, _t)
	_veut_gonfle = u if _fait == 0 else 0.2
	_poser(_pose(0.0, -0.12 * u, {"cou": Vector3(-0.2 * u, 0.5 * sin(_t * 2.4) * (1.0 if _fait > 0 else 0.0), 0)}), 8.0, dt)
	var nb := 5 if phase == 2 else 6
	if _t > 1.0 and _fait < nb and _t > 1.0 + _fait * 0.13:
		var a := (float(_fait) - (nb - 1) * 0.5)
		var cote := vers.cross(Vector3.UP)
		var but := Vector3(ici.x, 0, ici.z) + cote * a * 3.9 - vers * (1.2 + 0.25 * a * a)
		but = but.limit_length(17.0) + Vector3(0, 1.5, 0)
		var o := bouche()
		var b := _faire_bulle(o, Vector3.ZERO, 1.05)
		b.create_tween().tween_property(b, "global_position", global_position + but, 0.65).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		b.duree = 3.1 - _fait * 0.13
		_fait += 1
		Sons.jouer_ici("bulle", o, 0.0, 0.7 + 0.06 * _fait)
	if _t > 2.4:
		_aller(Etat.MARCHE)
		_t = 0.4


# --- le feu -----------------------------------------------------------------------
func _inspirer(dt: float, j: Joueur, vers: Vector3, l: float) -> void:
	_regarder(dt)
	_tourner(dt, vers, 1.5)
	_veut_gonfle = clampf(_t / 1.1, 0.0, 1.0)
	_poser(_pose(0.0, -0.10, {"cou": Vector3(-0.12, 0, 0), "trompe": Vector3(-0.10, 0.12 * sin(_temps * 22.0), 0)}), 8.0, dt)
	if l < 17.0 and j.actif and etat == Etat.INSPIRE and j.global_position.y - global_position.y < 3.0 and _voit(bouche(), j.global_position + Vector3(0, 1.0, 0)):
		j.velocity -= vers * 8.0 * dt
		if fmod(_t, 0.10) < dt:
			var p := j.global_position + Vector3(randf_range(-2, 2), randf_range(0.2, 2.0), randf_range(-2, 2))
			Etincelles.creer(get_parent(), p, Color("e8c79a"), 2, 1.0, 0.06)
	if _t > 1.55:
		_aller(Etat.FEU)
		_brule = 0.0
		Sons.jouer_ici("tym_souffle", bouche(), 6.0, 0.6)
		Sons.jouer_ici("rugit", bouche(), 2.0, 0.7)


func _voit(a: Vector3, b: Vector3) -> bool:
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1)).is_empty()


## Le feu balaie la salle : elle tourne lentement vers lui. Une colonne l'arrête, le temps de fondre.
func _cracher(dt: float, j: Joueur, ici: Vector3, vers: Vector3) -> void:
	var duree := 2.3 + 0.2 * phase
	_tourner(dt, vers, 0.72 + 0.16 * phase)
	_tete = _tete.lerp(Vector2(0, -0.10), 1.0 - exp(-8.0 * dt))
	_veut_gonfle = 1.0 - _t / duree
	_poser(_pose(0.0, 0.05, {"cou": Vector3(0.05, 0.05 * sin(_temps * 30.0), 0), "trompe": Vector3(-0.05, 0.06 * sin(_temps * 37.0), 0)}), 14.0, dt)
	var o := bouche()
	var f := _corps.global_basis.z
	var loin := 15.5
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + f * loin, 1))
	if not r.is_empty():
		loin = o.distance_to(r.position)
		var c := r.collider as ColonneVerre
		if c:
			c.chauffer(dt)
	for b: BulleVerre in get_tree().get_nodes_in_group("bulles"):
		var q := b.global_position - o
		if not b.eclatee and q.length() < loin + 1.0 and q.normalized().dot(f) > 0.93:
			b.exploser(0.05)
	_brule -= dt
	if _brule <= 0.0:
		_brule = 0.085
		var u := randf()
		var q := o + f * lerpf(1.2, loin, u) + Vector3(randf_range(-1, 1), randf_range(-0.5, 0.7), randf_range(-1, 1)) * (0.3 + 1.3 * u)
		# pas de boule de feu en plein sur la visière : on doit voir par où sortir
		if q.distance_to(j.camera.global_position) > 2.2 + 2.2 * u:
			ExplosionFigee.souffler(get_parent(), q, 0.8 + 1.5 * u)
		if _fait % 3 == 0:
			Etincelles.creer(get_parent(), q, Color("ffb44a"), 5, 6.0, 0.12)
		_fait += 1
	var d := j.global_position + Vector3(0, 0.9, 0) - o
	var pl := Vector3(d.x, 0, d.z)
	if pl.length() < loin + 0.8 and pl.length() > 0.3 and pl.normalized().dot(f) > cos(0.24 + 0.9 / maxf(pl.length(), 1.0)) and d.y < 3.0 and j.invulnerable <= 0.0 and _voit(o, j.global_position + Vector3(0, 1.0, 0)):
		if _temps > float(_dit.get("_feu", 0.0)):
			_dit["_feu"] = _temps + 0.36
			j.blesser(degats_feu, o, o)
			j.pousser(pl.normalized() * 4.0 + Vector3(0, 1.0, 0))
	if _t > duree:
		_aller(Etat.MARCHE)


# --- la charge --------------------------------------------------------------------
func _viser(dt: float, vers: Vector3) -> void:
	_regarder(dt)
	var d := 1.15 - 0.12 * phase
	if _t < d * 0.72:
		_tourner(dt, vers, 3.2)
	_foulee += dt * 3.0
	_poser(_pose(0.25, 0.14, {"cou": Vector3(0.28, 0, 0), "tete": Vector3(0.12, 0, 0), "brasD": Vector3(-0.35 * maxf(0.0, sin(_t * 13.0)), 0, 0)}), 10.0, dt)
	_bande.visible = true
	var l := 2.0 * rayon_salle
	_bande.scale = Vector3(1, 1, l)
	_bande.position = _corps.position + _corps.basis.z * (l * 0.5 + 2.0) + Vector3(0, 0.10, 0)
	_bande.rotation.y = _cap
	(_bande.material_override as StandardMaterial3D).albedo_color.a = 0.16 + 0.30 * (_t / d)
	if fmod(_t, 0.30) < dt:
		Sons.jouer_ici("creuse", _corps.global_position, -2.0, 0.8)
	if _t > d:
		_axe = _corps.basis.z
		_aller(Etat.CHARGE)
		Sons.jouer_ici("rugit", _corps.global_position, 3.0, 0.8)


func _charger(dt: float, j: Joueur, ici: Vector3) -> void:
	var v := 14.0 + 1.5 * phase
	var p := _corps.position + _axe * v * dt
	_allure = 1.3
	_foulee += v * dt * 0.40
	_tete = _tete.lerp(Vector2(0, 0.35), 1.0 - exp(-8.0 * dt))
	_poser(_pose(1.35, 0.06), 18.0, dt)
	if fmod(_t, 0.16) < dt:
		Sons.jouer_ici("pas_lourd", _corps.global_position, 3.0, 0.8)
		Effets.ici(self).fumee(_corps.global_position, Vector3.UP, 3, 0.8, 1.6, 0.9, Color(0.72, 0.58, 0.44))
		j.secouer(0.15)
	for c: ColonneVerre in get_tree().get_nodes_in_group("colonnes"):
		var q := c.global_position - global_position - (p + _axe * 2.6)
		q.y = 0.0
		if c.debout and q.length() < 2.4:
			c.casser(true)
			_dire("colonne", "Assommée contre sa propre colonne !")
			_corps.position = p
			_assommer()
			return
	for b: BulleVerre in get_tree().get_nodes_in_group("bulles"):
		if not b.eclatee and b.global_position.distance_to(global_position + p + _axe * 2.4 + Vector3(0, 1.6, 0)) < 2.6 + b.grosseur:
			b.exploser(0.0)
	if etat != Etat.CHARGE:
		return
	var d := ici - (p + _axe * 1.6)
	if not _touche and Vector2(d.x, d.z).length() < 2.5 and d.y < 2.6 and j.invulnerable <= 0.0:
		_touche = true
		j.blesser(degats_charge, global_position + p, global_position + p)
		j.pousser(_axe * 11.0 + Vector3(0, 6.0, 0))
	_corps.position = p
	if p.length() > rayon_salle and p.dot(_axe) > 0.0:
		_corps.position = p.limit_length(rayon_salle)
		Sons.jouer_ici("choc_coque", _corps.global_position, 4.0, 0.6)
		j.secouer(0.5)
		Effets.ici(self).debris(_corps.global_position + _axe * 4.0 + Vector3(0, 2.0, 0), -_axe, Color(0.30, 0.26, 0.28), 12, 6.0, 0.3)
		if _encore > 0:
			_encore -= 1
			_aller(Etat.VISE)
			_t = 0.25
			Sons.jouer_ici("grogne1", _corps.global_position, 4.0, 0.6)
			return
		_aller(Etat.MARCHE)
		_t = -0.4


# --- le pilon ---------------------------------------------------------------------
func _pilonner(dt: float, vers: Vector3) -> void:
	_regarder(dt)
	var nb: int = [2, 3, 4][phase - 1]
	var c := 1.05 + _fait * 0.72
	var u := clampf(1.0 - (c - _t) / 0.66, 0.0, 1.0) if _fait < nb else 0.0
	if _fait == 0:
		_tourner(dt, vers, 1.6)
	var h := smoothstep(0.0, 0.8, u)
	_poser(_pose(0.0, -0.42 * h, {"brasG": Vector3(-0.9 * h, 0, 0.2 * h), "brasD": Vector3(-0.9 * h, 0, -0.2 * h), "avantG": Vector3(-0.5 * h, 0, 0), "avantD": Vector3(-0.5 * h, 0, 0), "cuisseG": Vector3(0.40 * h, 0, 0), "cuisseD": Vector3(0.40 * h, 0, 0), "cou": Vector3(0.25 * h, 0, 0)}), 13.0, dt)
	_corps.position.y = 0.55 * h
	if _fait < nb and _t >= c:
		_fait += 1
		_corps.position.y = 0.0
		var p := _corps.position + _corps.basis.z * 2.4
		_ondoyer(p)
		Sons.jouer_ici("presse", global_position + p, 5.0, 0.6)
		_joueur().secouer(0.55)
		Effets.ici(self).fumee(global_position + p, Vector3.UP, 8, 0.8, 3.0, 1.0, Color(0.72, 0.58, 0.44))
		_dire("onde", "Le verre se soulève tout autour. Saute par-dessus.")
	if _t > 1.05 + nb * 0.72 + 0.15:
		_corps.position.y = 0.0
		_aller(Etat.MARCHE)


func _ondoyer(p: Vector3) -> void:
	var m := MeshInstance3D.new()
	m.mesh = TorusMesh.new()
	m.mesh.inner_radius = 0.86
	m.mesh.outer_radius = 1.0
	m.mesh.rings = 48
	m.mesh.ring_segments = 5
	m.material_override = Portail._lueur(BRAISE)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.position = p + Vector3(0, 0.25, 0)
	add_child(m)
	_ondes.append([m, 1.0, false])


func _suivre_ondes(dt: float, j: Joueur, ici: Vector3) -> void:
	for o in _ondes.duplicate():
		o[1] += (10.0 + 1.2 * phase) * dt
		var m: MeshInstance3D = o[0]
		m.scale = Vector3(o[1], 1.6, o[1])
		var d := Vector2(ici.x - m.position.x, ici.z - m.position.z).length()
		if not o[2] and absf(d - float(o[1])) < 0.55 and ici.y < 0.75 and j.invulnerable <= 0.0:
			o[2] = true
			j.blesser(degats_onde, global_position + m.position, global_position + m.position)
			j.pousser(Vector3(ici.x - m.position.x, 0, ici.z - m.position.z).normalized() * 4.0 + Vector3(0, 6.0, 0))
		if o[1] > 34.0:
			m.queue_free()
			_ondes.erase(o)


# --- la grande bulle --------------------------------------------------------------
func _au_centre(dt: float) -> void:
	_regarder(dt)
	var d := -_corps.position
	d.y = 0.0
	if d.length() < 1.2 or _t > 5.0:
		_aller(Etat.GRANDE)
		Sons.jouer_ici("aspire", bouche(), 6.0, 0.42)
		_joueur().message.emit("Elle va tout faire sauter. Crève la bulle tant qu'elle est petite, ou cache-toi derrière une colonne !", 4.5)
		return
	if _tourner(dt, d.normalized(), 2.6) < 0.6:
		_avancer(dt, 7.0)
	_poser(_pose(_allure), 12.0, dt)


func _grande(dt: float, j: Joueur, vers: Vector3) -> void:
	_regarder(dt)
	_tourner(dt, vers, 0.7)
	if _t < 1.4:
		_veut_gonfle = _t / 1.2
		_poser(_pose(0.0, -0.16, {"cou": Vector3(-0.3, 0, 0), "trompe": Vector3(-0.2, 0.1 * sin(_temps * 20.0), 0)}), 7.0, dt)
		return
	if _geante == null:
		if _touche:
			return
		_touche = true
		_geante = _faire_bulle(bouche() + _corps.global_basis.z * 0.8, Vector3.ZERO, 1.0)
		_geante.remove_from_group("bulles")       # elle ne part pas avec les autres
		_geante.partie.connect(_geante_partie)
		_geante_pv = 9.0
		_geante._cible.set_script(null)
		_geante._cible.collision_layer = 0
		var z := Zone.new()
		z.bete = self
		z.genre = "geante"
		z.collision_layer = 4
		z.collision_mask = 0
		z.monitoring = false
		var f := CollisionShape3D.new()
		f.shape = SphereShape3D.new()
		f.shape.radius = 1.0
		z.add_child(f)
		_geante.add_child(z)
		return
	_veut_gonfle = 0.75 + 0.25 * sin(_temps * 5.0)
	_poser(_pose(0.0, -0.10, {"cou": Vector3(-0.18, 0, 0), "trompe": Vector3(-0.12, 0, 0)}), 7.0, dt)
	# l'Ancre l'arrête de grossir ; pas longtemps
	if _geante.ancre:
		_geante.reste = minf(_geante.reste, 3.0)
	else:
		_brule += dt
	var u := clampf(_brule / 6.2, 0.0, 1.0)
	_geante.scale = Vector3.ONE * lerpf(1.0, 4.6, u)
	_geante.global_position = bouche() + _corps.global_basis.z * (0.7 + 3.4 * u) + Vector3(0, 1.9 * u, 0)
	_geante._peau_ici.set_instance_shader_parameter("chaud", u * 0.8)
	if u >= 1.0:
		_tout_sauter(j)


func recevoir_geante(n: float) -> void:
	_geante_pv -= n
	_flash = 0.05
	if _geante_pv <= 0.0 and _geante:
		var g := _geante
		g._eclater()


func _geante_partie(_b: BulleVerre) -> void:
	_geante = null
	_brule = 0.0
	if etat != Etat.GRANDE:
		return
	Sons.jouer("explose", 2.0, 0.6)
	_perdre(14.0)
	if etat == Etat.GRANDE:
		_assommer()
		_t = -1.2                             # celle-là, elle s'en remet mal


func _ranger_geante() -> void:
	if _geante:
		_geante.partie.disconnect(_geante_partie)
		_geante.queue_free()
		_geante = null
	_brule = 0.0


func _tout_sauter(j: Joueur) -> void:
	var o := _geante.global_position
	_ranger_geante()
	Sons.jouer("explose", 4.0, 0.42)
	j.secouer(1.0)
	ExplosionFigee.souffler(get_parent(), o, 9.0)
	for k in 8:
		ExplosionFigee.souffler(get_parent(), o + Vector3(cos(k * 0.785), 0.1, sin(k * 0.785)) * 8.0, 4.5)
	Etincelles.creer(get_parent(), o, Color("ffb44a"), 80, 20.0, 0.25)
	var abri := not _voit(o, j.global_position + Vector3(0, 1.0, 0))
	if not abri:
		var d := j.global_position - o
		d.y = 0.0
		j.blesser(degats_grande, o, o)
		j.pousser(d.normalized() * 13.0 + Vector3(0, 6.0, 0))
	# toutes les colonnes partent avec
	for c: ColonneVerre in get_tree().get_nodes_in_group("colonnes"):
		get_tree().create_timer(0.25 + 0.03 * c.global_position.distance_to(o)).timeout.connect(c.casser.bind(false))
	_aller(Etat.MARCHE)
	_t = -0.8


# --- à terre ----------------------------------------------------------------------
func _sonner(dt: float) -> void:
	var u := smoothstep(0.0, 0.4, maxf(_t, 0.0) if _t >= 0.0 else 1.0)
	_corps.position.y = lerpf(_corps.position.y, -0.75, 1.0 - exp(-7.0 * dt))
	_veut_gonfle = 0.55 + 0.25 * sin(_temps * 7.0)
	var g := sin(_temps * 8.0) * 0.12
	var p := _couchee()
	p["cou"] = Vector3(0.05 + g * 0.4, 0.2 * sin(_temps * 2.0), 0)
	p["tete"] = Vector3(-0.15, g, 0.2 * u)
	p["trompe"] = Vector3(0.2, g * 2.0, 0)
	_poser(p, 8.0, dt)
	if fmod(_temps, 0.35) < dt:
		Effets.ici(self).fumee(bouche(), Vector3.UP, 2, 0.4, 0.8, 0.8, Color(0.5, 0.42, 0.40))
	if _t > duree_sonne[phase - 1]:
		_garde = 3.5
		_aller(Etat.MARCHE)
		_t = -0.9
		create_tween().tween_property(_corps, "position:y", 0.0, 0.5)


# --- la fin -----------------------------------------------------------------------
func _finir() -> void:
	vie = 0.0
	_ranger_geante()
	_ranger()
	_aller(Etat.TOMBE)
	remove_from_group("cibles")
	remove_from_group("souffles")
	for z in _zones:
		z.collision_layer = 0
	for q in _dessins:
		q.material_overlay = null
	Engine.time_scale = 0.35
	Sons.jouer_ici("colosse_mal", _corps.global_position, 6.0, 0.6)
	var j := _joueur()
	j.secouer(0.6)
	j.invulnerable = 6.0
	# tout l'air qu'elle gardait part d'un coup, vers la voûte
	for k in 10:
		ExplosionFigee.souffler(get_parent(), bouche() + Vector3(randf_range(-0.6, 0.6), 0.6 + k * 0.9, randf_range(-0.6, 0.6)), 1.4 + 0.25 * k)
	await get_tree().create_timer(0.9, true, false, true).timeout
	Engine.time_scale = 1.0
	await get_tree().create_timer(2.4).timeout
	if is_inside_tree():
		_aller(Etat.FIN)
		vaincue.emit()


## Une partie où elle est déjà battue.
func deja_vaincue() -> void:
	etat = Etat.FIN
	remove_from_group("boss")
	remove_from_group("souffles")
	for z in _zones:
		z.collision_layer = 0
	_corps.position = sortie + Vector3(0, -1.05, 0)
	_cap = atan2(sortie.x, sortie.z)
	_corps.rotation.y = _cap


func _exit_tree() -> void:
	Engine.time_scale = 1.0
