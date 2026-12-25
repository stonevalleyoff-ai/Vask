@tool
class_name Salle
extends Marker3D
## Une salle de la carte : son volume, et l'endroit où l'on reprend après une chute.

@export var code := ""
@export var nom := ""
@export var taille := Vector3(10, 10, 10)
@export var depart := Vector3.ZERO
@export var lacet := 0.0
## En dessous de cette hauteur, on revient au départ de la salle.
@export var fond := -12.0
@export_multiline var conseil := ""
## Recoin caché : compté à part, et prioritaire sur la salle qui l'entoure.
@export var secret := false
var vue := false


func contient(p: Vector3, marge := 0.0) -> bool:
	var d := (p - global_position).abs() - taille / 2.0
	return d.x < marge and d.y < marge and d.z < marge
