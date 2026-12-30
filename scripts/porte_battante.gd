class_name PorteBattante
extends AnimatableBody3D
## Porte oumée déréglée : elle bat si vite qu'on ne passe pas. Le Frein la ralentit : elle monte alors pour de bon,
## reste ouverte tant qu'il dure, puis retombe. Elle ne retombe jamais sur Soren.

@export var taille := Vector3(0.7, 5.2, 4.6)
## De combien elle monte, une fois ralentie.
@export var hauteur := 5.1
@export var matiere := Bloc.Matiere.PALE
var marge_frein := 6.0
var _base := Vector3.ZERO
var _frein := 0.0
var _k := 0.0                         # 0 : fermée ; 1 : ouverte
var _t := 0.0
var _dit := false
var _mat: StandardMaterial3D


func _ready() -> void:
	_base = position
	add_to_group("freinable")
	add_to_group("remise")
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = taille
	add_child(f)
	_mat = Lisere.habiller(self, taille, matiere)


func remise() -> void:
	_frein = 0.0


func freiner(t: float) -> void:
	_frein = t + 2.5


func ralentie() -> bool:
	return _frein > 0.0


func centre() -> Vector3:
	return global_position - Vector3(0, position.y - _base.y, 0)


func _physics_process(dt: float) -> void:
	_frein -= dt
	_t += dt
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	var vers := 1.0 if ralentie() else 0.0
	var k := move_toward(_k, vers, dt * (0.9 if vers > _k else 3.5))
	# tant qu'elle bat, elle ne se lève jamais de plus d'une main : on ne passe pas dessous
	var but := _base + Vector3(0, hauteur * smoothstep(0.0, 1.0, k) + (0.0 if ralentie() else absf(sin(_t * 38.0)) * 0.42 * (1.0 - k)), 0)
	_mat.albedo_color = Lisere.LENT if ralentie() else Lisere.DANGER
	if ralentie():
		but.y = maxf(but.y, position.y)      # retenue, elle ne fait que monter, même si Soren pousse déjà dessus
	if j and but.y < position.y - 0.0001:
		var g := global_position + (but - position)
		if j.global_position.y < g.y - taille.y * 0.5 + 0.1 and Lisere.touche(j, j.global_position - global_basis.inverse() * (j.global_position - g + Vector3(0, 0.06, 0)), taille, -0.02):
			return                # elle attend que Soren soit passé
	_k = k
	position = but
	if j and not _dit and not ralentie() and j.actif and j.global_position.distance_to(centre()) < 6.5:
		_dit = true
		j.message.emit("La porte bat trop vite pour passer." + (" Le Frein la ralentirait." if j.a_frein else " Il faudrait la ralentir."), 4.5)
