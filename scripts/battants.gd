class_name Battants
extends Node3D
## La grande porte du temple, vue de l'intérieur : deux battants d'or, et le jour derrière.

signal ouverte
var ouvert := 0.0                    # de 0 à 1
var _corps: Array[AnimatableBody3D] = []


func _ready() -> void:
	var mat := Temple.matiere(Vector3(0.95, 0.80, 0.55))
	for i in 2:
		var s := 1.0 if i == 0 else -1.0
		var b := AnimatableBody3D.new()
		b.sync_to_physics = false
		b.add_to_group("lisse")
		# la charnière est au bord de l'ouverture : chaque battant se replie vers l'intérieur
		b.position = Vector3(0, 0, -6.0 * s)
		var m := MeshInstance3D.new()
		m.mesh = Temple.forme("battant_g" if i == 0 else "battant_d")
		m.material_override = mat
		b.add_child(m)
		var f := CollisionShape3D.new()
		f.shape = BoxShape3D.new()
		f.shape.size = Vector3(0.8, 12, 6)
		f.position = Vector3(0, 6, 3.0 * s)
		b.add_child(f)
		add_child(b)
		_corps.append(b)


func _placer() -> void:
	for i in 2:
		_corps[i].rotation.y = (-1.0 if i == 0 else 1.0) * ouvert * 1.45


func ouvrir(tout_de_suite := false) -> void:
	if tout_de_suite:
		ouvert = 1.0
		_placer()
		return
	Sons.jouer_ici("grince", global_position, 2.0, 0.42)
	Sons.jouer_ici("eboule", global_position, -3.0, 0.6)
	var t := create_tween()
	t.tween_method(func(v: float):
		ouvert = v
		_placer(), 0.0, 1.0, 5.0).set_trans(Tween.TRANS_SINE)
	t.tween_callback(func():
		Sons.jouer_ici("presse", global_position, 0.0, 0.6)
		ouverte.emit())
