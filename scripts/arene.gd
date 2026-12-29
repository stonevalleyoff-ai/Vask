class_name Arene
extends Region
## Arène de la Fouisseuse, à l'ouest du temple : réveille la machine, puis ouvre la suite et lance la radio de Maar.

@onready var boss: Fouisseuse = $Fouisseuse


func _ready() -> void:
	zone = "arene"
	# depuis l'écran de départ, ou lancée toute seule : un essai, sans toucher à la partie
	var direct := essai == "arene" or passage.is_empty() and zone_reprise() != "arene"
	essai = ""
	if direct:
		sauvegarde = ""
	super()
	if direct:
		joueur.a_frein = true
		hud.dire("Accès direct, pour l'essai : Soren a déjà le Frein.", 4.0)
	boss.detruite.connect(_victoire)
	if fait("fouisseuse"):
		boss.queue_free()
		if "CleCoeur1" in _pris_noms:
			(func():
				for n in ["Portes/PorteDesChutes", "Portes/Eboulis"]:
					get_node(n).ouvrir()).call_deferred()
		else:
			_poser_cle(Vector3(-252.8, -19.95, -112))


func _arriver(entree: String) -> void:
	if entree == "temple":
		joueur.global_position = Vector3(-169.2, 0.2, -112)
		joueur.orienter(PI / 2.0)
		joueur.reset_physics_interpolation()
	elif entree == "chutes":
		# on remonte de la faille : en haut de l'escalier, face à l'arène
		joueur.global_position = Vector3(-314.0, 0.2, -112)
		joueur.reprise = joueur.global_position
		joueur.orienter(-PI / 2.0)
		joueur.reset_physics_interpolation()


func _physics_process(dt: float) -> void:
	super(dt)
	if is_instance_valid(boss) and boss.etat == Fouisseuse.Etat.DORT and salle and salle.code == "ar2" and joueur.au_sol() and joueur.global_position.y < boss.sol() + 1.5:
		boss.reveiller()


func _entrer(s: Salle) -> void:
	super(s)
	if s.code == "ar2" and (not is_instance_valid(boss) or boss.etat == Fouisseuse.Etat.MORTE):
		hud.objectif("La porte de l'ouest est ouverte")


func _victoire(p: Vector3) -> void:
	faire("fouisseuse")
	hud.objectif("Fouisseuse détruite. Ramasse la clé")
	_poser_cle(Vector3(p.x, boss.sol(), p.z))
	Etincelles.creer(self, p + Vector3(0, 1.2, 0), Color("f0cf4c"), 30, 6.0, 0.12)
	Sons.jouer("scan", -4.0)


func _poser_cle(p: Vector3) -> void:
	var o: Objet = OBJET.instantiate()
	o.name = "CleCoeur1"
	o.genre = Objet.Genre.CLE
	o.texte = "Première clé du Cœur."
	o.position = p
	o.pris.connect(_pris)
	$Objets.add_child(o)


func _pris(o: Objet) -> void:
	super(o)
	if o.genre != Objet.Genre.CLE:
		return
	await _attendre(2.0)
	for n in ["Portes/PorteDesChutes", "Portes/Eboulis"]:
		var b: Bloc = get_node(n)
		b.ouvrir()
		Etincelles.creer(self, b.global_position, Color("ff7a59"), 34, 9.0, 0.24)
	Sons.jouer("porte", -3.0)
	joueur.secouer(0.3)
	hud.objectif("Sors par la porte de l'ouest, ou fouille le terrier au sud")
	await _attendre(1.5)
	# première fois que Maar parle directement à Soren
	for l in [
		["Maar : « Soren. J'ai parié que tu survivrais au crash. »", 4.2],
		["Maar : « Cette machine m'a coûté deux équipes. Toi, tu la casses en passant. »", 5.0],
		["Maar : « Garde la clé. Il en faut d'autres, et je sais que tu viendras me les apporter. »", 5.6],
	]:
		if not is_inside_tree():
			return
		Sons.jouer("scan", -14.0, 0.6)
		hud.dire(l[0], l[1])
		await _attendre(l[1] + 0.4)


func _attendre(t: float) -> Signal:
	return get_tree().create_timer(t).timeout
