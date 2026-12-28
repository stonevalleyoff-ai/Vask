class_name Epreuve
extends Node3D
## Salle d'épreuve oumée : un lieu à part, fait pour essayer un seul pouvoir. Quelques épreuves, puis une grande salle libre.
## Tomber ramène au début de l'épreuve en cours. Les salles sont fabriquées par outils/epreuve.py.

const POUVOIRS := ["frein", "portail", "ancre", "memoire", "echo", "moteur"]
const NOMS := {"frein": "le Frein", "portail": "le portail", "ancre": "l'Ancre", "memoire": "la Mémoire", "echo": "l'Écho", "moteur": "le moteur du temps"}
# load et non preload : ces scènes et ces scripts se citent en rond, et le premier lu se retrouverait sans son script
var RODEUR: PackedScene = load("res://scenes/rodeur.tscn")
@export var pouvoir := "portail"
@export var reprises := PackedVector3Array()
@export var seuils := PackedFloat32Array()
@export var titres := PackedStringArray()
@export var conseils := PackedStringArray()
## Rempli par la région quand Soren vient chercher un pouvoir : où le renvoyer, avec quoi. Vide : c'est un essai, on revient à la zone d'essai.
static var retour := {}
var _salle := -1
var _sort := false
var _fini := 0.0
var _fond := 0.0                      # temps passé au fond d'un puits
var _pierre: ShaderMaterial
@onready var joueur: Joueur = $Joueur
@onready var hud: CanvasLayer = $HUD


static func scene(p: String) -> String:
	return "res://scenes/epreuve_%s.tscn" % p


func _ready() -> void:
	joueur.message.connect(hud.dire)
	joueur.mort.connect(func(): get_tree().call_group("remise", "remise"))
	joueur.reprise_lacet = 0.0
	joueur.a_frein = pouvoir == "frein"
	$Sortie.active.connect(_sortir)
	$Debut.active.connect(_recommencer)
	if has_node("Combat"):
		$Combat.active.connect(_combat)
	_volants()
	# la pierre d'ici est neuve, et la lumière court le long des lignes
	for m in $Habits.find_children("*", "MeshInstance3D", true, false):
		if m.mesh and m.mesh.surface_get_material(0) is ShaderMaterial:
			_pierre = m.mesh.surface_get_material(0)
			_pierre.set_shader_parameter("pouls", 1.0)
			_pierre.set_shader_parameter("fissures", 0.25)
			break
	$HUD._voile = 1.0
	if not retour.is_empty():
		joueur.energie_max = retour.etat.get("energie_max", 100.0)
		joueur.energie = joueur.energie_max
		joueur.temps_charge = Joueur.TEMPS_CHARGE * float(retour.etat.get("part_charge", 1.0))
		$Sortie.texte = "Sortie. Elle s'ouvrira quand tu auras le solide d'or."
	_entrer(0)


## De grands solides qui tournent lentement dans le vide.
func _volants() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = 5
	for q in [[-24, 9, -14, 3.4], [26, 4, -26, 4.4], [-27, -6, -48, 5.2], [30, 16, -72, 3.8], [-26, 20, -86, 4.6], [34, -9, -100, 5.6], [-34, 6, -128, 4.2], [18, -14, -18, 2.6]]:
		var m := MeshInstance3D.new()
		m.mesh = Bloc.boite(Vector3.ONE * q[3], Bloc.Matiere.PALE if r.randf() < 0.5 else Bloc.Matiere.DORE)
		m.material_override = Bloc.peint()
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.position = Vector3(q[0], q[1], q[2])
		m.rotation = Vector3(r.randf() * TAU, r.randf() * TAU, 0.6)
		$Volants.add_child(m)


func _entrer(i: int) -> void:
	_salle = i
	joueur.reprise = reprises[i]
	hud.objectif(titres[i])
	hud.dire(conseils[i], 6.5)


func _physics_process(dt: float) -> void:
	if not retour.is_empty() and not _sort and $Trophee.pris:
		_fini += dt
		if _fini > 2.4:
			_sortir()
	var p := joueur.global_position
	for i in range(reprises.size() - 1, maxi(_salle, 0), -1):
		if p.z < seuils[i] and p.y > reprises[i].y - 1.0 and joueur.au_sol():
			_entrer(i)
			break
	# au fond d'un puits sans pouvoir en sortir : la salle le remonte
	_fond = _fond + dt if joueur.au_sol() and p.y < reprises[maxi(_salle, 0)].y - 10.0 else 0.0
	if p.y < reprises[maxi(_salle, 0)].y - (34.0 if pouvoir == "portail" else 14.0) or _fond > 1.6:
		_fond = 0.0
		joueur.reapparaitre()
		if joueur.portails and joueur.portails.charges < 2:
			joueur.portails.recharger(2)


func _process(dt: float) -> void:
	for m in $Volants.get_children():
		m.rotate(Vector3(0.3, 1, 0.2).normalized(), dt * 0.12 * MoteurTemps.k)
	if pouvoir == "moteur" and _pierre:
		_pierre.set_shader_parameter("pouls", MoteurTemps.k)


func _sortir() -> void:
	if _sort:
		return
	if not retour.is_empty() and not $Trophee.pris:
		hud.dire("Le terminal reste froid. L'épreuve n'est pas finie.", 3.0)
		return
	_sort = true
	hud.noir = true
	await get_tree().create_timer(0.7).timeout
	if not retour.is_empty():
		var r := retour
		retour = {}
		r.etat[r.don] = true
		Region.passage = r
		get_tree().change_scene_to_file(Region.SCENES[r.zone])
		return
	get_tree().change_scene_to_file("res://scenes/dunes.tscn")


func _recommencer() -> void:
	if joueur.portails:
		joueur.portails.fermer()
		joueur.portails.charges = 4
	if joueur.outil:
		joueur.outil.remettre()
	joueur.reprise = reprises[0]
	joueur.reapparaitre()
	_salle = -1
	_entrer(0)


## Deux Rôdeurs, pour essayer le pouvoir en plein combat.
func _combat() -> void:
	if get_tree().get_nodes_in_group("pirates_essai").size() > 1:
		return
	for s in [-1.0, 1.0]:
		var p: Pirate = RODEUR.instantiate()
		p.position = Vector3(s * 5.0, reprises[-1].y, $Combat.position.z + (-14.0 if pouvoir == "frein" else 12.0))
		p.add_to_group("pirates_essai")
		add_child(p)
	hud.dire("La Main Noire. Bouge.", 2.0)
