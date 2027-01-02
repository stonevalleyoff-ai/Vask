class_name Passage
extends Node3D
## Bord d'une zone : Soren y entre, il passe dans l'autre.

@export var taille := Vector3(2, 6, 8)
@export var vers := "grottes"
@export var code := "g10"
@export var entree := ""
## Fermé tant que ce fait n'est pas arrivé.
@export var besoin := ""
## Il faut y venir la tête en bas, collé au plafond par les Semelles magnétiques.
@export var envers := false
var _region: Region


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p


func _physics_process(_dt: float) -> void:
	if _region == null or _region.en_route or not _region.joueur.actif or besoin != "" and not _region.fait(besoin) or envers and not _region.joueur.a_l_envers():
		return
	var d := (_region.joueur.global_position + Vector3(0, 0.9, 0) - global_position).abs()
	if d.x < taille.x * 0.5 and d.y < taille.y * 0.5 and d.z < taille.z * 0.5:
		_region.aller(vers, code, entree)
