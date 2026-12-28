class_name Vues
extends RefCounted
## Quelles salles on voit depuis chaque endroit d'une zone. Tout est calculé d'avance par outils/vues.py :
## le jeu ne dessine que ces salles-là, sans jamais laisser de trou dans la roche.

var noms: PackedStringArray
var _o := Vector3.ZERO
var _n := Vector3i.ZERO
var _pas := 4.0
var _cases: PackedByteArray


static func charger(zone: String) -> Vues:
	var f := "res://scenes/region/%s_vues.tres" % zone
	if not ResourceLoader.exists(f):
		return null
	var im: Image = load(f)
	var v := Vues.new()
	v.noms = im.get_meta("noms")
	v._o = im.get_meta("origine")
	v._n = im.get_meta("cases")
	v._pas = im.get_meta("pas")
	v._cases = im.get_data()
	return v


## Un bit par salle, dans l'ordre de noms. Zéro : endroit inconnu, dans la roche par exemple.
func masque(p: Vector3) -> int:
	var c := Vector3i(((p - _o) / _pas).floor())
	if c.x < 0 or c.y < 0 or c.z < 0 or c.x >= _n.x or c.y >= _n.y or c.z >= _n.z:
		return 0
	return _cases.decode_u16(((c.y * _n.z + c.z) * _n.x + c.x) * 2)


func bit(nom: String) -> int:
	return 1 << noms.find(nom) if nom in noms else 0
