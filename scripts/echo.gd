class_name Echo
extends Outil
## L'Écho : un double de Soren refait ses huit dernières secondes, puis reste un instant et s'efface.

@export var memoire := 8.0
@export var recharge := 0.4
var double: DoubleEcho
var _trace: Array = []
var _tirs: Array = []
var _t := 0.0
var _tic := 0


func _ready() -> void:
	nom = "Écho"
	teinte = Color("5ff2dc")
	super()


func pret() -> void:
	joueur.tire.connect(func(g, o, d): _tirs.append([_t, g, o, d]))


func utiliser() -> void:
	if is_instance_valid(double):
		double.queue_free()
		double = null
		jauge = 0.5
		Sons.jouer("coupure", -10.0, 1.4)
		return
	if jauge < 1.0 or _trace.size() < 10:
		Sons.jouer("pince", -10.0, 0.6)
		return
	if not joueur.depenser_charge("L'Écho a"):
		return
	double = DoubleEcho.new()
	double.trace = _trace.duplicate()
	double.tirs = _tirs.filter(func(q): return q[0] >= _trace[0][0])
	double.fin = _t
	get_parent().add_child(double)
	joueur.canon.tir("frein")
	Sons.jouer("fige", -12.0, 1.5)
	jauge = 0.0


func utilisable() -> bool:
	return is_instance_valid(double) or super()


func remettre() -> void:
	if is_instance_valid(double):
		double.queue_free()
	double = null
	_trace.clear()
	_tirs.clear()
	jauge = 1.0


func _physics_process(dt: float) -> void:
	if joueur == null:
		return
	_t += dt
	_tic += 1
	if _tic % 4 == 0:
		_trace.append([_t, joueur.global_position, joueur._lacet, joueur._tangage, joueur.bas])
		while _trace.size() > 2 and _trace[0][0] < _t - memoire:
			_trace.pop_front()
		while not _tirs.is_empty() and _tirs[0][0] < _t - memoire - 0.1:
			_tirs.pop_front()
	if not is_instance_valid(double):
		jauge = minf(1.0, jauge + dt / recharge)


func peindre(v: Control, bas: Vector2, m: Vector2) -> void:
	super(v, bas, m)
	if is_instance_valid(double):
		# où en est l'écho de ses huit secondes
		var k := clampf((double._t - double.trace[0][0]) / maxf(0.1, double.fin - double.trace[0][0]), 0.0, 1.0)
		v.draw_arc(bas - Vector2(0, 14), 8.0, -PI / 2.0, -PI / 2.0 + TAU * k, 24, teinte, 4.0, true)
