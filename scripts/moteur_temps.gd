class_name MoteurTemps
extends Outil
## Le moteur du temps : il cale Soren sur le temps des Oumé. Tout ce qui était figé se met à vivre ; un second appui le fige de nouveau, sans rien dépenser.

static var k := 1.0                   # 0 : le monde est figé, 1 : il vit
var vivant := false
var _pause := 0.0
var _env: Environment
var _lum := 0.8


func _ready() -> void:
	nom = "Temps"
	teinte = Lisere.VIF
	k = 0.0
	super()


func _exit_tree() -> void:
	k = 1.0


func pret() -> void:
	_env = joueur.get_world_3d().environment
	if _env:
		_env = _env.duplicate()
		joueur.camera.environment = _env
		_lum = _env.ambient_light_energy


func utiliser() -> void:
	if _pause > 0.0:
		return
	_pause = 0.3
	if not vivant and not joueur.depenser_charge("Le moteur du temps a"):
		return
	vivant = not vivant
	joueur.canon.tir("frein")
	Sons.jouer("energie" if vivant else "fige", -11.0, 0.8 if vivant else 0.9)
	joueur.message.emit("Le temps des Oumé reprend." if vivant else "Tout se fige.", 1.2)


func utilisable() -> bool:
	return vivant or joueur != null and joueur.armee


func remettre() -> void:
	vivant = false


func _physics_process(dt: float) -> void:
	_pause -= dt
	k = move_toward(k, 1.0 if vivant else 0.0, dt / 0.22)
	jauge = k
	if _env:
		# figé, le monde est froid et sombre ; vivant, il se réchauffe
		_env.ambient_light_color = Color(0.46, 0.58, 0.86).lerp(Color(0.72, 0.70, 0.74), k)
		_env.ambient_light_energy = _lum * lerpf(0.80, 1.12, k)


func peindre(v: Control, bas: Vector2, _m: Vector2) -> void:
	# une petite roue : elle tourne quand le temps passe
	var a := Time.get_ticks_msec() * 0.0022 * k
	v.draw_arc(bas, 13.0, 0, TAU, 32, Color(1, 0.97, 0.86, 0.45), 2.0, true)
	for i in 6:
		var d := Vector2.from_angle(a + i * TAU / 6.0)
		v.draw_line(bas + d * 6.0, bas + d * 12.0, Lisere.DORT.lerp(Lisere.VIF, k), 3.0, true)
