class_name Forges
extends Canyon
## Une zone des Forges du soir, sous la Cité muette. La fournaise gronde, et très loin, des marteaux battent encore tout seuls.
## Le décor vient de outils/forges.py (la Descente) et outils/marteaux.py (les Halles), avec leurs outils communs, forges_*.py.

## Depuis l'écran de départ : le nom d'un repère du groupe Reprises.
static var lieu := ""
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
		if lieu != "" and has_node("Reprises/" + lieu):
			var m: Marker3D = $Reprises.get_node(lieu)
			joueur.global_position = m.global_position
			joueur.reprise = m.global_position
			joueur.orienter(float(m.get_meta("lacet", 0.0)))
			joueur.reset_physics_interpolation()
	lieu = ""
	if has_node("Cloches"):
		for c: ClocheForge in $Cloches.get_children():
			c.frappe.connect(_sonner_cloche)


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
	var b: Couveuse = $Decor/Couveuse
	if n < 3:
		b.sursauter(n)
	else:
		b.plonger()
