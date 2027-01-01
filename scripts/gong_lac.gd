class_name GongLac
extends ClocheForge
## Un gong au bord du lac. Les Oumé le frappaient avant de chanter. La bête vient toujours l'écouter : de quoi l'éloigner. On peut le frapper autant qu'on veut.
var _reste := 0.0


func centre() -> Vector3:
	return global_position + Vector3(0, -1.35, 0)


func toucher(_n: float, p: Vector3) -> void:
	var d := to_local(p)
	_v += 2.4 * (1.0 if d.z > 0.0 else -1.0)
	Sons.jouer_ici("gong", centre(), 9.0, note * 1.5)
	_reste = 12.0
	sonnee = true
	_peindre()
	get_tree().call_group("traqueuse", "appeler", centre())
	Ouie.faire(self, centre(), 1.0)


func _process(dt: float) -> void:
	super(dt)
	if _reste > 0.0:
		_reste -= dt
		if _reste <= 0.0:
			sonnee = false
			_peindre()
