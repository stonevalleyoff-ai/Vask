class_name CourDuGuet
extends Node3D
## La cour du guet : deux pirates montent la garde devant les Semelles de verre. Le Colosse leur tombe dessus,
## les envoie contre les murs, puis se tourne vers Soren. Le battre ouvre la grille.
## Le nœud est au centre de la cour, au niveau du sol.

enum { ATTENTE, SCENE, COMBAT, FINI }

const PIRATE := preload("res://modeles/rodeur.glb")
# load et non preload : ces scènes et ces scripts se citent en rond, et le premier lu se retrouverait sans son script
var ORBE: PackedScene = load("res://scenes/orbe.tscn")

@export var grilles: Array[NodePath] = []       # devant la récompense, ouvertes après la victoire
@export var entree: NodePath                     # se ferme derrière Soren

var etat := ATTENTE
var colosse: Colosse
var _t := 0.0
var _fait := {}
var _p: Array[Node3D] = []
var _corps: Array[CorpsPirate] = []
var _place := [Vector3.ZERO, Vector3.ZERO]
var _vol := {}
var _cam: Camera3D
var _bandes: CanvasLayer
var _texte: Label
var _cam_a := Vector3.ZERO
var _cam_b := Vector3.ZERO
var _but_a := Vector3.ZERO
var _but_b := Vector3.ZERO
var _cam_t := 0.0
var _cam_d := 1.0
var _choc := 0.0
var _suivre := false

@onready var joueur: Joueur = get_parent().get_node("Joueur")
@onready var hud: CanvasLayer = get_parent().get_node("HUD")
@onready var _entree: Bloc = get_node(entree)


func _ready() -> void:
	(func(): _entree.ouvrir()).call_deferred()
	joueur.mort.connect(func():
		if etat == COMBAT:
			colosse.recommencer())


## Partie reprise après la victoire : plus de gardien, la grille est ouverte.
func deja_battu() -> void:
	etat = FINI
	for g in grilles:
		(func(): get_node(g).ouvrir()).call_deferred()


func _physics_process(dt: float) -> void:
	match etat:
		ATTENTE:
			var d := joueur.global_position - global_position
			if joueur.actif and joueur.au_sol() and absf(d.x) < 17.0 and d.z < 14.6 and d.z > -17.0 and absf(d.y) < 3.0:
				_commencer()
		SCENE:
			_t += dt
			_scene(dt)
			# deux appuis pour passer, pour ne pas rater la scène avec un tir de trop
			if _t > 0.6 and (Input.is_action_just_pressed("sauter") or Input.is_action_just_pressed("tirer") or _passe):
				_passe = false
				if _presque > 0.0:
					_finir()
					return
				_presque = 2.5
				_aide.text = "Encore une fois pour passer"
			_presque -= dt
			if _presque <= 0.0:
				_aide.text = ""
		COMBAT:
			joueur.reprise = global_position + Vector3(0, 0.05, 15.0)
			joueur.reprise_lacet = 0.0
			for i in _p.size():
				_voler(i, dt)


var _passe := false
var _presque := 0.0
var _aide: Label


func _input(e: InputEvent) -> void:
	if etat == SCENE and _t > 0.6 and e is InputEventScreenTouch and e.pressed:
		_passe = true


# --- la scène ---------------------------------------------------------------------
func _commencer() -> void:
	etat = SCENE
	_t = 0.0
	joueur.actif = false
	joueur.velocity = Vector3.ZERO
	hud.visible = false
	_entree.fermer()
	for i in 2:
		var p: Node3D = PIRATE.instantiate()
		add_child(p)
		p.position = [Vector3(-1.5, 0, -1.2), Vector3(1.3, 0, -0.3)][i]
		p.rotation.y = [1.25, -1.9][i]
		p.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		var c := CorpsPirate.new(p, false)
		c.pose = ["ecoute", "parle"][i]
		_p.append(p)
		_corps.append(c)
		_place[i] = p.position
	colosse = Colosse.new()
	get_parent().add_child(colosse)
	colosse.arene = global_position
	colosse.global_position = global_position + Vector3(-17.4, 9.0, -5.0)
	colosse.rotation.y = 1.3
	colosse.reset_physics_interpolation()
	colosse.vaincu.connect(_victoire)
	colosse.pose_scene = {"bassin": Vector3(0.12, 0, 0), "tete": Vector3(0.35, 0, 0)}
	_cam = Camera3D.new()
	_cam.fov = 58.0
	_cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(_cam)
	_cam.make_current()
	_bandes = CanvasLayer.new()
	add_child(_bandes)
	for bas in [false, true]:
		var r := ColorRect.new()
		r.color = Color(0.01, 0.03, 0.04)
		r.anchor_right = 1.0
		r.anchor_top = 0.88 if bas else 0.0
		r.anchor_bottom = 1.0 if bas else 0.12
		_bandes.add_child(r)
	_texte = Label.new()
	_texte.anchor_right = 1.0
	_texte.anchor_top = 0.80
	_texte.anchor_bottom = 0.87
	_texte.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_texte.add_theme_font_size_override("font_size", 24)
	_texte.add_theme_color_override("font_color", Color("fdf8dc"))
	_texte.add_theme_color_override("font_outline_color", Color(0.02, 0.06, 0.08))
	_texte.add_theme_constant_override("outline_size", 8)
	_bandes.add_child(_texte)
	_aide = _texte.duplicate()
	_aide.text = ""
	_aide.anchor_top = 0.92
	_aide.anchor_bottom = 0.98
	_aide.add_theme_font_size_override("font_size", 18)
	_bandes.add_child(_aide)
	colosse.visible = false
	_plan(Vector3(3.9, 1.5, 4.2), Vector3(2.8, 1.5, 3.4), Vector3(-0.3, 1.25, -0.9), Vector3(-0.2, 1.35, -0.9), 3.2)


func _plan(a: Vector3, b: Vector3, but_a: Vector3, but_b: Vector3, d: float, suivre := false) -> void:
	_cam_a = a
	_cam_b = b
	_but_a = but_a
	_but_b = but_b
	_cam_t = 0.0
	_cam_d = d
	_suivre = suivre


func _process(dt: float) -> void:
	for i in _corps.size():
		var c := _corps[i]
		c.vitesse = (_p[i].position - _place[i]) / maxf(dt, 0.001) if not c.au_sol else Vector3.ZERO
		_place[i] = _p[i].position
		if colosse:
			c.cible = colosse.global_position + Vector3(0, 1.9, 0)
		c.image(dt)
	if etat != SCENE or _cam == null:
		return
	_cam_t += dt
	_choc = maxf(0.0, _choc - dt * 1.6)
	var u := smoothstep(0.0, 1.0, clampf(_cam_t / _cam_d, 0.0, 1.0))
	var p := _cam_a.lerp(_cam_b, u)
	var but := _but_a.lerp(_but_b, u)
	if _suivre:
		but = to_local(colosse.get_global_transform_interpolated().origin) + Vector3(0, 1.9, 0)
	var s := _choc * 0.22
	_cam.position = p + Vector3(randf_range(-s, s), randf_range(-s, s), 0)
	_cam.look_at(to_global(but), Vector3.UP)


## Vrai une seule fois, quand la scène passe l'instant donné.
func _a(nom: String, quand: float) -> bool:
	if _t < quand or _fait.has(nom):
		return false
	_fait[nom] = true
	return true


func _scene(dt: float) -> void:
	for i in _p.size():
		_voler(i, dt)
	if _a("mot1", 0.4):
		_texte.text = "« T'as entendu ça ? »"
	if _a("gronde", 1.5):
		Sons.jouer("creuse", -4.0, 0.7)
		_choc = 0.35
	if _a("mot2", 1.9):
		_texte.text = "« C'est le vent. C'est toujours le vent. »"
		_corps[1].jouer("non", 1.3, 0.3)
	# le Colosse, perché sur le mur
	if _a("perche", 3.4):
		_texte.text = ""
		colosse.visible = true
		_plan(Vector3(-9.6, 1.6, 1.0), Vector3(-9.0, 1.8, 0.4), Vector3(-17.0, 10.4, -5.0), Vector3(-17.0, 10.8, -5.0), 1.2)
		Sons.jouer("colosse2", 1.0, 0.9)
		colosse.pose_scene = colosse.dresse(0.8)
		colosse.pose_scene.brasG = Vector3(-0.9, 0, 0.5)
		colosse.pose_scene.brasD = Vector3(-0.9, 0, -0.5)
		for i in 2:
			_p[i].rotation.y = -2.0
			_corps[i].pose = "garde"
			_corps[i].regarder = true
			_corps[i].tremble = 0.8
		_corps[0].arreter()
		_corps[1].jouer("degaine", 1.4, 0.2)
	if _a("bond", 4.5):
		colosse.bondir(global_position + Vector3(-0.2, 0, -2.6), 0.85)
		colosse.pose_scene = {"brasG": Vector3(-2.0, 0, 0.3), "brasD": Vector3(-2.0, 0, -0.3), "cuisseG": Vector3(0.4, 0, 0), "cuisseD": Vector3(0.4, 0, 0)}
		_plan(Vector3(7.5, 1.7, 5.5), Vector3(7.0, 1.5, 5.0), Vector3(-6, 4.5, -4), Vector3(-0.2, 1.8, -2.6), 0.8, true)
	if _fait.has("bond") and not _fait.has("pose"):
		if colosse.avancer_bond(dt, 4.0):
			_fait["pose"] = true
			_choc = 1.0
			Sons.jouer("explose", -1.0, 0.9)
			Etincelles.creer(get_parent(), global_position + Vector3(-0.2, 0.3, -2.6), Color("c9b69a"), 40, 10.0, 0.3)
			colosse.pose_scene = {"bassin": Vector3(0.15, 0, 0), "tete": Vector3(-0.2, 0, 0)}
			colosse.haut_scene = -0.2
			# le choc renverse presque les deux gardes
			_lancer_corps(0, Vector3(-3.6, 0, 0.6), 0.45, 0.7, false)
			_lancer_corps(1, Vector3(3.8, 0, 1.2), 0.45, 0.7, false)
	# ils se battent : l'un tire, l'autre charge à la lame
	if _a("riposte", 6.0):
		colosse.haut_scene = 0.0
		colosse.pose_scene = {}
		for i in 2:
			_tourner(i)
			_corps[i].arreter()
		_corps[1].viser = true
		_plan(Vector3(6.4, 1.6, 4.4), Vector3(5.6, 1.7, 3.8), Vector3(-0.2, 1.7, -2.4), Vector3(-0.8, 1.7, -2.4), 2.2)
	for k in 3:
		if _a("tir%d" % k, 6.15 + k * 0.32):
			_corps[1].recul(0.6)
			var o := _p[1].position + Vector3(0, 1.25, 0)
			var but := colosse.global_position - global_position + Vector3(0.5, 1.9 + k * 0.25, 0.6)
			Sons.jouer("tir_pirate", -6.0)
			Etincelles.creer(get_parent(), to_global(o + (but - o).normalized() * 0.7), Color("ff4a2b"), 5, 5.0, 0.08)
			# les tirs rebondissent sur les plaques : la leçon du combat, montrée avant
			get_tree().create_timer(0.1).timeout.connect(func():
				if etat == SCENE:
					Sons.jouer("ricoche", -4.0, 0.9 + k * 0.1)
					Etincelles.creer(get_parent(), to_global(but), Color("9fe8d8"), 12, 9.0, 0.1))
	if _a("lame", 6.5):
		_vol[0] = {"a": _p[0].position, "b": Vector3(-1.9, 0, -1.6), "t": 0.0, "d": 0.45, "h": 0.0}
	if _a("coup", 6.95):
		_corps[0].jouer("coup1", 0.7, 0.08)
		Sons.jouer("lame", -6.0)
	# revers du bras droit : le premier vole contre le mur ouest
	if _a("arme1", 7.05):
		colosse.pose_scene = {"buste": Vector3(-0.1, 0.55, 0), "brasD": Vector3(-1.3, 0, -0.9), "avantD": Vector3(-0.6, 0, 0), "tete": Vector3(0, -0.4, 0)}
		Sons.jouer("colosse_mal", -3.0)
	if _a("revers", 7.40):
		colosse.pose_scene = {"buste": Vector3(0.1, -0.75, 0), "brasD": Vector3(-1.4, 0, 0.8), "tete": Vector3(0, 0.3, 0)}
		_choc = 0.7
		Sons.jouer("impact", 0.0, 0.5)
		Sons.jouer("explose", -8.0, 1.5)
		_lancer_corps(0, Vector3(-17.0, 2.2, 2.5), 0.5, 1.6, true)
		_plan(Vector3(1.6, 2.0, 4.6), Vector3(-9.4, 1.8, 6.6), Vector3(-4, 1.8, -1), Vector3(-16.4, 1.7, 2.5), 0.5)
	# il se retourne sur le second et le charge
	if _a("tourne", 8.35):
		colosse.pose_scene = {"bassin": Vector3(0.15, 0, 0), "tete": Vector3(0.3, 0, 0)}
		_plan(Vector3(9.0, 1.5, 6.5), Vector3(10.2, 1.7, 6.8), Vector3(2.0, 1.6, 0), Vector3(3.6, 1.6, 0.6), 0.8)
		_vol[1] = {"a": _p[1].position, "b": _p[1].position + Vector3(1.6, 0, 0.4), "t": 0.0, "d": 0.8, "h": 0.0}
	if _fait.has("tourne") and not _fait.has("prise"):
		var d := _p[1].position - to_local(colosse.global_position)
		colosse.regarder(d, dt, 9.0)
	if _a("elan", 8.75):
		colosse.bondir(to_global(_p[1].position - Vector3(1.6, 0, 0.5)), 0.38)
		colosse.pose_scene = {"bassin": Vector3(0.2, 0, 0), "brasG": Vector3(-1.5, 0, 0.2), "brasD": Vector3(-1.5, 0, -0.2), "tete": Vector3(0.3, 0, 0)}
	if _fait.has("elan") and not _fait.has("prise"):
		if colosse.avancer_bond(dt, 0.5):
			_fait["prise"] = true
			_choc = 0.9
			Sons.jouer("impact", 0.0, 0.45)
			Sons.jouer("explose", -6.0, 1.3)
			colosse.pose_scene = {"buste": Vector3(0.25, 0, 0), "brasG": Vector3(-0.9, 0, 0), "brasD": Vector3(-0.9, 0, 0)}
			_lancer_corps(1, Vector3(17.0, 2.4, 3.6), 0.42, 1.2, true)
			_plan(Vector3(3.4, 2.1, 6.2), Vector3(9.8, 1.9, 8.0), Vector3(6, 1.8, 1), Vector3(16.4, 1.8, 3.6), 0.45)
	# puis il voit Soren
	if _a("voit", 10.2):
		_plan(Vector3(1.6, 1.6, 9.4), Vector3(1.0, 1.7, 7.4), to_local(colosse.global_position) + Vector3(0, 2.2, 0), to_local(colosse.global_position) + Vector3(0, 2.5, 0), 2.4)
		colosse.pose_scene = {"tete": Vector3(-0.1, 0, 0)}
	if _fait.has("voit"):
		colosse.regarder(joueur.global_position - colosse.global_position, dt, 3.2)
	if _a("rugit", 11.2):
		colosse.pose_scene = colosse.dresse(1.0)
		colosse.pose_scene.brasG = Vector3(-0.8, 0, 0.7)
		colosse.pose_scene.brasD = Vector3(-0.8, 0, -0.7)
		Sons.jouer("colosse1", 3.0, 0.92)
		_choc = 0.6
		_texte.text = "Le Colosse de verre"
	if _fait.has("rugit"):
		# il se frappe la poitrine
		var g := sin(_t * 17.0)
		colosse.pose_scene.avantG = Vector3(-1.5 - maxf(0.0, g) * 0.7, 0, 0)
		colosse.pose_scene.avantD = Vector3(-1.5 - maxf(0.0, -g) * 0.7, 0, 0)
	if _t > 13.0:
		_finir()


func _tourner(i: int) -> void:
	var d := to_local(colosse.global_position) - _p[i].position
	_p[i].rotation = Vector3(0, atan2(d.x, d.z), 0)


func _lancer_corps(i: int, b: Vector3, d: float, h: float, mur: bool) -> void:
	if mur:
		# il part comme une poupée de chiffon et s'écrase où la physique l'emmène
		_vol.erase(i)
		var v := (b - _p[i].position) / d
		var c := _corps[i]
		c.tomber(v + Vector3(0, h * 2.2, 0), c.tete(), v * 0.35)
		get_tree().create_timer(d).timeout.connect(func():
			_choc = 0.8
			Sons.jouer("explose", -3.0, 1.25)
			Sons.jouer("mort", -6.0)
			Etincelles.creer(get_parent(), to_global(b), Color("ff7a59"), 24, 8.0, 0.14)
			Etincelles.creer(get_parent(), to_global(b), Color("8d7a6e"), 20, 6.0, 0.26))
		return
	_vol[i] = {"a": _p[i].position, "b": b, "t": 0.0, "d": d, "h": h}
	_corps[i].jouer("touche1", 0.9, 0.06)


func _voler(i: int, dt: float) -> void:
	if not _vol.has(i):
		return
	var v: Dictionary = _vol[i]
	v.t += dt
	var u := minf(1.0, v.t / v.d)
	var p: Vector3 = (v.a as Vector3).lerp(v.b, u)
	p.y += sin(u * PI) * v.h
	_p[i].position = p
	if u < 1.0:
		return
	_vol.erase(i)


## Fin de la scène, ou scène passée : tout le monde est à sa place et Soren reprend la main.
func _finir() -> void:
	etat = COMBAT
	for i in 2:
		_vol.erase(i)
		if not _corps[i].au_sol:
			_p[i].position = [Vector3(-15.4, 0.02, 2.5), Vector3(15.4, 0.02, 3.6)][i]
			_corps[i].tomber(Vector3([-2, 2][i], 1, 0), _corps[i].tete(), Vector3([-3, 3][i], 0, 0))
	if not _fait.has("prise"):
		colosse.global_position = global_position + Vector3(2.0, 0.05, -1.0)
	colosse.visible = true
	colosse.pose_scene = {}
	colosse.haut_scene = 0.0
	colosse.global_position.y = global_position.y + 0.02
	colosse.reset_physics_interpolation()
	_cam.queue_free()
	_cam = null
	_bandes.queue_free()
	joueur.camera.make_current()
	hud.visible = true
	var d := colosse.global_position - joueur.global_position
	joueur.orienter(atan2(-d.x, -d.z), 0.08)
	joueur.reprise = global_position + Vector3(0, 0.05, 15.6)
	joueur.reprise_lacet = 0.0
	joueur.invulnerable = 1.0
	joueur.actif = true
	hud.objectif("Le Colosse de verre\nVise entre ses plaques")
	colosse.attaquer()


func _victoire() -> void:
	etat = FINI
	for g in grilles:
		var b: Bloc = get_node(g)
		b.ouvrir()
		Etincelles.creer(get_parent(), b.global_position, Color("ff7a59"), 8, 6.0, 0.16)
	_entree.ouvrir()
	Sons.jouer("porte", -3.0)
	hud.dire("La grille est ouverte.", 4.0)
	hud.objectif("Prends ce qu'il gardait")
	get_parent().colosse_battu = true
	get_parent()._sauver()
