class_name Haleine
extends Control
## L'air dans le casque, et l'eau dessus.
## Soren s'essouffle quand il sprinte longtemps : son souffle s'entend, la buée monte sur le bas du verre et se regonfle à
## chaque expiration, puis s'en va quand il ralentit. Quand sa tête passe sous l'eau, la surface monte sur la visière et le
## monde s'étouffe ; à la sortie, des gouttes glissent sur le verre et sèchent.

## Secondes de sprint, élan plein, pour être hors d'haleine.
const MONTEE := 7.0
## Secondes pour retrouver son souffle, à l'arrêt (en marchant, c'est moitié plus long).
const RETOUR := 7.0
## Secondes que met la buée à quitter le verre, une fois le souffle revenu.
const BUEE := 5.0
## En dessous de cet effort, rien ne se voit ni ne s'entend.
const SEUIL := 0.22
## Où Soren expire, en secondes, dans la boucle « respire » : la buée se regonfle là.
const SOUFFLES := [[1.35, 2.15], [4.8, 5.4], [8.4, 8.9], [11.45, 12.05]]
## Secondes que mettent les gouttes à sécher.
const SECHAGE := 6.5
## Hauteur de verre, de part et d'autre des yeux.
const VERRE := 0.22

var joueur: Joueur
var effort := 0.0
var voix := AudioStreamPlayer.new()
var _buee := 0.0
var _bouffee := 0.0
var _mouille := 0.0
var _age := 99.0
var _sous := false
var _temps := 0.0
var _fond := ColorRect.new()
var _m := ShaderMaterial.new()


## Le souffle du casque où se trouve ce Soren-là.
static func de(j: Joueur) -> Haleine:
	if j == null or not j.is_inside_tree():
		return null
	for h: Haleine in j.get_tree().get_nodes_in_group("haleines"):
		if h.joueur == j:
			return h
	return null


func _ready() -> void:
	add_to_group("haleines")
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var b := FastNoiseLite.new()
	b.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	b.frequency = 0.045
	b.fractal_octaves = 3
	_m.shader = load("res://shaders/buee.gdshader")
	_m.set_shader_parameter("bruit", ImageTexture.create_from_image(b.get_seamless_image(128, 128)))
	_fond.material = _m
	_fond.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fond.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_fond.visible = false
	add_child(_fond)
	voix.stream = Sons.boucle("respire")
	voix.volume_db = -60.0
	voix.bus = &"Effets"
	add_child(voix)
	voix.play(randf() * 10.0)


func _exit_tree() -> void:
	if _sous:
		_etouffer(false)


func _process(dt: float) -> void:
	if joueur == null or not is_instance_valid(joueur):
		return
	_temps += dt
	_essouffler(dt)
	_mouiller(dt)
	var vu := _buee > 0.01 or _mouille > 0.0 or _sous
	_fond.visible = vu
	if vu:
		_m.set_shader_parameter("ratio", size.x / maxf(size.y, 1.0))
		_m.set_shader_parameter("temps", _temps)
		_m.set_shader_parameter("buee", _buee)
		_m.set_shader_parameter("bouffee", _bouffee)
		_m.set_shader_parameter("mouille", _mouille)
		_m.set_shader_parameter("age", _age)


## L'effort monte quand Soren court de toutes ses jambes ; glisser sur le verre ou tomber ne coûte rien.
func _essouffler(dt: float) -> void:
	var kmh := joueur.vitesse_kmh()
	var sprint := joueur.au_sol() and not joueur.surfe() and joueur.elan > 0.5 and kmh > 30 and joueur.immersion < 0.5
	if sprint:
		effort = minf(1.0, effort + dt / MONTEE * (0.55 + 0.45 * joueur.elan))
	elif joueur.au_sol() or joueur.immersion > 0.5:
		effort = maxf(0.0, effort - dt / RETOUR * (1.0 if kmh < 8 else 0.65))
	var e := smoothstep(SEUIL, 1.0, effort)
	# la buée suit l'effort, mais elle met du temps à partir
	_buee = maxf(e, _buee - dt / BUEE) if not _sous else maxf(0.0, _buee - dt)
	# elle se regonfle quand il expire
	var p := voix.get_playback_position()
	var dehors := false
	for s: Array in SOUFFLES:
		dehors = dehors or (p >= s[0] and p <= s[1])
	_bouffee = move_toward(_bouffee, 1.0 if dehors else 0.0, dt * (5.0 if dehors else 0.9))
	# le souffle : dans les lieux où l'essai de solitude le règle déjà, on le lui laisse
	var r := joueur.get_parent()
	if Sons.muet:
		voix.volume_db = -60.0
	elif not (r and r.has_method("discret") and r.discret()):
		voix.volume_db = lerpf(voix.volume_db, lerpf(-34.0, -10.0, e) if e > 0.0 else -60.0, 1.0 - exp(-dt * 2.5))
		voix.pitch_scale = lerpf(voix.pitch_scale, 1.0 + 0.42 * e, 1.0 - exp(-dt * 1.5))


## L'eau : la zone dit combien il y en a au-dessus des pieds, on en tire où passe la surface sur le verre.
func _mouiller(dt: float) -> void:
	var h := -9.0                    # hauteur de l'eau au-dessus des yeux
	if joueur.immersion > 0.05:
		h = joueur.global_position.y + joueur.immersion - joueur.camera.global_position.y
	var ligne := clampf(h / VERRE, -2.0, 2.0)
	_m.set_shader_parameter("ligne", ligne)
	var sous := h > 0.0
	if sous != _sous:
		_sous = sous
		_etouffer(sous)
		if sous:
			Sons.jouer("bulle", -9.0, 0.8)
	if ligne > -1.0:
		# l'eau touche le verre : il ruisselle
		_mouille = 1.0
		_age = 0.0
	elif _mouille > 0.0:
		_age += dt
		_mouille = maxf(0.0, 1.0 - _age / SECHAGE)


## Sous l'eau, tous les sons deviennent sourds.
func _etouffer(oui: bool) -> void:
	var b := AudioServer.get_bus_index(&"Master")
	var i := -1
	for k in AudioServer.get_bus_effect_count(b):
		if AudioServer.get_bus_effect(b, k) is AudioEffectLowPassFilter:
			i = k
	if i < 0:
		if not oui:
			return
		var f := AudioEffectLowPassFilter.new()
		f.cutoff_hz = 650.0
		f.resonance = 0.6
		# avant le limiteur, pour qu'il garde le dernier mot
		AudioServer.add_bus_effect(b, f, 0)
		i = 0
	AudioServer.set_bus_effect_enabled(b, i, oui)
