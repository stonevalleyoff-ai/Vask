class_name MaisonChute
extends BlocChute
## Une maison oumée qui tombe sans fin. Figée au bon moment, on entre par une porte et on ressort par l'autre. Elle s'ouvre le long de x.
## taille : ses mesures dehors. Le dessin est dans outils/vide_pieces.py (« maison »), aux mêmes mesures.

const MUR := 0.32
const PORTE := Vector2(2.0, 2.6)


func _ready() -> void:
	super()
	for n in get_children():
		if n is CollisionShape3D:
			n.queue_free()
	$Dessin.mesh = load("res://scenes/region/vide_pieces/maison.res")
	var h := taille * 0.5
	_boite(Vector3(0, -h.y + MUR * 0.5, 0), Vector3(taille.x, MUR, taille.z))
	_boite(Vector3(0, h.y - MUR * 0.5, 0), Vector3(taille.x, MUR, taille.z))
	for s: float in [-1.0, 1.0]:
		_boite(Vector3(0, 0, s * (h.z - MUR * 0.5)), Vector3(taille.x, taille.y, MUR))
		var l := (taille.z - PORTE.x) * 0.5
		for k: float in [-1.0, 1.0]:
			_boite(Vector3(s * (h.x - MUR * 0.5), 0, k * (h.z - l * 0.5)), Vector3(MUR, taille.y, l))
		var d := taille.y - MUR - PORTE.y
		_boite(Vector3(s * (h.x - MUR * 0.5), h.y - d * 0.5, 0), Vector3(MUR, d, PORTE.x))


func _boite(p: Vector3, t: Vector3) -> void:
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = t
	f.position = p
	add_child(f)


## La hauteur de son plancher.
func plancher() -> float:
	return global_position.y - taille.y * 0.5 + MUR


func _physics_process(dt: float) -> void:
	if ancre and collision_layer == 0:
		var j: Joueur = get_tree().get_first_node_in_group("joueur")
		if j and Lisere.touche(j, global_position, taille):
			var d := (j.global_position - global_position).abs()
			if d.x < taille.x * 0.5 - MUR - 0.4 and d.z < taille.z * 0.5 - MUR - 0.4:
				j.global_position.y = maxf(j.global_position.y, plancher() + 0.03)
				j._libre = j.global_position
				collision_layer = 1
			reste -= dt
			return
	super(dt)
