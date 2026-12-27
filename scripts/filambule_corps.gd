extends AnimatableBody3D
## Le dos ou les pattes d'un filambule : ce que Soren touche, vise ou scanne.

var maitre: Node3D
var rayon_cible := 2.2


func centre() -> Vector3:
	return maitre.centre()


func fiche() -> Array:
	return maitre.fiche()


func toucher(_n: float, _p: Vector3) -> void:
	maitre.surpris()
