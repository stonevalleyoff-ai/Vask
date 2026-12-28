class_name PlanMonde
extends Resource
## La forme de chaque salle de la région, pour la carte. Fabriqué par outils/plan.py et rangé par outils/plan_range.gd.

## { code, nom, zone, secret, centre, bas, haut, faces (ArrayMesh), traits (ArrayMesh) }
@export var salles: Array[Dictionary] = []
## { a, b (codes des deux salles), p } : là où l'on passe de l'une à l'autre.
@export var passages: Array[Dictionary] = []
## { a, b, haut, bas, porte } : ce qui relie deux zones. porte : la clé de la porte coulissante, s'il y en a une.
@export var liaisons: Array[Dictionary] = []
