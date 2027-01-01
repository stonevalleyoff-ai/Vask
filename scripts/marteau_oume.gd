class_name MarteauOume
extends AnimatableBody3D
## Un marteau des Forges : il monte lentement, s'arrête, et tombe d'un coup. Le Frein le ralentit : on passe dessous, ou l'on monte sur sa tête.
## L'origine est sur l'enclume. Le dessin est le nœud Dessin, sa face à l'origine.

@export var periode := 3.4
@export var decalage := 0.0
## Côté et hauteur de la tête, longueur de la tige, et de combien il monte.
@export var cote := 6.2
@export var hauteur := 4.6
@export var tige := 10.5
@export var course := 6.7
@export var degats := 22.0
## Quand ceci est arrivé, il reste en haut pour toujours.
@export var arret := ""
var marge_frein := 3.0
var _u := 0.0
var _frein := 0.0
var _y := 0.0
var _bas := false
var _region: Region
var _h := 0.0


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	sync_to_physics = false
	add_to_group("freinable")
	add_to_group("lisse")
	_y = position.y
	_u = decalage
	for q in [[Vector3(cote, hauteur, cote), hauteur * 0.5], [Vector3(cote * 0.36, tige, cote * 0.36), hauteur + tige * 0.5]]:
		var f := CollisionShape3D.new()
		f.shape = BoxShape3D.new()
		f.shape.size = q[0]
		f.position.y = q[1]
		add_child(f)
	position.y = _y + _haut(_u) * course


func freiner(t: float) -> void:
	_frein = t + 1.2


func ralentie() -> bool:
	return _frein > 0.0


func centre() -> Vector3:
	return global_position + Vector3(0, hauteur * 0.5, 0)


## Il monte, il tient, il tombe, il reste un instant sur l'enclume.
func _haut(u: float) -> float:
	if u < 0.58:
		return smoothstep(0.0, 1.0, u / 0.58)
	if u < 0.74:
		return 1.0
	if u < 0.81:
		return 1.0 - pow((u - 0.74) / 0.07, 2.0)
	return 0.0


func _physics_process(dt: float) -> void:
	_frein -= dt
	if arret != "" and _region.fait(arret):
		# débrayé : il finit de monter, et il y reste
		if _u < 0.66 or _u > 0.81:
			_u = fposmod(_u + dt / 3.4, 1.0)
	else:
		_u = fposmod(_u + dt / periode * (minf(1.0, 0.10 * periode) if ralentie() else 1.0), 1.0)
	var avant := _h
	_h = _haut(_u)
	position.y = _y + _h * course
	var j := _region.joueur
	var d := j.global_position - global_position
	var loin := Vector2(d.x, d.z).length()
	var bas := _h < 0.02
	if bas and not _bas and avant > 0.0 and loin < 42.0:
		Sons.jouer_ici("presse", global_position, 5.0 if cote > 4.0 else -3.0, 0.55 if cote > 4.0 else 0.9)
		if not ralentie() and cote > 4.0:
			if loin < 14.0:
				j.secouer(0.22 * (1.0 - loin / 14.0))
			for a: float in [0.0, 1.6, 3.1, 4.7]:
				Etincelles.creer(get_parent(), Vector3(global_position.x + cos(a) * cote * 0.5, _y + 0.3, global_position.z + sin(a) * cote * 0.5), Color("ffb24a"), 7, 9.0, 0.08)
	_bas = bas
	if not j.actif or _h > avant:
		return
	# dessous quand il descend
	var m := cote * 0.5 + 0.22
	var tete := j.global_position.y + (0.95 if j.bas else 1.75)
	if absf(d.x) > m or absf(d.z) > m or tete < global_position.y or d.y > 0.6:
		return
	if not ralentie():
		j.blesser(degats)
		j.reapparaitre("Trop rapide. Attends qu'il remonte, ou ralentis-le avec le Frein.")
	else:
		# même lent, il pousse dehors
		var s := Vector3(signf(d.x), 0, 0) if m - absf(d.x) < m - absf(d.z) else Vector3(0, 0, signf(d.z))
		j.global_position += s * (m + 0.3 - absf(d.dot(s)))
		j.blesser(6.0)
