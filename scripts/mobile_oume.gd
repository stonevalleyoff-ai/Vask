class_name MobileOume
extends AnimatableBody3D
## Pierre oumée qui va et vient, et qui porte Soren. Trois régimes :
## « temps » : elle ne bouge que si le moteur du temps tourne ; « frein » : trop rapide, le Frein la ralentit ;
## « source » : elle va au bout de sa course tant que sa source (une plaque) est active.

@export var taille := Vector3(4, 0.8, 4)
@export_enum("temps", "frein", "source") var regime := "temps"
@export var course := Vector3(8, 0, 0)
@export var periode := 5.0            # secondes pour un aller-retour, ou pour la course d'une « source »
@export var phase := 0.0              # de 0 à 1
@export var lente := 0.08
@export var source: NodePath
@export var arret := 0.0              # part du trajet où elle s'attarde à chaque bout
@export var matiere := Bloc.Matiere.PALE
var marge_frein := 6.0
var _base := Vector3.ZERO
var _phase := 0.0
var _frein := 0.0
var _k := 0.0
var _mat: StandardMaterial3D


func _ready() -> void:
	_base = position
	_phase = phase
	add_to_group("remise")
	if regime == "frein":
		add_to_group("freinable")
	var f := CollisionShape3D.new()
	f.shape = BoxShape3D.new()
	f.shape.size = taille
	add_child(f)
	_mat = Lisere.habiller(self, taille, matiere)
	position = _base + course * _ou(_phase) if regime != "source" else _base


func remise() -> void:
	_frein = 0.0
	if regime == "temps":
		_phase = phase
		position = _base + course * _ou(_phase)
		reset_physics_interpolation()


func freiner(t: float) -> void:
	_frein = t + 2.5


func ralentie() -> bool:
	return _frein > 0.0


## Place sur la course, de -1 à 1.
func _ou(p: float) -> float:
	return clampf(sin(p * TAU) * (1.0 + arret), -1.0, 1.0)


func _physics_process(dt: float) -> void:
	var but := position
	var p := _phase
	if regime == "source":
		var s = get_node_or_null(source)
		var monte: bool = s and s.actif()
		# elle redescend vite : prête quand Soren arrive
		var k := move_toward(_k, 1.0 if monte else 0.0, dt / periode * (1.0 if monte else 2.6))
		_mat.albedo_color = Lisere.VIF if k != _k else (Lisere.FIGE if _k > 0.5 else Lisere.DORT)
		but = _base + course * smoothstep(0.0, 1.0, k)
		if _coince(but):
			return
		_k = k
	else:
		_frein -= dt
		var v := MoteurTemps.k if regime == "temps" else (lente if ralentie() else 1.0)
		p = fposmod(_phase + dt * v / periode, 1.0)
		if regime == "temps":
			_mat.albedo_color = Lisere.DORT.lerp(Lisere.VIF, v)
		else:
			_mat.albedo_color = Lisere.LENT if ralentie() else Lisere.DANGER
		but = _base + course * _ou(p)
		if v <= 0.0 or _coince(but):
			return
		_phase = p
	position = but


## Elle descendrait sur Soren : elle attend.
func _coince(but: Vector3) -> bool:
	if but.y >= position.y - 0.0001:
		return false
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	var g := global_position + (but - position)
	return j != null and j.global_position.y < g.y - taille.y * 0.5 + 0.1 and Lisere.touche(j, g - Vector3(0, 0.06, 0), taille, -0.02)
