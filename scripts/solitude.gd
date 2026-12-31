class_name Solitude
extends Node
## Essai de solitude, dans les grottes seulement (Region.discret). Le lieu se tait, et ce qu'on entend d'abord, c'est soi :
## le souffle de Soren dans son casque, ses pas sur la pierre et leur écho. Autour, des gouttes qui ne tombent jamais deux fois
## au même endroit, de loin en loin un bruit qu'on n'identifie pas, et très rarement deux ou trois notes de piano.
## Les sons viennent de vrais enregistrements, montés par outils/sons_solitude.py.

## Secondes entre deux gouttes, entre deux bruits lointains, entre deux phrases de piano.
const GOUTTES := Vector2(3.5, 12.0)
const LOINTAIN := Vector2(20.0, 48.0)
const PIANO := Vector2(120.0, 240.0)
## Niveau de chaque bruit lointain : ils n'ont pas tous la même force au départ.
const LOIN := [-2.0, -2.0, -12.0, -12.0, -14.0, -10.0, -6.0]
## Ré mineur, comme les cristaux chanteurs. Jamais plus de trois notes.
const PHRASES := [["re4", "la3"], ["la3", "do4", "re4"], ["fa4", "mi4"], ["mi4", "la3"], ["la4", "fa4", "re4"], ["re4", "fa4", "mi4"], ["do4", "la3"], ["la3", "mi4"]]

static var _sons := {}

var region: Node3D
## Un lieu sec : aucune goutte.
var sec := false
var _ici: Array[AudioStreamPlayer3D] = []
var _pas: Array[AudioStreamPlayer] = []
var _notes: Array[AudioStreamPlayer] = []
var _souffle: AudioStreamPlayer
var _k := 0
var _t_goutte := 2.0
var _t_loin := 11.0
var _t_piano := 50.0
var _calme := 0.0                  # secondes sans combat
var _effort := 0.0                 # 0 au repos, 1 hors d'haleine
var _immobile := 0.0
var _foulee := 0.0
var _dernier_pas := -1
var _derniers: Array[int] = []
var _phrase: Array = []
var _t_phrase := 0.0
var _eveille := false
## Pour les essais : ce qui a été joué.
var joues := {"goutte": 0, "loin": 0, "note": 0, "pas": 0}


static func son(nom: String) -> AudioStream:
	if not _sons.has(nom):
		_sons[nom] = load("res://sons/sol_%s.wav" % nom)
	return _sons[nom]


func _ready() -> void:
	region = get_parent()
	for i in 3:
		var v := AudioStreamPlayer3D.new()
		v.bus = &"Effets"
		v.unit_size = 20.0
		v.max_distance = 0.0
		v.attenuation_filter_cutoff_hz = 3200.0
		v.attenuation_filter_db = -14.0
		v.panning_strength = 1.4
		add_child(v)
		_ici.append(v)
	for i in 3:
		var v := AudioStreamPlayer.new()
		v.bus = &"Echo"
		add_child(v)
		_pas.append(v)
	for i in 3:
		var v := AudioStreamPlayer.new()
		v.bus = &"Musique"
		add_child(v)
		_notes.append(v)
	_souffle = AudioStreamPlayer.new()
	_souffle.stream = Sons.boucle("respire")
	_souffle.volume_db = -60.0
	add_child(_souffle)


func _exit_tree() -> void:
	_dormir()


func _dormir() -> void:
	if _eveille:
		_eveille = false
		_souffle.stop()
		Sons.resonner(false)


func _process(dt: float) -> void:
	var j := region.get_node_or_null("Joueur") as Joueur
	if j == null or Sons.muet:
		# Soren est passé dans la zone d'à côté
		_dormir()
		return
	if not _eveille:
		_eveille = true
		Sons.resonner(true)
		_souffle.play(randf() * 10.0)
	var v := Vector2(j.velocity.x, j.velocity.z).length()
	_calme = _calme + dt if _tranquille() else 0.0
	_respirer(dt, j, v)
	_marcher(dt, j, v)
	if not sec:
		_t_goutte -= dt
	if _t_goutte <= 0.0:
		_t_goutte = randf_range(GOUTTES.x, GOUTTES.y)
		if not _tomber(j):
			_poser(j, "goutte%d" % randi_range(1, 8), randf_range(5.0, 22.0), randf_range(0.5, 6.0), randf_range(-13.0, -5.0), randf_range(0.88, 1.12))
		joues.goutte += 1
	_couler(dt)
	if _calme > 6.0:
		_t_loin -= dt
		_t_piano -= dt
	if _t_loin <= 0.0:
		_t_loin = randf_range(LOINTAIN.x, LOINTAIN.y)
		var i := randi() % LOIN.size()
		while i in _derniers:
			i = randi() % LOIN.size()
		_derniers.append(i)
		if _derniers.size() > 3:
			_derniers.pop_front()
		_poser(j, "loin%d" % (i + 1), randf_range(28.0, 60.0), randf_range(-8.0, 8.0), LOIN[i] + randf_range(-3.0, 1.0), randf_range(0.9, 1.08))
		joues.loin += 1
	if _t_piano <= 0.0 and _calme > 20.0 and _phrase.is_empty():
		_t_piano = randf_range(PIANO.x, PIANO.y)
		_phrase = (PHRASES.pick_random() as Array).duplicate()
		_t_phrase = 0.0
	if not _phrase.is_empty():
		_t_phrase -= dt
		if _calme <= 0.0:
			# un combat commence : le piano se tait
			_phrase.clear()
		elif _t_phrase <= 0.0:
			_t_phrase = randf_range(2.3, 3.4)
			var n := _notes[_k % 3]
			_k += 1
			n.stream = son("note_" + _phrase.pop_front())
			n.volume_db = randf_range(-12.0, -9.0)
			n.play()
			joues.note += 1


# --- les gouttes qu'on voit : presque rien d'autre ne bouge -------------------------------------------------------
var _gouttes: Array = []            # [filet, rond, départ, arrivée, temps, durée de la chute, son]


## Une goutte se détache du plafond, de préférence devant Soren. Le bruit vient quand elle touche le sol. Faux : pas de plafond ici.
func _tomber(j: Joueur) -> bool:
	var e := j.get_world_3d().direct_space_state
	var a := j.camera.global_rotation.y + PI + randf_range(-0.9, 0.9) if randf() < 0.65 else randf() * TAU
	var d := randf_range(4.0, 15.0)
	var p := j.global_position + Vector3(-sin(a + PI) * d, 1.0, -cos(a + PI) * d)
	var haut := e.intersect_ray(PhysicsRayQueryParameters3D.create(p, p + Vector3(0, 16, 0), 1))
	var bas := e.intersect_ray(PhysicsRayQueryParameters3D.create(p, p - Vector3(0, 9, 0), 1))
	if haut.is_empty() or bas.is_empty() or haut.position.y - bas.position.y < 2.0 or _gouttes.size() >= 3:
		return false
	var filet := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(0.035, 0.30)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y
	m.albedo_color = Color(0.72, 0.88, 1.0, 0.75)
	q.material = m
	filet.mesh = q
	var rond := MeshInstance3D.new()
	var pl := PlaneMesh.new()
	pl.size = Vector2(0.9, 0.9)
	var mr := ShaderMaterial.new()
	mr.shader = load("res://shaders/rond.gdshader")
	pl.material = mr
	rond.mesh = pl
	rond.visible = false
	for n: MeshInstance3D in [filet, rond]:
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.top_level = true
		add_child(n)
	filet.global_position = haut.position
	rond.global_position = bas.position + bas.normal * 0.03
	_gouttes.append([filet, rond, haut.position, bas.position, 0.0, sqrt(2.0 * (haut.position.y - bas.position.y) / 9.8), "goutte%d" % randi_range(1, 8)])
	return true


func _couler(dt: float) -> void:
	for g in _gouttes.duplicate():
		g[4] += dt
		var t: float = g[4]
		if t < g[5]:
			g[0].global_position = Vector3(g[2].x, g[2].y - 4.9 * t * t, g[2].z)
			continue
		if g[0].visible:
			g[0].visible = false
			g[1].visible = true
			var v := _ici[_k % 3]
			_k += 1
			v.stream = son(g[6])
			v.global_position = g[3]
			v.volume_db = randf_range(-9.0, -3.0)
			v.pitch_scale = randf_range(0.88, 1.12)
			v.play()
		var k: float = (t - g[5]) / 0.9
		(g[1].mesh.material as ShaderMaterial).set_shader_parameter("t", k)
		if k >= 1.0:
			g[0].queue_free()
			g[1].queue_free()
			_gouttes.erase(g)


## Ni pirate en alerte, ni gros combat.
func _tranquille() -> bool:
	for p in get_tree().get_nodes_in_group("pirates"):
		if not p.etat in [Pirate.Etat.GARDE, Pirate.Etat.DOUTE, Pirate.Etat.RENDU]:
			return false
	for b in get_tree().get_nodes_in_group("boss"):
		if b.en_combat():
			return false
	return true


func _poser(j: Joueur, nom: String, loin: float, haut: float, db: float, hauteur: float) -> void:
	var a := randf() * TAU
	var v := _ici[_k % 3]
	_k += 1
	v.stream = son(nom)
	v.global_position = j.global_position + Vector3(cos(a) * loin, haut, sin(a) * loin)
	v.volume_db = db
	v.pitch_scale = hauteur
	v.play()


## Son souffle : on l'entend quand il s'arrête, et il s'emballe après un effort ou un coup.
func _respirer(dt: float, j: Joueur, v: float) -> void:
	var cible := clampf((v - 7.0) / 9.0, 0.0, 1.0)
	if j.energie < 30.0:
		cible = maxf(cible, 0.55)
	if _calme <= 0.0:
		cible = maxf(cible, 0.7)
	_effort = move_toward(_effort, cible, dt * (0.25 if cible > _effort else 0.07))
	_immobile = _immobile + dt if v < 0.6 else 0.0
	var db := lerpf(-26.0, -11.0, _effort) + (5.0 if _immobile > 1.2 else 0.0)
	# un seul souffle par casque : celui de la visière, pour que la buée suive ce qu'on entend
	var h := Haleine.de(j)
	var s: AudioStreamPlayer = h.voix if h else _souffle
	if h:
		_effort = maxf(_effort, smoothstep(Haleine.SEUIL, 1.0, h.effort))
		_souffle.stop()
	s.volume_db = lerpf(s.volume_db, db, 1.0 - exp(-dt * 2.0))
	s.pitch_scale = lerpf(s.pitch_scale, 0.94 + 0.3 * _effort + (0.18 * smoothstep(Haleine.SEUIL, 1.0, h.effort) if h else 0.0), 1.0 - exp(-dt * 1.5))


## Ses pas : jamais en rafale, même quand il file.
func _marcher(dt: float, j: Joueur, v: float) -> void:
	if not j.au_sol() or v < 1.2 or j.fonce():
		_foulee = minf(_foulee, 0.5)
		return
	_foulee += dt * clampf(1.6 + v * 0.25, 1.8, 3.2) * (0.8 if j.bas else 1.0)
	if _foulee < 1.0:
		return
	_foulee = 0.0
	var i := randi_range(1, 7)
	if i == _dernier_pas:
		i = i % 7 + 1
	_dernier_pas = i
	var p := _pas[_k % 3]
	_k += 1
	p.stream = son("pas%d" % i)
	p.volume_db = lerpf(-17.0, -11.0, clampf((v - 3.0) / 9.0, 0.0, 1.0)) - (9.0 if j.bas else 0.0) + randf_range(-2.0, 1.0)
	p.pitch_scale = randf_range(0.9, 1.08)
	p.play()
	joues.pas += 1
