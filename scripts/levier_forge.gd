class_name LevierForge
extends Node3D
## Un levier des Forges : quand Soren est devant, il le tire. L'origine est au pivot ; le dessin est le nœud Dessin.
@export var cle := ""
@export_multiline var texte := ""
## Il claque si fort que la Couveuse vient voir.
@export var bruyant := false
var _k := 0.0
var _tire := false
var _region: Region


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	add_to_group("scannables")
	_tire = _region.fait(cle)
	_k = 1.0 if _tire else 0.0
	_poser()


func centre() -> Vector3:
	return global_position + Vector3(0, 0.8, 0)


func _poser() -> void:
	$Dessin.rotation.x = lerpf(-0.75, 0.85, smoothstep(0.0, 1.0, _k))


func _physics_process(dt: float) -> void:
	if not _tire:
		var j := _region.joueur
		if j.actif and j.global_position.distance_to(global_position - Vector3(0, 0.7, 0)) < 2.0:
			_tire = true
			Sons.jouer_ici("verrou", global_position, 4.0, 0.7)
			j.secouer(0.15)
		return
	if _k < 1.0:
		_k = minf(1.0, _k + dt * 1.6)
		_poser()
		if _k >= 1.0:
			_region.faire(cle)
			Sons.jouer("marteau_loin", -6.0, 0.7)
			if bruyant:
				Sons.jouer_ici("presse", global_position, 6.0, 0.8)
				get_tree().call_group("traqueuse", "appeler", global_position)
			if texte != "":
				_region.hud.dire(texte, 5.0)
