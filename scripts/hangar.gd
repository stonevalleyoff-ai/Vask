class_name Hangar
extends Node3D
## Le hangar des drones : la porte se ferme derrière Soren, le Ferrailleur en chef se retourne.
## Le battre ouvre la porte du forage.

@export var entree: NodePath
@export var sortie: NodePath
@export var chef: NodePath
@export var demi := Vector2(16, 17)
var _etat := 0
var _t := 0.0
@onready var region: Region = get_parent()
@onready var _chef: Chef = get_node(chef)
@onready var _joueur: Joueur = get_parent().get_node("Joueur")


func _ready() -> void:
	(func(): get_node(entree).ouvrir()).call_deferred()
	_chef.vaincu.connect(_victoire)
	_joueur.mort.connect(func():
		if _etat >= 1 and _etat < 3:
			_joueur.reprise = global_position + Vector3(-demi.x + 1.5, 0.2, 0)
			_chef.recommencer())


func deja_battu() -> void:
	_etat = 3
	_chef.queue_free()
	(func(): get_node(entree).ouvrir(); get_node(sortie).ouvrir()).call_deferred()


func _physics_process(dt: float) -> void:
	_t += dt
	var d := _joueur.global_position - global_position
	match _etat:
		0:
			if region.chef_battu:
				deja_battu()
			elif absf(d.x) < demi.x and absf(d.z) < demi.y and d.y < 6.0 and _joueur.au_sol():
				_etat = 1
				_t = 0.0
				get_node(entree).fermer()
				Sons.jouer("presse", -4.0)
				region.hud.dire("« Une griffe sur le logo de la guilde... Delk va m'adorer. »", 3.6)
				region.hud.objectif("Le Ferrailleur en chef\nVise le compresseur, dans son dos")
		1:
			_joueur.reprise = global_position + Vector3(-demi.x + 1.5, 0.2, 0)
			_joueur.reprise_lacet = -PI / 2.0
			var v := _joueur.global_position - _chef.global_position
			_chef.rotation.y = lerp_angle(_chef.rotation.y, atan2(v.x, v.z), 1.0 - exp(-2.4 * dt))
			if _t > 2.2:
				_etat = 2
				_chef.attaquer()
		2:
			_joueur.reprise = global_position + Vector3(-demi.x + 1.5, 0.2, 0)


func _victoire(p: Vector3) -> void:
	_etat = 3
	region.chef_battu = true
	for n in [entree, sortie]:
		get_node(n).ouvrir()
	Sons.jouer("porte", -3.0)
	for d in get_tree().get_nodes_in_group("drones"):
		if d.global_position.distance_to(global_position) < 30.0:
			d.toucher(99.0, d.global_position)
	var o: Objet = Region.OBJET.instantiate()
	o.name = "AimantChef"
	o.genre = Objet.Genre.AIMANT
	o.texte = "Module aimant : l'énergie que lâchent les ennemis vient à toi."
	o.position = Vector3(p.x, global_position.y, p.z) + (global_position - p).normalized() * Vector3(1.8, 0, 1.8)
	o.pris.connect(region._pris)
	region.get_node("Objets").add_child(o)
	region.hud.dire("Le Ferrailleur en chef est à terre. La porte du forage est ouverte.", 4.5)
	region.hud.objectif("Ramasse son module, puis va au forage")
	region._sauver()
