class_name Pilon
extends AnimatableBody3D
## Presse oumée ronde, au-dessus d'une enclume. Trop rapide pour passer : le Frein la ralentit. Son nœud est à la hauteur de l'enclume.

@export var course := 5.4
@export var periode := 0.66           # secondes pour un coup, à pleine vitesse
@export var decalage := 0.0           # de 0 à 1
@export var lente := 0.036
@export var rayon := 1.95
var marge_frein := 1.5
var _phase := 0.0
var _frein := 0.0
var _sol := Vector3.ZERO
var _filet: StandardMaterial3D
var _bas := false


func _ready() -> void:
	sync_to_physics = false
	add_to_group("freinable")
	add_to_group("lisse")
	_sol = position
	_phase = decalage
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = rayon
	f.shape.height = 10.0
	f.position.y = 5.05
	add_child(f)
	var m := MeshInstance3D.new()
	m.mesh = Temple.forme("pilon")
	m.material_override = Temple.matiere(Vector3(0.95, 0.78, 0.58))
	add_child(m)
	_filet = Portail._lueur(Lisere.DANGER)
	for y: float in [0.42, 1.62]:
		var t := MeshInstance3D.new()
		t.mesh = TorusMesh.new()
		t.mesh.inner_radius = rayon + 0.0 if y < 1.0 else 1.76
		t.mesh.outer_radius = t.mesh.inner_radius + 0.10
		t.mesh.rings = 32
		t.mesh.ring_segments = 5
		t.position.y = y
		t.material_override = _filet
		t.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(t)
	position.y = _sol.y + _haut(_phase) * course


func freiner(t: float) -> void:
	_frein = t + 0.6


func ralentie() -> bool:
	return _frein > 0.0


func centre() -> Vector3:
	return global_position + Vector3(0, 0.6, 0)


## Elle tombe d'un coup, écrase, et remonte aussitôt.
func _haut(p: float) -> float:
	if p < 0.12:
		return 1.0
	if p < 0.32:
		return 1.0 - pow((p - 0.12) / 0.20, 2.0)
	if p < 0.46:
		return 0.0
	return smoothstep(0.46, 1.0, p)


func _physics_process(dt: float) -> void:
	_frein -= dt
	if not ralentie():
		_phase = fposmod(_phase + dt / periode, 1.0)
	elif _phase > 0.14:
		# prise par le Frein, elle finit de remonter, puis redescend avec la lenteur d'un glacier
		_phase = _phase + dt * 0.55 if _phase >= 0.32 or _phase < 0.10 else _phase + dt * lente
		if _phase >= 1.0:
			_phase = 0.0
	else:
		_phase += dt * lente
	var h := _haut(_phase)
	position.y = _sol.y + 0.06 + h * course
	_filet.albedo_color = Lisere.LENT if ralentie() else Lisere.DANGER
	var bas := h < 0.03
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null:
		return
	if bas and not _bas and j.global_position.distance_to(global_position) < 22.0:
		Sons.jouer_ici("presse", global_position, -11.0, 0.8)
		Effets.ici(self).fumee(_sol + get_parent().global_position + Vector3(0, 0.2, 0), Vector3.UP, 5, 0.5, 2.4, 0.7)
	_bas = bas
	if not j.actif:
		return
	var d := j.global_position - global_position
	var tete := j.global_position.y + (0.95 if j.bas else 1.75)
	if Vector2(d.x, d.z).length() > rayon + 0.25 or tete < global_position.y or j.global_position.y > global_position.y + 6.0:
		return
	if not ralentie():
		j.blesser(20.0)
		j.reapparaitre("Trop rapide. Ralentis les presses avec le Frein.")
	elif global_position.y - j.global_position.y > 0.97 and j.au_sol():
		j.bas = true
	else:
		# coincé dessous, même lentement : elle le pousse dehors
		var s := Vector3(d.x, 0, d.z)
		s = Vector3(1, 0, 0) if s.length() < 0.1 else s.normalized()
		j.global_position += s * (rayon + 0.5 - Vector2(d.x, d.z).length())
		j.bas = false
		j.invulnerable = 0.0
		j.blesser(12.0)
