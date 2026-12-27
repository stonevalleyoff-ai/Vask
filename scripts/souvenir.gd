class_name Souvenir
extends StaticBody3D
## Un morceau de décor qui n'existe qu'à une époque. Du passé : il n'est là que pendant la Mémoire, en lumière.
## Du présent (gravats, mur tombé) : la Mémoire l'efface le temps du souvenir.

@export var taille := Vector3(4, 1, 4)
@export var du_passe := true
@export var gravats := false
@export var matiere := Bloc.Matiere.PALE
var _la := false
var _dessin: Node3D
var _attend := false


func _ready() -> void:
	add_to_group("souvenirs")
	add_to_group("lisse")
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = taille
	add_child(f)
	_dessin = Node3D.new()
	add_child(_dessin)
	if gravats:
		var r := RandomNumberGenerator.new()
		r.seed = hash(name)
		for i in int(taille.x * taille.y * taille.z / 1.6) + 6:
			var t := Vector3(r.randf_range(0.5, 1.7), r.randf_range(0.4, 1.2), r.randf_range(0.5, 1.4))
			var y := r.randf()
			var m := _piece(Bloc.boite(t, Bloc.Matiere.PALE if i % 4 else Bloc.Matiere.DORE))
			m.position = Vector3(r.randf_range(-0.5, 0.5) * taille.x, (y * y - 0.5) * taille.y, r.randf_range(-0.5, 0.5) * taille.z)
			m.rotation = Vector3(r.randf(), r.randf() * TAU, r.randf())
	else:
		_piece(Bloc.boite(taille, matiere))
	epoque(false)


func _piece(m: ArrayMesh) -> MeshInstance3D:
	var i := MeshInstance3D.new()
	i.mesh = m
	i.material_override = PetitOume.voile() if du_passe else Bloc.peint()
	if du_passe:
		i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_dessin.add_child(i)
	return i


func epoque(passe: bool) -> void:
	_la = passe == du_passe
	_dessin.visible = _la
	_attend = _la
	if not _la:
		collision_layer = 0


func _physics_process(_dt: float) -> void:
	if not _attend:
		return
	# il revient là où Soren se tient : on attend qu'il soit sorti
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or not Lisere.touche(j, global_position, taille):
		collision_layer = 1
		_attend = false
