class_name Glyphe
extends StaticBody3D
## Un signe oumé à toucher d'un tir. Il reste allumé un moment.

signal touche(g: Glyphe)
@export var duree := 1.2
@export var signe := 0
var reste := 0.0
var _mat: StandardMaterial3D


func _ready() -> void:
	collision_layer = 4
	collision_mask = 0
	add_to_group("cibles")
	var f := CollisionShape3D.new()
	f.shape = SphereShape3D.new()
	f.shape.radius = 0.8
	add_child(f)
	_mat = Portail._lueur(Lisere.DORT)
	var socle := MeshInstance3D.new()
	socle.mesh = CylinderMesh.new()
	socle.mesh.top_radius = 0.72
	socle.mesh.bottom_radius = 0.80
	socle.mesh.height = 0.22
	socle.mesh.radial_segments = 8
	socle.mesh.rings = 1
	socle.rotation.x = PI / 2.0
	socle.material_override = Bloc.materiau(Bloc.Matiere.PALE)
	add_child(socle)
	# le signe : un anneau, et un, deux, trois ou quatre points
	var a := MeshInstance3D.new()
	a.mesh = TorusMesh.new()
	a.mesh.inner_radius = 0.50
	a.mesh.outer_radius = 0.58
	a.mesh.rings = 28
	a.mesh.ring_segments = 6
	a.rotation.x = PI / 2.0
	a.position.z = 0.13
	a.material_override = _mat
	add_child(a)
	for i in signe + 1:
		var p := MeshInstance3D.new()
		p.mesh = SphereMesh.new()
		p.mesh.radius = 0.115
		p.mesh.height = 0.23
		p.mesh.radial_segments = 8
		p.mesh.rings = 4
		var d := Vector2.from_angle(PI / 2.0 + i * TAU / (signe + 1)) * (0.0 if signe == 0 else 0.27)
		p.position = Vector3(d.x, d.y, 0.14)
		p.material_override = _mat
		add_child(p)


func centre() -> Vector3:
	return global_position


func actif() -> bool:
	return reste > 0.0


func allumer(t: float) -> void:
	reste = t


func toucher(_n: float, _p: Vector3) -> void:
	reste = duree
	Sons.jouer("energie", -10.0, 1.0 + 0.15 * signe)
	touche.emit(self)


func _physics_process(dt: float) -> void:
	reste -= dt
	_mat.albedo_color = Lisere.FIGE if reste > 0.0 else Lisere.DORT
