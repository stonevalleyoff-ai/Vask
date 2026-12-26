class_name CarteTactique
extends Resource
## Le terrain vu par les pirates : cases où l'on marche, et abris. Fabriqué par outils/carte.gd à partir de la scène.
## zones[i] = { nom, x, z, l, h, y, libre (octets : 1 on marche, 2 on saute par-dessus), abris (Array de { p, dir, bas, g, d }) }

@export var zones: Array[Dictionary] = []
