class_name Mouvements
extends Resource
## Les mouvements d'un pirate, image par image. Fabriqués par outils/mouvements/adapter.py puis ranger.gd.
## clips[nom] = { n, boucle, vit (m/s au sol), q (os après os), h (décalage du bassin), r (avancée au sol) }

@export var ips := 30.0
@export var clips := {}
## Bouche de l'arme et pointe de la lame, depuis leur main, dans les axes du modèle.
@export var bouche := Vector3.ZERO
@export var lame := Vector3.ZERO
