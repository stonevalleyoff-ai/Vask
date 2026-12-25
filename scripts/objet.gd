class_name Objet
extends Node3D
## Objet à ramasser. Son effet dépend du genre.

signal pris(o: Objet)

enum Genre { RESERVE, FREIN, CHARGE, AIMANT, MOT, CLE, ECLAT, CARNET, ESQUIVE, PLAQUES, GLANDE, BOTTES, ECLATS }
const COULEURS := [Color("ff7f73"), Color("8fe9ff"), Color("c9b6ff"), Color("c9b6ff"), Color("fff6df"), Color("f0cf4c"), Color("ff9d8a"), Color("d8c39a"), Color("c9b6ff"), Color("9fe0cf"), Color("8fe9ff"), Color("f4e26a"), Color("c9b6ff")]
## Recharge du Frein, en secondes, une fois la glande de la raie récupérée.
const RECHARGE_GLANDE := 3.2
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
	if genre == Genre.ECLAT:
		$Dessin.scale *= 0.62


func _process(dt: float) -> void:
	_t += dt
	$Dessin.rotation.y = _t * 1.4
	$Dessin.position.y = 1.1 + sin(_t * 2.0) * 0.12
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or j.global_position.distance_to(global_position) > 2.0:
		return
	# pas à travers un mur ou un plancher
	if not j._rayon(j.global_position + Vector3(0, 0.6, 0), global_position + Vector3(0, 0.9, 0)).is_empty():
		return
	match genre:
		Genre.RESERVE:
			j.energie_max += 20.0
			j.energie = j.energie_max
		Genre.FREIN:
			j.a_frein = true
		Genre.CHARGE:
			j.temps_charge *= 0.65
		Genre.ESQUIVE:
			j.esquives_max = 2
		Genre.PLAQUES:
			j.resistance *= 0.85
			j.plaques = true
		Genre.GLANDE:
			j.recharge_frein = RECHARGE_GLANDE
		Genre.AIMANT:
			j.aimant = 13.0
		Genre.ECLATS:
			j.a_eclats = true
			j.arme = "eclats"
		Genre.BOTTES:
			j.bottes = true
	Sons.jouer("energie", -4.0)
	if genre in [Genre.RESERVE, Genre.CHARGE, Genre.ESQUIVE, Genre.PLAQUES, Genre.GLANDE, Genre.BOTTES, Genre.AIMANT, Genre.ECLATS]:
		# une vraie amélioration se fête
		Sons.jouer("scan", -5.0, 0.8)
		Etincelles.creer(get_parent(), global_position + Vector3(0, 1.4, 0), Color("f0cf4c"), 50, 9.0, 0.16)
		j.secouer(0.25)
	Etincelles.creer(get_parent(), global_position + Vector3(0, 1.1, 0), COULEURS[genre], 36, 7.0, 0.12)
	j.message.emit(texte, 6.0)
	pris.emit(self)
	queue_free()
