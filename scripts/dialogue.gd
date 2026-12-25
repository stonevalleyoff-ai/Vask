class_name Dialogue
extends CanvasLayer
## Fait parler les personnages : la voix, le sous-titre, et les autres sons qui s'effacent pendant ce temps.
## Appel : dialogue.dire("soren", "in_non", "Non.")

const QUI := {
	"soren": ["Soren", Color("f4e26a")],
	"creancier": ["Le Créancier", Color("8fe9ff")],
	"maar": ["Radio", Color("ff7a59")],
	"delk": ["Maar Delk", Color("ff7a59")],
	"relais": ["Le Relais", Color("c9b6ff")],
}
var bas := 0.80
var _voix: AudioStreamPlayer
var _nom: Label
var _texte: Label
var _boite: VBoxContainer
var _reste := 0.0
var _file: Array = []
var _baisse := 0.0


func _ready() -> void:
	layer = 6
	_voix = AudioStreamPlayer.new()
	_voix.bus = &"Voix"
	add_child(_voix)
	_boite = VBoxContainer.new()
	_boite.anchor_left = 0.2
	_boite.anchor_right = 0.8
	_boite.anchor_top = bas
	_boite.anchor_bottom = bas
	_boite.alignment = BoxContainer.ALIGNMENT_CENTER
	_boite.add_theme_constant_override("separation", 0)
	_boite.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_boite.modulate.a = 0.0
	add_child(_boite)
	_nom = _etiquette(19)
	_texte = _etiquette(28)


func _etiquette(taille: int) -> Label:
	var l := Label.new()
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", taille)
	l.add_theme_color_override("font_outline_color", Color(0.02, 0.07, 0.09, 0.92))
	l.add_theme_constant_override("outline_size", 9)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_boite.add_child(l)
	return l


## Renvoie la durée de la réplique, en secondes.
func dire(qui: String, son: String, texte: String) -> float:
	var s: AudioStream = load("res://voix/%s.ogg" % son)
	_voix.stream = s
	_voix.play()
	_nom.text = QUI[qui][0]
	_nom.add_theme_color_override("font_color", QUI[qui][1])
	_texte.text = texte
	_reste = s.get_length() + 0.45
	return s.get_length()


## Enchaîne plusieurs répliques : [qui, son, texte, silence avant].
func suite(liste: Array) -> void:
	_file = liste.duplicate()


func occupe() -> bool:
	return _reste > 0.0 or not _file.is_empty()


func couper() -> void:
	_file.clear()
	_voix.stop()
	_reste = 0.0


func _process(dt: float) -> void:
	_reste -= dt
	if not _file.is_empty() and _reste <= 0.0:
		_file[0][3] -= dt
		if _file[0][3] <= 0.0:
			var r: Array = _file.pop_front()
			dire(r[0], r[1], r[2])
	_boite.modulate.a = move_toward(_boite.modulate.a, 1.0 if _reste > 0.0 else 0.0, dt * 7.0)
	# le reste du monde baisse d'un ton quand quelqu'un parle
	_baisse = move_toward(_baisse, 1.0 if _voix.playing else 0.0, dt * (5.0 if _voix.playing else 1.6))
	for b in [["Effets", -8.0], ["Musique", -5.0]]:
		var i := AudioServer.get_bus_index(b[0])
		if i > 0:
			AudioServer.set_bus_volume_db(i, b[1] * _baisse)


func _exit_tree() -> void:
	for b in ["Effets", "Musique"]:
		var i := AudioServer.get_bus_index(b)
		if i > 0:
			AudioServer.set_bus_volume_db(i, 0.0)
