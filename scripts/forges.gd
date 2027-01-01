class_name Forges
extends Canyon
## Les Forges du soir, sous la Cité muette : une salle d'essai pour l'ambiance. La fournaise gronde, et très loin, des marteaux battent encore tout seuls.
## Le décor vient de outils/forges.py. On n'y entre que depuis l'écran de départ : ce n'est pas encore dans l'aventure.
var _marteau := 5.0


func _fond() -> Array:
	return ["fournaise", -13.0]


func _process(dt: float) -> void:
	_marteau -= dt
	if _marteau < 0.0:
		# une machine, pas une bête : toujours le même temps entre deux coups
		_marteau = 7.5
		Sons.jouer("marteau_loin", -21.0, 1.0)
