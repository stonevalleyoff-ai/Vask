class_name Region
extends Node3D
## Région des Dunes de verre : suit la salle où l'on se trouve, les reprises, les pirates et les objets.

const RODEUR := preload("res://scenes/rodeur.tscn")
const OBJET := preload("res://scenes/region/objet.tscn")
const FERRAILLEUR := preload("res://scenes/ferrailleur.tscn")

@export var avec_pirates := true
## Nom du fichier de sauvegarde. Vide : rien n'est gardé.
@export var sauvegarde := "dunes"
var salle: Salle
var vues := 0
var secrets := 0
var eclats := 0
var mots := 0
var _pris_noms: Array = []
var colosse_battu := false
var raie_battue := false
var chef_battu := false
var radio := false                # le message de Maar a été décodé
## Accès direct depuis l'écran de départ, sans toucher à la partie en cours : « colosse », « raie », « meute », « descente », « camp » ou « chef ».
static var essai := ""
## Fin de l'introduction : Soren se relève. butin : ce qu'il a sauvé pendant la chute.
static var reveil := false
static var butin: Array = []
static var sans_partie := false
const BUTIN := {
	"secours": [Objet.Genre.SECOURS, Vector3(-5.2, 0, -10.5), "Réserve de secours : elle te relève une fois, si ton armure tombe à zéro."],
	"module": [Objet.Genre.CHARGE, Vector3(-9.0, 0, -7.0), "Module de charge du Créancier : tes tirs chargés se préparent plus vite."],
	"journal": [Objet.Genre.CARNET, Vector3(0.6, 0, -6.6), "Journal de bord : « Passager : Soren Vask. Humeur : fermée. Il a reconnu la voix à la radio. Il ne dira pas qui. »"],
}
var _butin: Array = []
var temps := 0.0
var _dehors := 0.0
var _reveils := {}
var _ouverts: Array = []
var _gardes := {}
## Secondes avant que les ennemis d'une salle reviennent.
const RETOUR_ENNEMIS := 240.0
var _salles: Array[Salle] = []
@onready var joueur: Joueur = $Joueur
@onready var hud: CanvasLayer = $HUD


func _ready() -> void:
	var direct := essai
	essai = ""
	var debout := not reveil
	reveil = false
	var revu := sans_partie
	sans_partie = false
	if direct != "" or revu:
		sauvegarde = ""
	joueur.message.connect(hud.dire)
	var normales: Array[Salle] = []
	for s in $Salles.get_children():
		if s.secret:
			_salles.append(s)
		else:
			normales.append(s)
	_salles.append_array(normales)
	for o in $Objets.get_children():
		o.pris.connect(_pris)
	joueur.orienter(normales[0].lacet)
	_butin = butin
	butin = []
	_charger()
	_deposer_butin()
	if not debout:
		var r := Reveil.new()
		r.region = self
		r.revu = revu
		add_child.call_deferred(r)
	if direct == "colosse":
		joueur.global_position = Vector3(205, 41.5, -92.5)
		joueur.reprise = joueur.global_position
		joueur.orienter(0.0)
		joueur.reset_physics_interpolation()
	elif direct == "descente":
		joueur.bottes = true
		_ouvrir_camp()
		joueur.global_position = Vector3(217.75, 41.5, -133.6)
		joueur.reprise = joueur.global_position
		joueur.orienter(0.0)
		joueur.reset_physics_interpolation()
		$Cour.deja_battu()
		hud.dire("Accès direct, pour l'essai : Soren a déjà les Semelles de verre.", 4.0)
	elif direct in ["camp", "chef"]:
		joueur.bottes = true
		_ouvrir_camp()
		$Cour.deja_battu()
		joueur.global_position = Vector3(217, 0.5, -150) if direct == "camp" else Vector3(260, 0.3, -156)
		joueur.reprise = joueur.global_position
		joueur.orienter(-1.57)
		joueur.reset_physics_interpolation()
		hud.dire("Accès direct, pour l'essai : Soren a déjà les Semelles de verre.", 4.0)
	elif direct != "":
		joueur.a_frein = true
		joueur.global_position = Vector3(-20, 1.5, 4) if direct == "raie" else Vector3(44, 2, 12)
		joueur.reprise = joueur.global_position
		joueur.orienter(1.57 if direct == "raie" else -1.57)
		joueur.reset_physics_interpolation()
		hud.dire("Accès direct, pour l'essai : Soren a déjà le Frein.", 4.0)
	_betes()


## Le matériel sauvé pendant la chute attend près de l'épave.
func _deposer_butin() -> void:
	for b in _butin:
		var nom := "Butin_" + String(b)
		if nom in _pris_noms:
			continue
		var o: Objet = OBJET.instantiate()
		o.name = nom
		o.genre = BUTIN[b][0]
		o.texte = BUTIN[b][2]
		o.facteur = 0.8
		o.position = BUTIN[b][1] + Vector3(0, 1, 0)
		o.poser = true
		o.pris.connect(_pris)
		var c: Node3D = load("res://modeles/d_caisse.glb").instantiate()
		c.scale = Vector3.ONE * 0.42
		c.position.y = 0.26
		c.rotation = Vector3(0.1, hash(b) % 6, 0.06)
		o.add_child(c)
		o.get_node("Dessin").scale *= 0.62
		$Objets.add_child.call_deferred(o)


## La raie et les meutes suivent le même réglage que les pirates.
func _betes() -> void:
	for n in get_children():
		if n is Meute and not avec_pirates or n is Raie and (raie_battue or not avec_pirates):
			n.queue_free()
		elif n is Raie:
			n.vaincue.connect(_raie_vaincue)
			joueur.mort.connect(n.souffler)


func _raie_vaincue(p: Vector3) -> void:
	raie_battue = true
	var o: Objet = OBJET.instantiate()
	o.name = "GlandeRaie"
	o.genre = Objet.Genre.GLANDE
	o.texte = "Glande de raie : le Frein se recharge presque deux fois plus vite."
	# toujours à portée de marche : jamais en haut d'une aiguille
	o.position = p if absf(p.y - joueur.global_position.y) < 3.5 else joueur.global_position + Vector3(0, 0.1, 0) - joueur.camera.global_basis.z * Vector3(3, 0, 3)
	o.pris.connect(_pris)
	$Objets.add_child(o)
	hud.objectif("La raie est tombée\nRécupère sa glande")
	_sauver()


func _physics_process(dt: float) -> void:
	temps += dt
	var p := joueur.global_position
	var pres := false
	var ici: Salle = null
	for s in _salles:
		if s.contient(p + Vector3(0, 0.5, 0)):
			ici = s
			break
		pres = pres or s.contient(p, 14.0)
	if ici and ici != salle:
		_entrer(ici)
	_dehors = 0.0 if ici or pres else _dehors + dt
	if salle and (p.y < salle.fond or _dehors > 0.6):
		_dehors = 0.0
		if p.y < salle.fond:
			joueur.energie = maxf(1.0, joueur.energie - 8.0)
		joueur.reapparaitre("" if p.y < salle.fond else "Rien par ici pour l'instant.")


func _nombre(secret: bool) -> int:
	return _salles.filter(func(s): return s.secret == secret).size()


func _entrer(s: Salle) -> void:
	salle = s
	joueur.reprise = s.depart
	joueur.reprise_lacet = s.lacet
	if not s.vue:
		s.vue = true
		if s.secret:
			secrets += 1
			hud.dire("Recoin caché : %s" % s.nom, 3.2)
			Sons.jouer("scan", -8.0, 1.3)
		else:
			vues += 1
			hud.dire(s.nom, 2.6)
	if avec_pirates and not s.secret:
		_reveiller(s.code)
	_objectif()
	_sauver()


func _objectif() -> void:
	var t := "%s\nSalles : %d sur %d" % [salle.conseil if salle.conseil != "" else salle.nom, vues, _nombre(false)]
	if _nombre(true) > 0:
		t += "   Recoins : %d sur %d" % [secrets, _nombre(true)]
	hud.objectif(t)


## Les ennemis d'une salle arrivent à la première visite de la partie, puis reviennent
## quand Soren repasse longtemps après.
func _reveiller(code: String) -> void:
	if temps < float(_reveils.get(code, -1.0)):
		return
	_reveils[code] = temps + RETOUR_ENNEMIS
	for a in $Pirates.get_children():
		if a is Apparition and a.salle == code and not is_instance_valid(_gardes.get(a)):
			_gardes[a] = _creer(a)


func _creer(a: Apparition) -> Node3D:
	var e: Node3D
	if a.genre in ["rodeur", "ferrailleur"]:
		e = (FERRAILLEUR if a.genre == "ferrailleur" else RODEUR).instantiate()
	else:
		e = Drone.new()
		e.modele = ["guetteur", "crecelle", "cogneur"].find(a.genre)
	e.position = a.global_position
	e.rotation.y = a.rotation.y
	if e is Pirate:
		e.ronde = a.ronde
		e.fixe = a.fixe
	add_child(e)
	return e


## Renfort appelé par une alarme.
func renfort(genre: String, p: Vector3) -> Node3D:
	var a := Apparition.new()
	a.genre = genre
	add_child(a)
	a.global_position = p
	var e := _creer(a)
	a.queue_free()
	return e


## Passage ouvert d'un seul côté : il le reste pour toute la partie.
func ouvrir_raccourci(chemin_bloc: String) -> void:
	if not chemin_bloc in _ouverts:
		_ouverts.append(chemin_bloc)
	(func(): get_node(chemin_bloc).ouvrir()).call_deferred()
	_sauver()


func _ouvrir_camp() -> void:
	(func(): get_node("CourDuGuet/PorteCamp").ouvrir()).call_deferred()


func _pris(o: Objet) -> void:
	_pris_noms.append(String(o.name))
	match o.genre:
		Objet.Genre.FREIN:
			var m := int(temps) / 60
			joueur.message.emit(o.texte + "\nTrajet jusqu'ici : %d min %02d." % [m, int(temps) % 60], 9.0)
		Objet.Genre.BOTTES:
			_ouvrir_camp()
		Objet.Genre.ECLAT:
			eclats += 1
			if eclats % 4 == 0:
				joueur.energie_max += 20.0
				joueur.energie = joueur.energie_max
				joueur.message.emit("Quatre éclats réunis : 20 points d'énergie de plus, pour toujours.", 6.0)
			else:
				joueur.message.emit("Éclat de réserve : %d sur 4." % (eclats % 4), 4.0)
		Objet.Genre.MOT:
			mots += 1
	_sauver()


# --- sauvegarde : ce qu'on a trouvé, et la salle où l'on reprend --------------------
static func chemin(n: String) -> String:
	return "user://%s.cfg" % n


static func existe(n := "dunes") -> bool:
	return FileAccess.file_exists(chemin(n))


static func effacer(n := "dunes") -> void:
	if existe(n):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(chemin(n)))


func _sauver() -> void:
	if sauvegarde == "" or salle == null:
		return
	var c := ConfigFile.new()
	var d := {
		"salle": salle.code, "temps": temps, "objets": _pris_noms, "eclats": eclats, "mots": mots,
		"vues": _salles.filter(func(s): return s.vue).map(func(s): return s.code),
		"energie_max": joueur.energie_max, "frein": joueur.a_frein, "colosse": colosse_battu, "raie": raie_battue, "recharge_frein": joueur.recharge_frein, "charge": joueur.temps_charge,
		"esquives": joueur.esquives_max, "resistance": joueur.resistance, "plaques": joueur.plaques, "bottes": joueur.bottes, "ouverts": _ouverts, "eclats_arme": joueur.a_eclats, "aimant": joueur.aimant, "radio": radio, "chef": chef_battu, "butin": _butin, "secours": joueur.secours,
	}
	for k in d:
		c.set_value("partie", k, d[k])
	c.save(chemin(sauvegarde))


func _charger() -> void:
	var c := ConfigFile.new()
	if sauvegarde == "" or c.load(chemin(sauvegarde)) != OK:
		return
	var codes: Array = c.get_value("partie", "vues", [])
	for s in _salles:
		if s.code in codes:
			s.vue = true
			if s.secret:
				secrets += 1
			else:
				vues += 1
		if s.code == c.get_value("partie", "salle", ""):
			joueur.global_position = s.depart
			joueur.reset_physics_interpolation()
			joueur.reprise = s.depart
			joueur.orienter(s.lacet)
	_pris_noms = c.get_value("partie", "objets", [])
	for o in $Objets.get_children():
		if String(o.name) in _pris_noms:
			o.queue_free()
	temps = c.get_value("partie", "temps", 0.0)
	eclats = c.get_value("partie", "eclats", 0)
	mots = c.get_value("partie", "mots", 0)
	joueur.energie_max = c.get_value("partie", "energie_max", 100.0)
	joueur.energie = joueur.energie_max
	joueur.a_frein = c.get_value("partie", "frein", false)
	colosse_battu = c.get_value("partie", "colosse", false)
	raie_battue = c.get_value("partie", "raie", false)
	joueur.recharge_frein = c.get_value("partie", "recharge_frein", joueur.recharge_frein)
	# partie quittée avant d'avoir ramassé la glande : elle est donnée
	if raie_battue:
		joueur.recharge_frein = Objet.RECHARGE_GLANDE
	if colosse_battu:
		$Cour.deja_battu()
	joueur.temps_charge = c.get_value("partie", "charge", joueur.temps_charge)
	joueur.esquives_max = c.get_value("partie", "esquives", 1)
	joueur.resistance = c.get_value("partie", "resistance", 1.0)
	joueur.plaques = c.get_value("partie", "plaques", false)
	joueur.bottes = c.get_value("partie", "bottes", false)
	joueur.a_eclats = c.get_value("partie", "eclats_arme", false)
	joueur.aimant = c.get_value("partie", "aimant", joueur.aimant)
	radio = c.get_value("partie", "radio", false)
	_butin = c.get_value("partie", "butin", [])
	joueur.secours = c.get_value("partie", "secours", false)
	chef_battu = c.get_value("partie", "chef", false)
	# partie quittée avant d'avoir ramassé le module : il est donné
	if chef_battu:
		joueur.aimant = 13.0
	_ouverts = c.get_value("partie", "ouverts", [])
	for o in _ouverts:
		ouvrir_raccourci(o)
	if joueur.bottes:
		_ouvrir_camp()
	hud.dire("Partie reprise.", 2.5)
