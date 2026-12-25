class_name Morceau
extends Area3D
## Un tronçon de la Fouisseuse. Il transmet les tirs à la machine.

var corps: Fouisseuse
var noyau := false
var rayon := 2.4
var decalage := 0.0       # distance derrière la pointe, le long du corps
var avance_centre := 0.0  # centre de la zone touchable, vers l'arrière
var modele: Node3D
var dessins: Array[MeshInstance3D] = []


func preparer(c: Fouisseuse, scene: PackedScene, echelle: float, r: float, recul: float) -> void:
	corps = c
	rayon = r
	avance_centre = recul
	collision_layer = 0
	collision_mask = 0
	monitoring = false
	modele = scene.instantiate()
	modele.scale = Vector3.ONE * echelle
	add_child(modele)
	var f := CollisionShape3D.new()
	var s := SphereShape3D.new()
	s.radius = r
	f.shape = s
	f.position.z = -recul
	add_child(f)
	for m in modele.find_children("*", "MeshInstance3D", true, false):
		dessins.append(m)


func centre() -> Vector3:
	return global_transform * Vector3(0, 0, -avance_centre)


func toucher(n: float, p: Vector3) -> void:
	corps.touche(self, n, p)


func teinter(m: Material) -> void:
	for d in dessins:
		d.material_overlay = m


func montrer(v: bool) -> void:
	visible = v
	collision_layer = 4 if v else 0
