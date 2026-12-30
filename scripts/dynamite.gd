class_name Dynamite
extends Grenade
## Le paquet de dynamite du Boutefeu. Comme les bidons des pirates, il clignote, et les pinces l'attrapent :
## renvoyé dans ses jambes, il fait sauter sa garde.

const PAQUET := preload("res://scenes/region/pirates/dynamite.res")
var chef: Boutefeu


func _ready() -> void:
	super()
	for m in _dessin.find_children("*", "MeshInstance3D", true, false):
		m.visible = false
	if _dessin is MeshInstance3D:
		(_dessin as MeshInstance3D).mesh = null
	var p := MeshInstance3D.new()
	p.mesh = PAQUET
	p.material_override = Bloc.peint()
	# le dessin du bidon est mis à l'échelle : on la compense
	p.scale = Vector3.ONE * 1.15 / _grand.x
	_dessin.add_child(p)


func casser() -> void:
	if _finie:
		return
	if _renvoyee and not tenu and is_instance_valid(chef) and chef.centre().distance_to(global_position) < RAYON - 0.4:
		chef.souffle(global_position)
	super()
