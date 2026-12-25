class_name Apparition
extends Marker3D
## Un pirate ou un drone attend ici. Il apparaît quand on entre dans la salle.

@export var salle := ""
@export_enum("rodeur", "ferrailleur", "guetteur", "crecelle", "cogneur") var genre := "rodeur"
## Points de ronde, dans le monde. Vide : il garde son poste.
@export var ronde := PackedVector3Array()
## Guetteur en hauteur : il ne quitte pas sa place.
@export var fixe := false
