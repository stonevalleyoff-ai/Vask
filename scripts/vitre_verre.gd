class_name VitreVerre
extends StaticBody3D
## Une vitre soufflée d'un seul jet, en travers d'un passage. Les tirs n'y font rien ; une bulle qui éclate tout près la brise.

signal brisee
@export var nom_fait := ""            # le fait retenu dans la partie
@export var portee := 5.0
## Vrai : rien ne la brise, elle s'ouvre quand l'histoire le veut.
@export var sourde := false
@export var refus := "Tes tirs glissent dessus. Il faudrait un vrai choc."
var _dit := 0.0


func _ready() -> void:
	add_to_group("souffles")
	add_child(ArbreVerre.dessin("vitre"))
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = Vector3(5.2, 4.7, 0.5)
	f.position = Vector3(0, 2.35, 0)
	add_child(f)


func _process(dt: float) -> void:
	_dit -= dt


func toucher(_n: float, p: Vector3) -> void:
	Sons.jouer_ici("tesson1", p, -4.0, 0.7)
	if _dit <= 0.0 and refus != "":
		_dit = 8.0
		get_tree().get_first_node_in_group("joueur").message.emit(refus, 3.0)


func recevoir_souffle(p: Vector3, _f: float, _b: Node) -> void:
	if not sourde and p.distance_to(global_position + Vector3(0, 2.3, 0)) < portee:
		briser()


func briser(calme := false) -> void:
	if collision_layer == 0:
		return
	collision_layer = 0
	remove_from_group("souffles")
	if calme:
		queue_free()
		return
	var o := global_position + Vector3(0, 2.2, 0)
	Sons.jouer_ici("casse_verre1", o, 5.0, 0.55)
	Sons.jouer_ici("eboule", o, 0.0, 1.3)
	Etincelles.creer(get_parent(), o, Color(0.66, 0.95, 0.82), 46, 10.0, 0.2)
	Effets.ici(self).debris(o, global_basis.z, Color(0.30, 0.62, 0.50), 22, 7.0, 0.30)
	brisee.emit()
	queue_free()
