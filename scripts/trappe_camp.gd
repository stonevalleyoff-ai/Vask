class_name TrappeCamp
extends Node3D
## La sortie du Grand forage, dans le camp des Dunes : deux battants de tôle dans un cadre, sous un portique. Ça ne s'ouvre que d'en bas, une fois pour toutes ;
## la cage du treuil est alors montée, et elle sert dans les deux sens. L'origine est au sol ; la cage s'ouvre vers +x. Les pièces viennent de outils/forage_bati.py.

const CLE := "fo_trappe"
const PIECES := "res://scenes/region/forage/"
var _region: Region
var _dit := 0.0
var _ouverte := false


func _ready() -> void:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	_piece("trappe")
	_ouverte = _region != null and _region.fait(CLE)
	_piece("trappe_ouverte" if _ouverte else "trappe_fermee")
	if _ouverte:
		var v := Passage.new()
		v.taille = Vector3(1.9, 3.0, 2.0)
		v.vers = "forage"
		v.code = "fo5"
		v.entree = "dunes"
		v.position = Vector3(-0.2, 1.6, 0)
		add_child(v)
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.66, 0.34)
		l.light_energy = 1.6
		l.omni_range = 7.0
		l.position = Vector3(0.9, 2.6, 0)
		add_child(l)


func _piece(n: String) -> void:
	var b := StaticBody3D.new()
	var m := MeshInstance3D.new()
	m.mesh = load(PIECES + n + ".res")
	m.material_override = Bloc.peint()
	b.add_child(m)
	var f := m.mesh.create_trimesh_shape()
	f.backface_collision = true
	b.shape_owner_add_shape(b.create_shape_owner(b), f)
	add_child(b)


## Là où Soren pose le pied en sortant de la cage.
func arrivee() -> Vector3:
	return to_global(Vector3(3.3, 0.25, 0))


func _physics_process(dt: float) -> void:
	_dit -= dt
	if _ouverte or _region == null or _dit > 0.0 or not _region.joueur.actif:
		return
	if _region.joueur.global_position.distance_to(global_position) < 3.4:
		_dit = 25.0
		_region.hud.dire("Le deuxième puits. Les battants sont verrouillés par en dessous.\nL'air chaud passe par la fente.", 4.0)
