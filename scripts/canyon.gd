class_name Canyon
extends Region
## Une zone du canyon des Chutes suspendues : le Défilé de l'ouest, les Terrasses... Le décor vient de outils/<zone>.py.
## Ici : le vent, l'écho du canyon, les mines des pirates qu'on entend de très loin, l'eau où l'on patauge, et l'arrivée par une porte.

## Le nom de la zone, comme dans Region.SCENES.
@export var nom_zone := "chutes"
## Niveau de l'eau : plus bas, Soren a les pieds dedans.
@export var niveau_eau := -2.25
var _mine := 0.0


func _ready() -> void:
	zone = nom_zone
	# depuis l'écran de départ, ou lancée toute seule : un essai, sans toucher à la partie
	var direct := essai == nom_zone or passage.is_empty() and zone_reprise() != nom_zone
	essai = ""
	if direct:
		sauvegarde = ""
	super()
	Sons.resonner(true)
	_mine = randf_range(20.0, 45.0)
	# une seule nappe pour les bassins et la rivière : ses bords sont sous la berge
	if has_node("Eau"):
		($Eau as MeshInstance3D).material_override.set_shader_parameter("rond", false)
	if direct:
		hud.dire("Accès direct, pour l'essai : %s." % NOMS.get(nom_zone, nom_zone), 4.0)


## On arrive par une porte : un repère « Arrivee_<d'où l'on vient> » dit où poser Soren, et vers où il regarde.
func _arriver(entree: String) -> void:
	var m := get_node_or_null("Arrivee_" + entree) as Node3D
	if m:
		joueur.global_position = m.global_position
		joueur.reprise = joueur.global_position
		joueur.orienter(float(m.get_meta("lacet", 0.0)))
		joueur.reset_physics_interpolation()


func _fond() -> Array:
	return ["vent", -21.0]


func _physics_process(dt: float) -> void:
	super(dt)
	# on patauge dans les bassins et la rivière ; là où c'est profond, la tête passe dessous
	joueur.immersion = clampf(niveau_eau - joueur.global_position.y, 0.0, 3.0)
	_mine -= dt
	if _mine < 0.0:
		# un coup de mine, très loin dans le canyon : sourd, grave, et le lieu le renvoie
		_mine = randf_range(50.0, 120.0)
		Sons.jouer("explose", randf_range(-33.0, -27.0), randf_range(0.5, 0.65))


func _exit_tree() -> void:
	Sons.resonner(false)
	super()
