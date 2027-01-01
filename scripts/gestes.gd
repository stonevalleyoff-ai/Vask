class_name Gestes
extends RefCounted
## Ce que Soren vient de faire, pour les automates du Conservatoire : sauter, se baisser, tirer, ou rien du tout.

var faits := {}
var _j: Joueur
var _ou := Vector3.ZERO
var _bas := false
var _air := false


func _init(j: Joueur) -> void:
	_j = j
	j.tire.connect(func(_g, _d, _v): faits["frappe"] = true)
	vider()


func vider() -> void:
	faits = {}
	_ou = _j.global_position


## À appeler à chaque image.
func suivre() -> void:
	var a := _j._bondit and not _j.au_sol()
	if a and not _air:
		faits["saute"] = true         # un saut ne compte qu'une fois
	_air = a
	var b := baisse()
	if b and not _bas:
		faits["baisse"] = true        # il vient de se baisser ; rester baissé ne compte pas
	_bas = b
	if Vector2(_j.global_position.x - _ou.x, _j.global_position.z - _ou.z).length() > 0.45:
		faits["bouge"] = true


func baisse() -> bool:
	return _j.accroupi or _j._glisse > 0.0


func immobile() -> bool:
	return faits.is_empty()
