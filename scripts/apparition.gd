class_name Apparition
extends Marker3D
## Un pirate ou un drone attend ici. Il apparaît quand on entre dans la salle.

@export var salle := ""
@export_enum("rodeur", "ferrailleur", "guetteur", "crecelle", "cogneur") var genre := "rodeur"
## Points de ronde, dans le monde. Vide : il garde son poste.
@export var ronde := PackedVector3Array()
## Guetteur en hauteur : il ne quitte pas sa place.
@export var fixe := false
## Son tempérament : il fixe son courage, et ce qu'il fait quand ça tourne mal.
@export_enum("gars", "bleu", "dur", "fou", "meneur") var caractere := "gars"
## Ce qu'il fait tant que tout est calme : garde, parle, ecoute, radio, bras_croises, appuye, repare, assis, dort, essouffle, rendu.
@export var activite := "garde"
## Il se cache derrière un bouclier de tôle, que seul le Percuteur casse.
@export var bouclier := false
## Surpris, il court d'abord prévenir les autres à cet endroit. Zéro : personne à prévenir.
@export var prevenir := Vector3.ZERO
