extends Control
## Écran de départ : choix de la zone à essayer, et mise à jour de l'appli.

@onready var maj: Maj = $Maj
@onready var bouton: Button = $Boite/MiseAJour
@onready var etat: Label = $Boite/Etat


func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	Input.emulate_mouse_from_touch = true
	$Boite/Region.pressed.connect(_aller.bind("res://scenes/region/dunes_region.tscn"))
	$Boite/Essai.pressed.connect(_aller.bind("res://scenes/dunes.tscn"))
	$Boite/Region.grab_focus()
	bouton.visible = OS.get_name() == "Android" or "maj" in OS.get_cmdline_user_args()
	bouton.pressed.connect(_toucher)
	maj.change.connect(_afficher)
	$Cle/Boite/Creer.pressed.connect(func(): OS.shell_open(Maj.PAGE_CLE))
	$Cle/Boite/Coller.pressed.connect(_coller)
	$Cle/Boite/Retour.pressed.connect(func(): $Cle.visible = false)
	_afficher()


func _process(_dt: float) -> void:
	if maj.etat == Maj.Etat.TELECHARGE:
		bouton.text = "Téléchargement : %d %%" % int(maj.progres() * 100.0)


func _afficher() -> void:
	var v := "Version %s" % Maj.version()
	bouton.disabled = maj.etat in [Maj.Etat.RECHERCHE, Maj.Etat.TELECHARGE]
	bouton.add_theme_color_override("font_color", Color("f4e26a") if maj.etat in [Maj.Etat.DISPONIBLE, Maj.Etat.PRETE] else Color("bfd9d9"))
	match maj.etat:
		Maj.Etat.SANS_CLE:
			bouton.text = "Activer les mises à jour"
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
		Maj.Etat.SANS_CLE:
			$Cle.visible = true
		Maj.Etat.DISPONIBLE:
			maj.telecharger()
		Maj.Etat.PRETE:
			maj.installer()
		Maj.Etat.ERREUR:
			if maj.erreur.contains("clé"):
				$Cle.visible = true
			else:
				maj.chercher()
		_:
			maj.chercher()


func _coller() -> void:
	if maj.retenir(DisplayServer.clipboard_get()):
		$Cle.visible = false
		$Cle/Boite/Avis.text = ""
	else:
		$Cle/Boite/Avis.text = "Je ne trouve pas de clé dans le presse-papiers. Elle commence par github_pat_."


func _aller(scene: String) -> void:
	$Boite/Region.disabled = true
	$Boite/Essai.disabled = true
	etat.text = "Chargement..."
	await get_tree().process_frame
	await get_tree().process_frame
	Input.emulate_mouse_from_touch = false
	get_tree().change_scene_to_file(scene)
