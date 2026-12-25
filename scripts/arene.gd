class_name Arene
extends Region
## Arène de la Fouisseuse : réveille la machine, puis ouvre la suite et lance la radio de Maar.

const OBJET := preload("res://scenes/region/objet.tscn")
@onready var boss: Fouisseuse = $Fouisseuse


func _ready() -> void:
	sauvegarde = ""
	super()
	joueur.a_frein = true
	boss.detruite.connect(_victoire)
	hud.dire("Accès direct, pour l'essai : Soren a déjà le Frein.", 4.0)


func _physics_process(dt: float) -> void:
	super(dt)
	if boss.etat == Fouisseuse.Etat.DORT and salle and salle.code == "ar2" and joueur.au_sol() and joueur.global_position.y < boss.sol() + 1.5:
		boss.reveiller()


func _entrer(s: Salle) -> void:
	super(s)
	if s.code == "ar2" and boss.etat == Fouisseuse.Etat.MORTE:
		hud.objectif("La porte de l'ouest est ouverte")


func _victoire(p: Vector3) -> void:
	hud.objectif("Fouisseuse détruite. Ramasse la clé")
	var o: Objet = OBJET.instantiate()
	o.genre = Objet.Genre.CLE
	o.texte = "Première clé du Cœur."
	o.position = Vector3(p.x, boss.sol(), p.z)
	o.pris.connect(_pris)
	$Objets.add_child(o)
	Etincelles.creer(self, o.position + Vector3(0, 1.2, 0), Color("f0cf4c"), 30, 6.0, 0.12)
	Sons.jouer("scan", -4.0)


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
