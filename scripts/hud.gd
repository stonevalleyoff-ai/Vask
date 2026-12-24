extends CanvasLayer
## Textes de la visière et commandes tactiles.

var joueur: Joueur
var _msg := 0.0
var _voile := 0.0
var _choc := 0.0


func _ready() -> void:
	joueur = get_parent().get_node("Joueur")
	$Visiere.joueur = joueur
	$Tactile.joueur = joueur
	joueur.mort.connect(func(): _voile = 1.0)
	if DisplayServer.is_touchscreen_available():
		for n in [$Energie, $Vitesse]:
			n.anchor_top = 0.04
			n.anchor_bottom = 0.04


func dire(t: String, duree := 3.5) -> void:
	$Message.text = t
	_msg = duree


func objectif(t: String) -> void:
	$Objectif.text = t


func _process(dt: float) -> void:
	_msg -= dt
	_voile = maxf(0.0, _voile - dt * 2.4)
	$Message.modulate.a = clampf(_msg * 4.0, 0.0, 1.0)
	$Voile.color.a = _voile
	$Choc.modulate.a = clampf(joueur.invulnerable - 0.35, 0.0, 0.35) * 2.2 if joueur.invulnerable < 0.75 else 0.0
	$Energie.text = "%d  Énergie" % maxi(0, ceili(joueur.energie))
	$Vitesse.text = "%d  km/h" % joueur.vitesse_kmh()
