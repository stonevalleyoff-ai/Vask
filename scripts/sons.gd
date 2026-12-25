extends Node
## Joue les sons courts et les boucles. Appel : Sons.jouer("tir")

var _voix: Array[AudioStreamPlayer] = []
var _i := 0
var _sons := {}
var vent: AudioStreamPlayer
var charge: AudioStreamPlayer


func _ready() -> void:
	for n in ["tir", "tir_charge", "saut", "atterrir", "pas_mur", "glisse", "dash", "frein", "bulle", "impact", "degat", "mort", "presse", "porte", "scan", "tir_pirate", "lame", "energie", "creuse", "rugit", "explose", "ricoche"]:
		_sons[n] = load("res://sons/%s.wav" % n)
	for i in 14:
		var v := AudioStreamPlayer.new()
		add_child(v)
		_voix.append(v)
	vent = _boucle("vent", -34.0)
	charge = _boucle("charge", -80.0)
	_boucle("ambiance", -19.0)


func _boucle(nom: String, db: float) -> AudioStreamPlayer:
	var s: AudioStreamWAV = load("res://sons/%s.wav" % nom)
	s.loop_mode = AudioStreamWAV.LOOP_FORWARD
	s.loop_end = int(s.get_length() * s.mix_rate)
	var v := AudioStreamPlayer.new()
	v.stream = s
	v.volume_db = db
	add_child(v)
	v.play()
	return v


func jouer(nom: String, db := -8.0, hauteur := 1.0) -> void:
	var v := _voix[_i]
	_i = (_i + 1) % _voix.size()
	v.stream = _sons[nom]
	v.volume_db = db
	v.pitch_scale = hauteur * randf_range(0.95, 1.05)
	v.play()
