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
## Accès direct depuis l'écran de départ, sans toucher à la partie en cours : « colosse », « raie » ou « meute ».
static var essai := ""
var temps := 0.0
var _dehors := 0.0
var _salles: Array[Salle] = []
@onready var joueur: Joueur = $Joueur
@onready var hud: CanvasLayer = $HUD


func _ready() -> void:
	var direct := essai
	essai = ""
	if direct != "":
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
	_charger()
	if direct == "colosse":
		joueur.global_position = Vector3(205, 41.5, -92.5)
		joueur.reprise = joueur.global_position
		joueur.orienter(0.0)
		joueur.reset_physics_interpolation()
	elif direct != "":
		joueur.a_frein = true
		joueur.global_position = Vector3(-20, 1.5, 4) if direct == "raie" else Vector3(44, 2, 12)
		joueur.reprise = joueur.global_position
		joueur.orienter(1.57 if direct == "raie" else -1.57)
		joueur.reset_physics_interpolation()
		hud.dire("Accès direct, pour l'essai : Soren a déjà le Frein.", 4.0)
	_betes()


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
			if avec_pirates:
				_reveiller(s.code)
	_objectif()
	_sauver()


func _objectif() -> void:
	var t := "%s\nSalles : %d sur %d" % [salle.conseil if salle.conseil != "" else salle.nom, vues, _nombre(false)]
	if _nombre(true) > 0:
		t += "   Recoins : %d sur %d" % [secrets, _nombre(true)]
	hud.objectif(t)


func _reveiller(code: String) -> void:
	for a in $Pirates.get_children():
		if a is Apparition and a.salle == code:
			var e: Pirate = (FERRAILLEUR if a.ferrailleur else RODEUR).instantiate()
			e.position = a.global_position
			add_child(e)


func _pris(o: Objet) -> void:
	_pris_noms.append(String(o.name))
	match o.genre:
		Objet.Genre.FREIN:
			var m := int(temps) / 60
			joueur.message.emit(o.texte + "\nTrajet jusqu'ici : %d min %02d." % [m, int(temps) % 60], 9.0)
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
		"esquives": joueur.esquives_max, "resistance": joueur.resistance, "plaques": joueur.plaques,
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
	hud.dire("Partie reprise.", 2.5)
