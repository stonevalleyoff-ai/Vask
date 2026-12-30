class_name GrandVide
extends Canyon
## Le Grand Vide : tout y tombe sans fin, et l'on traverse sur ce qu'on fige. Le décor vient de outils/vide.py.


func _ready() -> void:
	var direct := essai == nom_zone
	super()
	if direct:
		joueur.bottes = true
		donner_ancre()
		joueur.donner_grappin()
