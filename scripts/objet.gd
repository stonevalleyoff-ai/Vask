class_name Objet
extends Node3D
## Objet à ramasser. Son effet dépend du genre.

signal pris(o: Objet)

enum Genre { RESERVE, FREIN, CHARGE, AIMANT, MOT, CLE }
const COULEURS := [Color("ff7f73"), Color("8fe9ff"), Color("c9b6ff"), Color("c9b6ff"), Color("fff6df"), Color("f0cf4c")]
@export var genre := Genre.RESERVE
@export_multiline var texte := ""
var _t := 0.0


func _ready() -> void:
	var m := StandardMaterial3D.new()
	m.albedo_color = COULEURS[genre]
	m.emission_enabled = true
	m.emission = COULEURS[genre]
	m.emission_energy_multiplier = 0.9
	$Dessin.material_override = m


func _process(dt: float) -> void:
	_t += dt
	$Dessin.rotation.y = _t * 1.4
	$Dessin.position.y = 1.1 + sin(_t * 2.0) * 0.12
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or j.global_position.distance_to(global_position) > 2.0:
		return
	match genre:
		Genre.RESERVE:
			j.energie_max += 20.0
			j.energie = j.energie_max
		Genre.FREIN:
			j.a_frein = true
		Genre.CHARGE:
			j.temps_charge *= 0.65
	Sons.jouer("energie", -4.0)
	Etincelles.creer(get_parent(), global_position + Vector3(0, 1.1, 0), COULEURS[genre], 36, 7.0, 0.12)
	j.message.emit(texte, 6.0)
	pris.emit(self)
	queue_free()
