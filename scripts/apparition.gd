class_name Apparition
extends Marker3D
## Un pirate ou un drone attend ici. Il apparaît quand on entre dans la salle.

@export var salle := ""
@export_enum("rodeur", "ferrailleur", "guetteur", "crecelle", "cogneur") var genre := "rodeur"
