class_name BoiteVoix
extends Node3D
## Une boîte à voix : un rouleau qui a gardé quelqu'un. Elle parle quand on s'approche. Sans la langue, ce ne sont que des syllabes.
## L'origine est au pied ; elle regarde vers -z.

@export var nom := ""
@export_multiline var texte := ""
@export var haut := 1.0
var _region: Region
var _rouleau: Node3D
var _la := false
var _reste := 0.0
var _feu: StandardMaterial3D


func _ready() -> void:
	add_to_group("scannables")
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	add_child(Ville.piece("res://scenes/region/conservatoire/piece_boite.res"))
	_rouleau = Node3D.new()
	_rouleau.position = Vector3(0, 1.08, 0)
	add_child(_rouleau)
	_rouleau.add_child(Ville.piece("res://scenes/region/conservatoire/piece_rouleau.res"))
	_feu = StandardMaterial3D.new()
	_feu.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var m := MeshInstance3D.new()
	m.mesh = SphereMesh.new()
	m.mesh.radius = 0.06
	m.mesh.height = 0.12
	m.material_override = _feu
	m.position = Vector3(0, 0.62, -0.30)
	add_child(m)


func centre() -> Vector3:
	return global_position + Vector3(0, 1.1, 0)


func fiche() -> Array:
	return ["boite_voix", "BOÎTE À VOIX", "Un rouleau gravé. %s" % (nom if _region and _region.langue else "Quelqu'un parle dedans.")]


func _physics_process(dt: float) -> void:
	_reste = maxf(0.0, _reste - dt)
	_rouleau.rotation.x += dt * 5.0 * smoothstep(0.0, 0.4, _reste)
	_feu.albedo_color = Color("ffcf6a") if _reste > 0.0 else Color(0.22, 0.48, 0.48)
	var la := _region.joueur.global_position.distance_to(global_position) < 2.1
	if la and not _la and _reste <= 0.0:
		_reste = clampf(texte.length() * 0.062, 3.5, 9.0)
		Repetiteur.syllabes(self, "a-lo-ti-né-sou-va-ké-mi", haut, -2.0)
		if _region.langue:
			_region.hud.dire("%s : « %s »" % [nom, texte], _reste)
			_region.faire("voix_" + String(name))
		else:
			_region.hud.dire("« A-lo ti né sou-va ké… » Une voix, sans personne.", 3.5)
	_la = la
