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
	for n in ["marteau_loin", "couveuse", "couveuse_cri", "couveuse_mord", "gong", "corne", "fusion", "braise_plonge", "braisin_cri", "braisin_choc", "braisin_eclate", "cloche", "tic", "allume", "syllabe", "tuyau", "souvenir", "souvenir_fin", "tir", "casse_pot1", "casse_pot2", "casse_pot3", "casse_pot4", "casse_bois1", "casse_bois2", "casse_bois3", "casse_tole1", "casse_tole2", "casse_verre1", "tesson1", "tesson2", "tesson3", "eclisse1", "eclisse2", "ferraille1", "tir_charge", "saut", "atterrir", "pas_mur", "glisse", "dash", "frein", "bulle", "impact", "degat", "mort", "presse", "porte", "scan", "tir_pirate", "radio1", "radio2", "radio3", "lame", "energie", "creuse", "rugit", "explose", "ricoche", "hurle1", "hurle2", "jappe1", "jappe2", "jappe3", "jappe4", "plainte1", "plainte2", "agonie", "grogne1", "grogne2", "attaque1", "attaque2", "morsure", "patte", "charge_elec", "decharge", "pince", "saisie", "bidon", "bourdon", "alerte", "sirene", "eclats", "parasites", "vapeur", "chaine", "respire", "reacteur", "rentree", "fige", "choc_coque", "passe", "bip", "crash", "baille", "cafe_bout", "cafe_verse", "paille", "tasse", "tasse_tombe", "toc", "boite", "pas1", "pas2", "pas3", "claque", "verrou", "grince", "outils", "fuite", "aspire", "impact_coque", "coupure", "servo", "klaxon", "survol", "chant", "boing", "sable", "grotte", "eau_court", "torrent", "plouf", "eboule", "mugit1", "mugit2", "mugit3", "mugit_peur", "ebroue", "petit1", "petit2", "petit3", "longue1", "longue2", "trompe", "pas_eau1", "pas_eau2", "pas_lourd", "raie1", "raie2", "raie_pique", "raie_mal", "raie_meurt", "colosse1", "colosse2", "colosse3", "colosse_mal", "fouisseuse1", "fouisseuse2", "tym_alerte", "tym_grogne", "tym_souffle", "tym_mal", "tym_attaque", "tym_rage", "tym_cri", "tym_meurt"]:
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


## Les bruits de Soren lui-même. Là où le lieu résonne (Solitude), ils passent par l'écho : entendre revenir son propre bruit,
## c'est sentir qu'il n'y a personne d'autre. Les bêtes et les pirates gardent leur son tel quel.
const PROPRES := ["saut", "atterrir", "pas_mur", "glisse", "dash", "tir", "tir_charge", "eclats", "frein"]
var echo := false


func resonner(oui: bool) -> void:
	echo = oui
	if AudioServer.get_bus_index(&"Echo") >= 0:
		return
	AudioServer.add_bus()
	var i := AudioServer.bus_count - 1
	AudioServer.set_bus_name(i, &"Echo")
	AudioServer.set_bus_send(i, &"Master")
	var r := AudioEffectReverb.new()
	r.room_size = 0.78
	r.damping = 0.5
	r.spread = 1.0
	r.hipass = 0.12
	r.predelay_msec = 70.0
	r.predelay_feedback = 0.25
	r.dry = 1.0
	r.wet = 0.3
	AudioServer.add_bus_effect(i, r)


func jouer(nom: String, db := -8.0, hauteur := 1.0) -> void:
	if muet:
		return
	var v := _voix[_i]
	_i = (_i + 1) % _voix.size()
	v.bus = &"Echo" if echo and nom in PROPRES else &"Effets"
	v.stream = _sons[nom]
	v.volume_db = db
	v.pitch_scale = hauteur * randf_range(0.95, 1.05)
	v.play()


# --- les bêtes ---------------------------------------------------------------------------------
var _silence := 4.0                 # secondes avant qu'une bête ait de nouveau le droit de se faire entendre
var _familles := {}                 # espèce -> secondes avant que l'une d'elles recrie
var _pieds := 0.0


func _process(dt: float) -> void:
	_silence -= dt
	_pieds -= dt
	for f in _familles:
		_familles[f] -= dt


## Une bête paisible demande la parole. Une seule à la fois, et de longs silences entre deux : c'est ce qui fait vivre un lieu.
## vif : elle a eu peur, elle crie tout de suite, mais ses voisines ne reprennent pas en chœur.
func peut_crier(espece: String, p: Vector3, vif := false, portee := 32.0) -> bool:
	var j: Node3D = get_tree().get_first_node_in_group("joueur")
	if muet or j == null or j.global_position.distance_to(p) > portee:
		return false
	if float(_familles.get(espece, 0.0)) > 0.0 or _silence > (6.0 if vif else 0.0):
		return false
	_familles[espece] = randf_range(9.0, 22.0) if vif else randf_range(24.0, 70.0)
	_silence = randf_range(7.0, 20.0)
	return true


## Le pas d'une grosse bête : on ne l'entend que de près, jamais en rafale, et pas à chaque fois.
func pas_lourd(p: Vector3, portee := 15.0, eau := false) -> void:
	var j: Node3D = get_tree().get_first_node_in_group("joueur")
	if j == null or _pieds > 0.0:
		return
	var d := j.global_position.distance_to(p)
	if d > portee or randf() < 0.35:
		return
	_pieds = randf_range(0.35, 0.9)
	var db := -9.0 - 13.0 * d / portee - randf() * 4.0
	jouer_ici("pas_lourd", p, db, randf_range(0.8, 1.1))
	if eau:
		jouer_ici("pas_eau%d" % randi_range(1, 2), p, db - 3.0, randf_range(0.8, 1.05))


## Son placé dans le monde : on entend d'où il vient, utile quand la bête est dans le dos.
func jouer_ici(nom: String, p: Vector3, db := 0.0, hauteur := 1.0) -> void:
	var v := _voix_ici[_k]
	_k = (_k + 1) % _voix_ici.size()
	v.stream = _sons[nom]
	v.global_position = p
	v.volume_db = db
	v.pitch_scale = hauteur * randf_range(0.95, 1.05)
	v.play()
