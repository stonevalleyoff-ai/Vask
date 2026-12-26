class_name Lumelin
extends MeshInstance3D
## Une méduse de l'air. Son vol est décidé par la troupe (lampions.gd).

var rayon_cible := 0.7


func _ready() -> void:
	add_to_group("scannables")


func centre() -> Vector3:
	return global_position


func fiche() -> Array:
	return ["lampion", "Lumelin", "Méduse de l'air. Elle se nourrit de poussière de verre et brille pour attirer les spores. Elle vient voir ce qui ne bouge pas."]
