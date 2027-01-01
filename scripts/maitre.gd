class_name Maitre
extends Node3D
## Le Maître du Conservatoire : un grand automate à la baguette, devant ses tuyaux. Il fait passer l'examen de langue.
## Il dit un mot, Soren obéit. Mais seulement si le Maître a dit « soua » d'abord : sans politesse, un Oumé n'obéit pas.
## L'origine est au sol de la tribune ; il regarde vers -z.

const PIECES := "res://scenes/region/conservatoire/piece_maitre_%s.res"
const MOTS := {"saute": "nou-mé", "baisse": "ké-ssa", "immobile": "i-laï", "frappe": "to-ro"}
const SENS := {"saute": "saute", "baisse": "baisse-toi", "immobile": "ne bouge plus", "frappe": "frappe"}
## [geste, poli, secondes pour répondre]
const PHRASES := [
	[["saute", true, 3.2], ["frappe", true, 3.2], ["baisse", true, 3.2]],
	[["baisse", true, 2.8], ["saute", false, 2.2], ["immobile", true, 2.8], ["frappe", false, 2.2], ["saute", true, 2.6]],
	[["frappe", true, 2.3], ["baisse", false, 1.9], ["saute", true, 2.2], ["saute", false, 1.9], ["immobile", true, 2.4], ["baisse", true, 2.2], ["frappe", true, 2.0]],
]
const FIN := ["« Ti-so la vou-né… »", "« Ti-so la… médiocre. »", "« C'était médiocre. »", "« C'est déjà beaucoup, pour quelqu'un qui n'a pas d'oreilles. »", "« Le cours est terminé. Il n'y a plus d'élèves. Rallumez la soufflerie en partant. »"]
## Le milieu de la scène, dans le repère du monde.
@export var scene := Vector3.ZERO
@export var tuyaux := PackedVector3Array()
var _region: Region
var _corps: Node3D
var _tete: Node3D
var _bras: Array[Node3D] = []
var _gestes: Gestes
var _etat := "dort"                   # dort, attend, annonce, ecoute, rate, accord, fin, parti
var _p := 0                           # la phrase
var _i := 0                           # le mot
var _t := 0.0
var _temps := 0.0
var _coup := 0.0
var _rates := 0
var _dit := 0.0
var _feux: Array[StandardMaterial3D] = []


func _ready() -> void:
	add_to_group("scannables")
	var p := get_parent()
	while p and not p is Region:
		p = p.get_parent()
	_region = p
	_corps = Node3D.new()
	add_child(_corps)
	_corps.add_child(Ville.piece(PIECES % "corps"))
	_tete = Node3D.new()
	_tete.position = Vector3(0, 2.05, 0)
	_corps.add_child(_tete)
	_tete.add_child(Ville.piece(PIECES % "tete"))
	for s: float in [-1.0, 1.0]:
		var b := Node3D.new()
		b.position = Vector3(s * 0.46, 1.62, 0)
		b.scale.x = s
		_corps.add_child(b)
		b.add_child(Ville.piece(PIECES % ("baguette" if s > 0.0 else "bras")))
		_bras.append(b)
	for i in tuyaux.size():
		var m := MeshInstance3D.new()
		m.mesh = SphereMesh.new()
		m.mesh.radius = 0.16
		m.mesh.height = 0.34
		m.mesh.radial_segments = 10
		m.mesh.rings = 5
		var f := StandardMaterial3D.new()
		f.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.material_override = f
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.top_level = true
		add_child(m)
		m.global_position = tuyaux[i]
		_feux.append(f)
	if _region.langue:
		_etat = "parti"
		_p = PHRASES.size()


func centre() -> Vector3:
	return global_position + Vector3(0, 1.7, 0)


func fiche() -> Array:
	return ["maitre", "LE MAÎTRE DES VOIX", "Un automate de concert. " + ("Il range ses partitions. Il les a déjà rangées." if _region and _region.langue else "Il attend, la baguette levée, un élève qui sache quatre mots.")]


func _mots_sus() -> int:
	var n := 0
	for g in MOTS:
		n += 1 if _region.fait("mot_" + g) else 0
	return n


func _dire(t: String, d: float, oume := "") -> void:
	_region.hud.dire(t, d)
	if oume != "":
		Repetiteur.syllabes(self, oume, 0.62, 4.0)


func _sur_scene() -> bool:
	var d := _region.joueur.global_position - scene
	return Vector2(d.x, d.z).length() < 2.5 and absf(d.y) < 2.2


func _accord(n: int) -> void:
	for k in [1.0, 1.25, 1.5, 2.0].slice(0, 2 + n):
		Sons.jouer("tuyau", -6.0, k * 0.75)


func _annoncer() -> void:
	var m: Array = PHRASES[_p][_i]
	_etat = "annonce"
	_t = 0.0
	_temps = m[2]
	_coup = 1.0
	var t: String = MOTS[m[0]]
	t = ("« Soua, %s ! »" % t) if m[1] else ("« %s ! »" % (t[0].to_upper() + t.substr(1)))
	if _rates >= 2:
		t += "   (%s%s)" % [SENS[m[0]], "" if m[1] else ", mais il n'a pas dit « soua »"]
	_dire(t, minf(2.4, m[2] + 0.4), ("soua-" if m[1] else "") + MOTS[m[0]])
	_gestes.vider()


func _rater(pourquoi: String) -> void:
	_etat = "rate"
	_t = 0.0
	_rates += 1
	_dire(pourquoi, 3.0, "né-né")
	Sons.jouer_ici("toc", global_position + Vector3(0, 1.5, 0), 2.0, 0.6)


func _physics_process(dt: float) -> void:
	_t += dt
	_dit -= dt
	_coup = maxf(0.0, _coup - dt * 2.2)
	var j := _region.joueur
	if _gestes == null:
		_gestes = Gestes.new(j)
	_gestes.suivre()
	var la := _sur_scene()
	match _etat:
		"dort":
			if la and _dit <= 0.0:
				_dit = 9.0
				if _mots_sus() < 4:
					_dire("« Ou-ma ti ké rou-vé ? Né. » Il te montre la sortie, puis quatre de ses doigts.", 4.5, "ou-ma-ti-ké-rou-vé")
				else:
					_etat = "attend"
					_t = 0.0
					_dire("« Ah. » Il lève sa baguette. Reste sur le cercle, et fais ce qu'il dit.", 3.5, "a")
		"attend":
			if not la:
				_etat = "dort"
				_dit = 1.0
			elif _t > 3.6:
				_i = 0
				_annoncer()
		"annonce":
			if not la:
				_rater("Tu as quitté la scène. Il soupire, et il attend.")
			else:
				var m: Array = PHRASES[_p][_i]
				var fait: bool = _gestes.faits.has(m[0])
				var bon := false
				if m[1] and m[0] == "immobile":
					if _t < 0.7:
						_gestes.vider()
					elif not _gestes.immobile():
						_rater("« I-laï » : il ne fallait plus bouger.")
						return
					bon = _t > _temps
				elif m[1]:
					bon = fait or m[0] == "baisse" and _t > 0.9 and _gestes.baisse()
					if not bon and _t > _temps:
						_rater("Trop tard. Il recommence depuis le début de la phrase.")
						return
				else:
					if fait and _t > 0.25:
						_rater("Il n'a pas dit « soua ». On n'obéit pas à quelqu'un qui ne demande pas poliment.")
						return
					bon = _t > _temps
				if bon:
					_i += 1
					Sons.jouer_ici("tic", global_position + Vector3(0, 2, 0), 2.0, 1.0)
					_etat = "ecoute"
					_t = 0.0
					if _i >= PHRASES[_p].size():
						_etat = "accord"
						_rates = 0
						_accord(_p)
		"ecoute":
			if _t > (0.75 if _p < 2 else 0.45) and j.au_sol():
				_annoncer()
		"rate":
			if _t > 3.0 and la:
				_i = 0
				_annoncer()
		"accord":
			if _t > 2.4:
				_p += 1
				_i = 0
				if _p >= PHRASES.size():
					_etat = "fin"
					_t = 0.0
				elif _p == 1:
					_dire("« Soua » d'abord : c'est de la politesse. S'il l'oublie, n'obéis pas.", 4.5)
					_etat = "attend"
					_t = -1.6
				else:
					_etat = "attend"
					_t = 1.6
		"fin":
			var k := int(_t / 3.4)
			if k >= FIN.size():
				_etat = "parti"
				_region.langue = true
				_region.faire("langue_oume")
				Sons.jouer("souvenir", -4.0, 1.2)
				_region.hud.dire("La visière a assez de mots, maintenant. Tu comprends la langue des Oumé.", 6.0)
			elif k != _i:
				_i = k
				_coup = 0.6
				_dire(FIN[k], 3.3, ["ti-so-la-vou-né", "ti-so-la-mé", "sé-té-mé-dio", "sé-dé-ja-bo-kou", "lé-kour-é-té"][k])
			elif k == 0 and _t < dt * 1.5:
				_dire(FIN[0], 3.3, "ti-so-la-vou-né")
	for i in _feux.size():
		var on := i * PHRASES.size() < _p * _feux.size()
		_feux[i].albedo_color = Color("ffcf6a") if on else Color(0.16, 0.22, 0.34)
	# le corps : il bat la mesure, il se penche vers l'élève
	var vit := _t if _etat != "dort" else Time.get_ticks_msec() * 0.001
	_bras[1].rotation.x = lerpf(_bras[1].rotation.x, 2.3 - 1.5 * _coup if _etat in ["annonce", "ecoute", "attend", "accord"] else 1.1 + 0.05 * sin(vit), 1.0 - exp(-14.0 * dt))
	_bras[0].rotation.x = lerpf(_bras[0].rotation.x, 0.5 + 0.8 * _coup if _etat != "accord" else 2.4, 1.0 - exp(-9.0 * dt))
	_corps.rotation.x = lerpf(_corps.rotation.x, 0.10 if _etat in ["annonce", "rate"] else 0.0, 1.0 - exp(-5.0 * dt))
	var l := to_local(j.global_position)
	_tete.rotation.y = lerp_angle(_tete.rotation.y, clampf(atan2(-l.x, -l.z), -1.0, 1.0), 1.0 - exp(-3.0 * dt))
	_tete.rotation.x = lerpf(_tete.rotation.x, -0.25 - 0.25 * _coup, 1.0 - exp(-8.0 * dt))
	_tete.rotation.z = 0.22 * sin(_t * 7.0) * (1.0 if _etat == "rate" and _t < 1.6 else 0.0)
