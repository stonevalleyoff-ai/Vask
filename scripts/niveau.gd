extends Node3D
## Zone d'essai des Dunes de verre : repères de reprise, combat, Frein, objectifs.

# load et non preload : ces scènes et ces scripts se citent en rond, et le premier lu se retrouverait sans son script
var PIRATE: PackedScene = load("res://scenes/rodeur.tscn")
var GROS: PackedScene = load("res://scenes/ferrailleur.tscn")
const REPRISES := [[-99.0, Vector3(0, 0.05, 4)], [54.0, Vector3(0, 4.45, -55)], [95.0, Vector3(0, 4.45, -96)], [132.0, Vector3(0, 4.45, -133)], [148.0, Vector3(0, 4.45, -148.4)], [193.0, Vector3(0, 4.45, -194)]]

var _repere := 0
var _combat := 0
var _restants := 0
@onready var joueur: Joueur = $Joueur
@onready var hud: CanvasLayer = $HUD


func _ready() -> void:
	joueur.message.connect(hud.dire)
	for t in $Terminaux.get_children():
		t.active.connect(_epreuve.bind(t.epreuve))


## Un terminal oumé envoie Soren dans la salle d'épreuve de son pouvoir.
func _epreuve(pouvoir: String) -> void:
	if hud.noir:
		return
	hud.noir = true
	joueur.actif = false
	await get_tree().create_timer(0.7).timeout
	get_tree().change_scene_to_file(Epreuve.scene(pouvoir))


func distance() -> float:
	return -joueur.global_position.z


func combat() -> int:
	return _combat


func _physics_process(_dt: float) -> void:
	var d := distance()
	for i in range(REPRISES.size() - 1, _repere, -1):
		if d > REPRISES[i][0] and joueur.au_sol():
			_repere = i
			joueur.reprise = REPRISES[i][1]
			if i > 1:
				joueur.energie = minf(joueur.energie_max, joueur.energie + 25.0)
			break
	if joueur.global_position.y < -14.0:
		joueur.energie = maxf(1.0, joueur.energie - 10.0)
		joueur.reapparaitre()
	if _combat == 0 and d > 97.0:
		_lancer_combat()
	if not joueur.a_frein and joueur.global_position.distance_to($Frein.global_position) < 2.6:
		joueur.a_frein = true
		$Frein.visible = false
		$Porte2.ouvrir()
		Sons.jouer("energie", -4.0)
		Etincelles.creer(self, $Frein.global_position, Color("8fe9ff"), 40, 7.0, 0.12)
		hud.dire("Frein obtenu. Charge le canon jusqu'au bip, puis " + ("bouton Frein" if DisplayServer.is_touchscreen_available() else "clic droit ou F") + " : tout ralentit autour de l'impact.", 7.0)
	hud.objectif(_objectif(d))


func _process(dt: float) -> void:
	$Frein.rotate_y(dt)


func _objectif(d: float) -> String:
	if d > 193.0:
		return "Fin de la zone d'essai"
	if d > 172.0:
		return "Ralentis la plateforme et traverse"
	if joueur.a_frein:
		return "Passe les presses avec le Frein"
	if _combat == 2:
		return "Entre dans le temple oumé"
	if _combat == 1:
		return "Élimine la Main Noire : %d" % _restants
	if d > 66.0:
		return "Saute en longeant un des murs dorés"
	if d > 50.0:
		return "Glisse sous la barre"
	if d > 30.0:
		return "Saute et agrippe le rebord"
	return "Suis les marques dorées"


func _lancer_combat() -> void:
	_combat = 1
	hud.dire("La Main Noire. Bouge.", 3.0)
	for e in [[PIRATE, -6, 112], [PIRATE, 8, 114], [PIRATE, -3, 121], [GROS, 3, 125]]:
		var p: Pirate = e[0].instantiate()
		p.position = Vector3(e[1], 4.45, -e[2])
		p.vaincu.connect(_vaincu)
		add_child(p)
		_restants += 1


func _vaincu(_p: Pirate) -> void:
	_restants -= 1
	if _restants <= 0:
		_combat = 2
		$Porte1.ouvrir()
		Sons.jouer("porte", -4.0)
		hud.dire("Voie ouverte.", 3.0)
