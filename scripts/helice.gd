class_name Helice
extends Node3D
## Hélice d'épave qui barre un couloir (axe Z du nœud). Le Frein la ralentit : on passe entre deux pales.

@export var rayon := 3.1
@export var vitesse_rapide := 15.0
@export var vitesse_lente := 0.85
@export var demi_epaisseur := 0.5
@export var marge_frein := 3.0
var _frein := 0.0
var _angle := 0.0
var _lisere: StandardMaterial3D


func _ready() -> void:
	var t := TorusMesh.new()
	t.inner_radius = rayon + 0.02
	t.outer_radius = rayon + 0.14
	t.rings = 40
	t.ring_segments = 6
	_lisere = StandardMaterial3D.new()
	_lisere.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var a := MeshInstance3D.new()
	a.mesh = t
	a.material_override = _lisere
	a.rotation.x = PI / 2.0
	add_child(a)
	if not has_node("Pales"):
		# le modèle oumé : trois pales de pierre autour d'un moyeu
		add_to_group("freinable")
		var n := Node3D.new()
		n.name = "Pales"
		add_child(n)
		for i in 3:
			var d := Vector2.from_angle(PI / 2.0 + TAU * i / 3.0)
			var b := Node3D.new()
			b.position = Vector3(d.x, d.y, 0) * rayon * 0.52
			b.rotation.z = d.angle() - PI / 2.0
			n.add_child(b)
			Lisere.habiller(b, Vector3(1.1, rayon * 0.92, 0.45)).albedo_color = Lisere.VIF
		var c := Node3D.new()
		n.add_child(c)
		Lisere.habiller(c, Vector3(1.0, 1.0, 0.7), Bloc.Matiere.DORE)


func freiner(t: float) -> void:
	_frein = t + 1.0


func ralentie() -> bool:
	return _frein > 0.0


func _physics_process(dt: float) -> void:
	_frein -= dt
	_angle = fposmod(_angle + dt * (vitesse_lente if ralentie() else vitesse_rapide), TAU)
	$Pales.rotation.z = _angle
	_lisere.albedo_color = Color("8fe9ff") if ralentie() else Color("ff4a2b")
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null or not j.actif:
		return
	var l := to_local(j.global_position)
	if absf(l.z) > demi_epaisseur + 0.3:
		return
	var h := 0.95 if j.bas else 1.75
	if not ralentie():
		if Vector2(l.x, clampf(0.0, l.y, l.y + h)).length() < rayon:
			j.blesser(20.0)
			j.reapparaitre("Trop rapide. Ralentis l'hélice avec le Frein.")
		return
	for k in 4:
		var p := Vector2(l.x, l.y + 0.15 + (h - 0.3) * k / 3.0)
		for i in 3:
			var d := Vector2.from_angle(PI / 2.0 + _angle + TAU * i / 3.0)
			if p.dot(d) > 0.2 and p.dot(d) < rayon and absf(p.cross(d)) < 0.62:
				var s := 1.0 if l.z > 0.0 else -1.0
				j.global_position = to_global(Vector3(l.x, l.y, s * (demi_epaisseur + 0.9)))
				j.velocity = global_basis.z * s * 7.0 + Vector3(0, 2, 0)
				j.invulnerable = 0.0
				j.blesser(8.0)
				j.indice("Attends que la pale soit passée.", 2.0)
				return
