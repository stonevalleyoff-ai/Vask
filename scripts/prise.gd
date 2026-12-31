class_name PriseDEau
extends Canyon
## La prise d'eau : ici l'eau court encore, parce que l'aqueduc des Dunes l'appelle. L'Ancre fige le courant. Le décor vient de outils/prise.py.

## Ce qu'on ne peut voir de nulle part dans une salle, on ne le dessine pas. Liste calculée par des lignes de vue
## (outils/cachables.gd, à relancer si la roche ou les machines changent) : une liste faite à la main laissait des trous sur le ciel.
const CACHES := {
	"pe0": ["PE3_Puits/Manege", "PE6_Bouche/Noria", "Habits/fixe_tobo_0", "Habits/fixe_tobo_1", "Habits/fixe_tobo_2", "Habits/fixe_tobo_3", "Habits/fixe_bouche", "Habits/fixe_bords_tobo_1", "Habits/fixe_bords_tobo_2", "Habits/fixe_bords_tobo_3", "Habits/fixe_bords_tobo_0"],
	"pe1": ["PE6_Bouche/Noria", "Habits/fixe_tobo_0", "Habits/fixe_tobo_1", "Habits/fixe_tobo_3", "Habits/fixe_bouche", "Habits/fixe_bords_tobo_1", "Habits/fixe_bords_tobo_2", "Habits/fixe_bords_tobo_3", "Habits/fixe_bords_tobo_0"],
	"pe2": ["Roche_1", "Habits/fixe_tobo_1", "Habits/fixe_tobo_3", "Habits/fixe_bouche", "Habits/fixe_bords_tobo_1", "Habits/fixe_bords_tobo_2", "Habits/fixe_bords_tobo_3"],
	"pe3": ["Roche_1", "PE6_Bouche/Noria", "Habits/grand_vanne", "Habits/fixe_tobo_2", "Habits/fixe_tobo_3", "Habits/fixe_bouche", "Habits/fixe_bords_tobo_2", "Habits/fixe_bords_tobo_3", "Habits/fixe_bords_tobo_0"],
	"pe5": ["Roche_2", "Roche_3", "Roche_4", "PE3_Puits/Roue", "PE3_Puits/Manege", "Habits/fixe_conduite", "Habits/grand_vanne", "Habits/grand_puits", "Habits/fixe_arches", "Habits/fixe_tobo_0", "Habits/fixe_tobo_1", "Habits/fixe_tobo_3", "Habits/grand_pompe", "Habits/fixe_bords", "Habits/fixe_bords_tobo_1", "Habits/fixe_bords_tobo_2", "Habits/fixe_bords_tobo_0", "Habits/fixe_bords_conduite", "Flore"],
	"pe6": ["PE3_Puits/Manege", "PE6_Bouche/Noria", "Habits/fixe_tobo_0", "Habits/fixe_tobo_1", "Habits/fixe_tobo_2", "Habits/fixe_tobo_3", "Habits/fixe_bouche", "Habits/fixe_bords_tobo_1", "Habits/fixe_bords_tobo_2", "Habits/fixe_bords_tobo_3", "Habits/fixe_bords_tobo_0"],
	"pe7": ["Roche_1", "Habits/grand_vanne", "Habits/fixe_tobo_1", "Habits/fixe_tobo_2", "Habits/fixe_tobo_3", "Habits/fixe_bouche", "Habits/fixe_bords_tobo_1", "Habits/fixe_bords_tobo_2", "Habits/fixe_bords_tobo_3", "Habits/fixe_bords_tobo_0"],
	"pe8": ["Roche_0", "Roche_1", "PE3_Puits/Roue", "PE3_Puits/Manege", "PE6_Bouche/Noria", "Habits/fixe_conduite", "Habits/grand_vanne", "Habits/grand_puits", "Habits/fixe_arches", "Habits/fixe_tobo_0", "Habits/fixe_bouche", "Habits/grand_pompe", "Habits/fixe_bords", "Habits/fixe_bords_tobo_0", "Habits/fixe_bords_conduite"],
}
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
	for q in CACHES.get(s.code, []):
		var n := get_node_or_null(NodePath(q)) as Node3D
		if n:
			n.visible = false
			_caches.append(n)
