class_name Region
extends Node3D
## Région des Dunes de verre : suit la salle où l'on se trouve, les reprises, les pirates et les objets.

# load et non preload : ces scènes et ces scripts se citent en rond, et le premier lu se retrouverait sans son script
var RODEUR: PackedScene = load("res://scenes/rodeur.tscn")
var OBJET: PackedScene = load("res://scenes/region/objet.tscn")
var FERRAILLEUR: PackedScene = load("res://scenes/ferrailleur.tscn")

@export var avec_pirates := true
## Nom du fichier de sauvegarde. Vide : rien n'est gardé.
@export var sauvegarde := "dunes"
## Les zones chargées à part. Une seule partie les relie : même fichier, même équipement.
const SCENES := {"dunes": "res://scenes/region/dunes_region.tscn", "grottes": "res://scenes/region/grottes.tscn", "aqueduc": "res://scenes/region/aqueduc.tscn",
	"temple": "res://scenes/region/temple.tscn", "arene": "res://scenes/region/arene.tscn", "chutes": "res://scenes/region/chutes.tscn", "terrasses": "res://scenes/region/terrasses.tscn", "bassins": "res://scenes/region/bassins.tscn", "sanctuaire": "res://scenes/region/sanctuaire.tscn", "cite": "res://scenes/region/cite.tscn",
	"chantier": "res://scenes/region/chantier.tscn",
	"nids": "res://scenes/region/nids.tscn",
	"vide": "res://scenes/region/vide.tscn",
	"prise": "res://scenes/region/prise.tscn",
	"trone": "res://scenes/region/trone.tscn",
	"profondeurs": "res://scenes/region/profondeurs.tscn",
	"observatoire": "res://scenes/region/observatoire.tscn",
	"gare": "res://scenes/region/gare.tscn", "faubourgs": "res://scenes/region/faubourgs.tscn", "marche": "res://scenes/region/marche.tscn",
	"jardins": "res://scenes/region/jardins.tscn", "conservatoire": "res://scenes/region/conservatoire.tscn", "memoire": "res://scenes/region/memoire.tscn", "cadran": "res://scenes/region/cadran.tscn", "archives": "res://scenes/region/archives.tscn", "grande_porte": "res://scenes/region/grande_porte.tscn",
	"forges": "res://scenes/region/forges.tscn", "marteaux": "res://scenes/region/marteaux.tscn", "fleuve": "res://scenes/region/fleuve.tscn", "repaire": "res://scenes/region/repaire.tscn", "forage": "res://scenes/region/forage.tscn", "plafonds": "res://scenes/region/plafonds.tscn"}
const NOMS := {"dunes": "les Dunes de verre", "grottes": "les grottes", "aqueduc": "l'aqueduc", "temple": "le temple", "arene": "l'arène", "chutes": "le Défilé de l'ouest", "terrasses": "les Terrasses", "bassins": "les Bassins du bas", "sanctuaire": "le sanctuaire de l'Ancre", "cite": "la cité suspendue", "chantier": "le chantier du Boutefeu", "nids": "les Nids", "vide": "le Grand Vide", "prise": "la prise d'eau", "trone": "le Trône du Géant", "observatoire": "l'Observatoire brisé", "profondeurs": "les Profondeurs", "gare": "la Gare des Seuils", "faubourgs": "les Faubourgs bas", "marche": "le Marché couvert", "jardins": "les Hauts quartiers", "conservatoire": "le Conservatoire des voix", "memoire": "le temple de la Mémoire", "cadran": "la place du Cadran", "archives": "les Archives", "grande_porte": "la Grande Porte", "forges": "la Descente", "marteaux": "les Halles des marteaux", "fleuve": "le Fleuve de braise", "repaire": "la base de la Main Noire", "forage": "le Grand forage", "plafonds": "les Plafonds"}
var zone := "dunes"
## Rempli quand Soren passe d'une zone à l'autre : l'état de la partie et la façon d'arriver.
static var passage := {}
var en_route := false
## La porte ouverte sur la zone d'à côté, s'il y en a une (voir Voisinage).
var seuil: Porte
## Air et lampe des souterrains.
var _env: Environment
var _lampe: Lampe
var _air := ""
var salle: Salle
var vues := 0
var secrets := 0
var eclats := 0
## L'Ancre, prise au sanctuaire des Chutes : la zone pose alors son nœud à côté de Soren.
var ancre := false
## Le Passage, pris à l'Observatoire : le canon tire des blocs sur la pierre claire, et les Seuils se réveillent.
var portail := false
## La Mémoire : elle rejoue le passé d'un lieu (voir LieuMemoire).
var memoire := false
## Soren comprend la langue des Oumé.
var langue := false
var mots := 0
var _pris_noms: Array = []
var colosse_battu := false
var raie_battue := false
var chef_battu := false
var tympane_battue := false
var forage := false               # le puits du forage est ouvert
var montecharge := false          # le monte-charge oumé est réparé
## Les indices déjà lus (empreinte du texte), et les salles vues avant que la partie ne les retienne.
var _lus: Array = []
var _vues_avant: Array = []
var _salle_neuve := true
var fiches: Array = []            # ce que le scan a appris
var eau := false                  # l'eau est revenue dans l'aqueduc
var eau_vers := 0                 # où le partiteur l'envoie : 0 citerne, 1 roue, 2 puits
var puits := false                # Soren a remonté le puits sec : il sert dans les deux sens
var faits: Array = []             # ce qui n'arrive qu'une fois : embuscade, gardien, grande porte...
var _vues_ailleurs: Array = []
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


## Avant que les pièces de la zone se préparent : elles ont besoin de savoir ce qui est déjà arrivé.
func _enter_tree() -> void:
	if essai != "" or sans_partie:
		return
	if not passage.is_empty():
		faits = passage.etat.get("faits", [])
		_pris_noms = passage.etat.get("objets", [])
		return
	var c := ConfigFile.new()
	if sauvegarde != "" and c.load(chemin(sauvegarde)) == OK:
		faits = c.get_value("partie", "faits", [])
		_pris_noms = c.get_value("partie", "objets", [])


func _ready() -> void:
	var direct := essai
	essai = ""
	var debout := not reveil
	reveil = false
	var revu := sans_partie
	sans_partie = false
	if direct != "" or revu:
		sauvegarde = ""
	var venu := passage
	passage = {}
	if not venu.is_empty():
		sauvegarde = venu.sauvegarde
	if not joueur.message.is_connected(hud.dire):
		joueur.message.connect(hud.dire)
	_recevoir_hud()
	_env = $Environnement.environment.duplicate()
	$Environnement.environment = _env
	_sien = _air_ici()
	if venu.has("porte"):
		_prendre_air(venu.porte)
	else:
		Voisinage.de(self).active = self
		_sonner()
	var normales: Array[Salle] = []
	for s in $Salles.get_children():
		if s.secret:
			_salles.append(s)
		else:
			normales.append(s)
	_salles.append_array(normales)
	for o in $Objets.get_children():
		o.pris.connect(_pris)
	if not venu.has("porte"):
		joueur.orienter(normales[0].lacet)
	add_child(Cassables.new())
	Regard.poser(self)
	if discret():
		add_child(Solitude.new())
	_butin = butin
	butin = []
	if venu.is_empty():
		_charger()
	else:
		_appliquer(venu.etat)
		joueur.energie = venu.energie
		if not venu.has("porte"):
			_arriver(venu.entree)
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
	if zone == "dunes" and ancre and joueur.grappin:
		add_child(RetourCamp.new())


## Soren vient d'une autre zone. entree : « chute », « monte-charge »...
func _arriver(entree: String) -> void:
	if entree == "monte-charge" and has_node("E2_Soute/MonteCharge"):
		joueur.global_position = $E2_Soute/MonteCharge.global_position + Vector3(0, 0.5, 0)
		joueur.reset_physics_interpolation()
	elif entree == "puits" and has_node("D1_DuneDuTemple/Margelle"):
		joueur.global_position = $D1_DuneDuTemple/Margelle.arrivee()
		joueur.orienter(PI / 2.0)
		joueur.reset_physics_interpolation()
	elif entree == "observatoire" and has_node("K8_Falaise"):
		joueur.global_position = Vector3(322.5, 0.25, -178.6)
		joueur.reprise = joueur.global_position
		joueur.orienter(PI)
		joueur.reset_physics_interpolation()
	elif entree == "forage" and has_node("TrappeForage"):
		joueur.global_position = $TrappeForage.arrivee()
		joueur.reprise = joueur.global_position
		joueur.orienter(-PI / 2.0)
		joueur.reset_physics_interpolation()
		if not fait("fo_sorti"):
			faire("fo_sorti")
			hud.dire.call_deferred("Le ciel. Après tout ce noir, il a l'air trop grand.", 5.0)
	elif entree == "profondeurs" and has_node("G5_Cascade"):
		joueur.global_position = Vector3(204, -63.6, -70)
		joueur.reprise = joueur.global_position
		joueur.orienter(PI)
		joueur.reset_physics_interpolation()
	elif entree == "temple" and porte("grande"):
		joueur.global_position = Vector3(-114.5, 1.2, -112)
		joueur.orienter(-PI / 2.0)
		joueur.reset_physics_interpolation()


## Quitte la zone pour une autre. code : la salle où l'on arrive.
func aller(z: String, code: String, entree := "") -> void:
	if en_route:
		return
	en_route = true
	var d := _etat()
	d.zone = z
	d.salle = code
	if sauvegarde != "":
		_ecrire(d)
	passage = {"etat": d, "sauvegarde": sauvegarde, "entree": entree, "energie": joueur.energie}
	hud.noir = true
	ResourceLoader.load_threaded_request(SCENES[z])
	await get_tree().create_timer(0.75).timeout
	joueur.actif = false
	while ResourceLoader.load_threaded_get_status(SCENES[z]) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		await get_tree().process_frame
	get_tree().change_scene_to_packed(ResourceLoader.load_threaded_get(SCENES[z]))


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
	if en_route:
		return
	temps += dt
	_analyser(dt)
	_montrer()
	var p := joueur.global_position
	if seuil:
		# la porte est ouverte : tant qu'il n'est pas passé, il n'est pas encore ici
		if seuil.profondeur(p) < 0.35:
			_dehors = 0.0
			return
		if not _franchie:
			_franchir()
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
			avaler()
		else:
			joueur.reapparaitre("Rien par ici pour l'instant.")


## Tombé dans le vide : ça coûte un peu d'énergie, et on reprend au dernier endroit sûr.
var avale := false                    # vrai le temps de cette reprise : ce n'est pas une mort
func avaler() -> void:
	joueur.energie = maxf(1.0, joueur.energie - 8.0)
	avale = true
	joueur.reapparaitre("")
	avale = false


# --- scan : garder une bête dans le viseur ouvre sa fiche ------------------------
var scan_cible: Node3D = null
var scan_avance := 0.0
var scan_nom := ""
var _scan_repos := {}


func _analyser(dt: float) -> void:
	if not joueur.scan or not joueur.actif:
		scan_cible = null
		scan_avance = 0.0
		return
	var c := joueur.camera
	var mieux: Node3D = null
	var ecart := 9.0
	for n in get_tree().get_nodes_in_group("scannables"):
		if not n.is_visible_in_tree():
			continue
		var f: Array = n.fiche()
		if f.is_empty() or temps < float(_scan_repos.get(f[0], -1.0)):
			continue
		var d: Vector3 = n.centre() - c.global_position
		var l := d.length()
		var a := d.angle_to(-c.global_basis.z)
		if l > 48.0 or a > 0.13 + 1.4 / maxf(l, 2.0) or a > ecart:
			continue
		var r := joueur._rayon(c.global_position, c.global_position + d * maxf(0.0, 1.0 - 2.6 / l))
		if not r.is_empty() and r.collider != n:
			continue
		ecart = a
		mieux = n
	if mieux != scan_cible:
		scan_cible = mieux
		scan_avance = 0.0
	if mieux == null:
		return
	var fi: Array = mieux.fiche()
	scan_nom = fi[1] if fi[0] in fiches else "Analyse..."
	if scan_avance == 0.0:
		Sons.jouer("bip", -14.0, 1.2)
	scan_avance += dt / 1.5
	if scan_avance < 1.0:
		return
	scan_avance = 0.0
	scan_cible = null
	var repos = mieux.get("repos_scan")
	_scan_repos[fi[0]] = temps + (repos if repos != null else 12.0)
	Sons.jouer("scan", -5.0, 1.15)
	var neuve: bool = not fi[0] in fiches
	hud.dire("%s%s\n%s" % [fi[1], "  (nouvelle fiche)" if neuve else "", fi[2]], 9.0)
	if neuve:
		fiches.append(fi[0])
		_sauver()
	if mieux.has_method("scannee"):
		mieux.scannee()


## Les cristaux sont accordés : le monte-charge relie les grottes à l'épave, pour toujours.
func reparer_montecharge() -> void:
	montecharge = true
	_sauver()


## Un événement est arrivé : il ne se reproduira pas dans cette partie.
func faire(n: String) -> void:
	if not n in faits:
		faits.append(n)
	_sauver()


func fait(n: String) -> bool:
	return n in faits


## Les salles où Soren est déjà entré, dans toutes les zones.
func salles_vues() -> Array:
	return _vues_ailleurs + _salles.filter(func(s): return s.vue).map(func(s): return s.code)


func _nombre(secret: bool) -> int:
	return _salles.filter(func(s): return s.secret == secret).size()


## Vrai la première fois qu'on lit ce texte dans la partie.
func a_lire(texte: String) -> bool:
	var cle := "%x" % texte.hash()
	if cle in _lus:
		return false
	_lus.append(cle)
	return salle == null or not salle.code in _vues_avant


# --- les portes : deux zones côte à côte (voir Voisinage et Porte) -----------------
## L'air d'une zone : ce qui se fond de l'une à l'autre, et ce qui bascule d'un coup, porte fermée.
const AIR_DOUX := ["fog_light_color", "fog_density", "fog_sky_affect", "ambient_light_color", "ambient_light_energy", "tonemap_exposure", "background_color"]
const AIR_FOND := ["background_mode", "sky"]
var _sien := {}
var _franchie := false
var _ambiant: Tween
var _soleils := {}


func porte(cle: String) -> Porte:
	for p in find_children("*", "Porte", true, false):
		if p.cle == cle:
			return p
	return null


## Vrai si la zone est à ciel ouvert.
func dehors() -> bool:
	return _sien.background_mode == Environment.BG_SKY


func _air_ici() -> Dictionary:
	var d := {"tonemap_mode": _env.tonemap_mode}
	for k in AIR_DOUX + AIR_FOND:
		d[k] = _env.get(k)
	return d


## Tout commence avec l'air de l'autre zone : rien ne doit changer à l'écran.
func _prendre_air(d: Dictionary) -> void:
	if d.background_mode == Environment.BG_SKY or not dehors():
		for k in AIR_FOND:
			_env.set(k, d[k])
	for k in AIR_DOUX:
		_env.set(k, d[k])
	# les deux rendus n'ont pas la même courbe : on rattrape l'écart, et il se fond avec le reste
	if d.tonemap_mode != _env.tonemap_mode:
		_env.tonemap_exposure = d.tonemap_exposure * (1.06 if _env.tonemap_mode == Environment.TONE_MAPPER_LINEAR else 0.95)


func _rendre_air(duree: float) -> void:
	if _ambiant:
		_ambiant.kill()
	var l := AIR_DOUX.filter(func(k): return _env.get(k) != _sien[k])
	if l.is_empty():
		return
	_ambiant = create_tween().set_parallel()
	for k in l:
		_ambiant.tween_property(_env, k, _sien[k], duree)


## L'air d'une salle : brouillard, densité, lumière ambiante. Sur le seuil, on attend d'être entré.
func _respirer(a: Array, duree: float) -> void:
	_sien.fog_light_color = a[0]
	_sien.background_color = (a[0] as Color).darkened(0.35)
	_sien.fog_density = a[1]
	if a.size() > 2:
		_sien.ambient_light_color = a[2]
	if seuil == null or _franchie:
		_rendre_air(duree)


## La porte commence à s'ouvrir. Si elle donne dehors, l'œil se fait déjà à la lumière.
func s_ouvrir(duree: float) -> void:
	if dehors():
		_rendre_air(duree * 1.2)


## Soren est passé.
func _franchir() -> void:
	_franchie = true
	Voisinage.de(self).franchir()
	_sonner()
	if _lampe == null and joueur.lampe:
		joueur.lampe.partir()
	_rendre_air(1.4)


## Est-il entré depuis que cette porte est ouverte ?
func passe() -> bool:
	return _franchie


## La porte s'est refermée derrière lui.
func installer() -> void:
	for k in AIR_FOND:
		_env.set(k, _sien[k])
	if not _franchie:
		_franchir()


## La zone passe la main : elle reste là, mais ne décide plus de rien.
func ceder() -> Dictionary:
	en_route = true
	_franchie = false
	set_process(false)
	set_physics_process(false)
	set_process_unhandled_input(false)
	var d := {"etat": _etat(), "sauvegarde": sauvegarde, "entree": "", "energie": joueur.energie, "porte": _air_ici()}
	d.etat.salle = ""
	d.etat.zone = zone
	_noeud_air = $Environnement
	remove_child(_noeud_air)
	return d


var _noeud_air: WorldEnvironment


## La porte s'est refermée sans que Soren passe : la zone reprend là où elle en était.
func reprendre(d: Dictionary) -> void:
	_prendre_air(d.porte)
	add_child(_noeud_air)
	_noeud_air = null
	en_route = false
	_franchie = true
	set_process(true)
	set_physics_process(true)
	_recevoir_hud()
	var e: Dictionary = d.etat
	var ici := _salles.map(func(q): return q.code)
	_vues_ailleurs = e.vues.filter(func(k): return not k in ici)
	temps = e.temps
	eclats = e.eclats
	mots = e.mots
	radio = e.radio
	chef_battu = e.chef
	raie_battue = e.raie
	colosse_battu = e.colosse
	forage = e.forage
	puits = e.puits
	if salle:
		joueur.reprise = salle.depart
		joueur.reprise_lacet = salle.lacet
		_salle_neuve = false
		_objectif()
		_sauver()
	for k in AIR_FOND:
		_env.set(k, _sien[k])
	_rendre_air(0.8)
	_sonner()
	if _lampe:
		_lampe.adopter(self)
	if _air != "":
		var a := _air
		_air = ""
		_voir(a)


func _exit_tree() -> void:
	if _noeud_air:
		_noeud_air.free()
	var v := Voisinage.de(self) if Voisinage.existe() else null
	if v and v.active == self:
		v.vider()
		Sons.ambiance.stream = Sons.boucle("ambiance")
		Sons.ambiance.volume_db = -19.0
		Sons.ambiance.play()


## Le fond sonore de la zone.
func _fond() -> Array:
	return ["ambiance", -19.0]


func _sonner() -> void:
	var f := _fond()
	var b := Sons.boucle(f[0])
	if Sons.ambiance.stream != b:
		Sons.ambiance.stream = b
		Sons.ambiance.play()
	create_tween().tween_property(Sons.ambiance, "volume_db", f[1], 0.8)


func _recevoir_hud() -> void:
	if hud.get("carte"):
		hud.carte.region = self


## Force des lumières du ciel de cette zone, de 0 à 1.
func eclairer(k: float) -> void:
	if _soleils.is_empty():
		for l in get_children():
			if l is DirectionalLight3D:
				_soleils[l] = l.light_energy
	for l: DirectionalLight3D in _soleils:
		l.light_energy = _soleils[l] * k
		l.visible = k > 0.01


# --- ce qu'on dessine : les salles visibles d'où l'on est -------------------------
var _vues: Vues
var _montrees := 0


## À chaque pas : on n'allume que les salles qu'on peut voir de là où se trouve la caméra.
func _montrer(defaut: Array = []) -> void:
	if _vues == null:
		return
	var c := get_viewport().get_camera_3d()
	var o := c.global_position if c else joueur.global_position + Vector3(0, 1.6, 0)
	if seuil:
		o = seuil.regard(o)
	var m := _vues.masque(o)
	if m == 0:
		# caméra dans la roche : on garde ce qu'on voyait
		m = _montrees
		for n in defaut:
			m |= _vues.bit(n)
	if m == _montrees:
		return
	_montrees = m
	for v in $Vues.get_children():
		v.visible = voit(v.name)
	_montrees_changees()


## Cette salle est-elle dessinée en ce moment ?
func voit(nom: String) -> bool:
	return _vues == null or _montrees & _vues.bit(nom) != 0


func _montrees_changees() -> void:
	pass


## Ce que fait encore une zone quand elle n'est plus qu'un décor derrière une porte ouverte.
func veiller() -> void:
	_montrer()


## Soren est dans cette partie du décor : son air, sa lampe. Les souterrains le remplissent.
func _voir(_code: String, _tout_de_suite := false) -> void:
	pass


func _entrer(s: Salle) -> void:
	# en reprenant une partie, le conseil de la salle où l'on se réveille s'affiche encore une fois
	_salle_neuve = not s.vue or salle == null
	salle = s
	joueur.reprise = s.depart
	joueur.reprise_lacet = s.lacet
	if not s.vue:
		s.vue = true
		if hud.get("carte"):
			hud.carte.neuve = true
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


## Vrai : la zone joue la solitude. La visière ne dit rien d'elle-même (le conseil et les comptes ne viennent qu'au scan
## ou sur la carte), et le lieu se tait pour laisser entendre Soren (voir Solitude). Pour l'instant, les grottes seulement.
func discret() -> bool:
	return false


func _objectif() -> void:
	if discret():
		hud.objectif("")
		return
	# déjà vue : on rappelle seulement où l'on est, et ça s'efface. Le conseil revient en mode scan.
	if _salle_neuve:
		hud.objectif(conseil())
	else:
		hud.objectif(salle.nom + _compte(), 4.0)


func _compte() -> String:
	var t := "\nSalles : %d sur %d" % [vues, _nombre(false)]
	if _nombre(true) > 0:
		t += "   Recoins : %d sur %d" % [secrets, _nombre(true)]
	return t


func conseil() -> String:
	return "" if salle == null else (salle.conseil if salle.conseil != "" else salle.nom) + _compte()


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
		e.caractere = a.caractere
		e.activite = a.activite
		e.prevenir = a.prevenir
		e.bouclier = a.bouclier
		e.palier = Pirate.PALIERS.get(a.salle.left(1), 1.0)
		Escouade.de(self, a.salle).ajouter(e)
	add_child(e)
	return e


## Un messager arrive dans une salle : ceux qui y vivent sont là, et prévenus. Rend leur bande.
func prevenir_salle(p: Vector3) -> Escouade:
	for a in $Pirates.get_children():
		if a is Apparition and a.genre in ["rodeur", "ferrailleur"] and a.global_position.distance_to(p) < 9.0:
			_reveiller(a.salle)
			return Escouade.de(self, a.salle)
	return null


## Renfort appelé par une alarme.
func renfort(genre: String, p: Vector3) -> Node3D:
	var a := Apparition.new()
	a.salle = salle.code if salle else ""
	a.caractere = "dur" if randf() < 0.5 else "gars"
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
	if has_node("CourDuGuet/PorteCamp"):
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
		Objet.Genre.VOILE:
			faire("voile")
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
	if sauvegarde == "" or salle == null or en_route:
		return
	_ecrire(_etat())


func _ecrire(d: Dictionary) -> void:
	var c := ConfigFile.new()
	for k in d:
		c.set_value("partie", k, d[k])
	c.save(chemin(sauvegarde))


func _etat() -> Dictionary:
	return {
		"zone": zone, "salle": salle.code if salle else "", "temps": temps, "objets": _pris_noms, "eclats": eclats, "mots": mots,
		"vues": salles_vues(),
		"energie_max": joueur.energie_max, "frein": joueur.a_frein, "colosse": colosse_battu, "raie": raie_battue, "part_charge": joueur.temps_charge / Joueur.TEMPS_CHARGE,
		"esquives": joueur.esquives_max, "resistance": joueur.resistance, "plaques": joueur.plaques, "bottes": joueur.bottes, "ouverts": _ouverts, "eclats_arme": joueur.a_eclats, "percuteur": joueur.a_percuteur, "ricochet": joueur.a_ricochet, "impulsion": joueur.a_impulsion, "blindage": joueur.a_blindage, "fusion": joueur.a_fusion, "grappin": joueur.grappin != null, "semelles": joueur.semelles != null, "aimant": joueur.aimant, "radio": radio, "chef": chef_battu, "butin": _butin, "secours": joueur.secours,
		"forage": forage, "montecharge": montecharge, "fiches": fiches, "ecoute": joueur.ecoute, "tympane": tympane_battue, "eau": eau, "eau_vers": eau_vers, "puits": puits, "gourde": joueur.gourde, "doublure": joueur.doublure, "trempe": joueur.trempe, "ancre": ancre, "portail": portail, "memoire": memoire, "langue": langue, "lus": _lus, "vues_avant": _vues_avant, "faits": faits,
	}


## La scène où reprendre la partie.
static func scene_reprise(n := "dunes") -> String:
	return SCENES.get(zone_reprise(n), SCENES.dunes)


static func zone_reprise(n := "dunes") -> String:
	var c := ConfigFile.new()
	var z: String = c.get_value("partie", "zone", "dunes") if c.load(chemin(n)) == OK else "dunes"
	# ces trois salles ont été refondues dans la cité suspendue
	return "cite" if z in ["terrasses", "bassins", "sanctuaire"] else z


## Soren a l'Ancre : son nœud vient à côté de lui, et le bouton du second pouvoir apparaît.
func donner_ancre() -> void:
	ancre = true
	if joueur.outil == null and not has_node("Ancre"):
		var a := Ancre.new()
		a.name = "Ancre"
		add_child(a)


## Soren a le Passage : le nœud des portails vient à côté de lui. Même bouton que l'Ancre : c'est la pierre claire dans le viseur qui décide.
func donner_portail() -> void:
	portail = true
	if joueur.portails == null and not has_node("Portails"):
		var p := Portails.new()
		p.name = "Portails"
		add_child(p)


## La Mémoire s'ouvre ou se referme : chaque région peut changer de lumière.
func epoque(_passe: bool, _ou: Vector3) -> void:
	pass


## Soren a la Mémoire. Même bouton que l'Ancre : c'est l'endroit où l'on se tient qui décide.
func donner_memoire() -> void:
	memoire = true
	if not has_node("Memoire"):
		var m := Memoire.new()
		m.name = "Memoire"
		add_child(m)


func _charger() -> void:
	var c := ConfigFile.new()
	if sauvegarde == "" or c.load(chemin(sauvegarde)) != OK:
		return
	var d := {}
	for k in c.get_section_keys("partie"):
		d[k] = c.get_value("partie", k)
	_appliquer(d)
	hud.dire("Partie reprise.", 2.5)


func _appliquer(d: Dictionary) -> void:
	var codes: Array = d.get("vues", [])
	var ici := _salles.map(func(s): return s.code)
	_vues_ailleurs = codes.filter(func(k): return not k in ici)
	for s in _salles:
		if s.code in codes:
			s.vue = true
			if s.secret:
				secrets += 1
			else:
				vues += 1
		if s.code == d.get("salle", ""):
			joueur.global_position = s.depart
			joueur.reset_physics_interpolation()
			joueur.reprise = s.depart
			joueur.orienter(s.lacet)
	_pris_noms = d.get("objets", [])
	for o in $Objets.get_children():
		if String(o.name) in _pris_noms:
			o.queue_free()
	temps = d.get("temps", 0.0)
	eclats = d.get("eclats", 0)
	mots = d.get("mots", 0)
	joueur.energie_max = d.get("energie_max", 100.0)
	joueur.energie = joueur.energie_max
	joueur.a_frein = d.get("frein", false)
	colosse_battu = d.get("colosse", false)
	raie_battue = d.get("raie", false)
	# partie quittée avant d'avoir ramassé la glande : elle est donnée
	if raie_battue:
		joueur.recharge_frein = Objet.RECHARGE_GLANDE
	if colosse_battu and has_node("Cour"):
		$Cour.deja_battu()
	# les parties d'avant gardaient le temps de charge en secondes, pour 0,75 au départ
	joueur.temps_charge = Joueur.TEMPS_CHARGE * float(d.get("part_charge", d.get("charge", 0.75) / 0.75))
	joueur.esquives_max = d.get("esquives", 1)
	joueur.resistance = d.get("resistance", 1.0)
	joueur.plaques = d.get("plaques", false)
	joueur.bottes = d.get("bottes", false)
	joueur.a_eclats = d.get("eclats_arme", false)
	joueur.a_percuteur = d.get("percuteur", false)
	joueur.a_impulsion = d.get("impulsion", false)
	joueur.a_blindage = d.get("blindage", false)
	joueur.a_fusion = d.get("fusion", false)
	if d.get("semelles", false):
		joueur.donner_semelles()
	if d.get("ricochet", false):
		joueur.donner_ricochet()
	if d.get("grappin", false):
		joueur.donner_grappin()
	joueur.aimant = d.get("aimant", joueur.aimant)
	radio = d.get("radio", false)
	_butin = d.get("butin", [])
	joueur.secours = d.get("secours", false)
	chef_battu = d.get("chef", false)
	# partie quittée avant d'avoir ramassé le module : il est donné
	if chef_battu:
		joueur.aimant = 13.0
	_ouverts = d.get("ouverts", [])
	forage = d.get("forage", false)
	montecharge = d.get("montecharge", false)
	fiches = d.get("fiches", [])
	_lus = d.get("lus", [])
	# partie commencée avant cette version : ce qui se trouve dans les salles déjà vues compte comme lu
	_vues_avant = d.get("vues_avant", [] if d.has("lus") else codes.duplicate())
	eau = d.get("eau", false)
	eau_vers = d.get("eau_vers", 0)
	puits = d.get("puits", false)
	faits = d.get("faits", [])
	joueur.gourde = d.get("gourde", false)
	joueur.doublure = d.get("doublure", false)
	joueur.trempe = d.get("trempe", false)
	ancre = d.get("ancre", false)
	if ancre:
		donner_ancre()
	if d.get("portail", false):
		donner_portail()
	langue = d.get("langue", false)
	if d.get("memoire", false):
		donner_memoire()
	# le scan audio se gagne sur la Tympane : une partie d'avant elle le rend. Quittée avant de l'avoir ramassé, il est donné
	tympane_battue = d.get("tympane", false)
	joueur.ecoute = tympane_battue
	if not tympane_battue:
		_pris_noms.erase("ScanAudio")
	for o in _ouverts:
		if has_node(o):
			ouvrir_raccourci(o)
	if joueur.bottes:
		_ouvrir_camp()
