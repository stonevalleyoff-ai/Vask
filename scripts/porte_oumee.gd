class_name PorteOumee
extends Node3D
## Porte de pierre des Oumé, entre les grottes et l'aqueduc. L'énergie des cristaux la fait glisser dans le sol.

@export var taille := Vector3(0.6, 5.4, 5.2)
var _region: Region
var _bloc: Bloc
var _ouverte := false
var _dit := 0.0


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	_bloc = Bloc.new()
	_bloc.taille = taille
	_bloc.matiere = Bloc.Matiere.PALE
	_bloc.add_to_group("lisse")
	add_child(_bloc)
	for q in [[Vector3(0.68, 0.14, 4.2), 1.3], [Vector3(0.68, 0.14, 4.2), -1.3], [Vector3(0.68, 2.6, 0.14), 0.0]]:
		var b := Bloc.new()
		b.taille = q[0]
		b.matiere = Bloc.Matiere.DORE
		b.position.y = q[1]
		_bloc.add_child(b)
	await get_tree().process_frame
	if _region and _region.montecharge:
		_ouverte = true
		_bloc.position.y = -taille.y - 0.2


func _physics_process(dt: float) -> void:
	_dit -= dt
	if _region == null or _ouverte:
		return
	var j := _region.joueur
	if _region.montecharge:
		_ouverte = true
		_descendre()
	elif _dit <= 0.0 and j.global_position.distance_to(global_position) < 4.5:
		_dit = 9.0
		j.message.emit("L'aqueduc oumé. La porte n'a plus d'énergie, comme le monte-charge.", 4.0)


func _descendre() -> void:
	Sons.jouer_ici("grince", global_position, 0.0, 0.5)
	Sons.jouer_ici("eboule", global_position, -8.0, 0.7)
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(_bloc, "position:y", -taille.y - 0.2, 3.0)
