class_name Chutes
extends Region
## Les Chutes suspendues, première salle : le Défilé de l'ouest. Un essai d'ambiance, ouvert depuis l'écran de départ.
## Le décor vient de outils/chutes.py. Ici : le vent, l'écho du canyon, et les mines des pirates qu'on entend de très loin.

const EAU := -2.25
var _mine := 0.0


func _ready() -> void:
	zone = "chutes"
	essai = ""
	sauvegarde = ""
	super()
	Sons.resonner(true)
	_mine = randf_range(20.0, 45.0)
	# une seule nappe pour le bassin et la rivière : ses bords sont sous la berge
	($Eau as MeshInstance3D).material_override.set_shader_parameter("rond", false)
	hud.dire("Essai d'ambiance : le Défilé de l'ouest, première salle des Chutes suspendues.", 5.0)


func _fond() -> Array:
	return ["vent", -21.0]


func _physics_process(dt: float) -> void:
	super(dt)
	# on patauge dans le bassin et la rivière
	var p := joueur.global_position
	joueur.immersion = clampf(EAU - p.y, 0.0, 3.0) if p.x < -66.0 and p.z < 20.0 else 0.0
	_mine -= dt
	if _mine < 0.0:
		# un coup de mine, très loin dans le canyon : sourd, grave, et le lieu le renvoie
		_mine = randf_range(50.0, 120.0)
		Sons.jouer("explose", randf_range(-33.0, -27.0), randf_range(0.5, 0.65))


func _exit_tree() -> void:
	Sons.resonner(false)
	super()
