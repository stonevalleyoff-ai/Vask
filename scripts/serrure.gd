class_name Serrure
extends Node
## Ouvre une porte quand toutes ses sources (plaques, signes) sont actives en même temps.

@export var sources: Array[NodePath] = []
@export var porte: NodePath
@export var verrou := false           # vrai : une fois ouverte, elle le reste
var ouverte := false


func _physics_process(_dt: float) -> void:
	if ouverte and verrou:
		return
	var tout := true
	for s in sources:
		tout = tout and get_node(s).actif()
	var p: Bloc = get_node(porte)
	if tout and not ouverte:
		ouverte = true
		p.ouvrir()
		Sons.jouer("porte", -5.0, 1.1)
	elif not tout and ouverte:
		var j: Joueur = get_tree().get_first_node_in_group("joueur")
		if not Lisere.touche(j, p.global_position, p.taille, 0.1):
			ouverte = false
			p.fermer()
			Sons.jouer("presse", -9.0)
