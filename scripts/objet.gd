class_name Objet
extends Node3D
## Objet à ramasser. Son effet dépend du genre.

signal pris(o: Objet)

enum Genre { RESERVE, FREIN, CHARGE, AIMANT, MOT, CLE, ECLAT, CARNET, ESQUIVE, PLAQUES, GLANDE, BOTTES, ECLATS, SECOURS, AUDIO, GOURDE, DOUBLURE, PERCUTEUR, GRAPPIN, TREMPE, RICOCHET, MEMOIRE, IMPULSION, VOILE, BLINDAGE, FUSION, SEMELLES }
const COULEURS := [Color("ff7f73"), Color("8fe9ff"), Color("c9b6ff"), Color("c9b6ff"), Color("fff6df"), Color("f0cf4c"), Color("ff9d8a"), Color("d8c39a"), Color("c9b6ff"), Color("9fe0cf"), Color("8fe9ff"), Color("f4e26a"), Color("c9b6ff"), Color("ff7f73"), Color("b2e386"), Color("8fd8ff"), Color("7fd6e0"), Color("ff7a3a"), Color("ffcf5a"), Color("ffb44a"), Color("6cf0a0"), Color("ffdb7a"), Color("9fd4ff"), Color("efe6d2"), Color("ff9a4a"), Color("fff0c0"), Color("ffc44a")]
## Recharge du Frein, en secondes, une fois la glande de la raie récupérée.
const RECHARGE_GLANDE := 1.8
@export var genre := Genre.RESERVE
@export_multiline var texte := ""
## Ce qui reste du temps de charge avec un module.
@export var facteur := 0.65
## Vrai : il se pose tout seul sur le sol qu'il a sous lui.
var poser := false
var _t := 0.0


func _ready() -> void:
	var m := StandardMaterial3D.new()
	m.albedo_color = COULEURS[genre].darkened(0.42)
	m.roughness = 0.22
	m.rim_enabled = true
	m.rim = 0.8
	m.emission_enabled = true
	m.emission = COULEURS[genre]
	m.emission_energy_multiplier = 0.42
	$Dessin.material_override = m
	if genre == Genre.ECLAT:
		$Dessin.scale *= 0.62


func _process(dt: float) -> void:
	_t += dt
	if poser and _t > 0.2:
		poser = false
		var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(global_position + Vector3(0, 4, 0), global_position - Vector3(0, 6, 0), 1))
		if not r.is_empty():
			global_position = r.position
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
			j.temps_charge *= facteur
		Genre.SECOURS:
			j.secours = true
		Genre.GOURDE:
			j.gourde = true
			j.secours = true
		Genre.AUDIO:
			j.ecoute = true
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
		Genre.DOUBLURE:
			j.doublure = true
		Genre.PERCUTEUR:
			j.a_percuteur = true
			j.arme = "percuteur"
		Genre.MEMOIRE:
			(j.get_parent() as Region).donner_memoire()
		Genre.IMPULSION:
			j.a_impulsion = true
		Genre.FUSION:
			j.a_fusion = true
			j.arme = "fusion"
		Genre.BLINDAGE:
			j.a_blindage = true
		Genre.SEMELLES:
			j.donner_semelles()
		Genre.RICOCHET:
			j.donner_ricochet()
			j.arme = "ricochet"
		Genre.GRAPPIN:
			j.donner_grappin()
		Genre.TREMPE:
			j.trempe = true
	Sons.jouer("energie", -4.0)
	if genre in [Genre.RESERVE, Genre.CHARGE, Genre.ESQUIVE, Genre.PLAQUES, Genre.GLANDE, Genre.BOTTES, Genre.AIMANT, Genre.ECLATS, Genre.SECOURS, Genre.AUDIO, Genre.GOURDE, Genre.DOUBLURE, Genre.PERCUTEUR, Genre.GRAPPIN, Genre.TREMPE, Genre.RICOCHET, Genre.MEMOIRE, Genre.IMPULSION, Genre.VOILE, Genre.BLINDAGE, Genre.FUSION, Genre.SEMELLES]:
		# une vraie amélioration se fête
		Sons.jouer("scan", -5.0, 0.8)
		Etincelles.creer(get_parent(), global_position + Vector3(0, 1.4, 0), Color("f0cf4c"), 50, 9.0, 0.16)
		j.secouer(0.25)
	Etincelles.creer(get_parent(), global_position + Vector3(0, 1.1, 0), COULEURS[genre], 36, 7.0, 0.12)
	j.message.emit(texte, 6.0)
	pris.emit(self)
	queue_free()
