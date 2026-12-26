class_name Carillon
extends CristalChanteur
## Grand cristal de l'antre. Il sonne fort quand on le touche : c'est l'appât. La Tympane qui le percute le brise,
## et il repousse après un moment.

const REPOUSSE := 26.0
var brise := false
var _pousse := 0.0


func _ready() -> void:
	super()
	_voix.volume_db = 3.0


func toucher(n: float, p: Vector3) -> void:
	if brise:
		return
	super(n, p)
	Ouie.faire(self, global_position, 1.0)


func briser(elan: Vector3) -> void:
	if brise:
		return
	brise = true
	collision_layer = 0
	_dessin.visible = false
	remove_from_group("cibles")
	var e := Effets.ici(self)
	for k in 4:
		e.debris(global_position + Vector3(0, haut * (0.12 + 0.2 * k), 0), (elan.normalized() + Vector3.UP * 0.4).normalized(), TEINTES[note], 8, 7.5, 0.24)
	for k in 3:
		Etincelles.creer(get_parent(), global_position + Vector3(0, haut * (0.15 + 0.3 * k), 0), TEINTES[note], 14, 9.0, 0.2)
	Sons.jouer_ici("explose", centre(), -1.0, 1.7)
	_voix.play()
	_pousse = REPOUSSE


func _process(dt: float) -> void:
	super(dt)
	if not brise:
		return
	_pousse -= dt
	if _pousse > 0.0:
		return
	# pas sous les pieds de quelqu'un
	for g in ["joueur", "boss"]:
		for n in get_tree().get_nodes_in_group(g):
			if Vector2(n.global_position.x - global_position.x, n.global_position.z - global_position.z).length() < (5.5 if g == "boss" else 2.6):
				_pousse = 1.0
				return
	brise = false
	collision_layer = 5
	add_to_group("cibles")
	_dessin.visible = true
	var fin := _dessin.scale
	_dessin.scale = fin * 0.05
	create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).tween_property(_dessin, "scale", fin, 1.4)
	lueur = 0.7
