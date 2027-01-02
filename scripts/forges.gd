class_name Forges
extends Canyon
## Une zone des Forges du soir, sous la Cité muette. La fournaise gronde, et très loin, des marteaux battent encore tout seuls.
## Le décor vient de outils/forges.py (la Descente) et outils/marteaux.py (les Halles), avec leurs outils communs, forges_*.py.

## Depuis l'écran de départ : le nom d'un repère du groupe Reprises.
static var lieu := ""
## Les lacs de braise, cinq nombres chacun : x de, x à, z de, z à, niveau. Avec le Blindage, leur croûte porte Soren.
@export var croutes := PackedFloat32Array()
## Combien de temps les bottes tiennent sur la croûte, et combien il leur faut pour refroidir.
const TIENT := 4.6
const FROIDIT := 2.2
var _croute: StaticBody3D
var _pieds := 0.0
var _jauge: JaugePieds
## Combien de secondes entre deux coups de marteau lointains. 0 : aucun.
@export var marteau := 7.5
var _marteau := 5.0


func _ready() -> void:
	var direct := essai == nom_zone
	super()
	if direct:
		joueur.bottes = true
		donner_ancre()
		donner_portail()
		joueur.donner_grappin()
		joueur.donner_ricochet()
		langue = true
		donner_memoire()
		joueur.a_impulsion = true
		joueur.a_fusion = nom_zone in ["forage", "plafonds"] or nom_zone == "repaire" and lieu == "Relais"
		joueur.a_blindage = nom_zone in ["repaire", "forage", "plafonds"] or lieu == "Canyon" or nom_zone == "forges" and lieu == "Lac"
		if nom_zone == "plafonds" and lieu != "":
			joueur.donner_semelles()
		if lieu != "" and has_node("Reprises/" + lieu):
			var m: Marker3D = $Reprises.get_node(lieu)
			joueur.global_position = m.global_position
			joueur.reprise = m.global_position
			joueur.orienter(float(m.get_meta("lacet", 0.0)))
			joueur.reset_physics_interpolation()
	lieu = ""
	if nom_zone == "repaire" and fait("fb_alerte"):
		# plus personne : ceux qui n'ont pas couru assez vite, et ceux qui ont couru
		avec_pirates = false
		for p in get_tree().get_nodes_in_group("pirates"):
			if is_ancestor_of(p):
				p.queue_free()
		hud.dire.call_deferred("La base est vide. On n'entend plus que la braise.", 5.0)
	if has_node("Cloches"):
		for c: ClocheForge in $Cloches.get_children():
			c.frappe.connect(_sonner_cloche)


func _arriver(entree: String) -> void:
	# la porte par laquelle on sort est forcément ouverte
	if nom_zone == "marteaux" and entree == "fleuve":
		faire("cloche_4")
		faire("fm_porte")
	if nom_zone == "forges" and entree == "fleuve":
		faire("fl_retour")
	if nom_zone == "fleuve" and entree == "repaire":
		faire("cloche_5")
		faire("fl_base")
	if nom_zone == "repaire" and entree == "forage":
		faire("fb_alerte")
	if nom_zone == "forage" and entree == "dunes":
		faire("fo_trappe")
	super(entree)


func _physics_process(dt: float) -> void:
	super(dt)
	if Engine.get_physics_frames() % 12 == 0:
		_noyer()
	if joueur.a_blindage and _croute == null and not croutes.is_empty():
		_poser_croute()
	if _croute == null:
		return
	var p := joueur.global_position
	var dessus := false
	if joueur.au_sol():
		for i in croutes.size() / 5:
			if absf(p.y - croutes[i * 5 + 4]) < 0.16 and p.x > croutes[i * 5] and p.x < croutes[i * 5 + 1] and p.z > croutes[i * 5 + 2] and p.z < croutes[i * 5 + 3]:
				dessus = true
	_pieds = clampf(_pieds + (dt / TIENT if dessus else -dt / FROIDIT), 0.0, 1.0)
	_jauge.montrer(_pieds, dessus)
	if dessus and Engine.get_physics_frames() % 9 == 0 and Vector2(joueur.velocity.x, joueur.velocity.z).length() > 2.0:
		Etincelles.creer(self, p + Vector3(0, 0.1, 0), Color("ff8a2c").lerp(Color("ffe08a"), _pieds), 5, 3.0, 0.07)
	if _pieds >= 1.0 and dessus:
		# les bottes rougissent : elle le rejette, à lui de trouver une pierre
		_pieds = 0.86
		joueur.blesser(9.0)
		joueur.velocity.y = 8.5
		Sons.jouer("aspire", -4.0, 1.6)


## Un pirate qui tombe dans la braise n'en ressort pas.
func _noyer() -> void:
	for p in get_tree().get_nodes_in_group("pirates"):
		if not p is Pirate or not is_ancestor_of(p):
			continue
		var q: Vector3 = p.global_position
		for i in croutes.size() / 5:
			if q.y < croutes[i * 5 + 4] + 0.35 and q.x > croutes[i * 5] and q.x < croutes[i * 5 + 1] and q.z > croutes[i * 5 + 2] and q.z < croutes[i * 5 + 3]:
				Etincelles.creer(self, q, Color("ff8a2c"), 30, 9.0, 0.22)
				Sons.jouer_ici("braisin_choc", q, 2.0, 0.7)
				p.toucher(99.0, q - Vector3(0, 1, 0))
				break


## Une croûte solide sur toute la braise, et plus de reprise au dernier repère quand on y tombe.
func _poser_croute() -> void:
	_croute = StaticBody3D.new()
	for i in croutes.size() / 5:
		var f := CollisionShape3D.new()
		f.shape = BoxShape3D.new()
		f.shape.size = Vector3(croutes[i * 5 + 1] - croutes[i * 5], 2.0, croutes[i * 5 + 3] - croutes[i * 5 + 2])
		f.position = Vector3((croutes[i * 5] + croutes[i * 5 + 1]) * 0.5, croutes[i * 5 + 4] - 1.0, (croutes[i * 5 + 2] + croutes[i * 5 + 3]) * 0.5)
		_croute.add_child(f)
		for s: Salle in $Salles.get_children():
			if absf(s.fond - croutes[i * 5 + 4]) < 2.5:
				s.fond = croutes[i * 5 + 4] - 12.0
	add_child(_croute)
	_jauge = JaugePieds.new()
	hud.add_child(_jauge)


func _fond() -> Array:
	return ["fournaise", -13.0]


func _process(dt: float) -> void:
	_marteau -= dt
	if marteau > 0.0 and _marteau < 0.0:
		# une machine, pas une bête : toujours le même temps entre deux coups
		_marteau = marteau
		Sons.jouer("marteau_loin", -21.0, 1.0)


## Chaque cloche la tire un peu plus de son sommeil. À la troisième, la porte s'ouvre, et elle plonge.
func _sonner_cloche(_c: ClocheForge) -> void:
	var n := 0
	for c: ClocheForge in $Cloches.get_children():
		n += 1 if c.sonnee else 0
	var b := get_node_or_null("Decor/Couveuse") as Couveuse
	if b == null:
		return
	if n < 3:
		b.sursauter(n)
	else:
		b.plonger()
