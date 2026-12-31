class_name Gouffre
extends Node3D
## Un trou où l'eau se perd, au milieu d'une galerie : Soren y tombe comme dans le vide, et reprend au dernier endroit sûr.

@export var taille := Vector3(6, 3, 6)
var _region: Region


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p


func _physics_process(_dt: float) -> void:
	if _region == null or not _region.joueur.actif:
		return
	var d := (_region.joueur.global_position - global_position).abs()
	if d.x < taille.x * 0.5 and d.y < taille.y * 0.5 and d.z < taille.z * 0.5:
		_region.avaler()
