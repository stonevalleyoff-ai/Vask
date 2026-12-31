class_name PriseDEau
extends Canyon
## La prise d'eau : ici l'eau court encore, parce que l'aqueduc des Dunes l'appelle. L'Ancre fige le courant. Le décor vient de outils/prise.py.

## Ce qu'on ne peut pas voir d'où l'on est, on ne le dessine pas. Des salles, puis ce qui disparaît quand Soren s'y trouve.
const CACHES := [
	[["pe0", "pe1", "pe2", "pe3", "pe6", "pe7"], ["Roche_5", "PE6_Bouche/Noria", "Habits/fixe_bouche", "Habits/fixe_tobo_2", "Habits/fixe_tobo_3", "Habits/fixe_bords_tobo_2", "Habits/fixe_bords_tobo_3"]],
	[["pe5"], ["Roche_0", "Roche_2", "Roche_3", "Roche_4", "Flore", "PE3_Puits/Roue", "PE3_Puits/Manege", "Habits/grand_puits", "Habits/fixe_conduite", "Habits/fixe_arches", "Habits/grand_pompe", "Habits/fixe_tobo_0", "Habits/fixe_tobo_1"]],
	[["pe4", "pe8"], ["Roche_0", "Habits/fixe_conduite", "Habits/grand_vanne", "Habits/menu_loge"]],
]
var _caches: Array[Node3D] = []


func _ready() -> void:
	var direct := essai == nom_zone
	super()
	if direct:
		joueur.bottes = true
		donner_ancre()


func _entrer(s: Salle) -> void:
	super(s)
	for n in _caches:
		n.visible = true
	_caches.clear()
	for c in CACHES:
		if s.code in c[0]:
			for q in c[1]:
				var n := get_node_or_null(NodePath(q)) as Node3D
				if n:
					n.visible = false
					_caches.append(n)
