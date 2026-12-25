class_name Console
extends Marker3D
## Base des machines qu'on utilise de près : poste radio, digicode. S'approcher suffit à les ouvrir.
## Pendant ce temps, Soren ne bouge pas. Il faut s'éloigner pour pouvoir la rouvrir.

@export var rayon := 1.7
var ouverte := false
var _repos := false
var _couche: CanvasLayer
var _panneau: VBoxContainer
@onready var region: Region = _region()


func _region() -> Region:
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	return p


func _utile() -> bool:
	return true


func _physics_process(_dt: float) -> void:
	var j := region.joueur
	var d := j.global_position.distance_to(global_position)
	if d > rayon + 1.2:
		_repos = false
	elif not ouverte and not _repos and d < rayon and j.actif and j.au_sol() and _utile() and not _danger():
		ouvrir()


## Pas question de lire la radio pendant qu'on se fait tirer dessus.
func _danger() -> bool:
	for p in get_tree().get_nodes_in_group("pirates"):
		if p is Pirate and p.etat == Pirate.Etat.COMBAT and p.global_position.distance_to(global_position) < 30.0:
			return true
	for b in get_tree().get_nodes_in_group("boss"):
		if b.en_combat() and b.global_position.distance_to(global_position) < 60.0:
			return true
	return false


func ouvrir() -> void:
	ouverte = true
	_repos = true
	var j := region.joueur
	j.actif = false
	j.velocity = Vector3.ZERO
	j.tactile = Vector2.ZERO
	region.hud.get_node("Tactile").visible = false
	region.hud.get_node("Tactile").set_process_input(false)
	Input.emulate_mouse_from_touch = true
	if DisplayServer.get_name() != "headless":
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_couche = CanvasLayer.new()
	_couche.layer = 5
	add_child(_couche)
	var fond := ColorRect.new()
	fond.color = Color(0.02, 0.07, 0.09, 0.93)
	fond.set_anchors_preset(Control.PRESET_FULL_RECT)
	_couche.add_child(fond)
	var centre := CenterContainer.new()
	centre.set_anchors_preset(Control.PRESET_FULL_RECT)
	_couche.add_child(centre)
	_panneau = VBoxContainer.new()
	_panneau.custom_minimum_size = Vector2(860, 0)
	_panneau.add_theme_constant_override("separation", 14)
	centre.add_child(_panneau)
	_construire()
	Sons.jouer("pince", -8.0, 0.8)


func _construire() -> void:
	pass


func fermer() -> void:
	if not ouverte:
		return
	ouverte = false
	_couche.queue_free()
	Input.emulate_mouse_from_touch = false
	region.hud.get_node("Tactile").visible = DisplayServer.is_touchscreen_available()
	region.hud.get_node("Tactile").set_process_input(DisplayServer.is_touchscreen_available())
	if not DisplayServer.is_touchscreen_available() and DisplayServer.get_name() != "headless":
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	region.joueur.actif = true
	region.joueur.relacher()


func _unhandled_input(e: InputEvent) -> void:
	if ouverte and e.is_action_pressed("pause"):
		fermer()
		get_viewport().set_input_as_handled()


func texte(t: String, taille := 24, couleur := Color("fdf8dc")) -> Label:
	var l := Label.new()
	l.text = t
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", taille)
	l.add_theme_color_override("font_color", couleur)
	_panneau.add_child(l)
	return l


## Gros curseur rond, assez large pour un pouce.
static func pastille(d: int, c: Color) -> ImageTexture:
	var i := Image.create_empty(d, d, false, Image.FORMAT_RGBA8)
	for x in d:
		for y in d:
			var r := Vector2(x + 0.5 - d / 2.0, y + 0.5 - d / 2.0).length()
			i.set_pixel(x, y, Color(c, clampf(d / 2.0 - r, 0.0, 1.0)))
	return ImageTexture.create_from_image(i)


func bouton(t: String, parent: Control, action: Callable, taille := Vector2(150, 74)) -> Button:
	var b := Button.new()
	b.text = t
	b.custom_minimum_size = taille
	b.add_theme_font_size_override("font_size", 28)
	for e in [["normal", Color("1d4a50")], ["hover", Color("25606a")], ["pressed", Color("3b8f8f")], ["focus", Color(1, 1, 1, 0)]]:
		var s := StyleBoxFlat.new()
		s.bg_color = e[1]
		s.set_corner_radius_all(12)
		b.add_theme_stylebox_override(e[0], s)
	b.pressed.connect(action)
	parent.add_child(b)
	return b
