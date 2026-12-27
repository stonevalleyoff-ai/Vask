extends Node
## Joue les sons courts et les boucles. Appel : Sons.jouer("tir")

var _voix: Array[AudioStreamPlayer] = []
var _voix_ici: Array[AudioStreamPlayer3D] = []
var _i := 0
var _k := 0
var _sons := {}
var vent: AudioStreamPlayer
var ambiance: AudioStreamPlayer
var charge: AudioStreamPlayer
## Vrai : jouer() ne fait rien (préchauffage des effets).
var muet := false


func _ready() -> void:
	for n in ["tir", "tir_charge", "saut", "atterrir", "pas_mur", "glisse", "dash", "frein", "bulle", "impact", "degat", "mort", "presse", "porte", "scan", "tir_pirate", "radio1", "radio2", "radio3", "lame", "energie", "creuse", "rugit", "explose", "ricoche", "cri_raie", "hurle1", "hurle2", "jappe1", "jappe2", "jappe3", "jappe4", "plainte1", "plainte2", "agonie", "grogne1", "grogne2", "attaque1", "attaque2", "morsure", "patte", "charge_elec", "decharge", "pince", "bidon", "bourdon", "alerte", "sirene", "eclats", "parasites", "vapeur", "chaine", "respire", "reacteur", "rentree", "fige", "choc_coque", "passe", "bip", "crash", "baille", "cafe_bout", "cafe_verse", "paille", "tasse", "tasse_tombe", "toc", "boite", "pas1", "pas2", "pas3", "claque", "verrou", "grince", "outils", "fuite", "aspire", "impact_coque", "coupure", "servo", "klaxon", "survol", "chant", "boing", "sable", "grotte", "petit_cri", "eau_court", "torrent", "plouf", "eboule"]:
		_sons[n] = load("res://sons/%s.wav" % n)
	for i in 14:
		var v := AudioStreamPlayer.new()
		v.bus = &"Effets"
		add_child(v)
		_voix.append(v)
	for i in 8:
		var v := AudioStreamPlayer3D.new()
		v.bus = &"Effets"
		v.unit_size = 9.0
		v.max_distance = 120.0
		v.attenuation_filter_db = -8.0
		add_child(v)
		_voix_ici.append(v)
	vent = _boucle("vent", -34.0)
	charge = _boucle("charge", -80.0)
	ambiance = _boucle("ambiance", -19.0)


## Version qui tourne en boucle d'un son : bourdonnement des drones, sirène.
func boucle(nom: String) -> AudioStreamWAV:
	var cle := nom + "_boucle"
	if not _sons.has(cle):
		var s: AudioStreamWAV = load("res://sons/%s.wav" % nom).duplicate()
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD
		s.loop_end = int(s.get_length() * s.mix_rate)
		_sons[cle] = s
	return _sons[cle]


func _boucle(nom: String, db: float) -> AudioStreamPlayer:
	var s := boucle(nom)
	var v := AudioStreamPlayer.new()
	v.stream = s
	v.volume_db = db
	v.bus = &"Effets"
	add_child(v)
	v.play()
	return v


func son(nom: String) -> AudioStreamWAV:
	return _sons[nom]


func jouer(nom: String, db := -8.0, hauteur := 1.0) -> void:
	if muet:
		return
	var v := _voix[_i]
	_i = (_i + 1) % _voix.size()
	v.stream = _sons[nom]
	v.volume_db = db
	v.pitch_scale = hauteur * randf_range(0.95, 1.05)
	v.play()


## Son placé dans le monde : on entend d'où il vient, utile quand la bête est dans le dos.
func jouer_ici(nom: String, p: Vector3, db := 0.0, hauteur := 1.0) -> void:
	var v := _voix_ici[_k]
	_k = (_k + 1) % _voix_ici.size()
	v.stream = _sons[nom]
	v.global_position = p
	v.volume_db = db
	v.pitch_scale = hauteur * randf_range(0.95, 1.05)
	v.play()
