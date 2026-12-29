extends CanvasLayer
## Textes de la visière et commandes tactiles.

var joueur: Joueur
var _msg := 0.0
var _voile := 0.0
## Vrai : l'écran devient noir et le reste, le temps de changer de zone.
var noir := false
var _retour := 0.0
var _objectif := ""
var _reste := INF
## La carte holographique, si l'on est dans une zone de la région.
var carte: CarteHolo


func _ready() -> void:
	joueur = get_parent().get_node("Joueur")
	$Visiere.joueur = joueur
	$Choc.suivre(joueur, $Visiere)
	# la buée et l'eau : sous tout le reste de la visière
	var h := Haleine.new()
	h.name = "Haleine"
	h.joueur = joueur
	add_child(h)
	move_child(h, 0)
	$Tactile.joueur = joueur
	joueur.mort.connect(func(): _voile = 1.0)
	if CarteHolo.connue(get_parent()):
		carte = CarteHolo.new()
		carte.name = "Carte"
		carte.region = get_parent()
		add_child(carte)
	if DisplayServer.is_touchscreen_available():
		$Energie.anchor_top = 0.04
		$Energie.anchor_bottom = 0.04


## Bouton Retour du téléphone : deux appuis ramènent à l'écran de départ.
func _notification(quoi: int) -> void:
	if quoi != NOTIFICATION_WM_GO_BACK_REQUEST:
		return
	if carte and carte.ouverte:
		carte.fermer()
		return
	if _retour > 0.0:
		Engine.time_scale = 1.0
		get_tree().change_scene_to_file.call_deferred("res://scenes/titre.tscn")
	else:
		_retour = 3.0
		dire("Appuie encore sur Retour pour revenir au menu.", 3.0)


func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("carte"):
		ouvrir_carte()


func ouvrir_carte() -> void:
	if carte == null or noir:
		return
	$Tactile.relacher_tout()
	carte.ouvrir()


func dire(t: String, duree := 3.5) -> void:
	$Message.text = t
	_msg = duree


## duree : 0 pour qu'il reste ; sinon il s'efface tout seul.
func objectif(t: String, duree := 0.0) -> void:
	_objectif = t
	_reste = duree if duree > 0.0 else INF
	var r := get_parent() as Region
	if r and r.discret() and duree <= 0.0:
		# la visière se tait : même une consigne ne reste que quelques secondes. Le scan la redonne.
		_reste = 7.0 if t != "" else 0.0


func _process(dt: float) -> void:
	_msg -= dt
	_retour -= dt
	_voile = minf(1.0, _voile + dt * 1.8) if noir else maxf(0.0, _voile - dt * 2.4)
	$Message.modulate.a = clampf(_msg * 4.0, 0.0, 1.0)
	# en mode scan, la visière redonne le conseil de la salle ; sinon un rappel s'efface de lui-même
	_reste -= dt
	var efface := _reste <= 0.0
	var r := get_parent() as Region
	var t := _objectif
	if efface and joueur.scan and r:
		t = _objectif if r.discret() and _objectif != "" else r.conseil()
	if $Objectif.text != t:
		$Objectif.text = t
	$Objectif.modulate.a = 1.0 if not efface or joueur.scan else maxf(0.0, 1.0 + _reste * 1.5)
	$Voile.color.a = _voile
	$Energie.text = "%d  Énergie" % maxi(0, ceili(joueur.energie))
