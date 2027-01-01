@tool
class_name Barriere
extends StaticBody3D
## Obstacle qu'une seule arme peut briser. La couleur des fissures dit laquelle :
## jaune = tir chargé, violet = tir en éclats, rouge = Percuteur, blanc = Fusion.

@export var taille := Vector3(1.6, 3.4, 0.8)
@export_enum("charge", "eclats", "percuteur", "fusion") var besoin := "charge"
@export var transparent := false
## Vrai : la pierre claire des carrières, au lieu de la roche sombre.
@export var claire := false
var _refus := 0
const TEINTES := {"charge": Color("f4e26a"), "eclats": Color("c9b6ff"), "percuteur": Color("ff5a3c"), "fusion": Color("fff0c0")}
const REFUS := {
	"charge": "La paroi est fissurée. Un tir chargé la briserait.",
	"eclats": "Des cristaux trop serrés. Il faudrait une arme qui tire large.",
	"fusion": "Une porte de tôles, soudée tout autour. Il faudrait de quoi refaire fondre la soudure.",
	"percuteur": "Un blindage de la Main Noire. Il faudra une arme bien plus lourde.",
}
var _repos := 0.0


func _ready() -> void:
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = taille
	add_child(f)
	var m := MeshInstance3D.new()
	m.mesh = BoxMesh.new()
	m.mesh.size = taille
	if transparent:
		var v := StandardMaterial3D.new()
		v.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		v.albedo_color = Color(TEINTES[besoin], 0.32)
		v.roughness = 0.15
		m.material_override = v
	else:
		m.material_override = Bloc.materiau(Bloc.Matiere.PALE if claire else Bloc.Matiere.ROCHE)
	if besoin in ["percuteur", "fusion"]:
		# une vraie porte de tôles, étirée à la taille demandée
		m.mesh = load("res://scenes/region/pirates/blindage.res")
		m.material_override = Bloc.peint()
		m.scale = Vector3(taille.x / 0.5, taille.y / 3.1, taille.z / 2.8) if taille.x <= taille.z else Vector3(taille.z / 0.5, taille.y / 3.1, taille.x / 2.8)
		m.rotation.y = 0.0 if taille.x <= taille.z else PI / 2.0
	add_child(m)
	var c := StandardMaterial3D.new()
	c.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	c.albedo_color = TEINTES[besoin]
	# fissures en étoile, sur les deux grandes faces
	var fine := 2 if taille.z < taille.x else 0
	var l := taille.x if fine == 2 else taille.z
	var r := RandomNumberGenerator.new()
	r.seed = 5
	for i in 7:
		var a := TAU * i / 7.0 + r.randf_range(-0.25, 0.25)
		var n := minf(l, taille.y) * r.randf_range(0.28, 0.46)
		var t := MeshInstance3D.new()
		t.mesh = BoxMesh.new()
		t.mesh.size = Vector3(n, 0.06 if besoin == "percuteur" else 0.045, taille[fine] * (1.68 if besoin == "percuteur" else 1.0) + 0.03)
		t.material_override = c
		t.rotation = Vector3(0, PI / 2.0 if fine == 0 else 0.0, 0)
		t.rotate_object_local(Vector3.BACK, a)
		t.translate_object_local(Vector3(n * 0.5, 0, 0))
		add_child(t)


## Appelé par les tirs. Renvoie vrai si l'arme est la bonne.
func frapper(genre: String, p: Vector3) -> void:
	if genre == besoin or genre == "percuteur" and besoin == "charge":
		for i in 5:
			Etincelles.creer(get_parent(), global_position + Vector3(randf_range(-0.5, 0.5) * taille.x, randf_range(-0.5, 0.5) * taille.y, randf_range(-0.5, 0.5) * taille.z), TEINTES[besoin] if i % 2 else Color("6f8f8c"), 14, 8.0, 0.24)
		Sons.jouer("explose", -6.0, 1.5)
		queue_free()
		return
	Sons.jouer("ricoche", -10.0)
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j and Time.get_ticks_msec() / 1000.0 > _repos:
		_repos = Time.get_ticks_msec() / 1000.0 + 5.0
		# lu une première fois ; ensuite, seulement s'il insiste avec la mauvaise arme
		_refus += 1
		if not j.indice(REFUS[besoin], 3.5) and _refus % 3 == 0:
			j.message.emit(REFUS[besoin], 3.5)
