class_name PosteRadio
extends Console
## Poste radio du camp. On cherche la bonne fréquence : plus on s'en approche, plus le texte devient lisible.
## Le message de Maar cache le code de l'armurerie : quatre nombres, dans l'ordre où ils sont dits.

const CODE := [7, 2, 9, 4]
const STATIONS := [
	[90.6, "Cantine", ["« ...qui a encore mangé ma ration ? »", "« Demande au Ferrailleur. »", "« ...non merci. J'ai plus faim. »"]],
	[97.4, "Canal des lieutenants", [
		"Une femme : « Relais, ici Delk. Il me faut sept hommes de plus au forage. »",
		"Le Relais : « Refusé. Tu en as déjà perdu deux. »",
		"Maar Delk : « Alors laisse-moi neuf jours. »",
		"Le Relais : « Tu en as quatre. Le chef n'attend pas. »",
		"Maar Delk : « Dis-lui que le Cœur est là-dessous. Dis-lui que c'est moi qui l'ai trouvé. »",
		"Le Relais : « Il le saura si tu réussis. »"]],
	[104.2, "Patrouille ouest", ["« La machine a encore bougé dans la cuvette. »", "« Laquelle ? »", "« Celle qui creuse. On n'y va plus. »"]],
]
const BROUILLAGE := "▚▞░▒#%&/\\|<>~=+*"

var _curseur: HSlider
var _affiche: Label
var _frequence: Label
var _onde: Control
var _ligne := 0
var _temps := 0.0
var _net := 0.0
var _souffle: AudioStreamPlayer
var _bouton: Button


func _construire() -> void:
	texte("POSTE RADIO", 34, Color("f4e26a"))
	_frequence = texte("", 28, Color("8fe9ff"))
	_onde = Control.new()
	_onde.custom_minimum_size = Vector2(860, 110)
	_onde.draw.connect(_dessiner_onde)
	_panneau.add_child(_onde)
	_affiche = texte("", 25)
	_affiche.custom_minimum_size = Vector2(860, 120)
	_affiche.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 12)
	_panneau.add_child(h)
	bouton("−", h, func(): _curseur.value -= 0.2, Vector2(84, 74))
	_curseur = HSlider.new()
	_curseur.min_value = 88.0
	_curseur.max_value = 108.0
	_curseur.step = 0.1
	_curseur.value = 88.0
	_curseur.custom_minimum_size = Vector2(0, 74)
	_curseur.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_curseur.size_flags_vertical = Control.SIZE_FILL
	for k in ["grabber", "grabber_highlight"]:
		_curseur.add_theme_icon_override(k, pastille(46, Color("f4e26a")))
	h.add_child(_curseur)
	bouton("+", h, func(): _curseur.value += 0.2, Vector2(84, 74))
	_bouton = bouton("Quitter", _panneau, fermer, Vector2(300, 70))
	_bouton.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_ligne = 0
	_temps = 0.0
	_souffle = AudioStreamPlayer.new()
	_souffle.stream = Sons.boucle("parasites")
	_souffle.volume_db = -14.0
	_couche.add_child(_souffle)
	_souffle.play()


func _station() -> Array:
	var mieux: Array = STATIONS[0]
	for s in STATIONS:
		if absf(s[0] - _curseur.value) < absf(mieux[0] - _curseur.value):
			mieux = s
	return mieux


var _derniere: Array = []


func _process(dt: float) -> void:
	if not ouverte:
		return
	var s := _station()
	if s != _derniere:
		_derniere = s
		_ligne = 0
		_temps = 0.0
	var ecart := absf(s[0] - _curseur.value)
	_net = clampf(1.0 - (ecart - 0.15) / 1.6, 0.0, 1.0)
	_frequence.text = "%.1f MHz%s" % [_curseur.value, "     " + s[1] if _net > 0.92 else ""]
	_souffle.volume_db = linear_to_db(0.03 + 0.35 * (1.0 - _net))
	if _net <= 0.02:
		_affiche.text = "Rien. Rien que du vent."
	elif Engine.get_process_frames() % 4 == 0:
		_affiche.text = _brouiller(s[2][_ligne], 1.0 - _net)
	if _net > 0.92:
		var avant := _temps
		_temps += dt
		if fmod(avant, 0.09) > fmod(_temps, 0.09) and _temps < 1.6:
			Sons.jouer("scan", -26.0, 0.5 if s[2][_ligne].begins_with("Le") else 0.8)
		if _temps > 2.0 + s[2][_ligne].length() * 0.045:
			_temps = 0.0
			if _ligne < s[2].size() - 1:
				_ligne += 1
			else:
				if s == STATIONS[1] and not region.radio:
					_decode()
				_ligne = 0
	_onde.queue_redraw()


func _decode() -> void:
	region.radio = true
	Sons.jouer("energie", -4.0)
	region._sauver()
	texte("Message décodé. Soren : « Cette voix... Maar. »", 24, Color("f4e26a"))
	texte("La visière garde le message en mémoire. Il servira peut-être ailleurs.", 19, Color("bfd9d9"))


func _brouiller(t: String, part: float) -> String:
	var r := ""
	for c in t:
		r += BROUILLAGE[randi() % BROUILLAGE.length()] if c != " " and randf() < part * 1.25 else c
	return r


func _dessiner_onde() -> void:
	var l := _onde.size.x
	var h := _onde.size.y
	var t := Time.get_ticks_msec() / 1000.0
	var p := PackedVector2Array()
	for i in 121:
		var x := i / 120.0
		var propre := sin(x * 34.0 + t * 7.0) * (0.35 + 0.3 * sin(x * 9.0 + t * 3.0)) * sin(x * PI)
		p.append(Vector2(x * l, h * (0.5 + 0.42 * lerpf(randf_range(-1, 1) * 0.7, propre, _net))))
	_onde.draw_rect(Rect2(0, 0, l, h), Color(0.03, 0.13, 0.16))
	_onde.draw_polyline(p, Color("8fe9ff").lerp(Color("f4e26a"), _net), 3.0, true)
