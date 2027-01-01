class_name Pirate
extends CharacterBody3D
## Pirate de la Main Noire. Rôdeur : rapide, pistolet et lame. Ferrailleur : lent, solide, rafales lourdes.
## Il vit sa vie, doute, puis se bat avec sa bande (escouade.gd) : abris, couverture, contournement, grenades.
## Son courage dépend de son caractère. La peur monte et descend ; trop haute, il craque : il fuit, se cache ou se rend.
## Ses gestes viennent de mouvements captés, mélangés par corps_pirate.gd.

signal vaincu(p: Pirate)

enum Etat { GARDE, DOUTE, COMBAT, CHERCHE, SIRENE, PEUR, RENDU, MESSAGER, POSTE }
enum Acte { SURPRIS, COURT, COUVERT, SORT, LIBRE, LAME, GRENADE, ESQUIVE, A_TERRE, RECHARGE, GESTE }

var _bete := false                 # il fuit la Couveuse, pas Soren
@export var ferrailleur := false
@export var vie := 7.5
@export var vitesse := 4.6
@export var degats_tir := 13.0
@export var degats_lame := 22.0
@export var rafale := 1
@export_group("Perception")
## Portée en plein jour, Soren debout. Moins à l'ombre ou s'il se baisse, plus quand on le cherche.
@export var portee_vue := 23.0
## Moitié du cône où il voit net. Un peu plus large de près, du coin de l'œil.
@export var angle_vue := 48.0

# --- La difficulté se règle ici (et dans les valeurs de départ des scènes rodeur et ferrailleur) ---
## Vie et dégâts selon la zone, d'après la première lettre de la salle : cimetière d'épaves, camp, aqueduc.
const PALIERS := {"m": 1.2, "e": 0.8, "d": 0.8, "c": 1.1, "k": 0.8, "q": 1.1}
## Chance qu'un tir simple casse ce qu'il est en train de faire. Une recrue sursaute, un ancien encaisse.
const SURSAUT := {"bleu": 0.55, "gars": 0.36, "dur": 0.20, "meneur": 0.18, "fou": 0.12}
## Chance, une fois touché, de rouler sur le côté au lieu d'attendre le tir suivant.
const ROULADE := {"bleu": 0.12, "gars": 0.34, "dur": 0.50, "meneur": 0.42, "fou": 0.30}
const VITESSE_TIR := 24.0                     # celle du gros est un peu plus basse
const ECART_TIR := 0.010                      # dispersion quand il est calme ; la peur et la course de Soren l'augmentent
var palier := 1.0
# load et non preload : ces scènes et ces scripts se citent en rond, et le premier lu se retrouverait sans son script
var ORBE: PackedScene = load("res://scenes/orbe.tscn")
## Courage de départ, puis part de peur en moins quand il est entouré.
const CRAN := {"bleu": 0.28, "gars": 0.52, "dur": 0.76, "meneur": 0.84, "fou": 1.05}
const PRENOMS := ["Vek", "Jorr", "Sarn", "Tob", "Rusk", "Nash", "Brann", "Ozo", "Fenn", "Griss", "Mako", "Dern", "Pell", "Yann", "Korb", "Lutz"]
## Teinte des vêtements selon le caractère : le meneur se repère de loin.
const TEINTES := {"bleu": Color(1.0, 0.95, 0.82), "gars": Color(1, 1, 1), "dur": Color(0.74, 0.76, 0.84), "fou": Color(1.0, 0.72, 0.68), "meneur": Color(1.12, 1.0, 0.72)}

static var _prenom := 0
static var _dernier_tir := 0
static var _habits := {}

var mort := false
var etat := Etat.GARDE
var acte := Acte.LIBRE
## Points de ronde. Vide : il garde son poste.
var ronde: PackedVector3Array = []
## Il ne quitte pas son poste (guetteur en hauteur).
var fixe := false
var caractere := "gars"
var activite := "garde"
var prevenir := Vector3.ZERO
var bouclier := false             # il porte un bouclier de tôle
var tole: Bouclier
var prenom := ""
var escouade: Escouade
## Ce que la bande attend de lui : appui, flanc, avance, assaut, repli, grenade, cherche.
var mission := "appui"
var cote := 1.0
var abri := {}
var peur := 0.0
var cran := 0.5
var rayon_cible := 1.0
var corps: CorpsPirate

var _vie0 := 3.0
var _a_t := 0.0                    # temps restant de l'acte en cours
var _a_n := 0                      # étape de l'acte
var _t := 0.0
var _frein := 0.0
var _soupcon := 0.0
var _voit := false
var _mefiance := 0.0               # secondes pendant lesquelles il reste sur ses gardes
var _lieu := Vector3.ZERO          # là où il croit avoir vu ou entendu quelque chose
var _balai := 0.0                  # la tête tourne, le regard avec
var _phase := 0                    # du doute : il fixe, il va voir, il fouille
var _reste := 0                    # cachettes à regarder avant de laisser tomber
var _attente := 0.0
var _reprise := 0.0                # il l'avait perdu, il croit le revoir
var _raison := 0.0                 # le plus fort de ce qui l'a intrigué
var _binome: Pirate
var _tic := randf() * 0.12
var _tic_pense := randf() * 0.1
var _i := 0
var _poste := Vector3.ZERO
var _regard := 0.0
var _but := Vector3.INF
var _chemin: PackedVector3Array = []
var _t_chemin := 0.0
var _but_chemin := Vector3.INF
var _coince := 0.0
var _coups := 0
var _entre := 0.0
var _chargeur := 4
var _vise_sur := false             # premier coup de la rafale : visé
var _sort_cote := 0.0
var _sens := 1.0
var _t_sens := 0.0
var _touche_lame := false
var _t_esquive := 0.0
var _t_contre := 0.0
var _t_peur := 0.0
var _signe: Label3D
var _t_signe := 0.0
var _sirene: Node3D = null
var _pas := 0
var _lacet_avant := 0.0
var _tourne := 0.0
var _depuis_vu := 99.0
var _t_mur := 0.0
var _don := false
var _loin := 0
var _veut := Vector3.ZERO
var _vise := false
var _bas := false
var _lent := 1.0
var _saut := false
var _haut := 1.7

@onready var modele: Node3D = $Modele
@onready var bouche: Marker3D = $Modele/Bouche
@onready var viseur: MeshInstance3D = $Modele/Bouche/Viseur


func _ready() -> void:
	add_to_group("pirates")
	add_to_group("scannables")
	add_to_group("oreilles")
	rayon_cible = 1.25 if ferrailleur else 0.95
	_sens = 1.0 if randf() < 0.5 else -1.0
	_poste = global_position
	_regard = rotation.y
	_lacet_avant = rotation.y
	_prenom += 1
	prenom = PRENOMS[(_prenom * 5) % PRENOMS.size()]
	cran = CRAN[caractere] + (0.12 if ferrailleur else 0.0)
	if not ferrailleur:
		vie += {"bleu": -1.5, "dur": 1.5, "meneur": 3.0}.get(caractere, 0.0)
	vie *= palier
	degats_tir *= palier
	degats_lame *= palier
	_vie0 = vie
	_chargeur = randi_range(2, 4)
	$Forme.shape = $Forme.shape.duplicate()
	_haut = $Forme.shape.height
	# la lueur qui annonce le tir
	var h := Effets.carre(2, true, Vector3(1.0, 0.42, 0.14))
	viseur.mesh = h.mesh
	viseur.material_override = h.material_override.duplicate()
	h.free()
	modele.transform = Transform3D.IDENTITY
	corps = CorpsPirate.new(modele, ferrailleur)
	_habiller()
	corps.pose = _pose_calme()
	if activite == "rendu":
		# celui-là n'a plus envie de se battre avant même qu'on arrive
		_se_rendre.call_deferred()
	if activite == "dort":
		corps.pose = "dort"
	if escouade == null:
		Escouade.de(get_parent(), "").ajouter(self)
	if bouclier:
		tole = Bouclier.new()
		tole.porteur = self
		add_child(tole)
		vitesse *= 0.82
	_signe = Label3D.new()
	_signe.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_signe.font_size = 96
	_signe.pixel_size = 0.007
	_signe.outline_size = 22
	_signe.outline_modulate = Color(0.03, 0.08, 0.1)
	_signe.position.y = 2.75 if ferrailleur else 2.4
	_signe.visible = false
	add_child(_signe)


## Chaque caractère a sa teinte ; le meneur porte un fanion jaune.
func _habiller() -> void:
	var t: Color = TEINTES[caractere]
	for d in modele.find_children("*", "MeshInstance3D", true, false):
		if d == viseur or t == Color(1, 1, 1):
			continue
		for k in d.mesh.get_surface_count():
			var m0 := d.mesh.surface_get_material(k) as StandardMaterial3D
			if m0 == null or m0.emission_enabled:
				continue
			var cle := "%s%s%d" % [caractere, ferrailleur, k]
			if not _habits.has(cle):
				var m: StandardMaterial3D = m0.duplicate()
				m.albedo_color = m0.albedo_color * t
				_habits[cle] = m
			d.set_surface_override_material(k, _habits[cle])
	if caractere == "meneur":
		var a := BoneAttachment3D.new()
		corps.sq.add_child(a)
		a.bone_name = "buste"
		var q := Quaternion(corps.sq.get_bone_global_rest(corps.sq.find_bone("buste")).basis.get_rotation_quaternion()).inverse()
		for e in [[Vector3(0.022, 0.95, 0.022), Vector3(0.16, 0.62, -0.26), Color("33383f")], [Vector3(0.02, 0.26, 0.34), Vector3(0.16, 0.94, -0.44), Color("f2b632")]]:
			var o := MeshInstance3D.new()
			o.mesh = BoxMesh.new()
			o.mesh.size = e[0]
			var m := StandardMaterial3D.new()
			m.albedo_color = e[2]
			m.roughness = 0.9
			o.material_override = m
			o.transform = Transform3D(Basis(q), q * (e[1] as Vector3))
			a.add_child(o)


func centre() -> Vector3:
	if corps and corps.au_sol:
		return global_position + Vector3(0, 0.4, 0)
	if acte == Acte.A_TERRE and etat == Etat.COMBAT and _a_n < 2:
		return global_position + Vector3(0, 0.45, 0)
	return global_position + Vector3(0, 1.25 if ferrailleur else (0.75 if _bas else 1.12), 0)


## Ce que dit le scan de la visière.
func fiche() -> Array:
	if mort:
		return []
	var c: String = {"bleu": "Une recrue. Il a peur, et il fuira ou se rendra si les autres tombent.", "gars": "Un pirate comme les autres. Courageux à plusieurs.", "dur": "Un ancien. Il garde son sang-froid et change souvent d'abri.",
		"fou": "Il ne connaît pas la peur. Il vient au contact avec sa lame.", "meneur": "Le meneur. Il donne les ordres et relève ceux qui craquent. Sans lui, la bande vacille."}[caractere]
	return ["pirate_" + caractere, "%s, %s" % [prenom, "ferrailleur" if ferrailleur else "rôdeur de la Main Noire"], c]


func se_bat() -> bool:
	return etat in [Etat.COMBAT, Etat.CHERCHE, Etat.POSTE] and acte != Acte.A_TERRE


func panique() -> bool:
	return etat == Etat.PEUR


## Courage qui lui reste, de 0 à 1.
func assurance() -> float:
	return clampf(cran - peur * 0.8 + 0.15, 0.0, 1.0)


func freiner(t: float) -> void:
	_frein = t
	Etincelles.creer(get_parent(), centre(), Color("8fe9ff"), 14, 3.0)


func parler(texte: String) -> void:
	get_tree().call_group("visieres", "radio", self, prenom, texte)
	Sons.jouer_ici("radio%d" % randi_range(1, 3), global_position + Vector3(0, 1.6, 0), -5.0, randf_range(0.92, 1.1) * (0.8 if ferrailleur else 1.0))


# --- courage -------------------------------------------------------------------------------------
func effrayer(n: float) -> void:
	peur = clampf(peur + n * clampf(1.45 - cran, 0.12, 1.2), 0.0, 1.5)


func rassurer(n: float) -> void:
	peur = maxf(0.0, peur - n)


func _vivre_sa_peur(dt: float, dist: float) -> void:
	_t_peur -= dt
	if _t_peur > 0.0:
		return
	_t_peur = 0.5
	var amis := 0
	for m in escouade.vaillants():
		if m != self and m.global_position.distance_to(global_position) < 9.0:
			amis += 1
	# à plusieurs on respire ; seul face à Soren, non
	peur = clampf(peur - 0.014 - 0.012 * mini(amis, 3) + (0.02 if dist < 5.0 and cran < 0.6 else 0.0), 0.0, 1.5)
	if etat == Etat.COMBAT and acte not in [Acte.A_TERRE, Acte.LAME, Acte.ESQUIVE] and not fixe and peur > 0.42 + cran * 0.62:
		_craquer(dist)


func _craquer(dist: float) -> void:
	if ferrailleur or caractere == "fou":
		peur *= 0.6
		return
	var seul := escouade.vaillants().size() <= 1
	if _voit and dist < 11.0 and (seul or cran < 0.4) and randf() < 0.75:
		_se_rendre()
		return
	etat = Etat.PEUR
	abri = {}
	viseur.visible = false
	_coups = 0
	_a_n = 0
	_a_t = randf_range(5.0, 8.0)
	_but = _loin_de(_joueur().global_position)
	corps.arreter_haut()
	escouade.dire(self, "fuite" if randf() < 0.5 else "peur", true)


## La Couveuse est là. La règle dit : pas un geste. Les durs s'y tiennent, et elle passe à côté. Les autres courent, et elle les entend.
func fuir_la_bete(ou: Vector3) -> void:
	if mort or fixe or etat in [Etat.PEUR, Etat.RENDU] or corps == null:
		return
	if etat == Etat.GARDE and (ferrailleur or cran > 0.7 and randf() < 0.7 or randf() < 0.2):
		corps.jouer("tremble", 1.0, 0.25)
		return
	_bete = etat != Etat.COMBAT
	peur = maxf(peur, 1.1)
	etat = Etat.PEUR
	abri = {}
	viseur.visible = false
	_coups = 0
	_a_n = 0
	_a_t = randf_range(3.5, 6.0)
	_but = _loin_de(ou)
	corps.arreter_haut()


func _se_rendre() -> void:
	etat = Etat.RENDU
	_a_t = 0.0
	_a_n = 0
	_don = false
	abri = {}
	viseur.visible = false
	remove_from_group("cibles")
	corps.arreter_haut()
	corps.jouer("a_genoux", 1.6, 0.25, true, 0.7)
	corps.geste_haut("aide", 0.0, [2, 3, 5, 6], 0.45)
	escouade.dire(self, "rend", true)


func dernier_debout() -> void:
	if etat != Etat.COMBAT:
		return
	if caractere in ["dur", "fou", "meneur"]:
		peur = 0.0
		cran = 1.1
		escouade.dire(self, "rage", true)
		_geste("rage", 1.2)
		mission = "assaut"
	else:
		escouade.dire(self, "seul", true)
		effrayer(0.55)


## Le meneur rejoint celui qui craque et le relève.
func rallier(p: Pirate) -> void:
	escouade.dire(self, "rallie", true, p)
	if acte in [Acte.COUVERT, Acte.LIBRE]:
		_geste("appelle" if randf() < 0.5 else "rage", 1.3)
	p.etre_rallie()


func etre_rallie() -> void:
	get_tree().create_timer(1.1).timeout.connect(func():
		if not mort and etat == Etat.PEUR:
			peur *= 0.35
			etat = Etat.COMBAT
			_nouvel_acte())


# --- alerte -------------------------------------------------------------------------------------------
func _afficher(t: String, c: Color) -> void:
	_signe.text = t
	_signe.modulate = c
	_signe.visible = true
	_t_signe = 1.1


## De 0 à 1 : à 1, Soren est repéré. L'œil dessiné dans la visière se remplit d'autant (visiere.gd).
func soupcon() -> float:
	return clampf(_soupcon, 0.0, 1.0)


func voit_soren() -> bool:
	return _voit


## Il a repéré Soren, ou un autre le lui a dit.
func reperer(par_un_autre := false) -> void:
	if mort or etat in [Etat.COMBAT, Etat.SIRENE, Etat.PEUR, Etat.RENDU, Etat.MESSAGER]:
		return
	var calme := etat == Etat.GARDE
	var surprise := calme and _soupcon < 0.5
	etat = Etat.COMBAT
	_binome = null
	_balai = 0.0
	_soupcon = 1.0
	_afficher("!", Color("ff7a59"))
	escouade.reperer(self if not par_un_autre else null, surprise)
	corps.pose = "garde"
	corps.allure = ""
	corps.regarder = true
	modele.position = Vector3.ZERO
	# la surprise se voit : chacun a sa façon de sursauter
	acte = Acte.SURPRIS
	_a_t = randf_range(0.35, 0.6) + (0.35 if caractere == "bleu" else 0.0) + (randf_range(0.1, 0.5) if par_un_autre else 0.0)
	if activite == "dort" and calme:
		_a_t = corps.jouer("se_leve", 1.25, 0.1)
	elif caractere == "bleu" and not par_un_autre:
		_a_t = corps.jouer("saute_ar", 1.5, 0.1) * 0.8
	elif activite == "assis" and calme:
		_a_t = corps.jouer("se_leve", 1.4, 0.2, false, 0.4)
	else:
		corps.geste_haut("degaine", 1.7, CorpsPirate.HAUT)
	activite = "garde"
	if par_un_autre:
		return
	Sons.jouer_ici("alerte", global_position, 2.0)
	for a in get_tree().get_nodes_in_group("pirates") + get_tree().get_nodes_in_group("drones"):
		if a != self and a.global_position.distance_to(global_position) < 26.0:
			a.reperer(true)
	# le premier qui voit Soren court donner l'alarme, s'il y en a une
	for s in get_tree().get_nodes_in_group("sirenes"):
		if not fixe and s.disponible() and s.global_position.distance_to(global_position) < 45.0:
			_sirene = s
			etat = Etat.SIRENE
			return


func _partir_prevenir() -> void:
	etat = Etat.MESSAGER
	_but = prevenir
	escouade.dire(self, "prevenir", true)


## Quelqu'un arrive en courant : on se poste, sans bruit, avant que Soren entre.
func se_poster(danger: Vector3) -> void:
	if etat in [Etat.COMBAT, Etat.PEUR, Etat.RENDU] or mort:
		return
	etat = Etat.POSTE
	activite = "garde"
	corps.pose = "garde"
	corps.allure = ""
	modele.position = Vector3.ZERO
	corps.arreter()
	abri = _choisir_abri(danger, 11.0, false)
	_but = abri.p if not abri.is_empty() else global_position
	_regard = atan2(danger.x - global_position.x, danger.z - global_position.z)
	_a_t = 90.0


func reprendre_poste() -> void:
	if etat in [Etat.COMBAT, Etat.CHERCHE, Etat.POSTE]:
		if etat != Etat.POSTE:
			_mefiance = 60.0
		etat = Etat.GARDE
		_balai = 0.0
		_soupcon = 0.0
		_bas = false
		_vise = false
		abri = {}
		corps.pose = _pose_calme()
		corps.regarder = false


func _pose_calme() -> String:
	match activite:
		"parle", "ecoute", "radio", "bras_croises", "appuye", "repare", "assis", "dort", "essouffle":
			return activite
	return "repos1" if randf() < 0.5 else "repos2"


# --- perception ------------------------------------------------------------------------------------------
func _joueur() -> Joueur:
	return get_tree().get_first_node_in_group("joueur")


func _rayon(a: Vector3, b: Vector3) -> Dictionary:
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1))


func _oeil() -> Vector3:
	return global_position + Vector3(0, 1.0 if _bas else 1.6, 0)


## La part de Soren qu'il a sous les yeux, de 0 (caché) à 1. Il faut qu'il regarde par là : pas d'yeux dans le dos.
func _regarder(j: Joueur, dist: float, chasse: bool) -> float:
	if not j.actif or activite == "dort" and etat == Etat.GARDE:
		return 0.0
	var clair := Regard.lumiere(j)
	# toute la bande l'a perdu depuis un moment : il faut le retrouver, pas seulement tourner la tête
	var perdu := chasse and escouade.sans_voir > 1.5
	var portee := portee_vue * (1.35 if chasse and not perdu else 1.12 if _mefiance > 0.0 or etat in [Etat.DOUTE, Etat.CHERCHE] else 1.0)
	portee *= lerpf(1.0, clair, 0.4 if chasse and not perdu else 1.0) * (0.78 if j.bas and (perdu or not chasse) else 1.0)
	if dist > portee:
		return 0.0
	var d := j.global_position - global_position
	d.y = 0.0
	var a := rotation.y + _balai
	var angle := rad_to_deg(Vector3(sin(a), 0, cos(a)).angle_to(d)) if d.length() > 0.1 else 0.0
	var plein := angle_vue * (0.7 if activite in ["repare", "assis", "radio"] and etat == Etat.GARDE else 1.0)
	var net := 1.0
	if chasse:
		# en plein combat il le suit des yeux ; s'il l'a perdu, il doit le retrouver
		if _depuis_vu > 1.2 and angle > (60.0 if perdu else 85.0):
			return 0.0
	elif angle > plein:
		# du coin de l'œil, seulement de près et moins bien
		if angle > plein + 27.0 or dist > 8.0:
			return 0.0
		net = 0.45
	return Regard.part(self, _oeil(), j) * net


## À quelle vitesse il comprend ce qu'il voit, par seconde.
func _attention(j: Joueur, dist: float, vu: float) -> float:
	var v := Vector2(j.velocity.x, j.velocity.z).length()
	return 18.0 / (2.0 + dist * 0.3 + dist * dist * 0.16) * vu * Regard.lumiere(j) * (0.6 if j.bas else 1.0) * (1.4 if v > 9.0 else 0.8 if v < 0.5 else 1.0)


func _percevoir(dt: float, j: Joueur, dist: float) -> void:
	_mefiance -= dt
	_tic -= dt
	if _tic > 0.0:
		return
	_tic = 0.12
	var chasse := etat in [Etat.COMBAT, Etat.SIRENE, Etat.PEUR, Etat.MESSAGER]
	var vu := _regarder(j, dist, chasse)
	_voit = vu > 0.0
	if chasse and _voit and escouade.sans_voir > 1.5:
		# une épaule qui dépasse de la caisse ne suffit pas d'un coup d'œil
		_reprise += _attention(j, dist, vu) * 0.24
		_voit = _reprise > 0.5
	else:
		_reprise = 0.0
	_depuis_vu = 0.0 if _voit else _depuis_vu + 0.12
	if chasse:
		if _voit:
			escouade.vu = j.global_position
			escouade.sans_voir = 0.0
		return
	if etat == Etat.POSTE:
		# l'embuscade : ils attendent qu'il soit bien entré
		if _voit and (dist < 15.0 or _a_t < 60.0):
			reperer()
		return
	var v := Vector2(j.velocity.x, j.velocity.z).length()
	if _voit:
		# de près il comprend tout de suite ; de loin, à l'ombre, baissé ou à moitié caché, il lui faut du temps
		_soupcon += _attention(j, dist, vu) * (1.5 if etat == Etat.CHERCHE or _mefiance > 0.0 else 1.0) * 0.12
		_lieu = j.global_position
		if _soupcon >= 1.0:
			reperer()
			return
	elif _depuis_vu > 0.6:
		_soupcon = maxf(0.42 if etat == Etat.DOUTE else 0.0, _soupcon - 0.03)
	# ses pas : baissé, presque rien ; en courant, on l'entend de loin
	if j.au_sol() and v > 1.0 and activite != "dort":
		var portee := 1.3 if j.bas else lerpf(4.0, 14.0, clampf((v - 3.0) / 9.0, 0.0, 1.0))
		if dist < portee * 2.0 and Regard.bouche(self, _oeil(), j.global_position + Vector3(0, 0.6, 0)):
			portee *= 0.55
		if dist < portee:
			_soupcon = minf(0.95, _soupcon + (1.0 - dist / portee) * 0.24 + 0.02)
			_lieu = _a_peu_pres(j.global_position, dist)
			if etat == Etat.CHERCHE:
				escouade.vu = _lieu
	if _soupcon > 0.35:
		_douter(_lieu, _soupcon)


## On situe mal un bruit lointain.
func _a_peu_pres(p: Vector3, dist: float) -> Vector3:
	var e := dist * 0.10
	return p + Vector3(randf_range(-e, e), 0, randf_range(-e, e))


## Un tir, un vase qui casse, une caisse qui tombe (voir Ouie). C'est l'endroit du bruit qu'il va voir : de quoi l'attirer ailleurs.
func entendre(p: Vector3, force: float) -> void:
	if mort or corps == null or not etat in [Etat.GARDE, Etat.DOUTE, Etat.CHERCHE]:
		return
	var dist := global_position.distance_to(p)
	var portee := force * 46.0
	if dist > portee:
		return
	if Regard.bouche(self, _oeil(), p + Vector3(0, 0.5, 0)):
		portee *= 0.75
	var n := 1.0 - dist / portee
	if n <= 0.0 or activite == "dort" and etat == Etat.GARDE and n < 0.45:
		return
	_lieu = _a_peu_pres(p, dist)
	if etat == Etat.CHERCHE:
		escouade.vu = _lieu
		_but = Vector3.INF
		return
	_soupcon = clampf(maxf(_soupcon, 0.4) + 0.05 + n * 0.35, 0.0, 0.95)
	_douter(_lieu, _soupcon)


# --- le doute ----------------------------------------------------------------------------------------------
## Quelque chose l'a intrigué. D'abord il s'arrête et regarde ; si ça se précise, il va voir, et il appelle quelqu'un.
func _douter(p: Vector3, force := 0.5) -> void:
	if etat == Etat.CHERCHE:
		return
	if etat == Etat.GARDE:
		Sons.jouer_ici("scan", global_position, -4.0, 0.7)
		etat = Etat.DOUTE
		modele.position = Vector3.ZERO
		corps.pose = "garde"
		corps.arreter()
		if activite in ["dort", "assis", "appuye"]:
			corps.jouer("se_leve", 1.3, 0.15, false, 0.3 if activite != "dort" else 0.0)
			activite = "garde"
		_phase = 0
		_raison = 0.0
		_t = randf_range(1.5, 2.1)
		_but = p
		escouade.dire(self, "doute")
	elif _phase == 0:
		_but = p
	elif _voit and _but.distance_to(p) > 2.5:
		# il vient de le revoir passer : il change de direction
		_but = p
		_phase = 1
	_raison = maxf(_raison, force)
	if force > 0.62 and _phase == 0 and _t > 0.5:
		_t = 0.5


## Il quitte son poste pour vérifier. À plusieurs, il ne part pas seul.
func _aller_verifier() -> void:
	_phase = 1
	_t = 14.0
	_reste = 2
	_a_t = 0.0
	escouade.noter(_but)
	if _binome and is_instance_valid(_binome) and not _binome.mort:
		return
	_binome = _collegue()
	if _binome:
		corps.geste_haut("appelle", 1.3, CorpsPirate.HAUT)
		escouade.dire(self, "appel", true, _binome)
		_binome.venir_chercher(self, _but)
		_t = 18.0
		_reste = 3
	else:
		escouade.dire(self, "va_voir_seul")


## Le plus proche qui soit libre, réveillé, et pas de garde sur un perchoir.
func _collegue() -> Pirate:
	var mieux: Pirate = null
	var dm := 30.0
	for m in get_tree().get_nodes_in_group("pirates"):
		if m == self or m.mort or m.fixe or m._binome or not m.etat in [Etat.GARDE, Etat.DOUTE] or m.activite == "dort":
			continue
		if absf(m.global_position.y - global_position.y) > 2.5:
			continue
		var d: float = m.global_position.distance_to(global_position)
		if d < dm and Carte.zone(m, m.global_position) == Carte.zone(self, global_position):
			dm = d
			mieux = m
	return mieux


## Un collègue l'appelle : il le rejoint, et prend un autre coin que lui.
func venir_chercher(chef: Pirate, p: Vector3) -> void:
	etat = Etat.DOUTE
	_binome = chef
	activite = "garde"
	modele.position = Vector3.ZERO
	corps.pose = "garde"
	corps.arreter()
	_soupcon = maxf(_soupcon, 0.45)
	_phase = 2
	_reste = 3
	_t = 18.0
	_a_t = 0.0
	_lieu = p
	_but = Vector3.INF
	_regard = atan2(p.x - global_position.x, p.z - global_position.z)
	_attente = randf_range(0.5, 1.0)
	get_tree().create_timer(1.5).timeout.connect(func():
		if is_instance_valid(self) and etat == Etat.DOUTE and not mort:
			escouade.dire(self, "j_arrive"))


# --- coups reçus ---------------------------------------------------------------------------------------------
func toucher(n: float, p: Vector3) -> void:
	if mort:
		return
	var surpris := etat in [Etat.GARDE, Etat.DOUTE]
	# touché sans avoir rien vu venir : la surprise fait plus mal
	vie -= n * (2.0 if etat == Etat.GARDE else 1.0)
	Sons.jouer("impact", -10.0)
	var j := _joueur()
	var f := centre() - p
	f.y *= 0.4
	if f.length() < 0.05 and j:
		f = global_position - j.global_position
	f = f.normalized()
	if j and f.dot((global_position - j.global_position).normalized()) < -0.3 and n < 4.0:
		f = (global_position - j.global_position).normalized()
	if vie <= 0.0:
		_mourir(p, f, n)
		return
	var c := Vector3(f.x, 0.15, f.z) * clampf(1.6 + n * 0.9, 1.6, 5.0) * (0.5 if ferrailleur else 1.0)
	corps.choc(p, c)
	velocity += Vector3(f.x, 0, f.z) * clampf(n * 1.2, 0.8, 5.0) * (0.35 if ferrailleur else 1.0)
	effrayer(0.06 + n * 0.045)
	if etat == Etat.RENDU:
		# tirer sur quelqu'un à genoux : il détale
		_relever_rendu()
		effrayer(1.0)
		_craquer(99.0)
		return
	reperer()
	if etat == Etat.PEUR:
		return
	if n >= (4.0 if ferrailleur else 2.0):
		_tomber_a_terre(f)
	elif acte in [Acte.LAME, Acte.GRENADE, Acte.RECHARGE] or randf() < (0.06 if ferrailleur else SURSAUT[caractere]) or surpris:
		# le coup casse ce qu'il était en train de faire
		_coups = 0
		viseur.visible = false
		if not ferrailleur or randf() < 0.4:
			acte = Acte.GESTE
			_a_t = corps.jouer("touche2" if p.y > global_position.y + 1.35 else "touche1", 1.35, 0.05) * 0.8
	if randf() < 0.3:
		escouade.dire(self, "touche")
	# il ne reste pas planté là à attendre le tir suivant
	if n < 2.0 and not ferrailleur and not fixe and _t_esquive <= 0.0 and acte not in [Acte.A_TERRE, Acte.ESQUIVE, Acte.LAME] and randf() < ROULADE[caractere]:
		var cote_l := Vector3(-f.z, 0, f.x).normalized() * (1.0 if randf() < 0.5 else -1.0)
		for s: float in [1.0, -1.0]:
			if _rayon(global_position + Vector3(0, 0.6, 0), global_position + Vector3(0, 0.6, 0) + cote_l * s * 3.0).is_empty() and _sol_devant(cote_l * s * 2.5):
				_bondir(cote_l * s)
				break


## Projeté au sol par un gros choc, il se relève s'il vit encore.
func _tomber_a_terre(f: Vector3) -> void:
	acte = Acte.A_TERRE
	_coups = 0
	_bas = false
	_vise = false
	abri = {}
	viseur.visible = false
	rotation.y = atan2(-f.x, -f.z)
	_a_n = 0
	_a_t = corps.jouer("sonne", 1.0, 0.06, true)
	corps.arreter_haut()
	Effets.ici(self).fumee(global_position, Vector3.UP, 4, 0.6, 1.0, 0.8)


func _mourir(p: Vector3, f: Vector3, n: float) -> void:
	mort = true
	remove_from_group("cibles")
	remove_from_group("scannables")
	remove_from_group("freinable")
	remove_from_group("pirates")
	collision_layer = 0
	viseur.visible = false
	_signe.visible = false
	# il part avec l'élan de ce qui l'a tué
	var force := clampf(3.5 + n * 1.5, 4.0, 12.0) * (0.6 if ferrailleur else 1.0)
	corps.tomber(Vector3(velocity.x, maxf(velocity.y, 0.0), velocity.z) * 0.9 + f * force * 0.16, p, f * force + Vector3(0, 1.0 + force * 0.14, 0))
	if tole:
		tole.tomber()
		tole = null
	add_to_group("corps")
	Sons.jouer("mort", -6.0)
	Etincelles.creer(get_parent(), centre(), Color("ff7a59"), 22, 8.0, 0.12)
	Goutte.creer(get_parent(), centre(), 3 if ferrailleur else 1, 8.0)
	vaincu.emit(self)
	if escouade:
		escouade.mort_de(self)
	await get_tree().create_timer(11.0).timeout
	# le sable l'avale
	var w := create_tween()
	w.tween_property(modele, "position:y", modele.position.y - 0.9, 2.2)
	w.tween_callback(queue_free)


## Une explosion bouscule ceux qui sont tombés.
func pousser(p: Vector3, f: Vector3) -> void:
	if mort:
		corps.pousser(p, f, 1.2)


# --- déplacement -------------------------------------------------------------------------------------------------
## Vitesse voulue pour rejoindre un point, par la carte si la voie n'est pas libre.
func _aller(p: Vector3, v: float, dt: float, discret := false) -> Vector3:
	var d := p - global_position
	d.y = 0.0
	if d.length() < 0.3:
		return Vector3.ZERO
	_t_chemin -= dt
	if _t_chemin <= 0.0 or _but_chemin.distance_to(p) > 1.2:
		_t_chemin = randf_range(0.8, 1.1)
		_but_chemin = p
		var z := Carte.zone(self, global_position)
		if z.is_empty() or (not discret and Carte.passe(z, p.x, p.z) and Carte.droit(z, global_position, p)):
			_chemin = PackedVector3Array()
		else:
			var j := _joueur()
			_chemin = Carte.chemin(self, global_position, p, j.global_position if discret else Vector3.INF, -j.camera.global_basis.z)
	while _chemin.size() > 0:
		var q := _chemin[0] - global_position
		q.y = 0.0
		if q.length() > 0.55:
			return q.normalized() * v
		_chemin.remove_at(0)
	return d.normalized() * minf(v, d.length() * 6.0)


func _loin_de(p: Vector3) -> Vector3:
	var z := Carte.zone(self, global_position)
	var mieux := global_position + (global_position - p).normalized() * 8.0
	if z.is_empty():
		return mieux
	var note := -1e9
	for i in 26:
		var q := Vector3(randf_range(z.x, z.x + z.l), global_position.y, randf_range(z.z, z.z + z.h))
		if not Carte.sol(z, q.x, q.z):
			continue
		var d := q.distance_to(global_position)
		if d > 34.0:
			continue
		var n := q.distance_to(p) * 1.4 - d * 0.6
		# pas en passant devant lui
		n -= maxf(0.0, (q - global_position).normalized().dot((p - global_position).normalized())) * 18.0
		if n > note:
			note = n
			mieux = q
	return mieux


## Un vide étroit sur son chemin : il prend son élan et saute.
func _sauter() -> bool:
	if ferrailleur or not is_on_floor() or not (etat in [Etat.MESSAGER, Etat.PEUR, Etat.POSTE, Etat.CHERCHE] or etat == Etat.COMBAT and acte in [Acte.COURT, Acte.LAME]) or _veut.length() < 2.0:
		return false
	var d := _veut.normalized()
	for k in range(4, 14):
		var o := global_position + d * (k * 0.5) + Vector3(0, 1.0, 0)
		var r := _rayon(o, o - Vector3(0, 2.2, 0))
		if r.is_empty():
			continue
		if not _rayon(global_position + Vector3(0, 0.9, 0), o).is_empty():
			return false
		var l := k * 0.5 + 0.5
		var v := maxf(6.4, _veut.length())
		var t := l / v
		velocity = d * v + Vector3(0, 11.0 * t + (r.position.y - global_position.y) / t, 0)
		_saut = true
		corps.jouer("en_l_air", 1.0, 0.12)
		return true
	return false


func _sol_devant(v: Vector3) -> bool:
	if v.length() < 0.1:
		return true
	var o := global_position + v.normalized() * 0.9 + Vector3(0, 0.5, 0)
	return not _rayon(o, o - Vector3(0, 2.0, 0)).is_empty()


## Un abri qui protège de d, à bonne distance, que personne n'occupe. flanc : sur le côté de son regard.
func _choisir_abri(d: Vector3, ideal: float, flanc: bool, mini_ := 4.5) -> Dictionary:
	var j := _joueur()
	var regard := -j.camera.global_basis.z
	regard.y = 0.0
	regard = regard.normalized()
	var l := []
	for a in Carte.abris(self, global_position, 24.0 if flanc else 17.0):
		var v: Vector3 = d - a.p
		v.y = 0.0
		var dist := v.length()
		if dist < mini_ or dist > 24.0:
			continue
		var n := v / dist
		var face: float = a.dir.dot(n)
		if face < 0.45 or (abri.has("p") and abri.p == a.p and randf() < 0.7) or escouade.abri_pris(a, self):
			continue
		var note := global_position.distance_to(a.p) * (0.3 if flanc else 0.6) + absf(dist - ideal) * 0.55 - face * 2.5 + randf() * 2.0 - (1.2 if a.bas else 0.0)
		if flanc:
			# sur le côté ou dans le dos : le regard de Soren ne tombe pas dessus
			note += maxf(-0.4, regard.dot(-n)) * 9.0
			note -= signf(regard.cross(-n).y) * cote * 2.0
		# se mettre à découvert pour y aller coûte cher quand on a peur
		note += maxf(0.0, (a.p - global_position).normalized().dot((d - global_position).normalized())) * (2.0 + peur * 5.0) * (0.0 if mission == "avance" else 1.0)
		l.append([note, a])
	l.sort_custom(func(x, y): return x[0] < y[0])
	var oeil := d + Vector3(0, 1.5, 0)
	for i in mini(l.size(), 6):
		var a: Dictionary = l[i][1]
		if not _rayon(oeil, a.p + Vector3(0, 0.75, 0)).is_empty():
			return a
	return {}


func _physics_process(dt_reel: float) -> void:
	_frein -= dt_reel
	_t_signe -= dt_reel
	if _t_signe <= 0.0:
		_signe.visible = false
	if mort:
		return
	_lent = 0.14 if _frein > 0.0 else 1.0
	var dt := dt_reel * _lent
	var j := _joueur()
	if j == null or corps == null:
		return
	var vers := j.global_position - global_position
	var dist3 := vers.length()
	vers.y = 0.0
	var dist := vers.length()
	_a_t -= dt
	_t -= dt
	_t_esquive -= dt
	_t_contre -= dt
	_t_mur -= dt
	_percevoir(dt, j, dist3)
	_veut = Vector3.ZERO
	var regard := rotation.y
	var raideur := 6.0
	match etat:
		Etat.GARDE:
			regard = _garder(dt)
			raideur = 4.0
		Etat.DOUTE:
			regard = _aller_voir(dt)
			raideur = 6.0
		Etat.CHERCHE:
			regard = _chercher(dt)
			raideur = 6.0
		Etat.POSTE:
			_bas = false
			if global_position.distance_to(_but) > 0.6 and _a_t > 80.0:
				_veut = _aller(_but, vitesse * 1.15, dt)
				regard = atan2(_veut.x, _veut.z)
			else:
				_bas = abri.get("bas", false)
				regard = _regard
			if _a_t <= 0.0:
				reprendre_poste()
		Etat.SIRENE:
			if _sirene == null or not is_instance_valid(_sirene) or not _sirene.disponible() or dist < 5.0:
				etat = Etat.COMBAT
				_nouvel_acte()
			else:
				var d := _sirene.global_position - global_position
				d.y = 0.0
				if d.length() < 1.7:
					if corps.geste != "actionne":
						corps.jouer("actionne", 1.8, 0.15)
						_a_t = 0.55
					elif _a_t <= 0.0:
						_sirene.declencher()
						etat = Etat.COMBAT
						_nouvel_acte()
					regard = atan2(d.x, d.z)
				else:
					_veut = _aller(_sirene.global_position, 7.0 if not ferrailleur else 3.0, dt)
					regard = atan2(_veut.x, _veut.z)
		Etat.MESSAGER:
			_vise = false
			_veut = _aller(_but, 6.6, dt)
			regard = atan2(_veut.x, _veut.z)
			if global_position.distance_to(_but) < 1.6:
				_arriver()
		Etat.PEUR:
			regard = _paniquer(dt, j, vers, dist)
			raideur = 9.0
		Etat.RENDU:
			regard = _supplier(dt, j, vers, dist)
		Etat.COMBAT:
			if not _voit and _depuis_vu > 0.7:
				# il ne le voit plus : il se bat contre l'endroit où il l'a vu en dernier
				vers = escouade.vu - global_position
				vers.y = 0.0
				dist = vers.length()
			regard = _combattre(dt, j, vers, dist)
			raideur = 11.0 if not ferrailleur else 5.0
			_vivre_sa_peur(dt, dist)
	# les corps s'écartent les uns des autres
	for m in escouade.membres:
		if is_instance_valid(m) and m != self and not m.mort:
			var e := global_position - m.global_position
			e.y = 0.0
			var l := e.length()
			if l < 1.15 and l > 0.01 and etat != Etat.GARDE:
				_veut += e / l * (1.15 - l) * 4.0
	if _saut:
		pass
	elif not _sol_devant(_veut):
		if not _sauter():
			_veut = Vector3.ZERO
			_sens *= -1.0
	rotation.y = _tourner(rotation.y, regard, raideur, dt)
	# il accélère et freine comme quelqu'un qui a une masse
	var h := Vector3(velocity.x, 0, velocity.z)
	var geste := corps.pas_au_sol(dt)
	if _saut:
		if is_on_floor() and velocity.y <= 0.1:
			_saut = false
			corps.jouer("recoit", 2.2, 0.08)
			get_tree().create_timer(0.28).timeout.connect(func():
				if not mort and corps.geste == "recoit":
					corps.arreter(0.2))
	elif geste != Vector3.ZERO or corps.geste in ["roule", "saute_g", "saute_d", "saute_ar", "sonne"]:
		h = basis * geste / maxf(dt_reel, 0.0001)
	else:
		h = h.move_toward(_veut * _lent, (26.0 if not ferrailleur else 9.0) * dt)
	velocity = Vector3(h.x, velocity.y - 22.0 * dt_reel, h.z)
	if _fige():
		velocity = Vector3.ZERO
	else:
		var avant := global_position
		move_and_slide()
		if _veut.length() > 1.5 and avant.distance_to(global_position) < dt_reel * 0.4:
			_coince += dt_reel
			if _coince > 0.5:
				_coince = 0.0
				_sens *= -1.0
				_t_chemin = 0.0
				if acte == Acte.COURT:
					abri = {}
					_acte(Acte.LIBRE, 1.2)
		else:
			_coince = 0.0
	_tasser()
	if etat in [Etat.COMBAT, Etat.SIRENE]:
		_tirer(dt, j)
	# tombé dans le vide
	if global_position.y < _poste.y - 28.0:
		_mourir(global_position, Vector3.DOWN, 1.0)


## Accroupi derrière un muret, il n'offre plus rien à toucher au-dessus.
func _tasser() -> void:
	var h := _haut
	if acte == Acte.A_TERRE and etat == Etat.COMBAT and _a_n < 2:
		h = $Forme.shape.radius * 2.05
	elif _bas:
		h = 1.14
	if absf($Forme.shape.height - h) > 0.02:
		$Forme.shape.height = h
		$Forme.position.y = h * 0.5


## Endormi ou assis sur un meuble : il ne bouge pas d'un cheveu.
func _fige() -> bool:
	return etat == Etat.GARDE and activite in ["dort", "assis", "appuye"]


func _tourner(a: float, b: float, k: float, dt: float) -> float:
	var e := wrapf(b - a, -PI, PI)
	return a + clampf(e * (1.0 - exp(-k * dt)), -9.0 * dt, 9.0 * dt)


# --- vie de tous les jours --------------------------------------------------------------------------------------------
func _garder(dt: float) -> float:
	corps.regarder = false
	_vise = false
	_bas = false
	corps.allure = "marche_calme"
	if not ronde.is_empty() and not fixe:
		var d := ronde[_i] - global_position
		d.y = 0.0
		if d.length() < 0.9:
			_i = (_i + 1) % ronde.size()
			_t = randf_range(1.6, 3.4)
			if randf() < 0.4:
				corps.jouer("secoue", 1.0, 0.3)
		if _t <= 0.0:
			_veut = _aller(ronde[_i], 1.45, dt)
			return atan2(_veut.x, _veut.z) if _veut.length() > 0.1 else rotation.y
		return rotation.y + sin(_t * 2.0) * dt * 2.0
	var r := _poste - global_position
	r.y = 0.0
	if r.length() > 1.0 and not fixe:
		_veut = _aller(_poste, 1.5, dt)
		return atan2(_veut.x, _veut.z)
	if activite == "garde":
		return _regard + sin(Time.get_ticks_msec() * 0.0005 + _poste.x) * 0.7
	if activite in ["parle", "ecoute"] and corps.geste == "" and _t < -9.0:
		_t = randf_range(-6.0, 0.0)
		corps.jouer(["oui", "non", "insulte"][randi() % 3] if activite == "ecoute" else ["insulte", "salue"][randi() % 2], 1.0, 0.3)
	return _regard


func _aller_voir(dt: float) -> float:
	corps.regarder = true
	corps.allure = "prudent"
	_vise = _phase > 0 and _soupcon > 0.5
	_bas = false
	match _phase:
		0:
			# il s'arrête et fixe l'endroit
			var d := _but - global_position
			corps.cible = _but + Vector3(0, 1.1, 0)
			_balai = 0.0
			if _t <= 0.0:
				if fixe:
					_laisser_tomber()
				elif _raison > 0.45:
					_aller_verifier()
				else:
					_laisser_tomber()
			return atan2(d.x, d.z)
		1:
			var d := _but - global_position
			d.y = 0.0
			corps.cible = _but + Vector3(0, 1.1, 0)
			_balai = 0.0
			if d.length() < 1.5 or _coince > 0.4 or _t < 4.0:
				_phase = 2
				_lieu = _but
				_but = Vector3.INF
				_regard = rotation.y
				_attente = randf_range(1.3, 2.0)
				_t = 13.0
			_veut = _aller(_but, 1.9 if caractere != "bleu" else 1.4, dt) if _phase == 1 else Vector3.ZERO
			return atan2(d.x, d.z)
	if _t <= 0.0 or _reste <= 0:
		_laisser_tomber()
		return rotation.y
	return _fouiller(dt, _lieu, 9.0, 2.3)


func _laisser_tomber() -> void:
	if _phase > 0 and (_binome == null or not is_instance_valid(_binome) or _binome.etat != Etat.DOUTE):
		escouade.dire(self, "rien")
	if _phase > 0:
		_mefiance = 45.0
	etat = Etat.GARDE
	_binome = null
	_soupcon = 0.0
	_balai = 0.0
	_bas = false
	corps.pose = _pose_calme()
	_t = 1.0


## Il passe d'une cachette à l'autre : derrière chaque caisse, chaque muret. Il choisit celles qu'il ne voit pas d'où il est.
func _fouiller(dt: float, centre_: Vector3, rayon: float, v: float) -> float:
	if _attente > 0.0:
		# il regarde autour de lui, la tête d'abord
		_attente -= dt
		_balai = sin(_attente * 3.4) * 0.95
		var a := rotation.y + _balai
		corps.cible = global_position + Vector3(sin(a) * 6.0, 1.0, cos(a) * 6.0)
		return _regard
	_balai = move_toward(_balai, 0.0, dt * 3.0)
	if _but == Vector3.INF:
		var c := _cachette(centre_, rayon)
		if c == Vector3.INF:
			_reste -= 1
			_attente = 1.6
			_regard = rotation.y + randf_range(-2.2, 2.2)
			return _regard
		_but = c
		_a_t = 9.0
	var d := _but - global_position
	d.y = 0.0
	if d.length() < 1.2 or _a_t <= 0.0 or _coince > 0.4:
		escouade.noter(_but)
		_reste -= 1
		_but = Vector3.INF
		_attente = randf_range(1.1, 1.9)
		_regard = rotation.y + randf_range(-0.7, 0.7)
		if randf() < 0.35:
			escouade.dire(self, "vide")
		return rotation.y
	_veut = _aller(_but, v, dt)
	corps.cible = _but + Vector3(0, 0.7, 0)
	return atan2(_veut.x, _veut.z) if _veut.length() > 0.2 else rotation.y


func _cachette(p: Vector3, rayon: float) -> Vector3:
	var l := []
	for a in Carte.abris(self, p, rayon):
		if escouade.deja_vu(a.p) or escouade.but_pris(a.p, self):
			continue
		var n: float = Vector2(a.p.x - p.x, a.p.z - p.z).length() + global_position.distance_to(a.p) * 0.35 + randf() * 2.5
		l.append([n, a.p])
	l.sort_custom(func(x, y): return x[0] < y[0])
	var oeil := _oeil()
	for i in mini(l.size(), 7):
		var c: Vector3 = l[i][1]
		if Regard.bouche(self, oeil, c + Vector3(0, 0.5, 0)):
			return c
		# il la voit d'ici, elle est vide : pas la peine d'y aller
		if oeil.distance_to(c) < 12.0:
			escouade.noter(c)
	return l[0][1] if not l.is_empty() and rayon > 12.0 else Vector3.INF


## Ils l'ont perdu : chacun son coin, l'arme levée. Plus le temps passe, plus ils s'écartent de l'endroit où ils l'ont vu.
func _chercher(dt: float) -> float:
	corps.allure = "prudent"
	corps.regarder = true
	_vise = true
	_bas = false
	if escouade.sans_voir > Escouade.PATIENCE:
		escouade.fin_de_recherche(self)
		return rotation.y
	if fixe:
		_balai = sin(_t * 1.1) * 0.9
		corps.cible = global_position + Vector3(sin(rotation.y + _balai) * 6.0, 1.0, cos(rotation.y + _balai) * 6.0)
		return rotation.y
	if _but == Vector3.INF and not escouade.deja_vu(escouade.vu) and not escouade.but_pris(escouade.vu, self):
		# le premier va droit où ils l'ont vu en dernier
		_but = escouade.vu
		_a_t = 9.0
	return _fouiller(dt, escouade.vu, minf(22.0, 7.0 + escouade.sans_voir * 0.5), 2.7)


func _arriver() -> void:
	# il déboule dans l'autre salle, à bout de souffle
	var r := get_parent()
	while r and not r.has_method("prevenir_salle"):
		r = r.get_parent()
	etat = Etat.POSTE
	prevenir = Vector3.ZERO
	corps.jouer("essouffle", 1.0, 0.25)
	if r:
		var e: Escouade = r.prevenir_salle(prevenir)
		if e and e != escouade:
			escouade.membres.erase(self)
			e.ajouter(self)
	escouade.tendre_embuscade(_joueur().global_position, self)


# --- peur -----------------------------------------------------------------------------------------------------------------
func _paniquer(dt: float, j: Joueur, vers: Vector3, dist: float) -> float:
	_vise = false
	corps.viser = false
	corps.allure = ""
	corps.regarder = _a_n == 1
	corps.cible = j.global_position + Vector3(0, 1.4, 0)
	if _a_n == 0:
		_bas = false
		# presque mort, il se traîne en boitant ; sinon il détale
		var boite := vie <= 1.6
		corps.allure = "blesse" if boite else ""
		_veut = _aller(_but, 2.1 if boite else vitesse * 1.35, dt)
		# il court en regardant derrière lui
		corps.regarder = fmod(_a_t, 1.6) < 0.5
		if global_position.distance_to(_but) < 1.5 or _coince > 0.3 or _a_t < 0.0:
			_a_n = 1
			_a_t = randf_range(3.0, 5.0)
			if dist < 7.0 and _voit:
				_se_rendre()
				return rotation.y
			corps.jouer("pleure" if randf() < 0.5 else "tremble", 1.0, 0.25)
		return atan2(_veut.x, _veut.z) if _veut.length() > 0.2 else rotation.y
	# tapi dans un coin, il tremble
	rassurer(dt * 0.10)
	if dist < 6.0 and _voit:
		_se_rendre()
	elif _a_t <= 0.0:
		corps.arreter(0.3)
		if _bete:
			# il n'a jamais vu Soren : il retourne à son poste, les jambes molles
			_bete = false
			peur = 0.3
			etat = Etat.GARDE
			reprendre_poste()
		elif peur < 0.5 + cran * 0.4:
			etat = Etat.COMBAT
			_nouvel_acte()
		else:
			_a_t = 2.5
			corps.jouer("tremble", 1.0, 0.3)
	return atan2(vers.x, vers.z)


## À genoux, les mains en l'air. S'il est épargné, il donne sa réserve et s'en va ; un dur peut reprendre son arme.
func _supplier(dt: float, j: Joueur, vers: Vector3, dist: float) -> float:
	_vise = false
	corps.viser = false
	corps.regarder = true
	corps.cible = j.global_position + Vector3(0, 1.4, 0)
	if _a_t < -2.6 and not _don:
		_don = true
		escouade.dire(self, "don", true)
		Goutte.creer(get_parent(), global_position + Vector3(0, 0.6, 0) + basis.z, 2, 8.0)
	var dos := (-j.camera.global_basis.z).dot(-vers.normalized()) < 0.1
	if _don and not fixe and _a_t < -5.0 and (dos or dist > 13.0):
		_relever_rendu()
		if cran > 0.45 and dos and dist < 14.0 and randf() < 0.4:
			peur = 0.2
			etat = Etat.COMBAT
			escouade.dire(self, "traitre", true)
			acte = Acte.LIBRE
			_a_t = 2.0
			_chargeur = 3
		else:
			etat = Etat.PEUR
			_a_n = 0
			_a_t = 9.0
			_but = _loin_de(j.global_position)
	return atan2(vers.x, vers.z)


func _relever_rendu() -> void:
	add_to_group("cibles")
	corps.arreter(0.3)
	corps.arreter_haut()
	etat = Etat.COMBAT


func fuir_grenade(ou: Vector3) -> void:
	if mort or etat == Etat.RENDU or acte == Acte.A_TERRE or fixe or ferrailleur:
		return
	var d := global_position - ou
	d.y = 0.0
	if d.length() < 0.2:
		d = basis.z * -1.0
	effrayer(0.10)
	_bondir(d.normalized())


## Roulade ou bond dans une direction du monde.
func _bondir(d: Vector3) -> void:
	acte = Acte.ESQUIVE
	_coups = 0
	viseur.visible = false
	_bas = false
	_vise = false
	abri = {}
	_t_esquive = randf_range(2.0, 3.6)
	rotation.y = atan2(d.x, d.z)
	corps.arreter_haut()
	_a_t = corps.jouer("roule", 1.75, 0.08) * 0.82
	Sons.jouer_ici("pas2", global_position, 0.0, 0.7)


# --- combat ------------------------------------------------------------------------------------------------------------------
func _acte(a: Acte, t: float) -> void:
	acte = a
	_a_t = t
	_a_n = 0


func _geste(nom: String, v: float) -> void:
	acte = Acte.GESTE
	_coups = 0
	viseur.visible = false
	_a_t = corps.jouer(nom, v, 0.15) * 0.9


## Que faire maintenant ? Selon la mission, son courage et ce qu'il y a autour.
func _nouvel_acte() -> void:
	var j := _joueur()
	var dist := global_position.distance_to(j.global_position)
	_coups = 0
	viseur.visible = false
	corps.arreter_haut()
	if fixe:
		_acte(Acte.LIBRE, 3.0)
		return
	if prevenir != Vector3.ZERO and etat == Etat.COMBAT:
		if randf() < 0.9 and dist > 4.0:
			_partir_prevenir()
			return
		prevenir = Vector3.ZERO
	if mission == "cherche" and not _voit:
		etat = Etat.CHERCHE
		_but = Vector3.INF
		_attente = randf_range(0.0, 0.8)
		_soupcon = 0.4
		_a_t = 0.0
		_t = 60.0
		abri = {}
		return
	if ferrailleur:
		_acte(Acte.LIBRE, 4.0)
		return
	if mission == "grenade" and peut_lancer(escouade.vu):
		_acte(Acte.GRENADE, 9.0)
		return
	if mission == "assaut" or caractere == "fou":
		_acte(Acte.LAME, 5.0)
		return
	var a := {}
	var d := j.global_position if _voit else escouade.vu
	match mission:
		"flanc":
			a = _choisir_abri(d, 8.0, true)
			if not a.is_empty():
				escouade.dire(self, "flanc")
		"avance":
			a = _choisir_abri(d, 7.0, false, 5.0)
		"repli":
			a = _choisir_abri(d, 18.0, false, 11.0)
		_:
			a = _choisir_abri(d, 9.0 + peur * 6.0 - cran * 2.0, false)
	if a.is_empty():
		abri = {}
		_acte(Acte.LIBRE, randf_range(1.6, 3.0))
		return
	abri = a
	_acte(Acte.COURT, 7.0)


func _protege(j: Joueur) -> bool:
	if abri.is_empty():
		return false
	var v: Vector3 = j.global_position - abri.p
	v.y = 0.0
	return v.length() > 3.0 and abri.dir.dot(v.normalized()) > 0.25


func _combattre(dt: float, j: Joueur, vers: Vector3, dist: float) -> float:
	var face := atan2(vers.x, vers.z)
	var but := j.global_position if _voit or _depuis_vu < 0.6 else escouade.vu
	corps.cible = but + Vector3(0, 0.75 if j.bas else 1.25, 0)
	corps.regarder = true
	corps.allure = ""
	_vise = false
	_bas = false
	corps.penche = lerpf(corps.penche, 0.0, 1.0 - exp(-8.0 * dt))
	_reagir(dt, j, vers, dist)
	match acte:
		Acte.SURPRIS, Acte.GESTE:
			if _a_t <= 0.0:
				_nouvel_acte()
			return face
		Acte.ESQUIVE:
			if _a_t <= 0.0:
				_nouvel_acte()
			return rotation.y
		Acte.A_TERRE:
			if _a_t <= 0.0:
				if _a_n == 0:
					_a_n = 1
					_a_t = randf_range(0.25, 0.8)
				elif _a_n == 1:
					_a_n = 2
					_a_t = corps.jouer("se_leve", 1.15, 0.2)
				else:
					_nouvel_acte()
			return rotation.y
		Acte.COURT:
			return _courir_a_l_abri(dt, j, vers, dist)
		Acte.COUVERT:
			return _rester_a_couvert(dt, j, vers, dist)
		Acte.SORT:
			return _sortir_tirer(dt, j, vers, dist)
		Acte.RECHARGE:
			_bas = abri.get("bas", false)
			if _a_t <= 0.0:
				_chargeur = randi_range(3, 5)
				_acte(Acte.COUVERT if not abri.is_empty() else Acte.LIBRE, randf_range(0.4, 1.2))
			return face
		Acte.GRENADE:
			return _lancer_grenade(dt, j, vers, dist)
		Acte.LAME:
			return _a_la_lame(dt, j, vers, dist)
	return _a_decouvert(dt, j, vers, dist)


## Ce qui ne peut pas attendre : un tir chargé pointé sur lui, un abri tourné, un objet brandi.
func _reagir(_dt: float, j: Joueur, vers: Vector3, dist: float) -> void:
	if _tic_pense > 0.0:
		_tic_pense -= _dt
		return
	_tic_pense = 0.1
	if acte in [Acte.A_TERRE, Acte.ESQUIVE, Acte.SURPRIS] or fixe:
		return
	var axe := -j.camera.global_basis.z
	var vise_moi := axe.dot((centre() - j.camera.global_position).normalized()) > 0.985 and _voit
	if vise_moi and j.charge > 0.55:
		escouade.dire(self, "charge_tir")
		if _t_esquive <= 0.0 and not ferrailleur:
			if acte == Acte.SORT and not abri.is_empty():
				_acte(Acte.COUVERT, randf_range(0.8, 1.6))
				return
			if acte != Acte.COUVERT:
				if randf() < 0.25 + cran * 0.6:
					var c := vers.normalized().cross(Vector3.UP) * (1.0 if randf() < 0.5 else -1.0)
					if _rayon(global_position + Vector3(0, 0.6, 0), global_position + Vector3(0, 0.6, 0) + c * 3.0).is_empty() and _sol_devant(c * 2.5):
						_bondir(c)
						return
				_t_esquive = 1.0
				effrayer(0.05)
	if j.tenu and _voit and dist < 16.0:
		escouade.dire(self, "objet")
	if not j.is_on_floor() and j.get("_mur") != Vector3.ZERO and _voit and _t_mur <= 0.0:
		_t_mur = 9.0
		escouade.dire(self, "mur")
	# il l'a contourné : l'abri ne vaut plus rien
	if acte in [Acte.COUVERT, Acte.SORT, Acte.RECHARGE] and _voit and not _protege(j) and _t_contre <= 0.0:
		_t_contre = 1.5
		effrayer(0.06)
		if randf() < 0.35 + cran * 0.3 and _t_esquive <= 0.0 and dist < 9.0:
			_bondir((vers.normalized().cross(Vector3.UP) * _sens - vers.normalized() * 0.5).normalized())
		else:
			_nouvel_acte()
		return
	# au corps à corps
	if dist < (2.6 if ferrailleur else 3.4) and absf(j.global_position.y - global_position.y) < 1.4 and _voit and acte != Acte.LAME and corps.geste == "" and escouade.autoriser_lame(self):
		if ferrailleur or assurance() > 0.3:
			_frapper(j)
		else:
			_bondir(-vers.normalized())


func _courir_a_l_abri(dt: float, j: Joueur, vers: Vector3, dist: float) -> float:
	var d: Vector3 = abri.p - global_position
	d.y = 0.0
	if d.length() < 0.45:
		var f := mission == "flanc" and _voit
		_acte(Acte.COUVERT, randf_range(0.25, 0.8) if f else randf_range(0.5, 1.4))
		if f:
			escouade.dire(self, "flanc_pret")
		return rotation.y
	if _a_t <= 0.0 or not _protege(j):
		_nouvel_acte()
		if acte == Acte.COURT:
			_acte(Acte.LIBRE, 1.5)
		return rotation.y
	var flanc := mission == "flanc"
	_veut = _aller(abri.p, vitesse * (1.42 if flanc else 1.3), dt, flanc)
	# en avançant, il tire ; en courant à l'abri, il baisse la tête et court
	if _voit and mission in ["avance", "appui"] and dist < 15.0 and d.length() > 3.0 and assurance() > 0.55:
		_veut *= 0.72
		_vise = true
		if _coups <= 0 and _chargeur > 0 and _entre < -0.9 and escouade.autoriser_tir(self):
			_rafale(2, false)
		return atan2(vers.x, vers.z)
	_bas = d.length() < 2.2 and abri.bas
	return atan2(_veut.x, _veut.z) if _veut.length() > 0.3 else rotation.y


func _rester_a_couvert(dt: float, j: Joueur, vers: Vector3, _dist: float) -> float:
	_bas = abri.get("bas", false)
	var d: Vector3 = abri.p - global_position if not abri.is_empty() else Vector3.ZERO
	d.y = 0.0
	if d.length() > 0.25:
		_veut = d.normalized() * minf(3.0, d.length() * 5.0)
	if _a_t > 0.0:
		return atan2(vers.x, vers.z)
	if mission in ["flanc", "avance", "repli", "assaut", "grenade", "cherche"] and _a_n == 0:
		_a_n = 1
		if mission != "flanc" or not _protege(j):
			_nouvel_acte()
			return atan2(vers.x, vers.z)
	if _chargeur <= 0:
		_acte(Acte.RECHARGE, 0.0)
		_a_t = corps.geste_haut("recharge", 1.25)
		Sons.jouer_ici("pince", global_position, -6.0, 1.3)
		escouade.dire(self, "recharge")
		return atan2(vers.x, vers.z)
	if escouade.sans_voir > 4.0 and not _voit:
		# plus rien à voir d'ici
		if mission == "cherche" or escouade.sans_voir > 7.0:
			mission = "cherche"
			_nouvel_acte()
		else:
			_a_t = 0.6
			escouade.dire(self, "perdue")
		return atan2(vers.x, vers.z)
	if not escouade.autoriser_tir(self):
		_a_t = randf_range(0.2, 0.45)
		return atan2(vers.x, vers.z)
	# de quel côté sortir : celui d'où on le voit
	_sort_cote = 0.0
	if not abri.bas:
		var g: Vector3 = Vector3(abri.dir.z, 0, -abri.dir.x)
		var oeil := j.global_position + Vector3(0, 1.3, 0)
		var libre := []
		for s in [1.0, -1.0]:
			if abri.g if s > 0.0 else abri.d:
				if _rayon(abri.p + g * s * 0.95 + Vector3(0, 1.4, 0), oeil).is_empty():
					libre.append(s)
		if libre.is_empty():
			_a_t = 0.4
			if randf() < 0.25:
				_nouvel_acte()
			return atan2(vers.x, vers.z)
		_sort_cote = libre[randi() % libre.size()]
	_acte(Acte.SORT, 3.0)
	return atan2(vers.x, vers.z)


## Il se découvre, vise un instant, lâche sa rafale et se remet à l'abri. C'est là qu'il faut le toucher.
func _sortir_tirer(_dt: float, _j: Joueur, vers: Vector3, _dist: float) -> float:
	_vise = true
	var place: Vector3 = abri.p if not abri.is_empty() else global_position
	if _sort_cote != 0.0:
		place += Vector3(abri.dir.z, 0, -abri.dir.x) * _sort_cote * 0.92
		corps.penche = lerpf(corps.penche, -_sort_cote * 0.6, 0.2)
	var d := place - global_position
	d.y = 0.0
	if d.length() > 0.12:
		_veut = d.normalized() * minf(3.6, d.length() * 7.0)
	if _a_n == 0:
		# le temps de viser : plus long quand il tremble
		_a_n = 1
		_a_t = 0.34 + peur * 0.35 + (0.2 if caractere == "bleu" else 0.0)
	elif _a_n == 1 and _a_t <= 0.0:
		_a_n = 2
		var appui := mission == "appui" and escouade.manoeuvre in ["deborder", "deloger", "bonds"]
		_rafale(4 if appui else randi_range(3, 4), appui and randf() < 0.6)
		if appui:
			escouade.dire(self, "appui")
		_a_t = 1.4
	elif _a_n == 2 and (_coups <= 0 or _a_t <= 0.0):
		_coups = 0
		viseur.visible = false
		if randf() < 0.22 + peur * 0.1 and not abri.is_empty():
			_nouvel_acte()
		else:
			_acte(Acte.COUVERT, randf_range(0.5, 1.2) * (1.35 - assurance() * 0.6))
	return atan2(vers.x, vers.z)


## Sans abri : il tourne autour, tire en marchant, garde ses distances.
func _a_decouvert(dt: float, j: Joueur, vers: Vector3, dist: float) -> float:
	_vise = _voit or _depuis_vu < 1.0
	var n := vers / maxf(dist, 0.01)
	var lat := Vector3(n.z, 0, -n.x)
	_t_sens -= dt
	if _t_sens <= 0.0:
		_t_sens = randf_range(0.8, 2.2)
		if randf() < 0.5:
			_sens *= -1.0
	if fixe:
		_bas = _coups <= 0 and _entre > -0.5
	elif ferrailleur:
		# il avance droit, lourdement ; les autres marchent dans son ombre
		var a := 1.0 if dist > 8.0 or not _voit else (-0.4 if dist < 3.5 else 0.15)
		_veut = (_aller(j.global_position if _voit else escouade.vu, 1.0, dt) if a > 0.5 else n * a) * vitesse * (0.45 if _coups > 0 else 1.0) * (1.5 if vie < _vie0 * 0.35 else 1.0)
		_veut += lat * _sens * vitesse * 0.3
		if randf() < dt * 0.05:
			escouade.dire(self, "gros")
	elif not _voit and _depuis_vu > 0.8:
		_veut = _aller(escouade.vu, vitesse, dt)
		if escouade.sans_voir > 6.5:
			mission = "cherche"
			_nouvel_acte()
			return rotation.y
	else:
		var a := 0.9 if dist > 13.0 else (-1.0 if dist < 5.0 else 0.1)
		_veut = (lat * _sens * 0.85 + n * a).limit_length(1.0) * vitesse * (0.62 if _coups > 0 else 0.85)
	if _coups <= 0 and _voit and _entre < (-0.8 if not ferrailleur else -0.5) and escouade.autoriser_tir(self):
		if _chargeur <= 0:
			_chargeur = randi_range(3, 5)
			_acte(Acte.RECHARGE, 0.0)
			_a_t = corps.geste_haut("recharge2", 1.4)
			escouade.dire(self, "recharge")
			return atan2(vers.x, vers.z)
		_rafale(5 if ferrailleur else randi_range(3, 4), ferrailleur and randf() < 0.4)
	if _a_t <= 0.0:
		_nouvel_acte()
	return atan2(vers.x, vers.z)


## Il fonce, la lame sortie, en zigzag, et frappe.
func _a_la_lame(dt: float, j: Joueur, vers: Vector3, dist: float) -> float:
	corps.bras_libre = true
	if corps.geste in ["coup1", "coup2", "poignard", "poing", "pied"]:
		_porter_le_coup(j, vers, dist)
		return atan2(vers.x, vers.z) if corps.avancee() < 0.35 else rotation.y
	if _a_n == 1:
		# le coup est parti : il rompt, ou il enchaîne s'il est fou
		_a_n = 0
		if caractere == "fou" and randf() < 0.55 and dist < 3.5:
			_frapper(j)
			return rotation.y
		mission = "appui"
		if caractere != "fou":
			acte = Acte.ESQUIVE
			_a_t = corps.jouer("saute_ar", 1.6, 0.1) * 0.8
			_t_esquive = 2.0
			return rotation.y
		_a_t = 5.0
	if _a_t <= 0.0:
		mission = "appui"
		_acte(Acte.LIBRE, 1.5)
		return rotation.y
	if randf() < dt * 0.25:
		escouade.dire(self, "fou" if caractere == "fou" else "rage")
	var v := _aller(j.global_position if _voit else escouade.vu, vitesse * (1.5 if caractere == "fou" else 1.38), dt)
	var lat := Vector3(vers.z, 0, -vers.x).normalized()
	if dist > 4.5:
		v += lat * sin(Time.get_ticks_msec() * 0.006 + _poste.x) * 2.6
	_veut = v
	if dist < 2.7 and absf(j.global_position.y - global_position.y) < 1.4:
		if escouade.autoriser_lame(self):
			_frapper(j)
		else:
			_veut = lat * _sens * vitesse * 0.8
	return atan2(vers.x, vers.z) if dist < 6.0 else atan2(v.x, v.z)


func _frapper(_j: Joueur) -> void:
	acte = Acte.LAME
	_a_n = 1
	_a_t = 3.0
	_coups = 0
	viseur.visible = false
	_touche_lame = false
	_vise = false
	corps.arreter_haut()
	var g: String = (["poing", "pied"] if ferrailleur else ["coup1", "poignard", "coup2"])[randi() % (2 if ferrailleur else 3)]
	corps.jouer(g, {"coup1": 0.62, "poignard": 1.5, "coup2": 1.35, "poing": 1.1, "pied": 1.2}[g], 0.1)
	Sons.jouer_ici("lame", global_position, -2.0, 0.7 if ferrailleur else 1.0)


func _porter_le_coup(j: Joueur, vers: Vector3, dist: float) -> void:
	var a := corps.avancee()
	var n := vers / maxf(dist, 0.01)
	# un élan court, juste avant l'impact
	if a > 0.22 and a < 0.55 and dist > 1.1:
		velocity.x = n.x * (3.0 if ferrailleur else 7.5) * _lent
		velocity.z = n.z * (3.0 if ferrailleur else 7.5) * _lent
	if not _touche_lame and a > 0.36 and a < 0.62 and dist < (2.1 if ferrailleur else 1.6) and absf(j.global_position.y - global_position.y) < 1.5:
		_touche_lame = true
		var e := j.energie
		j.blesser(degats_lame, global_position)
		if j.energie < e:
			escouade.il_saigne(self)


# --- grenade ---------------------------------------------------------------------------------------------------------------------
func peut_lancer(p: Vector3) -> bool:
	var d := global_position.distance_to(p)
	if ferrailleur or fixe or d < 6.0 or d > 24.0 or acte in [Acte.A_TERRE, Acte.ESQUIVE, Acte.LAME]:
		return false
	# la cloche passe-t-elle ?
	var a := global_position + Vector3(0, 1.9, 0)
	var haut := (a + p) * 0.5 + Vector3(0, 1.0 + d * 0.13, 0)
	return _rayon(a, haut).is_empty() and _rayon(haut, p + Vector3(0, 0.5, 0)).is_empty()


func _lancer_grenade(_dt: float, _j: Joueur, _vers: Vector3, _dist: float) -> float:
	var d := escouade.vu - global_position
	if _a_n == 0:
		_a_n = 1
		mission = "appui"
		_a_t = corps.jouer("grenade", 1.35, 0.15)
		escouade.dire(self, "grenade", true)
	elif _a_n == 1 and (corps.avancee() > 0.47 or corps.geste != "grenade"):
		_a_n = 2
		var g := Grenade.new()
		get_parent().add_child(g)
		g.global_position = corps.main_gauche()
		g.envoyer(escouade.vu, self)
	elif _a_n == 2 and _a_t <= 0.0:
		_nouvel_acte()
	return atan2(d.x, d.z)


# --- tir -------------------------------------------------------------------------------------------------------------------------------
## large : il tire autour pour lui faire baisser la tête, pas pour toucher.
func _rafale(n: int, large: bool) -> void:
	_coups = n
	_entre = 0.0 if acte == Acte.SORT else 0.32
	_vise_sur = not large
	_chargeur -= 1
	viseur.visible = true


func _tirer(dt: float, j: Joueur) -> void:
	_entre -= dt
	viseur.visible = _coups > 0
	if _coups <= 0 or _entre > 0.0:
		return
	if not _voit and _depuis_vu > 0.7:
		_coups = 0
		return
	var maintenant := Time.get_ticks_msec()
	if maintenant - _dernier_tir < 70:
		return
	_dernier_tir = maintenant
	_coups -= 1
	_entre = (0.17 if ferrailleur else 0.15) if _coups > 0 else 0.0
	var o := corps.bouche()
	# le canon dépasse d'un muret ou d'un angle : on vérifie depuis l'œil
	if not _rayon(global_position + Vector3(0, 1.45, 0), o).is_empty():
		_coups = 0
		return
	var but := j.global_position + Vector3(0, (0.95 if j.bas else 1.75) * 0.6, 0)
	var v := VITESSE_TIR * (0.88 if ferrailleur else 1.0)
	# il anticipe, plus ou moins bien
	but += Vector3(j.velocity.x, 0, j.velocity.z) * (o.distance_to(but) / v) * minf(0.95, 0.38 + cran * 0.58)
	var ecart := ECART_TIR + peur * 0.05 + (0.022 if Vector2(j.velocity.x, j.velocity.z).length() > 9.0 else 0.0) + (0.0 if _vise_sur and _coups % 2 == 0 else 0.024)
	if not _vise_sur:
		ecart += 0.07
	var d := (but - o).normalized()
	d = (d + Vector3(randfn(0, ecart), randfn(0, ecart * 0.6), randfn(0, ecart))).normalized()
	var p: Orbe = ORBE.instantiate()
	get_parent().add_child(p)
	p.lancer(o, d * v, degats_tir)
	get_tree().call_group("traqueuse", "entendre_autre", global_position, 0.30)
	p.tireur = self
	corps.recul(0.55 if ferrailleur else 0.4)
	var e := Effets.ici(self)
	e.gerbe(o, d, Color(1.0, 0.45, 0.2), 5, 7.0, 26.0, 0.05, 0.16)
	e.eclairer(o, Color(1.0, 0.4, 0.2), 1.6, 5.0)
	Sons.jouer_ici("tir_pirate", o, -3.0, 0.75 if ferrailleur else randf_range(0.95, 1.08))


# --- image ---------------------------------------------------------------------------------------------------------------------------------
func _process(dt: float) -> void:
	if corps == null:
		return
	var j := _joueur()
	var d := j.global_position.distance_to(global_position) if j else 0.0
	# de loin, une image sur deux ou trois suffit
	_loin += 1
	var pas := 1 if d < 26.0 or corps.au_sol else (2 if d < 45.0 else 4)
	_tourne += dt
	if _loin % pas != 0:
		return
	var h := _tourne * (_lent if not mort else 1.0)
	_tourne = 0.0
	if mort:
		corps.image(h)
		return
	corps.accroupi = _bas
	corps.viser = _vise and corps.geste == ""
	corps.bras_libre = not ferrailleur and (acte == Acte.LAME or caractere == "fou")
	corps.tremble = clampf(peur * 1.2 - cran * 0.5, 0.0, 1.0)
	var v := get_real_velocity() if not _fige() else Vector3.ZERO
	v.y = 0.0
	# tourner sur place fait faire de petits pas
	var l := absf(wrapf(rotation.y - _lacet_avant, -PI, PI)) / maxf(h, 0.001)
	_lacet_avant = rotation.y
	if v.length() < 0.35 and l > 1.6 and corps.geste == "" and not _bas:
		v = basis.z * 0.55
	corps.vitesse = v / maxf(_lent, 0.01)
	corps.image(h)
	bouche.global_position = corps.bouche()
	if viseur.visible:
		viseur.scale = Vector3.ONE * (0.55 + 0.25 * sin(Time.get_ticks_msec() * 0.03)) * (1.5 if ferrailleur else 1.0)
	# les pas s'entendent : on devine celui qui contourne
	var q := int(corps.phase() * 2.0)
	if q != _pas:
		_pas = q
		if v.length() > 1.2 and d < 22.0 and corps.geste == "":
			Sons.jouer_ici("pas%d" % randi_range(1, 3), global_position, -13.0 + v.length() * 1.3 + (4.0 if ferrailleur else 0.0), 0.7 if ferrailleur else randf_range(0.9, 1.1))
