class_name CristalPuits
extends Node3D
## Le cristal, au milieu de la grande salle. Quand la lumière l'atteint, le sol s'ouvre dessous, comme une pupille,
## et le trait descend jusqu'au planétarium. On peut s'y laisser tomber : la lumière retient la chute.

@export var sol := 46.0
@export var fond := 28.0
const LAMES := 10
var ouvert := false
var _ouvre := 0.0
var _lames: Array[Node3D] = []
var _bouchon: StaticBody3D
var _cristal: MeshInstance3D
var _trait: Node3D
var _feu: OmniLight3D
var _t := 0.0


func _ready() -> void:
	for n in ["cristal_pied", "cristal"]:
		var m := MeshInstance3D.new()
		m.mesh = load("res://scenes/region/observatoire_pieces/%s.res" % n)
		m.material_override = Bloc.peint()
		if n == "cristal_pied":
			m.position.y = sol - position.y
		else:
			_cristal = m
		add_child(m)
	for k in LAMES:
		var p := Node3D.new()
		p.rotation.y = TAU * k / LAMES
		p.position.y = sol - position.y - 0.02 - 0.006 * (k % 2)
		var m := MeshInstance3D.new()
		m.mesh = load("res://scenes/region/observatoire_pieces/iris_lame.res")
		m.material_override = Bloc.peint()
		p.add_child(m)
		add_child(p)
		_lames.append(m)
	_bouchon = StaticBody3D.new()
	var f := CollisionShape3D.new()
	f.shape = CylinderShape3D.new()
	f.shape.radius = 2.4
	f.shape.height = 0.5
	_bouchon.add_child(f)
	_bouchon.position.y = sol - position.y - 0.26
	add_child(_bouchon)
	_trait = Lentille.rayon_(self, 3.4)
	_feu = OmniLight3D.new()
	_feu.light_color = Color(1.0, 0.86, 0.6)
	_feu.omni_range = 11.0
	_feu.light_energy = 0.0
	add_child(_feu)


func ouvrir(vite := false) -> void:
	if ouvert:
		return
	ouvert = true
	_feu.light_energy = 1.5
	if vite:
		_ouvre = 1.0
		_poser()
		_fin()
		return
	Sons.jouer("porte", 0.0, 0.6)
	Sons.jouer("scan", -4.0, 0.6)
	var t := create_tween()
	t.tween_interval(0.5)
	t.tween_method(func(u: float):
		_ouvre = u
		_poser(), 0.0, 1.0, 2.2).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	t.tween_callback(_fin)


func _fin() -> void:
	for f in _bouchon.get_children():
		f.set_deferred("disabled", true)
	_trait.visible = true
	Lentille.tendre(_trait, global_position, Vector3(global_position.x, fond + 7.6, global_position.z))


func _poser() -> void:
	for m in _lames:
		m.position.x = 2.32 * _ouvre
		m.visible = _ouvre < 0.98


func _physics_process(dt: float) -> void:
	_t += dt
	_cristal.rotation.y = _t * 0.3
	if not ouvert or _ouvre < 0.9:
		return
	# la lumière retient la chute
	var j: Joueur = get_tree().get_first_node_in_group("joueur")
	if j == null:
		return
	var p := j.global_position
	if Vector2(p.x - global_position.x, p.z - global_position.z).length() < 2.7 and p.y < sol + 0.5 and p.y > fond and not j.au_sol():
		j.velocity.y = maxf(j.velocity.y, -5.5)
