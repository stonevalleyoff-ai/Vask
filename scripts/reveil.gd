class_name Reveil
extends Node
## Après le crash : Soren se relève face à l'étoile, son vaisseau lui répond, le titre s'affiche, et le jeu commence.

const REPLIQUES := [
	["soren", "in_reveil", "Aïe... Ma tête.", 4.3],
	["creancier", "in_mort", "Réacteur... mort. Il me faudrait... beaucoup... d'énergie.", 0.7],
	["soren", "in_trouver", "Je vais... en trouver.", 0.6],
	["creancier", "in_temps", "Prenez... votre temps.", 0.6],
]
## Vrai quand on revoit l'introduction depuis l'écran de départ : retour au menu à la fin.
var revu := false
var region: Region
var _t := 0.0
var _cam: Camera3D
var _blanc: ColorRect
var _titre: Label
var _dialogue: Dialogue
var _souffle: AudioStreamPlayer
var _t_titre := -1.0
var _pas := 0
var _fini := false


func _ready() -> void:
	var j := region.joueur
	j.actif = false
	region.hud.visible = false
	_cam = Camera3D.new()
	_cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_cam.fov = 78.0
	_cam.near = 0.05
	_cam.far = j.camera.far
	add_child(_cam)
	_cam.make_current()
	var c := CanvasLayer.new()
	c.layer = 7
	add_child(c)
	_titre = Label.new()
	var f := FontVariation.new()
	f.base_font = ThemeDB.fallback_font
	f.variation_embolden = 0.6
	f.spacing_glyph = 38
	_titre.add_theme_font_override("font", f)
	_titre.add_theme_font_size_override("font_size", 170)
	_titre.add_theme_color_override("font_color", Color("f4e26a"))
	_titre.add_theme_color_override("font_shadow_color", Color(0.02, 0.07, 0.09, 0.6))
	_titre.add_theme_constant_override("shadow_offset_y", 6)
	_titre.text = "VASK"
	_titre.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_titre.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_titre.set_anchors_preset(Control.PRESET_FULL_RECT)
	_titre.offset_left = 38
	_titre.offset_bottom = -90
	_titre.modulate.a = 0.0
	_titre.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(_titre)
	_blanc = ColorRect.new()
	_blanc.color = Color(1, 0.97, 0.90, 1)
	_blanc.set_anchors_preset(Control.PRESET_FULL_RECT)
	_blanc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_child(_blanc)
	# ce que l'on voit d'abord, couché sur le flanc : l'écrou du cockpit, et la tasse
	var o: Node3D = load("res://modeles/bord/main.glb").instantiate()
	var mat := StandardMaterial3D.new()
	mat.albedo_texture = load("res://modeles/bord/main_c.jpg")
	mat.roughness = 0.5
	for q in [["ecrou", Vector3(-0.50, 0.012, -0.20), Vector3(PI / 2.0, 0, 0.4), 1.5], ["tasse", Vector3(-0.86, 0.05, -0.62), Vector3(1.35, 0.9, 0), 1.0]]:
		var n := MeshInstance3D.new()
		n.mesh = (o.find_child(q[0], true, false) as MeshInstance3D).mesh
		n.material_override = mat
		n.rotation = q[2]
		n.scale = Vector3.ONE * q[3]
		region.add_child(n)
		n.global_position = j.global_position + q[1]
	o.queue_free()
	_dialogue = Dialogue.new()
	add_child(_dialogue)
	_dialogue.suite(REPLIQUES.map(func(r): return r.duplicate()))
	_souffle = AudioStreamPlayer.new()
	_souffle.stream = Sons.boucle("respire")
	_souffle.volume_db = -6.0
	_souffle.bus = &"Effets"
	add_child(_souffle)
	_souffle.play()
	Sons.jouer("fige", -9.0, 1.6)
	get_tree().create_timer(0.8, false).timeout.connect(func(): if not _fini and _t_titre < 0.0: Sons.jouer("tousse", -5.0, 0.92))


func _unhandled_input(e: InputEvent) -> void:
	if _t > 1.0 and (e is InputEventScreenTouch and e.pressed or e is InputEventKey and e.pressed or e is InputEventMouseButton and e.pressed or e is InputEventJoypadButton and e.pressed):
		if _t_titre >= 0.0:
			if _t_titre < 3.0:
				_t_titre = 3.0
		else:
			_dialogue.couper()
			_t = maxf(_t, 9.0)


func _process(dt: float) -> void:
	if _fini:
		return
	_t += dt
	var j := region.joueur
	var p := j.global_position
	_blanc.color.a = 1.0 - smoothstep(0.5, 3.2, _t) * (0.86 + 0.14 * smoothstep(3.0, 4.0, _t))
	# couché sur le flanc, à genoux, puis debout ; le regard trouve l'étoile, puis le désert
	var genou := smoothstep(2.0, 4.4, _t)
	var debout := smoothstep(5.6, 8.2, _t)
	var vacille := (1.0 - smoothstep(6.0, 9.5, _t)) * smoothstep(1.6, 3.0, _t)
	var haut := 0.26 + 0.62 * genou + 0.72 * debout
	var lacet := lerp_angle(lerp_angle(1.15, 0.247, smoothstep(2.4, 5.4, _t)), j._lacet, smoothstep(9.0, 12.5, _t))
	var tangage := lerpf(lerpf(-0.42, -0.95, smoothstep(1.4, 2.6, _t)), 0.14, smoothstep(3.0, 5.6, _t)) * (1.0 - smoothstep(9.0, 12.5, _t))
	_cam.global_position = p + Vector3(sin(_t * 1.1) * 0.05 * vacille, haut + sin(_t * 1.9) * 0.02 * vacille, 0)
	_cam.rotation = Vector3(tangage + sin(_t * 1.5) * 0.03 * vacille, lacet, lerpf(1.05, 0.0, smoothstep(1.4, 4.0, _t)) + sin(_t * 0.9) * 0.05 * vacille)
	_souffle.volume_db = lerpf(-6.0, -30.0, smoothstep(7.0, 12.0, _t))
	if _pas == 0 and _t > 4.0:
		_pas = 1
		Sons.jouer("atterrir", -14.0, 0.8)
	elif _pas == 1 and _t > 7.6:
		_pas = 2
		Sons.jouer("atterrir", -11.0, 0.9)
	if _t_titre < 0.0 and _t > 9.5 and not _dialogue.occupe():
		_t_titre = 0.0
		var m := AudioStreamPlayer.new()
		m.stream = load("res://sons/titre_musique.ogg")
		m.bus = &"Musique"
		m.finished.connect(m.queue_free)
		get_tree().root.add_child(m)
		m.play()
	if _t_titre >= 0.0:
		_t_titre += dt
		_titre.modulate.a = smoothstep(0.35, 1.3, _t_titre) * (1.0 - smoothstep(4.0, 5.0, _t_titre))
		_titre.scale = Vector2.ONE * (1.0 + 0.02 * _t_titre)
		_titre.pivot_offset = _titre.size / 2.0
		if _t_titre > 5.1:
			_finir()


func _finir() -> void:
	_fini = true
	if revu:
		get_tree().change_scene_to_file.call_deferred("res://scenes/titre.tscn")
		return
	var j := region.joueur
	j.orienter(j._lacet, 0.0)
	j.camera.make_current()
	j.actif = true
	region.hud.visible = true
	region.hud._voile = 0.25
	Sons.jouer("scan", -8.0, 0.8)
	queue_free()
