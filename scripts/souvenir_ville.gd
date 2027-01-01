class_name SouvenirVille
extends StaticBody3D
## Un morceau du passé, dessiné par une fonction de outils/ : il n'est là que pendant la Mémoire, en lumière dorée, et il porte Soren.
## L'inverse aussi (du_passe = false) : des gravats d'aujourd'hui, que la Mémoire efface le temps du souvenir.

@export var dessin: Mesh
@export var choc: ArrayMesh
@export var du_passe := true
## Vrai : on ne peut pas s'y hisser.
@export var lisse := false
## Quand ce fait est arrivé, le morceau d'aujourd'hui a disparu pour de bon.
@export var fini := ""
var _la := false
var _corps: CollisionShape3D
var _dedans: MeshInstance3D


func _ready() -> void:
	add_to_group("souvenirs")
	if lisse:
		add_to_group("lisse")
	_dedans = MeshInstance3D.new()
	_dedans.mesh = dessin
	_dedans.layers = 2
	_dedans.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_dedans.material_override = PetitOume.voile() if du_passe else Ville.matiere
	add_child(_dedans)
	_corps = CollisionShape3D.new()
	var f := ConcavePolygonShape3D.new()
	f.backface_collision = true
	f.set_faces((choc if choc else dessin).get_faces())
	_corps.shape = f
	add_child(_corps)
	epoque(false)


func epoque(passe: bool) -> void:
	_la = passe == du_passe
	if fini != "":
		var p := get_parent()
		while p and not p is Region:
			p = p.get_parent()
		if p and (p as Region).fait(fini):
			_la = false
	_dedans.visible = _la
	_corps.set_deferred("disabled", not _la)
