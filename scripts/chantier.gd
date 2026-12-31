class_name Chantier
extends Canyon
## Le chantier du Boutefeu : la carrière, l'éboulis qu'on fait sauter, et le cratère où il attend.
## Le décor vient de outils/chantier.py. Une fois le Boutefeu battu, plus personne ne met le feu aux mines : le canyon se tait (voir Canyon).

## Le trajet du fil des mines, de la poignée au bouchon.
@export var fil := PackedVector3Array()
## Depuis l'écran de départ : « boutefeu » commence au cratère.
static var lieu := ""
const MILIEU := Vector3(0, -14, 56)
var _chef: Boutefeu
var _porte: Node3D
var _bouchon: StaticBody3D
## Ce qu'on ne dessine pas toujours : 0 la carrière (vue du cratère), 1 le cratère, ou la boîte d'un bout de galerie.
var _loin := {}
var _tic := 0.0


func _ready() -> void:
	var direct := essai == nom_zone
	super()
	_chef = $CB11_Cratere/Boutefeu
	_chef.milieu = MILIEU
	_porte = $CB11_Cratere/PorteCratere
	_bouchon = $Roche_bouchon
	_fermer(false)
	_chef.vaincu.connect(_victoire)
	joueur.mort.connect(_repris)
	$CB8_MiseAFeu/Detonateur.enfonce.connect(_mise_a_feu)
	if fait("bouchon") or direct and lieu == "boutefeu":
		$CB8_MiseAFeu/Detonateur.deja_fait()
		_oter_bouchon()
	if fait("boutefeu"):
		_chef.deja_vaincu()
		if not "Percuteur" in _pris_noms:
			_poser_arme(MILIEU + Vector3(0, 0, 3))
	if direct:
		joueur.bottes = true
		joueur.orienter(PI)
		if lieu == "boutefeu":
			_au_cratere()
	lieu = ""
	_trier.call_deferred()


## Le point de reprise passe à l'entrée du cratère.
func _au_cratere(aller := true) -> void:
	var m: Marker3D = $Arrivee_cratere
	joueur.reprise = m.global_position
	joueur.reprise_lacet = m.get_meta("lacet", 0.0)
	if aller:
		joueur.global_position = joueur.reprise
		joueur.orienter(joueur.reprise_lacet)
		joueur.reset_physics_interpolation()


## Le cratère d'un côté, la carrière de l'autre : le passage est étroit, on ne voit jamais les deux en entier.
func _trier() -> void:
	for n in find_children("*", "GeometryInstance3D", true, false):
		if joueur.is_ancestor_of(n) or _chef.is_ancestor_of(n) or not n.visible or String(n.name).begins_with("ombre"):
			continue
		var b: AABB = n.global_transform * n.get_aabb()
		var nom := String(n.name)
		if nom.begins_with("grand_galerie") or nom.begins_with("grand_poudriere") or nom.begins_with("grand_veine") or nom.contains("CB9") or nom.ends_with("_mine") and not (nom.contains("numeros") or nom.contains("volantes")):
			_loin[n] = b.grow(15.0)
		elif b.position.z > 40.0:
			_loin[n] = 1
		# ce qu'on voit par le passage reste : une bande étroite, jusqu'à la tour
		elif b.end.z < 24.0 and (b.position.x > 9.0 or b.end.x < -9.0 or b.end.z < -22.0):
			_loin[n] = 0


func _physics_process(dt: float) -> void:
	super(dt)
	var p := joueur.global_position
	if _chef.etat == Boutefeu.Etat.ATTEND and joueur.actif and Vector2(p.x - MILIEU.x, p.z - MILIEU.z).length() < 13.2 and p.y < MILIEU.y + 3.0 and joueur.au_sol():
		_commencer()
	_tic -= dt
	if _tic <= 0.0:
		_tic = 0.25
		# au fond du cratère on ne dessine plus la carrière ; loin au nord, plus le cratère
		var dans := p.z > 45.0 and p.y < -6.0
		# le cratère ne se voit que par le passage, une fois l'éboulis parti
		var enfile := p.y < -5.0 and absf(p.x) < 4.5 + maxf(0.0, 26.0 - p.z) * 0.28
		var cratere := p.z > 24.0 and p.y < 0.0 and absf(p.x) < 20.0 or _bouchon == null and enfile
		for n in _loin:
			if is_instance_valid(n):
				var q: Variant = _loin[n]
				n.visible = (q as AABB).has_point(p) if q is AABB else (not dans if q == 0 else cratere)


func _commencer() -> void:
	_au_cratere(false)
	_fermer(true)
	_chef.attaquer()
	Sons.jouer_ici("rugit", _chef.global_position, 0.0, 1.6)
	joueur.message.emit("« Tiens, un casque ! On va voir s'il tient. »", 3.0)
	hud.objectif("Le Boutefeu\nAttrape sa dynamite, et renvoie-la")


func _repris() -> void:
	if _chef.en_combat():
		_chef.recommencer()


## La grille du cratère, le temps du combat.
func _fermer(oui: bool) -> void:
	_porte.visible = oui
	for c in [_porte] + _porte.find_children("*", "CollisionObject3D", true, false):
		if c is CollisionObject3D:
			c.collision_layer = 1 if oui else 0
	if oui:
		Sons.jouer_ici("porte", _porte.global_position, 0.0, 1.2)


# --- la mise à feu -------------------------------------------------------------------------
func _mise_a_feu() -> void:
	if _bouchon == null:
		return
	faire("bouchon")
	hud.dire("Le fil brûle…", 2.0)
	var t := create_tween()
	var e := Effets.ici(self)
	for i in range(1, fil.size()):
		var a := fil[i - 1]
		var b := fil[i]
		t.tween_method(func(k: float):
			var q := a.lerp(b, k) - Vector3(0, 1.4 * k * (1.0 - k), 0)
			Etincelles.creer(self, q, Color("ffd68a"), 3, 3.0, 0.08), 0.0, 1.0, a.distance_to(b) / 17.0)
	t.tween_callback(func():
		Sons.jouer("bip", -6.0, 0.8))
	t.tween_interval(0.35)
	# trois coups dans les parois, puis le gros
	for k in 3:
		t.tween_callback(func():
			var a := deg_to_rad([238.0, 262.0, 300.0][k])
			var q := Vector3(cos(a), 0, -sin(a)) * 27.0 + Vector3(0, -9.0 + 3.0 * k, 0)
			_souffler(q, 1.4)
			e.eclairer(q, Color(1.0, 0.6, 0.25), 4.0, 16.0))
		t.tween_interval(0.28)
	t.tween_callback(_sauter_bouchon)


func _souffler(q: Vector3, gros: float) -> void:
	var e := Effets.ici(self)
	e.impact(q, Vector3.UP, Color(1.0, 0.55, 0.2), 1.6 * gros, Color("c7b18c"), false)
	e.debris(q, Vector3(0, 0.4, -1), Color("d9c6a4"), int(16 * gros), 11.0, 0.18)
	e.fumee(q, Vector3.UP, int(6 * gros), 1.5 * gros, 3.2, 1.6, Color(0.92, 0.82, 0.66))
	Sons.jouer_ici("explose", q, 8.0, randf_range(0.6, 0.8))
	joueur.secouer(0.35)


func _oter_bouchon() -> void:
	if is_instance_valid(_bouchon):
		_bouchon.queue_free()
	_bouchon = null
	var d := find_child("grand_bouchon", true, false)
	if d:
		d.queue_free()


func _sauter_bouchon() -> void:
	var q := Vector3(0, -11, 31.5)
	for d in [Vector3.ZERO, Vector3(-2, 1.5, 0), Vector3(2, 1, -0.5), Vector3(0, 3, 0)]:
		_souffler(q + d, 2.0)
	joueur.secouer(0.9)
	Sons.jouer("explose", 0.0, 0.55)
	_oter_bouchon()
	# quelques pierres roulent jusque dans la carrière
	for i in 5:
		var o := ObjetLibre.new()
		o.genre = "roche"
		o.taille = randf_range(1.0, 1.6)
		add_child(o)
		o.global_position = q + Vector3(randf_range(-2, 2), randf_range(-1, 2), -2.0)
		o.linear_velocity = Vector3(randf_range(-4, 4), randf_range(3, 7), randf_range(-13, -7))
		o.reset_physics_interpolation()
	hud.objectif("Le passage du sud est ouvert\nLe Boutefeu a dû entendre")


# --- la victoire ----------------------------------------------------------------------------
func _victoire(p: Vector3) -> void:
	faire("boutefeu")
	_fermer(false)
	await get_tree().create_timer(1.3).timeout
	var ec := (p - MILIEU) * Vector3(1, 0, 1)
	_poser_arme(MILIEU + ec.limit_length(9.0) + Vector3(0, 0, -2.6))


## Le Percuteur, tombé du bras du Boutefeu.
func _poser_arme(p: Vector3) -> void:
	var o: Objet = OBJET.instantiate()
	o.name = "Percuteur"
	o.genre = Objet.Genre.PERCUTEUR
	o.texte = "Le Percuteur : un coup de piston, lourd et court. Il casse les boucliers, et les blindages à fissures rouges."
	o.position = Vector3(p.x, MILIEU.y + 0.05, p.z)
	o.pris.connect(_pris)
	o.pris.connect(_arme_prise)
	$Objets.add_child(o)


## Ses hommes ont entendu. Ils arrivent derrière leurs boucliers : l'occasion d'essayer.
func _arme_prise(_o: Objet) -> void:
	hud.objectif("Le Percuteur est à toi\nChange d'arme, et casse leurs boucliers")
	if not avec_pirates:
		return
	await get_tree().create_timer(1.6).timeout
	for i in 3:
		var a := Apparition.new()
		a.salle = "cb6"
		a.genre = "rodeur"
		a.caractere = ["dur", "gars", "gars"][i]
		a.bouclier = i < 2
		add_child(a)
		a.global_position = Vector3(-2.0 + 2.0 * i, -13.9, 36.0 - 1.5 * (i % 2))
		var e := _creer(a)
		a.queue_free()
		e.reperer(true)
	joueur.message.emit("« Le chef ! Ils ont eu le chef ! »", 2.5)
