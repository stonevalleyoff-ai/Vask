class_name PorteParole
extends PortePont
## La porte du temple de la Mémoire : elle parle. Tant que Soren n'a pas appris la langue des Oumé, elle répète la même phrase, et il n'y comprend rien.
## Quand il la comprend, elle s'ouvre. À contrecœur.

const SIGNES := ["ouma", "ti", "ké", "rou", "naï", "so", "emm", "la", "vou"]
const REPLIQUES := ["« Visiteur. Motif de la visite ? »", "« … »", "« Pas de motif. Évidemment. »", "« Essuyez vos pieds. Ne touchez à rien. Entrez. »"]
var _i := 0
var _pause := 0.0
var _parle := false
var _g := RandomNumberGenerator.new()


func _ready() -> void:
	besoin = 0
	super()
	_g.seed = 7
	if _region.fait("porte_temple"):
		_k = 1.0
		_finir()
		for i in 2:
			_battants[i].rotation.y = (1.0 if i == 0 else -1.0) * 1.75


func _dire(t: String, d: float) -> void:
	_region.hud.dire(t, d)
	for i in 4:
		get_tree().create_timer(i * 0.17 + _g.randf() * 0.05).timeout.connect(func(): Sons.jouer_ici("syllabe", global_position + Vector3(0, 3, 0), 2.0, [0.72, 0.85, 0.64, 0.95][_g.randi() % 4]))


func _physics_process(dt: float) -> void:
	for t in _lampes:
		t.albedo_color = Color("ffb84a") if ouverte or _parle else Color(0.20, 0.55, 0.55)
	if ouverte:
		return
	_pause -= dt
	if _k > 0.0:
		if _k == 0.001:
			Sons.jouer_ici("porte", global_position, 4.0, 0.55)
		_k = minf(1.0, _k + dt * 0.4)
		if _k >= 1.0:
			_finir()
			_region.faire("porte_temple")
			Sons.jouer_ici("presse", global_position, 0.0, 0.7)
		for i in 2:
			_battants[i].rotation.y = (1.0 if i == 0 else -1.0) * smoothstep(0.0, 1.0, _k) * 1.75
		return
	if _region.joueur.global_position.distance_to(global_position) > 7.0 or _pause > 0.0:
		return
	if not _region.langue:
		var m := []
		for i in 5:
			m.append(SIGNES[_g.randi() % SIGNES.size()])
		_dire("« %s-%s, %s %s-%s ? »" % m, 3.2)
		_pause = 9.0
		return
	_parle = true
	_dire(REPLIQUES[_i], 3.0)
	_pause = 3.0 if _i != 1 else 1.8
	_i += 1
	if _i >= REPLIQUES.size():
		_k = 0.001
