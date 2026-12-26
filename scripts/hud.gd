extends CanvasLayer
## Textes de la visière et commandes tactiles.

var joueur: Joueur
var _msg := 0.0
var _voile := 0.0
## Vrai : l'écran devient noir et le reste, le temps de changer de zone.
var noir := false
var _choc := 0.0
var _retour := 0.0


func _ready() -> void:
	joueur = get_parent().get_node("Joueur")
	$Visiere.joueur = joueur
	$Tactile.joueur = joueur
	joueur.mort.connect(func(): _voile = 1.0)
	if DisplayServer.is_touchscreen_available():
		for n in [$Energie, $Vitesse]:
			n.anchor_top = 0.04
			n.anchor_bottom = 0.04


## Bouton Retour du téléphone : deux appuis ramènent à l'écran de départ.
func _notification(quoi: int) -> void:
	if quoi != NOTIFICATION_WM_GO_BACK_REQUEST:
		return
	if _retour > 0.0:
		Engine.time_scale = 1.0
		get_tree().change_scene_to_file.call_deferred("res://scenes/titre.tscn")
	else:
		_retour = 3.0
		dire("Appuie encore sur Retour pour revenir au menu.", 3.0)


func dire(t: String, duree := 3.5) -> void:
	$Message.text = t
	_msg = duree


func objectif(t: String) -> void:
	$Objectif.text = t


func _process(dt: float) -> void:
	_msg -= dt
	_retour -= dt
	_voile = minf(1.0, _voile + dt * 1.8) if noir else maxf(0.0, _voile - dt * 2.4)
	$Message.modulate.a = clampf(_msg * 4.0, 0.0, 1.0)
	$Voile.color.a = _voile
	$Choc.modulate.a = clampf(joueur.invulnerable - 0.35, 0.0, 0.35) * 2.2 if joueur.invulnerable < 0.75 else 0.0
	$Energie.text = "%d  Énergie" % maxi(0, ceili(joueur.energie))
	$Vitesse.text = "%d  km/h" % joueur.vitesse_kmh()
