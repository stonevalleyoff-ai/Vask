extends Control
## Écran de départ : choix de la zone à essayer, et mise à jour de l'appli.

@onready var maj: Maj = $Maj
@onready var bouton: Button = $Boite/MiseAJour
@onready var etat: Label = $Boite/Etat


func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	Input.emulate_mouse_from_touch = true
	$Boite/Region.pressed.connect(_jouer)
	$Boite/Autres/Intro.pressed.connect(func(): Intro.nouvelle_partie = false; _aller("res://scenes/bord.tscn"))
	$Boite/Combats/Colosse.pressed.connect(func(): Region.essai = "colosse"; _aller("res://scenes/region/dunes_region.tscn"))
	$Boite/Combats/Arene.pressed.connect(func(): Region.essai = "arene"; _aller("res://scenes/region/arene.tscn"))
	$Boite/Betes/Grottes.pressed.connect(func(): Region.essai = "grottes"; _aller("res://scenes/region/grottes.tscn"))
	$Boite/Combats/Tympane.pressed.connect(func(): Region.essai = "tympane"; _aller("res://scenes/region/grottes.tscn"))
	for b in ["Aqueduc", "Citerne"]:
		$Boite/Betes.get_node(b).pressed.connect(func(): Region.essai = b.to_lower(); _aller("res://scenes/region/aqueduc.tscn"))
	for b in ["Betes/Temple", "Betes/Hall", "Combats/Gardien"]:
		$Boite.get_node(b).pressed.connect(func(): Region.essai = b.get_file().to_lower(); _aller("res://scenes/region/temple.tscn"))
	for b in ["Raie", "Meute"]:
		$Boite/Betes.get_node(b).pressed.connect(func(): Region.essai = b.to_lower(); _aller("res://scenes/region/dunes_region.tscn"))
	for b in ["Autres/Descente", "Autres/Camp", "Combats/Chef"]:
		$Boite.get_node(b).pressed.connect(func(): Region.essai = b.get_file().to_lower(); _aller("res://scenes/region/dunes_region.tscn"))
	$Boite/Autres/Essai.pressed.connect(_aller.bind("res://scenes/dunes.tscn"))
	# la cité, et un départ direct dans chacun de ses quartiers (le code d'une salle)
	$Boite/Combats/Agrippe.pressed.connect(func(): Cite.lieu = "agrippe"; Region.essai = "cite"; _aller("res://scenes/region/cite.tscn"))
	var lieux := {"Cite": "", "Jardins": "ci10", "Bassins": "ci11", "Sanctuaire": "ci12"}
	for b in lieux:
		$Boite/LesChutes.get_node(b).pressed.connect(func(): Cite.lieu = lieux[b]; Region.essai = "cite"; _aller("res://scenes/region/cite.tscn"))
	$Boite/Sommets/Chantier.pressed.connect(func(): Chantier.lieu = ""; Region.essai = "chantier"; _aller("res://scenes/region/chantier.tscn"))
	$Boite/Sommets/Nids.pressed.connect(func(): Nids.lieu = ""; Region.essai = "nids"; _aller("res://scenes/region/nids.tscn"))
	$Boite/Sommets/Grappin.pressed.connect(func(): Nids.lieu = "grappin"; Region.essai = "nids"; _aller("res://scenes/region/nids.tscn"))
	$Boite/Sommets/Vide.pressed.connect(func(): Region.essai = "vide"; _aller("res://scenes/region/vide.tscn"))
	$Boite/Sommets/Prise.pressed.connect(func(): Region.essai = "prise"; _aller("res://scenes/region/prise.tscn"))
	$Boite/Sommets/Trone.pressed.connect(func(): Trone.lieu = ""; Region.essai = "trone"; _aller("res://scenes/region/trone.tscn"))
	# le retour aux Dunes : la falaise du camp, et ce qu'il y a en haut
	var hauts := {"Falaise": "", "Observatoire": "haut", "Planetarium": "planetarium", "Seuil": "seuil"}
	for b in hauts:
		$Boite/LeRetour.get_node(b).pressed.connect(func(): Observatoire.lieu = hauts[b]; Region.essai = "observatoire"; _aller("res://scenes/region/observatoire.tscn"))
	var bas := {"Foret": "foret", "Gorge": "gorge", "Souffleuse": "bete"}
	for b in bas:
		$Boite/LeRetour.get_node(b).pressed.connect(func(): Profondeurs.lieu = bas[b]; Region.essai = "profondeurs"; _aller("res://scenes/region/profondeurs.tscn"))
	# la Cité muette : le nom d'une zone, puis celui d'un repère de son groupe Reprises
	var ville := {"Gare": ["gare", ""], "Faubourgs": ["faubourgs", ""], "Toits": ["faubourgs", "Toits"], "Marche": ["marche", ""], "Jeu": ["marche", "Jeu"], "Terrasse": ["marche", "Terrasse"]}
	for b in ville:
		$Boite/LaCite.get_node(b).pressed.connect(func(): Ville.lieu = ville[b][1]; Region.essai = ville[b][0]; _aller("res://scenes/region/%s.tscn" % ville[b][0]))
	var haute := {"Hauts": ["jardins", ""], "Conservatoire": ["conservatoire", ""], "Memoire": ["memoire", ""], "Doyenne": ["memoire", "Rotonde2"], "JardinsToits": ["jardins", "Jardins"], "Serre": ["jardins", "Serre"]}
	for b in haute:
		$Boite/LaVilleHaute.get_node(b).pressed.connect(func(): Ville.lieu = haute[b][1]; Region.essai = haute[b][0]; _aller("res://scenes/region/%s.tscn" % haute[b][0]))
	var fin := {"Avenue": ["cadran", ""], "Archives": ["archives", ""], "Voile": ["cadran", "Duel"], "Porte": ["grande_porte", ""], "Depart": ["grande_porte", "Porte"]}
	for b in fin:
		$Boite/LeCadran.get_node(b).pressed.connect(func(): Ville.lieu = fin[b][1]; Region.essai = fin[b][0]; _aller("res://scenes/region/%s.tscn" % fin[b][0]))
	var forges := {"Descente": ["forges", ""], "Halles": ["marteaux", ""], "Laminoir": ["marteaux", "Laminoir"], "Trempe": ["marteaux", "Trempe"], "Fleuve": ["fleuve", ""], "Canyon": ["fleuve", "Canyon"], "Base": ["repaire", ""], "Forage": ["forage", ""]}
	for b in forges:
		$Boite/LesForges.get_node(b).pressed.connect(func(): Forges.lieu = forges[b][1]; Region.essai = forges[b][0]; _aller("res://scenes/region/%s.tscn" % forges[b][0]))
	$Boite/Combats/Geant.pressed.connect(func(): Trone.lieu = "geant"; Region.essai = "trone"; _aller("res://scenes/region/trone.tscn"))
	$Boite/Combats/Boutefeu.pressed.connect(func(): Chantier.lieu = "boutefeu"; Region.essai = "chantier"; _aller("res://scenes/region/chantier.tscn"))
	$Boite/LesChutes/Chutes.pressed.connect(func(): Region.essai = "chutes"; _aller("res://scenes/region/chutes.tscn"))
	# les salles d'épreuve prennent la place des combats, le temps de choisir
	for p in Epreuve.POUVOIRS:
		var b: Button = $Boite/Autres/Epreuves.duplicate(0)
		b.name = p.capitalize()
		b.text = {"frein": "Frein", "portail": "Portail", "ancre": "Ancre", "memoire": "Mémoire", "echo": "Écho", "moteur": "Temps"}[p]
		b.pressed.connect(func(): Epreuve.retour = {}; _aller(Epreuve.scene(p)))
		$Boite/Salles.add_child(b)
	_onglets()
	$Boite/Autres/Epreuves.pressed.connect(func():
		$Boite/Salles.visible = not $Boite/Salles.visible
		$Boite/Combats.visible = not $Boite/Salles.visible)
	$Boite/Recommencer.visible = Region.existe()
	$Boite/Recommencer.pressed.connect(_recommencer)
	if Region.existe():
		$Boite/Region.text = "Continuer : %s" % Region.NOMS.get(Region.zone_reprise(), Region.NOMS.dunes)
	$Boite/Region.grab_focus()
	bouton.visible = OS.get_name() == "Android" or "maj" in OS.get_cmdline_user_args()
	bouton.pressed.connect(_toucher)
	maj.change.connect(_afficher)
	_afficher()
	if bouton.visible:
		maj.chercher()


## Les accès directs, rangés par région : une seule à la fois, avec de gros boutons.
const REGIONS := {
	"Les Dunes": ["Combats", "Betes", "Autres"],
	"Les Chutes": ["LesChutes", "Sommets", "Gardiens", "LeRetour"],
	"La Cité muette": ["LaCite", "LaVilleHaute", "LeCadran"],
	"Les Forges": ["LesForges"],
}
var _barre: HBoxContainer


func _onglets() -> void:
	var g := HBoxContainer.new()
	g.name = "Gardiens"
	g.add_theme_constant_override("separation", 12)
	$Boite.add_child(g)
	$Boite.move_child(g, $Boite/Sommets.get_index() + 1)
	for b in ["Agrippe", "Boutefeu", "Geant"]:
		$Boite/Combats.get_node(b).reparent(g, false)
	_barre = HBoxContainer.new()
	_barre.name = "Onglets"
	_barre.add_theme_constant_override("separation", 12)
	$Boite.add_child(_barre)
	$Boite.move_child(_barre, $Boite/Direct.get_index() + 1)
	for r in REGIONS:
		var b := Button.new()
		b.text = r
		b.custom_minimum_size = Vector2(0, 54)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.add_theme_font_size_override("font_size", 25)
		b.pressed.connect(_ouvrir_onglet.bind(r))
		_barre.add_child(b)
		for n in REGIONS[r]:
			for c in $Boite.get_node(n).get_children():
				(c as Button).custom_minimum_size.y = 58.0
	var z: String = Region.zone_reprise() if Region.existe() else "gare"
	_ouvrir_onglet("Les Dunes" if z in ["dunes", "grottes", "aqueduc", "temple", "arene"] else ("Les Chutes" if z in ["chutes", "cite", "chantier", "nids", "vide", "prise", "trone", "observatoire", "profondeurs"] else "La Cité muette"))


func _ouvrir_onglet(choix: String) -> void:
	$Boite/Salles.visible = false
	for r in REGIONS:
		for n in REGIONS[r]:
			$Boite.get_node(n).visible = r == choix
	for b: Button in _barre.get_children():
		b.add_theme_color_override("font_color", Color("f4e26a") if b.text == choix else Color("bfd9d9"))


func _jouer() -> void:
	if Region.existe():
		_aller(Region.scene_reprise())
	else:
		_commencer()


func _commencer() -> void:
	Intro.nouvelle_partie = true
	_aller("res://scenes/bord.tscn")


## Deux appuis, pour ne pas perdre une partie par erreur.
func _recommencer() -> void:
	if $Boite/Recommencer.text == "Recommencer au début":
		$Boite/Recommencer.text = "Tout effacer ? Appuie encore"
		return
	Region.effacer()
	_commencer()


func _notification(quoi: int) -> void:
	if quoi == NOTIFICATION_WM_GO_BACK_REQUEST:
		get_tree().quit()


func _process(_dt: float) -> void:
	if maj.etat == Maj.Etat.TELECHARGE:
		bouton.text = "Téléchargement : %d %%" % int(maj.progres() * 100.0)


func _afficher() -> void:
	var v := "Version %s" % Maj.version()
	bouton.disabled = maj.etat in [Maj.Etat.RECHERCHE, Maj.Etat.TELECHARGE]
	bouton.add_theme_color_override("font_color", Color("f4e26a") if maj.etat in [Maj.Etat.DISPONIBLE, Maj.Etat.PRETE] else Color("bfd9d9"))
	match maj.etat:
		Maj.Etat.REPOS:
			bouton.text = "Chercher une mise à jour"
			etat.text = v
		Maj.Etat.RECHERCHE:
			bouton.text = "Recherche d'une mise à jour..."
			etat.text = v
		Maj.Etat.A_JOUR:
			bouton.text = "Vask est à jour"
			etat.text = v
		Maj.Etat.DISPONIBLE:
			bouton.text = "Mettre à jour (%d Mo)" % roundi(maj.taille / 1048576.0)
			etat.text = "%s, la %s est prête. %s" % [v, maj.nouvelle, maj.notes]
		Maj.Etat.TELECHARGE:
			etat.text = "Garde Vask ouvert pendant le téléchargement."
		Maj.Etat.PRETE:
			bouton.text = "Installer la version %s" % maj.nouvelle
			etat.text = "Android va te demander de confirmer."
		Maj.Etat.ERREUR:
			bouton.text = "Réessayer la mise à jour"
			etat.text = maj.erreur


func _toucher() -> void:
	match maj.etat:
		Maj.Etat.DISPONIBLE:
			maj.telecharger()
		Maj.Etat.PRETE:
			maj.installer()
		_:
			maj.chercher()


func _aller(scene: String) -> void:
	for b in $Boite.find_children("*", "Button", true, false):
		b.disabled = true
	etat.text = "Chargement..."
	await get_tree().process_frame
	await get_tree().process_frame
	Input.emulate_mouse_from_touch = false
	get_tree().change_scene_to_file(scene)
